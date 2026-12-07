"""Publica no Supabase uma amostra de caixas candidatas para você rotular (Modelo Olho).

    python scripts/publicar_candidatos.py --n 600

Amostra estratificada da base do backtest (dados/_base_caixote.parquet):
1/3 que a regra aprovou (A/B), 1/3 que ela descartou, 1/3 fora dos limites da regra.
Cada candidato leva as velas até o rompimento (o que você vê para julgar) e 40 depois
(reveladas só após o seu veredito). Sem chave do Supabase, roda em modo seco.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.data.base import Ativo, Classe  # noqa: E402
from rudasys.data.store import Armazem  # noqa: E402

ANTES, DEPOIS = 220, 40


def limpo(v):
    if isinstance(v, dict):
        return {k: limpo(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [limpo(x) for x in v]
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float):
        return None if (math.isnan(v) or math.isinf(v)) else round(v, 6)
    if isinstance(v, pd.Timestamp):
        return v.date().isoformat()
    return v


def amostrar(base: pd.DataFrame, n: int, semente: int = 11) -> pd.DataFrame:
    base = base[base["r"].notna()]
    grupos = {
        "aprovado": base[base["classe_regra"].isin(["A", "B"])],
        "descartado": base[base["classe_regra"] == "descartar"],
        "fora": base[base["classe_regra"] == "fora_da_regra"],
    }
    partes = []
    for g in grupos.values():
        if len(g):
            # no máximo 3 por ativo em cada grupo, para variar
            g = g.groupby("simbolo", group_keys=False).apply(lambda x: x.sample(min(3, len(x)), random_state=semente))
            partes.append(g.sample(min(len(g), n // 3), random_state=semente))
    return pd.concat(partes)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=600)
    ap.add_argument("--dados", default="dados")
    a = ap.parse_args()
    base = pd.read_parquet(Path(a.dados) / "_base_caixote.parquet")
    amostra = amostrar(base, a.n)
    arm = Armazem(a.dados)
    linhas = []
    for r in amostra.itertuples():
        df = arm.ler(Ativo(simbolo=r.simbolo, classe=Classe(r.classe_ativo)))
        df = df[~df.index.duplicated()].sort_index()
        i = df.index.get_loc(r.date)
        w = df.iloc[max(0, i - ANTES): i + DEPOIS + 1]
        velas = {"d": [d.date().isoformat() for d in w.index], "o": w["open"].tolist(), "h": w["high"].tolist(),
                 "l": w["low"].tolist(), "c": w["close"].tolist(), "v": w["volume"].fillna(0).tolist(),
                 "i_rompe": int(i - max(0, i - ANTES))}
        d = r._asdict()
        itens = {k[5:]: bool(v) for k, v in d.items() if k.startswith("item_")}
        feats = {k[2:]: v for k, v in d.items() if k.startswith("f_")}
        res = {k: d.get(k) for k in ("r", "r_bruto", "tipo_saida", "dias", "mfe_r", "mae_r", "alvo", "saida")}
        linhas.append(limpo({
            "simbolo": r.simbolo, "classe_ativo": r.classe_ativo, "data": r.date, "inicio_caixa": r.inicio_caixa,
            "candles_caixa": int(r.candles_caixa), "topo": r.topo, "fundo": r.fundo, "entrada": r.entrada,
            "stop": r.stop, "classe_regra": r.classe_regra, "nota": int(r.nota), "itens": itens, "feats": feats,
            "resultado": res, "velas": velas,
        }))
    print(f"{len(linhas)} candidatos montados "
          f"({amostra['classe_regra'].value_counts().to_dict()})")
    if not os.environ.get("SUPABASE_SECRET_KEY"):
        print("sem SUPABASE_SECRET_KEY: modo seco, nada publicado")
        return
    from rudasys.publicar import Supabase
    sb = Supabase()
    n = sb.upsert("candidatos", linhas, "simbolo,data,inicio_caixa", lote=100)
    print(f"{n} candidatos publicados")


if __name__ == "__main__":
    main()
