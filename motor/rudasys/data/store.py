"""Armazém local: um arquivo Parquet por ativo.

    dados/<classe>/<SIMBOLO>.parquet   -> candles no formato padrão + coluna 'fonte'
    dados/_registro.parquet            -> de onde veio cada ativo e quando foi atualizado

Os dados ficam no SEU computador. Cancelar uma assinatura não apaga nada daqui.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

from .base import COLUNAS, Ativo, padronizar


class Armazem:
    def __init__(self, raiz: str | Path = "dados"):
        self.raiz = Path(raiz)
        self.raiz.mkdir(parents=True, exist_ok=True)

    def _arquivo(self, ativo: Ativo) -> Path:
        pasta = self.raiz / ativo.classe.value
        pasta.mkdir(parents=True, exist_ok=True)
        return pasta / f"{ativo.simbolo.replace('/', '_')}.parquet"

    def ler(self, ativo: Ativo) -> pd.DataFrame:
        f = self._arquivo(ativo)
        if not f.exists():
            return pd.DataFrame(columns=COLUNAS + ["fonte"]).rename_axis("date")
        return pd.read_parquet(f)

    def salvar(self, ativo: Ativo, novos: pd.DataFrame, fonte: str) -> pd.DataFrame:
        """Junta com o que já existe. Em datas repetidas, o dado novo vence."""
        novos = padronizar(novos)
        novos["fonte"] = fonte
        atual = self.ler(ativo)
        if atual.empty:
            junto = novos
        else:
            junto = pd.concat([atual[~atual.index.isin(novos.index)], novos]).sort_index()
        junto.to_parquet(self._arquivo(ativo))
        self._registrar(ativo, fonte, junto)
        return junto

    def _registrar(self, ativo: Ativo, fonte: str, df: pd.DataFrame) -> None:
        reg_f = self.raiz / "_registro.parquet"
        reg = pd.read_parquet(reg_f) if reg_f.exists() else pd.DataFrame()
        linha = pd.DataFrame([{
            "simbolo": ativo.simbolo, "classe": ativo.classe.value, "fonte": fonte,
            "primeiro": df.index.min(), "ultimo": df.index.max(), "candles": len(df),
            "atualizado_em": datetime.now(),
        }])
        if not reg.empty:
            reg = reg[~((reg["simbolo"] == ativo.simbolo) & (reg["classe"] == ativo.classe.value))]
        pd.concat([reg, linha], ignore_index=True).to_parquet(reg_f)
