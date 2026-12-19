"""Candle parcial de hoje pela Alpaca (API oficial, plano grátis), para a rodada de pré-fechamento.

Preço: último negócio na IEX, em tempo real. Máxima, mínima e volume: mercado inteiro (SIP) em barras de 5 min,
com os 15 minutos de atraso que o plano grátis impõe. Assim o volume do dia é comparável ao do histórico.
Chaves em ALPACA_KEY_ID e ALPACA_SECRET_KEY.
"""
from __future__ import annotations

import os

import pandas as pd
import requests

NY = "America/New_York"
DADOS = "https://data.alpaca.markets/v2/stocks"


def configurada() -> bool:
    return bool(os.environ.get("ALPACA_KEY_ID") and os.environ.get("ALPACA_SECRET_KEY"))


def _get(url: str, **params) -> dict:
    r = requests.get(url, params=params, timeout=30, headers={"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"],
                                                              "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    if not r.ok:
        raise RuntimeError(f"Alpaca {r.status_code}: {r.text[:160]}")
    return r.json()


def pregao_aberto() -> bool:
    """Relógio oficial: já conta feriado e meio pregão. A chave pode ser da conta simulada ou da real."""
    for host in ("paper-api", "api"):
        try:
            return bool(_get(f"https://{host}.alpaca.markets/v2/clock")["is_open"])
        except RuntimeError as e:
            erro = e
    raise erro


def _lotes(s: list[str], n: int = 100):
    return (s[i:i + n] for i in range(0, len(s), n))


def montar(barras: list[dict], snap: dict, dia, agora: pd.Timestamp, ao_vivo: bool) -> dict | None:
    """Junta as barras de 5 min do pregão regular com o último negócio da IEX."""
    reg = []
    for b in barras:
        t = pd.Timestamp(b["t"]).tz_convert(NY)
        if t.date() == dia and (t.hour, t.minute) >= (9, 30) and t.hour < 16:
            reg.append(b)
    if not reg:
        return None
    c = {"open": reg[0]["o"], "high": max(b["h"] for b in reg), "low": min(b["l"] for b in reg), "close": reg[-1]["c"],
         "volume": float(sum(b["v"] for b in reg)), "ao_vivo": False}
    tr = (snap or {}).get("latestTrade")
    if ao_vivo and tr:
        t = pd.Timestamp(tr["t"]).tz_convert(NY)
        if t.date() == dia and agora - t <= pd.Timedelta(minutes=15):  # mais velho que isso, o SIP já é mais novo
            c.update(close=tr["p"], high=max(c["high"], tr["p"]), low=min(c["low"], tr["p"]), ao_vivo=True)
    return c


def hoje(simbolos: list[str], ao_vivo: bool = True) -> dict:
    """{'dia', 'anterior', 'hora', 'candles': {simbolo: {...}}, 'fech_ant': {simbolo: fechamento de ontem}}."""
    agora = pd.Timestamp.now(tz=NY)
    snaps: dict = {}
    for lote in _lotes(sorted(set(simbolos) | {"SPY"})):
        snaps.update(_get(f"{DADOS}/snapshots", symbols=",".join(lote), feed="iex"))
    spy = snaps["SPY"]
    data = lambda b: pd.Timestamp(b["t"]).tz_convert(NY).date()
    dia, anterior = data(spy["dailyBar"]), data(spy["prevDailyBar"])
    ini = pd.Timestamp(dia, tz=NY) + pd.Timedelta(hours=9, minutes=30)
    fim = min(ini + pd.Timedelta(hours=6, minutes=30), agora - pd.Timedelta(minutes=16))
    barras: dict[str, list] = {}
    for lote in _lotes(simbolos):
        pagina = None
        while True:
            p = {"symbols": ",".join(lote), "timeframe": "5Min", "start": ini.isoformat(), "end": fim.isoformat(),
                 "feed": "sip", "adjustment": "raw", "limit": 10000}
            if pagina:
                p["page_token"] = pagina
            r = _get(f"{DADOS}/bars", **p)
            for s, b in (r.get("bars") or {}).items():
                barras.setdefault(s, []).extend(b)
            pagina = r.get("next_page_token")
            if not pagina:
                break
    candles = {s: c for s in simbolos if (c := montar(barras.get(s, []), snaps.get(s), dia, agora, ao_vivo))}
    hora = agora if ao_vivo else fim
    return {"dia": dia, "anterior": anterior, "hora": hora, "candles": candles,
            "fech_ant": {s: (snaps.get(s) or {}).get("prevDailyBar", {}).get("c") for s in simbolos}}


def com_hoje(hist: pd.DataFrame, candle: dict, dia, anterior, fech_ant: float | None) -> pd.DataFrame | None:
    """Histórico guardado até ontem + candle de hoje. None se o histórico estiver velho ou houver desdobramento."""
    h = hist[hist.index < pd.Timestamp(dia)][["open", "high", "low", "close", "volume"]]
    if h.empty or h.index[-1].date() != anterior:
        return None
    if fech_ant and abs(h["close"].iloc[-1] / fech_ant - 1) > 0.05:
        return None
    novo = pd.DataFrame([{k: float(candle[k]) for k in h.columns}], index=[pd.Timestamp(dia)])
    return pd.concat([h, novo]).rename_axis("date")
