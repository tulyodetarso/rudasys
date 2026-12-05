"""Fonte gratuita: Yahoo Finance (via pacote yfinance).

Uso: histórico diário longo para calibrar o detector (fase atual).
Limitações conhecidas (aceitas nesta fase):
  - não inclui empresas que saíram da bolsa (viés de sobrevivência);
  - intraday só dos últimos ~30 dias;
  - de vez em quando um dado vem errado -> por isso existe data/quality.py.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from .base import Ativo, FonteDeDados, padronizar

# símbolos do sistema -> símbolo no Yahoo (commodities via futuro contínuo)
MAPA_YAHOO = {
    "XAUUSD": "GC=F",   # ouro
    "XAGUSD": "SI=F",   # prata
    "WTI": "CL=F",      # petróleo WTI
    "NATGAS": "NG=F",   # gás natural
    "COFFEE": "KC=F",   # café
    "NDX": "^NDX",
    "SPX": "^GSPC",
    "DXY": "DX-Y.NYB",
    "JP225": "^N225",
}


class Yahoo(FonteDeDados):
    nome = "yahoo"

    def _simbolo(self, ativo: Ativo) -> str:
        if ativo.simbolo_fonte:
            return ativo.simbolo_fonte
        if ativo.simbolo in MAPA_YAHOO:
            return MAPA_YAHOO[ativo.simbolo]
        if ativo.classe.value == "forex":
            return f"{ativo.simbolo}=X"
        if ativo.classe.value == "cripto":
            return f"{ativo.simbolo[:-3]}-{ativo.simbolo[-3:]}"  # BTCUSD -> BTC-USD
        return ativo.simbolo.replace(".", "-")                  # BRK.B -> BRK-B

    def historico_diario(self, ativo: Ativo, inicio: date, fim: date) -> pd.DataFrame:
        import yfinance as yf  # import tardio: só exige o pacote quem usa a fonte

        bruto = yf.Ticker(self._simbolo(ativo)).history(
            start=inicio.isoformat(),
            end=(fim + timedelta(days=1)).isoformat(),  # Yahoo trata 'end' como exclusivo
            interval="1d",
            auto_adjust=False,   # OHLC já vem ajustado por split; não queremos ajuste por dividendo
            actions=False,
        )
        if bruto.empty:
            return padronizar(pd.DataFrame(columns=["open", "high", "low", "close", "volume"]))
        bruto = bruto.rename(columns=str.lower)
        return padronizar(bruto)
