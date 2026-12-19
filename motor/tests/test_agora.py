import numpy as np
import pandas as pd

from rudasys import agora as mod
from rudasys.agora import agora, estado_obv


def _df(ultimo, vol_hoje=1e6, n=300):
    """Alta longa, depois caixa de 100 a 104 com dois ou mais toques no topo; a última linha é o candle de hoje."""
    caixa = np.array([104, 102.5, 101, 100, 101, 102.5] * 5 + [104, 103, 103.5])
    c = np.r_[np.linspace(60, 103, n - len(caixa) - 1), caixa, ultimo]
    idx = pd.bdate_range("2025-01-01", periods=len(c))
    df = pd.DataFrame({"open": c - 0.3, "high": c + 0.5, "low": c - 0.8, "close": c, "volume": 1e6}, index=idx)
    df.iloc[-1, df.columns.get_loc("volume")] = vol_hoje
    return df


def test_rompendo_quase_e_fora():
    assert agora(_df(105.0))["estado"] == "rompendo"
    assert agora(_df(103.8))["estado"] == "quase"
    assert agora(_df(101.0)) is None


def test_figura_vem_de_ontem_sem_olhar_hoje():
    a, b = agora(_df(105.0)), agora(_df(109.0))
    assert a["nivel"] == b["nivel"] and a["figura"] == b["figura"]


def test_ltb_anda_um_candle():
    df = _df(105.0)
    d = lambda i: df.index[i].date().isoformat()
    x = {"figura": "LTB", "nivel": 0, "geo": {"linha": [{"data": d(-41), "preco": 120.0}, {"data": d(-21), "preco": 110.0}]}}
    assert abs(mod._nivel_hoje(df, x) - 100.0) < 1e-9


def test_obv_antes_junto_nao():
    c = np.r_[np.tile([10.0, 9.0], 20), 9.5, 9.4, 9.3, 9.2, 9.1, 11.0]
    v = np.full(len(c), 100.0)
    assert estado_obv(c, v * 0 + np.where(np.arange(len(c)) == 40, 1000, 100)) == "antes"
    v2 = v.copy(); v2[-1] = 5000
    assert estado_obv(c, np.where(np.arange(len(c)) == 40, 1, v2)) == "junto"
    v3 = v.copy(); v3[41:45] = 500
    assert estado_obv(c, np.where(np.arange(len(c)) == 40, 1, v3)) == "não"
