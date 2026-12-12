import numpy as np
import pandas as pd
import pytest

from rudasys.validacao import ErroValidacao, simular_carteira, simular_trade


def _df(precos):
    idx = pd.bdate_range("2020-01-01", periods=len(precos))
    p = np.array(precos, float)
    return pd.DataFrame({"open": p, "high": p * 1.01, "low": p * 0.99, "close": p, "volume": 1e6}, index=idx)


def test_trade_alvo_e_stop():
    df = _df([100, 100, 101, 103, 106, 110])
    s = simular_trade(df, 1, 100, 97, 105, custo=0)
    assert s.tipo == "alvo_gap" and s.r == pytest.approx(6 / 3) and s.data > df.index[1]   # abriu acima do alvo
    df2 = _df([100, 100, 99, 96, 95])
    s2 = simular_trade(df2, 1, 100, 97, 110, custo=0)
    assert s2.tipo in ("stop", "stop_gap") and s2.r <= -1


def _sinais(n=10, dur=10):
    d = pd.bdate_range("2020-01-01", periods=n)
    return pd.DataFrame({"simbolo": [f"S{i}" for i in range(n)], "date": d, "saida_data": d + pd.offsets.BDay(dur),
                         "r": [1.0, -1.0] * (n // 2), "entrada": 100.0, "stop": 97.0, "setor": [f"x{i}" for i in range(n)]})


def test_limite_de_posicoes():
    res = simular_carteira(_sinais(10, 30), max_pos=3, exposicao_max=None)
    assert res.trades == 3                      # todos abertos ao mesmo tempo -> só 3 cabem


def test_preco_no_lugar_de_data_e_bloqueado():
    s = _sinais()
    s["saida_data"] = 51.36                     # o erro de 12/12: preço de saída usado como data
    with pytest.raises(ErroValidacao):
        simular_carteira(s)


def test_duplicado_bloqueado():
    s = _sinais()
    s = pd.concat([s, s.iloc[:1]])
    with pytest.raises(ErroValidacao):
        simular_carteira(s)


def test_exposicao_so_dinheiro():
    s = _sinais(10, 30)                         # stop 3% e risco 2% -> cada posição ~67% do saldo
    res = simular_carteira(s, exposicao_max=1.0, max_pos=5)
    assert res.trades <= 2
