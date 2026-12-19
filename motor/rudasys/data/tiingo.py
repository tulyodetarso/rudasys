"""Preço ao vivo do Tiingo (plano grátis) para a rodada de pré-fechamento.

Usa o preço de referência consolidado (tngoLast). O volume deles não é o do mercado inteiro, então o volume do dia
continua vindo do Yahoo. Limites do plano: 500 ações diferentes por mês e 50 consultas por hora; por isso só se pede
preço de quem já tem figura e OBV. Licença: uso próprio. O preço NÃO pode ir para arquivo, log ou branch público.
"""
from __future__ import annotations

import os

import pandas as pd
import requests

NY = "America/New_York"
URL = "https://api.tiingo.com/tiingo/equity/intraday/"


def configurado() -> bool:
    return bool(os.environ.get("TIINGO_TOKEN", "").strip())


def cotacoes(simbolos: list[str]) -> dict[str, dict]:
    """{simbolo com ponto: {preco, open, high, low, prev_close, prev_dia, hora}}. Erro vira RuntimeError sem a chave."""
    out: dict[str, dict] = {}
    for i in range(0, len(simbolos), 100):
        lote = simbolos[i:i + 100]
        try:
            r = requests.get(URL, params={"tickers": ",".join(s.replace(".", "-").lower() for s in lote)}, timeout=30,
                             headers={"Authorization": f"Token {os.environ['TIINGO_TOKEN'].strip()}"})
        except requests.RequestException as e:
            raise RuntimeError(f"Tiingo: falha de rede ({type(e).__name__})") from None
        if not r.ok or not isinstance(r.json(), list):
            raise RuntimeError(f"Tiingo: HTTP {r.status_code}")
        for x in r.json():
            if x.get("tngoLast") and x.get("timestamp"):
                t = pd.Timestamp(x["timestamp"])
                t = (t.tz_localize("UTC") if t.tzinfo is None else t).tz_convert(NY)
                out[str(x["ticker"]).upper().replace("-", ".")] = {
                    "preco": float(x["tngoLast"]), "open": x.get("open"), "high": x.get("high"), "low": x.get("low"),
                    "prev_close": x.get("prevClose"), "prev_dia": str(x.get("prevDate") or "")[:10], "hora": t}
    return out


def vale(q: dict | None, agora: pd.Timestamp, dia, max_min: int | None = 10) -> bool:
    """Cotação do próprio dia e com no máximo `max_min` minutos (None = só confere o dia, para simulação)."""
    if not q or q["hora"].date() != dia:
        return False
    return max_min is None or agora - q["hora"] <= pd.Timedelta(minutes=max_min)


def com_preco(df: pd.DataFrame, q: dict) -> pd.DataFrame:
    """Troca o preço do candle de hoje pelo ao vivo. Volume, mínima e máxima do dia seguem do histórico."""
    d = df.copy()
    i = d.index[-1]
    d.loc[i, "close"] = q["preco"]
    d.loc[i, "high"] = max(float(d.loc[i, "high"]), q["preco"])
    d.loc[i, "low"] = min(float(d.loc[i, "low"]), q["preco"])
    return d


def candle_de_reserva(hist: pd.DataFrame, q: dict, dia) -> pd.DataFrame | None:
    """Sem Yahoo: histórico guardado da véspera + candle do Tiingo, sem volume (o OBV de hoje fica neutro)."""
    h = hist[hist.index < pd.Timestamp(dia)][["open", "high", "low", "close", "volume"]]
    if h.empty or str(h.index[-1].date()) != q["prev_dia"]:
        return None                                                     # histórico velho
    if not q["prev_close"] or abs(h["close"].iloc[-1] / float(q["prev_close"]) - 1) > 0.05:
        return None                                                     # desdobramento ou dado ruim
    p = q["preco"]
    novo = {"open": float(q["open"] or p), "high": max(float(q["high"] or p), p), "low": min(float(q["low"] or p), p),
            "close": p, "volume": 0.0}
    return pd.concat([h, pd.DataFrame([novo], index=[pd.Timestamp(dia)])]).rename_axis("date")
