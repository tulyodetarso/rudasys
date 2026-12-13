"""Paper trading da caixa A: congela cada sinal A do painel na primeira vez que aparece e acompanha o resultado.

Roda depois da rodada diária (Actions). O livro fica no branch 'paper' (paper.csv), separado do cache de dados,
para nunca ser perdido nem reescrito: um sinal entra uma vez e os campos do sinal não mudam depois.

Regra simulada (a mesma do teste): entra na ABERTURA do pregão seguinte ao sinal (é quando dá para executar, já que
o sinal sai depois do fechamento), stop de pânico = stop do sinal, alvo = 100% da caixa, até 250 pregões.
Se a abertura seguinte já estiver no stop ou acima do alvo, o trade é 'não entrou'.

    python scripts/paper_trading.py --livro /tmp/paper/paper.csv
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

CUSTO = 0.0005
COLS = ["simbolo", "data", "entrada_sinal", "stop", "alvo", "visto_em"]


def sinais_a() -> pd.DataFrame:
    url = os.environ["SUPABASE_URL"].rstrip("/")
    k = os.environ["SUPABASE_SECRET_KEY"].strip()
    h = {"apikey": k, "Authorization": f"Bearer {k}"}
    desde = (pd.Timestamp.today() - pd.Timedelta(days=20)).date().isoformat()
    r = requests.get(f"{url}/rest/v1/sinais", headers=h, timeout=60, params={
        "select": "simbolo,setup,data,fase,classe_trade,entrada,stop,topo,fundo,itens",
        "classe_trade": "eq.A", "fase": "eq.rompendo", "setup": "eq.caixa_ruda", "data": f"gte.{desde}"})
    r.raise_for_status()
    d = pd.DataFrame(r.json())
    if d.empty:
        return pd.DataFrame(columns=COLS)
    alvo = d["itens"].map(lambda x: (x or {}).get("alvo"))
    d["alvo"] = alvo.where(alvo.notna(), d["topo"] + (d["topo"] - d["fundo"]))
    d = d.rename(columns={"entrada": "entrada_sinal"})
    d["visto_em"] = pd.Timestamp.today().date().isoformat()
    return d[COLS]


def acompanhar(livro: pd.DataFrame, dados: Path) -> pd.DataFrame:
    out = []
    for r in livro.itertuples():
        f = dados / "acao" / f"{r.simbolo}.parquet"
        linha = r._asdict()
        linha.pop("Index")
        if not f.exists():
            out.append({**linha, "status": "sem preço"}); continue
        df = pd.read_parquet(f).sort_index()
        df = df[df.index > pd.Timestamp(r.data)]
        if df.empty:
            out.append({**linha, "status": "aguardando abertura"}); continue
        o, hi, lo, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
        ent, stop, alvo = float(o[0]), float(r.stop), float(r.alvo)
        if ent <= stop or ent >= alvo:
            out.append({**linha, "entrada": ent, "status": "não entrou (abriu fora)"}); continue
        risco, status, px, quando = ent - stop, "aberto", float(c[-1]), df.index[-1]
        for i in range(len(df)):
            if i > 0 and o[i] <= stop: status, px = "stop (gap)", o[i]
            elif lo[i] <= stop: status, px = "stop", stop
            elif i > 0 and o[i] >= alvo: status, px = "alvo (gap)", o[i]
            elif hi[i] >= alvo: status, px = "alvo", alvo
            elif i >= 249: status, px = "tempo", c[i]
            else: continue
            quando = df.index[i]; break
        rr = (px - ent) / risco - (ent + px) * CUSTO / risco
        out.append({**linha, "entrada": ent, "status": status, "preco_atual_ou_saida": float(px),
                    "data_saida": None if status == "aberto" else str(pd.Timestamp(quando).date()),
                    "r": round(float(np.clip(rr, -3, 10)), 3), "dias": i + 1 if status != "aberto" else len(df)})
    return pd.DataFrame(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--livro", required=True)
    ap.add_argument("--dados", default="dados")
    a = ap.parse_args()
    p = Path(a.livro)
    livro = pd.read_csv(p, dtype={"data": str}) [COLS] if p.exists() else pd.DataFrame(columns=COLS)
    novos = sinais_a()
    chave = set(zip(livro["simbolo"], livro["data"].astype(str)))
    novos = novos[[(s, str(d)) not in chave for s, d in zip(novos["simbolo"], novos["data"])]]
    livro = pd.concat([livro, novos], ignore_index=True).sort_values(["data", "simbolo"])
    livro.to_csv(p, index=False)
    res = acompanhar(livro, Path(a.dados))
    res.to_csv(p.with_name("acompanhamento.csv"), index=False)
    fech = res[res.get("status", pd.Series(dtype=str)).astype(str).str.match(r"^(stop|alvo|tempo)")] if len(res) else res
    md = ["# Paper trading — caixa A", "", f"Atualizado em {pd.Timestamp.today().date()}. Sinais congelados: {len(livro)} "
          f"(novos hoje: {len(novos)}). Fechados: {len(fech)}.", "",
          "Referência do teste revalidado (2007–2024): R médio +0,55 por trade (sem os 5 maiores: +0,35), acerto 43%, uns 9 sinais por ano. Critério: só operar real com ≥ +0,2R depois de 3 meses e, para concluir, 30+ trades fechados. Só tirar conclusão com 30+ trades fechados.", ""]
    if len(fech):
        md.append(f"Fechados: R médio {fech['r'].mean():+.2f}, acerto {(fech['r'] > 0).mean():.0%}, soma {fech['r'].sum():+.1f}R.")
    md += ["", "| Ativo | Sinal | Entrada | Stop | Alvo | Status | R |", "|---|---|---:|---:|---:|---|---:|"]
    for r in res.sort_values("data", ascending=False).itertuples():
        md.append(f"| {r.simbolo} | {r.data} | {getattr(r, 'entrada', np.nan):.2f} | {r.stop:.2f} | {r.alvo:.2f} | "
                  f"{r.status} | {getattr(r, 'r', np.nan):+.2f} |")
    p.with_name("PAPER.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:6]))


if __name__ == "__main__":
    main()
