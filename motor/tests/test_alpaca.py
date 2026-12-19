from datetime import date

import pandas as pd

from rudasys.data.alpaca import NY, com_hoje, montar

DIA = date(2026, 12, 21)
AGORA = pd.Timestamp("2026-12-21 15:20", tz=NY)


def _b(hora, o, h, l, c, v):
    return {"t": pd.Timestamp(f"2026-12-21 {hora}", tz=NY).tz_convert("UTC").isoformat(), "o": o, "h": h, "l": l, "c": c, "v": v}


def test_junta_sip_com_preco_ao_vivo_e_ignora_pre_mercado():
    barras = [_b("08:00", 1, 999, 1, 1, 9e9), _b("09:30", 10, 11, 9, 10.5, 100), _b("15:00", 10.5, 12, 10, 11.8, 200)]
    tr = {"latestTrade": {"t": AGORA.isoformat(), "p": 12.4}}
    c = montar(barras, tr, DIA, AGORA, True)
    assert (c["open"], c["high"], c["low"], c["close"], c["volume"]) == (10, 12.4, 9, 12.4, 300) and c["ao_vivo"]
    velho = {"latestTrade": {"t": "2026-12-21T15:00:00Z", "p": 5.0}}
    assert montar(barras, velho, DIA, AGORA, True)["close"] == 11.8


def test_historico_velho_ou_com_desdobramento_nao_passa():
    h = pd.DataFrame({k: [10.0, 10.0] for k in ("open", "high", "low", "close", "volume")}, index=pd.to_datetime(["2026-12-17", "2026-12-18"]))
    c = {"open": 1, "high": 2, "low": 1, "close": 2, "volume": 3}
    assert len(com_hoje(h, c, DIA, date(2026, 12, 18), 10.1)) == 3
    assert com_hoje(h, c, DIA, date(2026, 12, 19), 10.1) is None
    assert com_hoje(h, c, DIA, date(2026, 12, 18), 5.0) is None
