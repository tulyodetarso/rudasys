"""Calibração do detector de caixote contra os exemplos tirados das aulas do Rudá.

    python scripts/calibrar_caixote.py --conjunto universo/calibracao_caixote.csv

Para cada exemplo, roda o detector só com dados até a data-limite (sem olhar o futuro) e confere:
  - exemplo positivo (esperado=1): saiu sinal válido (A ou B) perto do fim da caixa?
  - exemplo negativo (esperado=0): o sistema ficou de fora (nenhum A/B na janela)?
Depois testa uma grade de parâmetros "a calibrar" e mostra qual concorda mais com o Rudá.
Os exemplos ouro (do próprio Rudá) pesam o dobro dos prata (alunos).

Gera dados/_calibracao.md (e o mesmo texto no resumo do GitHub Actions).
"""
from __future__ import annotations

import argparse
import itertools
import os
import sys
from dataclasses import replace
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.data.base import Ativo, Classe  # noqa: E402
from rudasys.data.store import Armazem  # noqa: E402
from rudasys.data.yahoo import Yahoo  # noqa: E402
from rudasys.setups.caixote import ParamsCaixote, varrer  # noqa: E402

FOLGA_ANTES = pd.Timedelta(days=21)   # o rompimento pode vir um pouco antes da data lida no print
GRADE = {
    "amplitude_max_atr": [11.0, 15.0, 20.0],
    "tolerancia_toque_atr": [0.5, 0.75],
    "obstaculo_k_atr": [2.0, 3.0, 4.0],
    "medias_modo": ["acima", "estrito"],
    "volume_x_media": [1.3, 1.6],
    "rompe_max_atr": [1.5, 99.0],
}
FIXOS = {"janela_max": 250}
INTEIROS = {"janela_max"}


def _rodar(args):
    conj, dados, p, combo = args
    return {**combo, **pontuar(avaliar(conj, dados, p))}


def carregar_dados(conj: pd.DataFrame, arm: Armazem) -> dict[str, pd.DataFrame]:
    fonte, dados = Yahoo(), {}
    for (simbolo, classe, sf), _ in conj.groupby(["simbolo", "classe", "simbolo_fonte"], dropna=False):
        ativo = Ativo(simbolo=simbolo, classe=Classe(classe), simbolo_fonte=None if pd.isna(sf) else sf)
        df = arm.ler(ativo)
        if df.empty or df.index.min() > pd.Timestamp("2008-06-01"):
            try:
                novo = fonte.historico_diario(ativo, date(2005, 1, 1), date.today())
                if not novo.empty:
                    df = arm.salvar(ativo, novo, "yahoo")
            except Exception as e:  # noqa: BLE001
                print(f"  {simbolo}: falha no download ({e})")
        dados[simbolo] = df
        print(f"  {simbolo:8s} {len(df):5d} candles")
    return dados


def avaliar(conj: pd.DataFrame, dados: dict[str, pd.DataFrame], p: ParamsCaixote) -> pd.DataFrame:
    linhas = []
    for _, ex in conj.iterrows():
        df = dados.get(ex["simbolo"])
        ini, fim, ate = (pd.Timestamp(ex[c]) for c in ("caixa_ini", "caixa_fim", "rompe_ate"))
        base = {"id": ex["id"], "simbolo": ex["simbolo"], "esperado": int(ex["esperado"]), "peso": ex["peso"]}
        if df is None or df.empty or df.index.min() > ini - pd.Timedelta(days=400):
            linhas.append({**base, "resultado": "sem dados"})
            continue
        recorte = df[(df.index >= ini - pd.Timedelta(days=800)) & (df.index <= ate)]
        usa_vol = Classe(ex["classe"]).usa_volume
        desde = (fim - FOLGA_ANTES) if ex["esperado"] == 1 else ini
        s = varrer(recorte, usa_volume=usa_vol, p=p, desde=desde)
        validos = s[s["classe_trade"].isin(["A", "B"])] if not s.empty else s
        melhor = (validos if not validos.empty else s).iloc[0] if not s.empty else None
        if ex["esperado"] == 1:
            res = "acertou" if not validos.empty else ("viu e descartou" if not s.empty else "não viu")
        else:
            res = "acertou (ficou de fora)" if validos.empty else "errou (deu sinal)"
        d = {**base, "resultado": res}
        if melhor is not None:
            itens = [k[5:] for k, v in melhor.items() if k.startswith("item_") and not v]
            d.update({"data_sinal": melhor["date"].date(), "classe": melhor["classe_trade"],
                      "caixa": f"{melhor['inicio_caixa'].date()} ({melhor['candles_caixa']} candles)",
                      "faixa": f"{melhor['fundo']:.2f}–{melhor['topo']:.2f}", "nota": melhor["nota"],
                      "itens_falhos": ", ".join(itens) or "—", "obs": melhor["observacoes"]})
        linhas.append(d)
    return pd.DataFrame(linhas)


def pontuar(r: pd.DataFrame) -> dict:
    r = r[r["resultado"] != "sem dados"]
    w = r["peso"].map({"ouro": 2.0, "prata": 1.0})
    ok = r["resultado"].str.startswith("acertou")
    pos, neg = r["esperado"] == 1, r["esperado"] == 0
    sens = (ok & pos).mul(w).sum() / w[pos].sum() if pos.any() else float("nan")
    espec = (ok & neg).mul(w).sum() / w[neg].sum() if neg.any() else float("nan")
    return {"sensibilidade": sens, "especificidade": espec, "equilibrada": (sens + espec) / 2,
            "pos_ok": int((ok & pos).sum()), "pos": int(pos.sum()), "neg_ok": int((ok & neg).sum()), "neg": int(neg.sum())}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--conjunto", default="universo/calibracao_caixote.csv")
    ap.add_argument("--dados", default="dados")
    ap.add_argument("--sem-grade", action="store_true")
    a = ap.parse_args()
    conj = pd.read_csv(a.conjunto, comment="#")
    arm = Armazem(a.dados)
    print("baixando/lendo dados...")
    dados = carregar_dados(conj, arm)

    atual = ParamsCaixote()
    r0 = avaliar(conj, dados, atual)
    s0 = pontuar(r0)

    grade = []
    if not a.sem_grade:
        from concurrent.futures import ProcessPoolExecutor
        chaves = list(GRADE)
        tarefas = []
        for valores in itertools.product(*GRADE.values()):
            combo = dict(zip(chaves, valores))
            tarefas.append((conj, dados, replace(atual, **FIXOS, **combo), combo))
        with ProcessPoolExecutor(max_workers=os.cpu_count()) as ex:
            grade = list(ex.map(_rodar, tarefas, chunksize=2))
        grade = pd.DataFrame(grade).sort_values(["equilibrada", "sensibilidade"], ascending=False)

    md = ["# Calibração do caixote contra os exemplos do Rudá", "",
          f"{len(conj)} exemplos ({(conj['esperado'] == 1).sum()} positivos, {(conj['esperado'] == 0).sum()} negativos). "
          "Ouro (Rudá) pesa 2, prata (alunos) pesa 1.", "",
          "## Parâmetros atuais", "",
          f"- Positivos com sinal válido: {s0['pos_ok']}/{s0['pos']} (sensibilidade ponderada {s0['sensibilidade']:.0%})",
          f"- Negativos em que ficou de fora: {s0['neg_ok']}/{s0['neg']} (especificidade ponderada {s0['especificidade']:.0%})",
          f"- Acurácia equilibrada: {s0['equilibrada']:.0%}", "",
          r0.fillna("").to_markdown(index=False), ""]
    if len(grade):
        md += ["## Melhores combinações da grade", "", grade.head(10).to_markdown(index=False, floatfmt=".2f"), ""]
        melhor = grade.iloc[0]
        pm = replace(atual, **FIXOS, **{k: (melhor[k] if isinstance(GRADE[k][0], str) else float(melhor[k])) for k in GRADE})
        rm = avaliar(conj, dados, pm)
        md += ["## Detalhe com a melhor combinação", "", rm.fillna("").to_markdown(index=False), ""]
    texto = "\n".join(md)
    Path(a.dados, "_calibracao.md").write_text(texto)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(texto)
    print(texto)


if __name__ == "__main__":
    main()
