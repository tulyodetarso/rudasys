"""Fonte MetaTrader 5 da corretora (Tickmill).

Para que serve:
  - lista dos ativos que você REALMENTE pode operar (o universo do screener);
  - ficha de cada um: contrato mínimo, passo, spread, swap, alavancagem;
  - preço de forex e commodities (o Rudá não usa volume nesses ativos).
Para que NÃO serve:
  - volume de ações: o MT5 só tem 'tick_volume' (contagem de cotações da corretora),
    que não é o volume da bolsa. Nunca usar no OBV.

Requisitos: Windows, MT5 da Tickmill instalado, logado e ABERTO,
e o pacote `MetaTrader5` (pip install MetaTrader5).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

import pandas as pd

from .base import Ativo, Classe, FonteDeDados, padronizar


def _mt5():
    try:
        import MetaTrader5 as mt5
    except ImportError as e:  # pragma: no cover
        raise RuntimeError("instale com: pip install MetaTrader5 (só funciona no Windows)") from e
    if not mt5.initialize():
        raise RuntimeError(f"não conectou no MT5 (ele está aberto e logado?): {mt5.last_error()}")
    return mt5


def classificar(caminho: str, nome: str) -> Classe:
    """Classifica pelo 'path' que a corretora usa (ex.: 'Forex\\Majors\\EURUSD')."""
    p = caminho.lower()
    if "forex" in p or "fx" in p:
        return Classe.FOREX
    if any(k in p for k in ("metal", "energ", "commod", "agri", "softs")):
        return Classe.COMMODITY
    if "indic" in p or "index" in p:
        return Classe.INDICE
    if "crypto" in p or "cripto" in p:
        return Classe.CRIPTO
    return Classe.ACAO


class MT5(FonteDeDados):
    nome = "mt5"

    def suporta(self, ativo: Ativo) -> bool:
        # para ações, o MT5 serve só para universo/custos, não para análise
        return ativo.classe is not Classe.ACAO

    def historico_diario(self, ativo: Ativo, inicio: date, fim: date) -> pd.DataFrame:
        mt5 = _mt5()
        rates = mt5.copy_rates_range(
            ativo.na_fonte, mt5.TIMEFRAME_D1,
            datetime.combine(inicio, datetime.min.time()),
            datetime.combine(fim + timedelta(days=1), datetime.min.time()),
        )
        if rates is None or len(rates) == 0:
            return padronizar(pd.DataFrame(columns=["open", "high", "low", "close", "volume"]))
        df = pd.DataFrame(rates)
        df.index = pd.to_datetime(df["time"], unit="s")
        # volume fica NaN de propósito: tick_volume não é volume real
        df["volume"] = float("nan")
        return padronizar(df)

    def fichas_dos_ativos(self) -> pd.DataFrame:
        """Universo + custos de todos os símbolos visíveis na corretora."""
        mt5 = _mt5()
        linhas = []
        for s in mt5.symbols_get() or []:
            linhas.append({
                "simbolo_corretora": s.name,
                "descricao": s.description,
                "caminho": s.path,
                "classe": classificar(s.path, s.name).value,
                "moeda": s.currency_profit,
                "contrato": s.trade_contract_size,
                "lote_minimo": s.volume_min,
                "passo_lote": s.volume_step,
                "spread_pontos": s.spread,
                "digitos": s.digits,
                "swap_compra": s.swap_long,
                "swap_venda": s.swap_short,
                "margem_inicial": s.margin_initial,
                "negociavel": s.trade_mode != 0,
            })
        return pd.DataFrame(linhas)
