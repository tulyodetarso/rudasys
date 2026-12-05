"""Fonte Massive (antigo Polygon.io) — ações e ETFs americanos com volume real.

Plano grátis (Stocks Basic): 5 chamadas/minuto, 2 anos, fim de dia.
  -> uso diário: `candles_do_dia` traz TODAS as ações de um pregão numa chamada só,
     e o sistema vai acumulando o histórico localmente.
Plano pago de um mês (Starter/Developer): baixar o histórico longo e o minuto
para o backtest (arquivos em lote; script próprio será feito na etapa 4).

A chave fica na variável de ambiente MASSIVE_API_KEY — nunca no código.
"""
from __future__ import annotations

import os
import time
from datetime import date

import pandas as pd
import requests

from .base import Ativo, Classe, FonteDeDados, padronizar

BASE = "https://api.polygon.io"  # o domínio antigo continua funcionando após a troca de marca


class Massive(FonteDeDados):
    nome = "massive"

    def __init__(self, chave: str | None = None, chamadas_por_minuto: int = 5):
        self.chave = chave or os.environ.get("MASSIVE_API_KEY")
        if not self.chave:
            raise RuntimeError("defina a variável de ambiente MASSIVE_API_KEY")
        self._intervalo = 60.0 / chamadas_por_minuto
        self._ultima = 0.0

    def suporta(self, ativo: Ativo) -> bool:
        return ativo.classe is Classe.ACAO

    def _get(self, caminho: str, **params) -> dict:
        espera = self._intervalo - (time.monotonic() - self._ultima)
        if espera > 0:
            time.sleep(espera)
        params["apiKey"] = self.chave
        r = requests.get(BASE + caminho, params=params, timeout=60)
        self._ultima = time.monotonic()
        r.raise_for_status()
        return r.json()

    @staticmethod
    def _para_df(resultados: list[dict]) -> pd.DataFrame:
        if not resultados:
            return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
        df = pd.DataFrame(resultados)
        # carimbo 't' = início do pregão em ms UTC; converte para data de Nova York
        idx = pd.to_datetime(df["t"], unit="ms", utc=True).dt.tz_convert("America/New_York")
        df.index = idx.dt.tz_localize(None).dt.normalize()
        return df.rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})

    def historico_diario(self, ativo: Ativo, inicio: date, fim: date) -> pd.DataFrame:
        js = self._get(
            f"/v2/aggs/ticker/{ativo.na_fonte}/range/1/day/{inicio.isoformat()}/{fim.isoformat()}",
            adjusted="true", sort="asc", limit=50000,
        )
        return padronizar(self._para_df(js.get("results", [])))

    def candles_do_dia(self, dia: date) -> pd.DataFrame:
        """Todas as ações dos EUA num pregão (1 chamada). Coluna extra: 'simbolo'."""
        js = self._get(f"/v2/aggs/grouped/locale/us/market/stocks/{dia.isoformat()}", adjusted="true")
        res = js.get("results", [])
        if not res:
            return pd.DataFrame()
        df = self._para_df(res)
        df["simbolo"] = [r["T"] for r in res]
        return df[["simbolo", "open", "high", "low", "close", "volume"]]
