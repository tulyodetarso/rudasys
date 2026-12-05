"""Leitura de listas de ativos (CSV com colunas simbolo, classe[, simbolo_fonte])."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .data.base import Ativo, Classe


def carregar(caminho: str | Path) -> list[Ativo]:
    df = pd.read_csv(caminho, comment="#")
    ativos = []
    for _, r in df.iterrows():
        fonte = r.get("simbolo_fonte")
        ativos.append(Ativo(
            simbolo=str(r["simbolo"]).strip(),
            classe=Classe(str(r["classe"]).strip()),
            simbolo_fonte=None if pd.isna(fonte) or fonte == "" else str(fonte).strip(),
        ))
    return ativos
