import numpy as np

from rudasys.setups.caixote import varrer
from tests.test_basico import serie


def caixote_com_rompimento():
    sobe = np.linspace(80, 100, 40)
    lat = 105 + 5 * np.sin(np.linspace(0, 6 * np.pi, 60))
    lat[-15:] = 108 + 2 * np.sin(np.linspace(0, 3 * np.pi, 15))
    rompe = np.array([111.4, 114, 116, 119, 122])
    df = serie(np.concatenate([sobe, lat, rompe]))
    v = np.full(len(df), 1e6)
    v[95:100] = np.linspace(1.3e6, 2e6, 5)
    v[100] = 3e6
    df["volume"] = v
    df.loc[df.index[100], ["open", "low"]] = [108.5, 108.3]
    return df


def test_acha_o_dia_do_rompimento_e_a_caixa():
    df = caixote_com_rompimento()
    s = varrer(df)
    assert len(s) == 1                                   # só o dia do rompimento, não os seguintes
    sinal = s.iloc[0]
    assert sinal["date"] == df.index[100]
    assert 108 < sinal["topo"] < 111 and 99 < sinal["fundo"] < 101
    assert sinal["item_faixa"] and sinal["item_estrutura"] and sinal["item_volume"] and sinal["item_ignicao"]
    assert sinal["stop"] < sinal["entrada"]
    assert sinal["classe_trade"] in {"A", "B"}


def test_nao_ve_o_futuro():
    df = caixote_com_rompimento()
    cortado = varrer(df.iloc[:101])                      # termina no dia do rompimento
    completo = varrer(df)
    assert cortado.iloc[0].drop("observacoes").equals(completo.iloc[0].drop("observacoes"))


def test_lateral_sem_rompimento_nao_gera_sinal():
    lat = 105 + 5 * np.sin(np.linspace(0, 8 * np.pi, 120))
    assert varrer(serie(lat)).empty


def test_forex_ignora_volume():
    df = caixote_com_rompimento()
    df["volume"] = np.nan
    s = varrer(df, usa_volume=False)
    assert s.iloc[0]["item_volume"] and s.iloc[0]["item_obv"]
