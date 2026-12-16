"""Critério do pré-registro de 16/12 (screener consenso) sobre os sinais gerados no Actions.

    python scripts/criterio_consenso.py --dev X/_sinais_screener_dev.parquet --cofre X/_sinais_screener_cofre.parquet
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rudasys.validacao import ic_por_mes, simular_trade, simular_trade_ruda, simular_carteira  # noqa: E402

SEED, SORTEIOS = 20261216, 20
PASTAS = {"acao": "acao", "etf": "acao", "commodity": "commodity", "indice": "indice"}


_CACHE = {}


def carregar(classe, sym):
    if sym not in _CACHE:
        f = Path("dados") / PASTAS.get(classe, "acao") / f"{sym}.parquet"
        if not f.exists():
            alt = [p for p in Path("dados").glob(f"*/{sym}.parquet")]
            f = alt[0] if alt else None
        _CACHE[sym] = None if f is None else pd.read_parquet(f).pipe(lambda d: d[d.index.notna()].sort_index())
    return _CACHE[sym]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dev"); ap.add_argument("--cofre"); ap.add_argument("--saida", default="dados/_criterio_consenso.md")
    a = ap.parse_args()
    S = pd.concat([pd.read_parquet(a.dev).assign(periodo="dev"), pd.read_parquet(a.cofre).assign(periodo="cofre")], ignore_index=True)
    S["date"] = pd.to_datetime(S["date"])
    md = ["# Critério do pré-registro — screener consenso (16/12)", "", f"Sinais 'entrar': {len(S)} ({S.groupby('periodo').size().to_dict()})", ""]
    rng = np.random.default_rng(SEED)
    for g in ("ruda", "estr"):
        T = S[S[f"r_{g}"].notna()].copy(); r = T[f"r_{g}"]
        lo, hi = ic_por_mes(r, T["date"])
        top5 = r.sort_values(ascending=False).iloc[5:].mean()
        # acaso: mesmo ativo, dia sorteado, mesmo stop/alvo em % (stop do pânico e alvo da figura)
        A = []
        for row in T.itertuples():
            df = carregar(row.classe_ativo, row.simbolo)
            if df is None: continue
            stop = row.stop_panico if g == "ruda" else row.stop_estrutura
            alvo = row.alvo_figura
            if not (np.isfinite(stop) and stop < row.entrada): continue
            cand = np.arange(250, len(df) - 2)
            if len(cand) == 0: continue
            for u in rng.choice(cand, size=SORTEIOS):
                e = float(df["close"].iat[int(u)]); k = e / row.entrada
                if g == "ruda":   # emenda 1: acaso com a MESMA gestão do Rudá (antes comparava com outra gestão)
                    a1 = row.alvo_1 * k if row.alvo_1 is not None and np.isfinite(row.alvo_1) else None
                    s = simular_trade_ruda(df, int(u), e, row.stop_panico * k, row.stop_tela * k, alvo_1=a1)
                else:
                    s = simular_trade(df, int(u), e, stop * k, (alvo * k) if alvo and np.isfinite(alvo) else None)
                if s is not None and np.isfinite(s.r): A.append(s.r)
        A = np.array(A)
        md += [f"## Gestão {'Rudá (principal)' if g == 'ruda' else 'estrutura (secundária)'}", "",
               f"- Trades {len(T)} · acerto {(r > 0).mean():.0%} · R médio {r.mean():+.3f} · IC95 mês [{lo:+.2f}; {hi:+.2f}] · sem 5 maiores {top5:+.3f}",
               f"- Acaso: {A.mean():+.3f} (n={len(A)}) → excesso {r.mean() - A.mean():+.3f}",
               f"- dev: {T[T.periodo=='dev'][f'r_{g}'].mean():+.3f} (n={(T.periodo=='dev').sum()}) · cofre: {T[T.periodo=='cofre'][f'r_{g}'].mean():+.3f} (n={(T.periodo=='cofre').sum()})",
               f"- Sinais por mês: {len(T) / max(1, T['date'].dt.to_period('M').nunique()):.2f} (nos meses com sinal) · {len(T) / ((T['date'].max() - T['date'].min()).days / 30.4):.2f} (média geral)", ""]
        if g == "ruda":
            ok = {"R médio ≥ +0,20": r.mean() >= 0.20, "IC95 acima de zero": lo > 0, "sem os 5 maiores > 0": top5 > 0,
                  "excesso sobre o acaso ≥ +0,15": r.mean() - A.mean() >= 0.15}
            md += [f"- {k}: {'PASSOU' if v else 'NÃO PASSOU'}" for k, v in ok.items()]
            md += [f"\n**Veredito: {'APROVADA' if all(ok.values()) else 'REPROVADA'}**", ""]
    Path(a.saida).write_text("\n".join(md), encoding="utf-8"); print("\n".join(md))


if __name__ == "__main__":
    main()
