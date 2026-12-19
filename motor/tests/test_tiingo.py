from datetime import date

import pandas as pd

from rudasys.data.tiingo import NY, candle_de_reserva, com_preco, vale

DIA = date(2026, 12, 21)
AGORA = pd.Timestamp("2026-12-21 15:22", tz=NY)


def _q(**k):
    return {"preco": 12.4, "open": 11.0, "high": 12.0, "low": 10.8, "prev_close": 10.1, "prev_dia": "2026-12-18", "hora": AGORA, **k}


def _h(dias=("2026-12-17", "2026-12-18")):
    return pd.DataFrame({k: 10.0 for k in ("open", "high", "low", "close", "volume")}, index=pd.to_datetime(list(dias)))


def test_cotacao_velha_ou_de_outro_dia_nao_vale():
    assert vale(_q(), AGORA, DIA)
    assert not vale(_q(hora=AGORA - pd.Timedelta(minutes=30)), AGORA, DIA)
    assert not vale(_q(hora=AGORA - pd.Timedelta(days=3)), AGORA, DIA, None)
    assert not vale(None, AGORA, DIA)


def test_preco_ao_vivo_ajusta_maxima_e_nao_mexe_no_original():
    h = _h()
    d = com_preco(h, _q())
    assert (d["close"].iloc[-1], d["high"].iloc[-1], d["low"].iloc[-1], d["volume"].iloc[-1]) == (12.4, 12.4, 10.0, 10.0)
    assert h["close"].iloc[-1] == 10.0


def test_reserva_recusa_historico_velho_e_desdobramento():
    assert len(candle_de_reserva(_h(), _q(), DIA)) == 3
    assert candle_de_reserva(_h(), _q(prev_dia="2026-12-19"), DIA) is None
    assert candle_de_reserva(_h(), _q(prev_close=5.0), DIA) is None
