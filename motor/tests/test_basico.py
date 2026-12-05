import numpy as np
import pandas as pd
import pytest

from rudasys.data.base import Ativo, Classe, padronizar
from rudasys.data.quality import checar
from rudasys.data.store import Armazem
from rudasys.indicators import adicionar_padrao, ema, ifr, obv
from rudasys.primitives import candles as cd
from rudasys.primitives.pivots import visiveis_em, zigzag
from rudasys.primitives.zones import zonas


def serie(precos, vol=1_000_000, inicio="2024-01-01"):
    idx = pd.bdate_range(inicio, periods=len(precos))
    c = pd.Series(precos, index=idx, dtype=float)
    o = c.shift().fillna(c.iloc[0])
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) + 0.2, "low": np.minimum(o, c) - 0.2,
                         "close": c, "volume": float(vol)}, index=idx)


def caixote_sintetico():
    """tendência de alta, caixote entre 100 e 110 por 60 dias, rompimento."""
    sobe = np.linspace(80, 100, 30)
    lateral = 105 + 5 * np.sin(np.linspace(0, 6 * np.pi, 60))
    rompe = np.linspace(111, 125, 15)
    return serie(np.concatenate([sobe, lateral, rompe]))


def test_padronizar_e_armazem(tmp_path):
    df = caixote_sintetico()
    arm = Armazem(tmp_path)
    a = Ativo("TESTE", Classe.ACAO)
    arm.salvar(a, df.iloc[:50], "sintetico")
    tudo = arm.salvar(a, df.iloc[40:], "sintetico")   # sobreposição: não duplica
    assert len(tudo) == len(df)
    assert list(arm.ler(a).columns[:5]) == ["open", "high", "low", "close", "volume"]


def test_qualidade_pega_problemas():
    df = caixote_sintetico()
    df.iloc[10, df.columns.get_loc("high")] = df["low"].iloc[10] - 1     # OHLC incoerente
    df.iloc[20, df.columns.get_loc("close")] *= 3                         # salto
    df.iloc[30, df.columns.get_loc("volume")] = np.nan
    tipos = set(checar(df, Classe.ACAO)["tipo"])
    assert {"ohlc_incoerente", "salto_suspeito", "volume_faltando"} <= tipos
    assert "volume_faltando" not in set(checar(df, Classe.FOREX)["tipo"])  # forex não usa volume


def test_indicadores_basicos():
    c = pd.Series(np.arange(1, 101, dtype=float))
    assert ema(c, 5).iloc[-1] == pytest.approx(98.0, abs=0.01)   # EMA de rampa fica (n-1)/2 atrás
    assert ifr(c, 14).iloc[-1] == 100.0                          # só alta
    df = serie([10, 11, 10, 12])
    assert obv(df).tolist() == [0, 1e6, 0, 1e6]
    fx = df.assign(volume=np.nan)
    assert obv(fx).isna().all()                                  # sem volume real -> sem OBV


def test_candles_regras_do_ruda():
    idx = pd.bdate_range("2024-01-01", periods=2)
    # martelo: corpo 1, sombra inferior 3 (>= 2,5x), sombra superior 0
    m = pd.DataFrame({"open": [10, 10], "high": [11, 11], "low": [9, 6], "close": [10.5, 11]}, index=idx)
    assert cd.martelo(m).iloc[1]
    # engolfo precisa engolir inclusive o pavio
    e = pd.DataFrame({"open": [10, 9.4], "high": [10.5, 10.6], "low": [9.3, 9.2], "close": [9.5, 10.4]}, index=idx)
    assert cd.engolfo_alta(e).iloc[1]
    e2 = e.copy(); e2.loc[idx[1], "high"] = 10.4          # não cobre o pavio de cima
    assert not cd.engolfo_alta(e2).iloc[1]
    assert cd.stop_marubozu(e).iloc[1] == pytest.approx(9.9)


def test_pivos_sem_olhar_o_futuro():
    df = caixote_sintetico()
    p = zigzag(df, k=1.5)
    assert (p["confirmado_em"] > p["date"]).all()        # confirmação sempre depois do pivô
    assert set(p["tipo"]) == {"topo", "fundo"}
    dia = df.index[60]
    assert (visiveis_em(p, dia)["confirmado_em"] <= dia).all()


def test_zonas_do_caixote():
    df = adicionar_padrao(caixote_sintetico())
    pc, pp = zigzag(df, k=1.5, por_corpo=True), zigzag(df, k=1.5)
    dia = df.index[88]                                    # fim da lateral, antes do rompimento
    z = zonas(pc, pp, df["atr14"].loc[dia], dia, tolerancia_atr=1.0)
    assert not z.empty
    assert (z["toques"] >= 2).all()
    niveis = sorted(z["nivel"])
    assert niveis[0] < 103 and niveis[-1] > 107           # achou fundo (~100) e topo (~110) da caixa
