"""Simulação de CARTEIRA como o Rudá opera: poucos trades, filtros de seleção e gestão de risco.

    python scripts/carteira.py

Lê as bases dos backtests (dados/_base_caixote.parquet, dados/_base_ltb.parquet) e simula a conta:
  - risco por trade: A = 2%, B = 1% (decisão do Tulyo); stop de pânico de 2% já embutido no R;
  - no máximo N posições abertas, no máximo 1 por setor ("não abrir duas do mesmo setor: vira um trade só");
  - MME5 na curva de capital: abaixo dela, baixa a mão pela metade (Aula 27: "afastou da cinco, baixa a mão");
Filtros de seleção (testados um a um e juntos):
  - mercado: S&P 500 acima da MM200 e MM50 subindo;
  - setor: ETF do setor acima da MM50 e EMA20 acima da MM50 (aula: "ler o ETF do setor primeiro");
  - earnings: não entra se tem resultado trimestral nos próximos 7 dias (o Rudá não opera notícia, mas checa earnings).
Só o período de desenvolvimento (até o cofre) entra no relatório: os 2 últimos anos seguem trancados.
Saída: dados/_carteira.md
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.data.base import Ativo, Classe  # noqa: E402
from rudasys.data.store import Armazem  # noqa: E402

COFRE = pd.Timestamp("2025-01-01")
FIM_DEV = COFRE - pd.Timedelta(days=90)
INICIO = pd.Timestamp("2008-01-01")


def setor_ok(arm: Armazem, etfs: list[str]) -> dict[str, pd.Series]:
    out = {}
    for e in etfs:
        df = arm.ler(Ativo(simbolo=e, classe=Classe.ACAO))
        if df.empty:
            continue
        c = df["close"]
        m50 = c.rolling(50).mean()
        e20 = c.ewm(span=20, adjust=False).mean()
        out[e] = ((c > m50) & (e20 > m50)).astype(float).where(m50.notna())
    return out


def simular(sinais: pd.DataFrame, col_r: str, max_pos: int = 5, mme5: bool = True,
            stops_seguidos: int | None = None, risco_reduzido: float = 0.005) -> dict:
    """stops_seguidos: regra da A06 (2:32 / 'depois de 5 stops baixar para 0,5%') — volta ao normal no 1º ganho."""
    # R vazio = não entraria (ex.: abriu esticado além do alvo); sem isso o NaN contamina a curva
    s = sinais[sinais[col_r].notna()].sort_values(["date", "prioridade"]).reset_index(drop=True)
    capital, curva, resultados = 1.0, [1.0], []
    seq = 0
    abertas: list[dict] = []        # {saida, setor, simbolo, risco_valor, r}
    for d, grupo in s.groupby("date", sort=True):
        # fecha as que saíram antes deste dia
        ainda = []
        for p in sorted(abertas, key=lambda x: x["saida"]):
            if p["saida"] < d:
                capital += p["risco_valor"] * p["r"]
                curva.append(capital)
                resultados.append(p["r"])
                seq = seq + 1 if p["r"] < 0 else 0
            else:
                ainda.append(p)
        abertas = ainda
        for r in grupo.itertuples():
            if len(abertas) >= max_pos:
                break
            if any(p["setor"] == r.setor for p in abertas if isinstance(r.setor, str)) or \
               any(p["simbolo"] == r.simbolo for p in abertas):
                continue
            risco = 0.02 if r.classe_regra == "A" else 0.01
            if stops_seguidos and seq >= stops_seguidos:
                risco = min(risco, risco_reduzido)
            if mme5 and len(curva) >= 6:
                ema = pd.Series(curva).ewm(span=5, adjust=False).mean().iat[-1]
                if capital < ema:
                    risco /= 2
            abertas.append({"saida": r.saida, "setor": r.setor, "simbolo": r.simbolo,
                            "risco_valor": capital * risco, "r": getattr(r, col_r)})
    for p in abertas:
        capital += p["risco_valor"] * p["r"]
        curva.append(capital)
        resultados.append(p["r"])
    curva = np.array(curva)
    dd = (curva / np.maximum.accumulate(curva) - 1).min()
    anos = (s["date"].max() - s["date"].min()).days / 365.25 if len(s) else 1
    res = np.array(resultados)
    return {"trades": len(res), "trades_ano": len(res) / max(anos, 1e-9), "acerto": float((res > 0).mean()) if len(res) else np.nan,
            "expectativa_R": float(res.mean()) if len(res) else np.nan,
            "retorno_total": float(capital - 1), "ao_ano": float(capital ** (1 / max(anos, 1e-9)) - 1) if capital > 0 else -1.0,
            "pior_queda": float(dd)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default="dados")
    ap.add_argument("--universo", default="universo/sp500.csv")
    ap.add_argument("--max-pos", type=int, default=5)
    a = ap.parse_args()
    arm = Armazem(a.dados)
    uni = pd.read_csv(a.universo)
    setor = dict(zip(uni["simbolo"], uni.get("setor", pd.Series(dtype=str))))
    etf = dict(zip(uni["simbolo"], uni.get("etf_setor", pd.Series(dtype=str))))
    filtros_setor = setor_ok(arm, sorted({e for e in etf.values() if isinstance(e, str)}))
    earn_f = Path(a.dados) / "_earnings.parquet"
    earn = pd.read_parquet(earn_f) if earn_f.exists() else pd.DataFrame(columns=["simbolo", "data"])
    earn_por = {k: np.sort(g["data"].to_numpy()) for k, g in earn.groupby("simbolo")}

    bases = []
    for setup in ("caixote", "ltb", "ruda"):
        f = Path(a.dados) / f"_base_{setup}.parquet"
        if f.exists():
            b = pd.read_parquet(f)
            b["setup"] = setup
            bases.append(b)
    base = pd.concat(bases, ignore_index=True)
    base = base[base["classe_regra"].isin(["A", "B"]) & base["g_r"].notna()
                & (base["date"] >= INICIO) & (base["date"] < FIM_DEV) & (base["classe_ativo"] == "acao")].copy()
    base["setor"] = base["simbolo"].map(setor)
    # saída aproximada em dias úteis (para saber quando a vaga da carteira libera)
    base["saida"] = base["date"] + pd.to_timedelta((base["g_dias"].fillna(5) * 7 / 5).round(), unit="D")
    base["prioridade"] = np.where(base["classe_regra"] == "A", 0, 1) * 100 - base["nota"].fillna(0)

    def f_setor(r):
        e = etf.get(r.simbolo)
        serie = filtros_setor.get(e) if isinstance(e, str) else None
        if serie is None:
            return np.nan
        v = serie.asof(r.date)
        return v

    base["setor_favor"] = [f_setor(r) for r in base.itertuples()]

    def sem_earnings(r):
        arr = earn_por.get(r.simbolo)
        if arr is None or not len(arr):
            return np.nan
        d0, d1 = np.datetime64(r.date), np.datetime64(r.date + pd.Timedelta(days=7))
        return float(not ((arr >= d0) & (arr <= d1)).any())

    base["sem_earnings"] = [sem_earnings(r) for r in base.itertuples()]
    cobertura_earn = base["sem_earnings"].notna().mean()
    cobertura_setor = base["setor_favor"].notna().mean()

    filtros = {
        "sem filtro": pd.Series(True, index=base.index),
        "mercado": base["mercado_favor"] == 1,
        "setor": base["setor_favor"] == 1,
        "earnings": base["sem_earnings"] != 0,
        "mercado + setor + earnings": (base["mercado_favor"] == 1) & (base["setor_favor"] == 1) & (base["sem_earnings"] != 0),
    }
    linhas = []
    for nome_setup, m_setup in (("caixa Rudá v3", base["setup"] == "ruda"), ("caixote v1", base["setup"] == "caixote"),
                                ("LTB", base["setup"] == "ltb")):
        for nome_f, m_f in filtros.items():
            for so_a in (False, True):
                sel = base[m_setup & m_f & ((base["classe_regra"] == "A") if so_a else True)]
                if len(sel) < 30:
                    continue
                for nome_s, col in (("alvo fixo", "r"), ("trailing pivô / antiga", "gi_r"), ("EMA5 / 2 camadas", "g_r"),
                                    ("+ pirâmide", "gp_r")):
                    res = simular(sel, col, max_pos=a.max_pos)
                    linhas.append({"setup": nome_setup, "filtro": nome_f, "classes": "só A" if so_a else "A e B",
                                   "saída": nome_s, "sinais": len(sel), **res})
    tab = pd.DataFrame(linhas)
    melhores = tab.sort_values("ao_ano", ascending=False).head(12)
    md = ["# Carteira simulada (como o Rudá opera)", "",
          f"Período de desenvolvimento: {INICIO.date()} → {FIM_DEV.date()} (cofre de 2025 em diante segue trancado). Só ações.",
          f"Regras: até {a.max_pos} posições, 1 por setor, risco 2% (A) / 1% (B), MME5 na curva de capital baixa a mão.",
          f"Cobertura dos dados: setor {cobertura_setor:.0%} dos sinais, earnings {cobertura_earn:.0%} (sem dado = não filtra).", "",
          "## As 12 melhores combinações", "", melhores.to_markdown(index=False, floatfmt=".3f"), "",
          "## Tudo", "", tab.to_markdown(index=False, floatfmt=".3f"), ""]
    texto = "\n".join(md)
    Path(a.dados, "_carteira.md").write_text(texto)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(texto)
    print(texto)


if __name__ == "__main__":
    main()
