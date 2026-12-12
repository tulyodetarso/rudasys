"""Testes sintéticos do screener do Rudá (rudasys/screener_ruda.py) e da condução em validacao.simular_trade_ruda."""
import numpy as np
import pandas as pd
import pytest

from rudasys.indicators import atr
from rudasys.primitives.pivots import zigzag
from rudasys.screener_ruda import (Contexto, _item5, _primeira_caixinha, _stops, _travas, armando, avaliar,
                                   preparar, varrer)
from rudasys.validacao import ErroValidacao, checar_sinais, simular_carteira, simular_trade_ruda


# ------------------------------------------------------------------ geradores
def montar(closes, vols=None, inicio="2015-01-02", pav=0.25):
    """Candles sem gap (abre no fechamento anterior), pavios pequenos e proporcionais ao corpo."""
    c = np.asarray(closes, float)
    o = np.r_[c[0], c[:-1]]
    w = pav * np.abs(c - o) + 0.02
    idx = pd.bdate_range(inicio, periods=len(c))
    v = np.full(len(c), 2e6) if vols is None else np.asarray(vols, float)
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) + w, "low": np.minimum(o, c) - w, "close": c,
                         "volume": v}, index=idx)


def base_alta(n=300, inclinacao=0.08, ini=50.0):
    i = np.arange(n)
    return ini + inclinacao * i + 2.5 * np.sin(i / 7)


def cenario_caixinha(inclinacao=0.08, rompe=0.9, volume_adiantado=True, base=None):
    """Tendência de alta com fundos mais altos, caixinha colada no topo (com um fundo mais alto dentro),
    OBV rompendo antes do preço (dias de alta com volume alto) e candle cheio de rompimento."""
    base = base_alta(inclinacao=inclinacao) if base is None else base
    a = float(atr(montar(base)).iloc[-1])
    cx = base[-1] + a * np.array([0.0, -1.1, -0.2, -0.5, 0.1, -0.3, 0.05])
    c = np.r_[base, cx, cx.max() + rompe * a]
    v = np.full(len(c), 2e6)
    if volume_adiantado:
        for k in range(len(base), len(c) - 1):
            v[k] = 5e6 if c[k] > c[k - 1] else 1e6
        v[-1] = 4e6
    return montar(c, v)


CTX = Contexto()


def item(r, n):
    return next(i for i in r["itens"] if i["n"] == n)


def trocar_ultimo(df, **kw):
    df = df.copy()
    for k, v in kw.items():
        df.iloc[-1, df.columns.get_loc(k)] = v
    return df


@pytest.fixture(scope="module")
def caso():
    df = cenario_caixinha()
    t = len(df) - 1
    r = avaliar(df, "TST", "acao", t, CTX)
    return df, t, r


# ------------------------------------------------------------------ cenário completo
def test_cenario_base_entra(caso):
    df, t, r = caso
    assert r["status"] == "entrar", r["vetos"]
    assert r["figura"]["tipo"] == "caixinha"
    assert r["entrada"] == pytest.approx(df["close"].iat[-1])            # ação: entrada no fechamento
    assert [i["n"] for i in r["itens"]] == list(range(1, 57))            # todos os itens, na ordem da seção 13
    assert r["stop_panico"] < r["stop_tela"] < r["entrada"]
    assert r["espaco_r"] >= 1 and r["mao"] in ("cheia", "meia")
    assert r["risco_pct"] == (0.02 if r["mao"] == "cheia" else 0.01)
    for n in (10, 11, 50, 51, 52, 53, 54, 55):                          # carteira/condução não decidem aqui
        assert item(r, n)["decide"] is False


# ------------------------------------------------------------------ gatilho (itens 29–32)
def test_gatilho_por_fechamento_acao_x_superacao_commodity(caso):
    df, t, r = caso
    L = r["figura"]["linha"]
    # máxima passou da linha, mas FECHOU abaixo: ação não tem gatilho (3.0.5 / item 29)
    df2 = trocar_ultimo(df, close=L - 0.05, high=L + 0.3)
    r2 = avaliar(df2, "TST", "acao", t, CTX)
    assert r2 is None or r2["status"] in ("armando", "observar")
    # o mesmo candle num ativo sem gap: gatilho na superação da máxima, entrada na linha + 1 centavo (5.3)
    r3 = avaliar(df2, "XAUUSD", "commodity", t, CTX)
    assert r3["status"] in ("entrar", "descartado")
    assert item(r3, 29)["passou"] is True and "Superou" in item(r3, 29)["texto"]
    assert r3["entrada"] == pytest.approx(L + 0.01)
    assert item(r3, 5)["passou"] is None and item(r3, 38)["passou"] is None   # commodity: OBV não confiável


def test_candle_hibrido_descarta(caso):
    df, t, r = caso
    L = r["figura"]["linha"]
    o = df["close"].iat[-2]
    df2 = trocar_ultimo(df, open=o, close=L + 0.06, high=L + 0.6, low=o - 0.02)   # metade pavio, metade corpo
    r2 = avaliar(df2, "TST", "acao", t, CTX)
    assert item(r2, 30)["passou"] is False
    assert r2["status"] == "descartado"
    assert "Candle híbrido — não é de decisão" in r2["vetos"]


def test_abriu_fora_e_no_centavo(caso):
    df, t, r = caso
    L = r["figura"]["linha"]
    # pré-registro (item 31): abriu acima da linha (fora) e fechou acima (fora) NÃO é veto (A16 2:11:08 só proíbe
    # "abriu fora e fechou dentro", que nem é gatilho)
    df2 = trocar_ultimo(df, open=L + 0.05, close=L + 0.3, high=L + 0.33, low=L + 0.03)
    r2 = avaliar(df2, "TST", "acao", t, CTX)
    assert item(r2, 31)["passou"] is True
    # fechou "no centavo" acima (< 1 tick): ainda não fechou fora (5.10)
    o = df["close"].iat[-2]
    df3 = trocar_ultimo(df, open=o, close=L + 0.004, high=L + 0.01, low=o - 0.01)
    r3 = avaliar(df3, "TST", "acao", t, CTX)
    assert item(r3, 31)["passou"] is False and r3["status"] == "descartado"


# ------------------------------------------------------------------ vetos
def test_esticado_mais_de_10pct_da_50():
    i = np.arange(300)
    df = cenario_caixinha(base=20 * np.exp(0.007 * i) + 1.0 * np.sin(i / 7))     # alta exponencial: longe da 50
    t = len(df) - 1
    sma50 = df["close"].rolling(50).mean().iat[-1]
    assert df["close"].iat[-1] > 1.10 * sma50
    r = avaliar(df, "TST", "acao", t, CTX)
    assert item(r, 33)["passou"] is False
    assert r["status"] == "descartado"


def test_earnings_em_ate_2_pregoes(caso):
    df, t, _ = caso
    d = df.index[-1]
    for k, veta in ((0, True), (1, True), (2, True), (3, False)):
        e = d + pd.offsets.BDay(k)
        ctx = Contexto(earnings=pd.DataFrame({"simbolo": ["TST"], "data": [e]}))
        r = avaliar(df, "TST", "acao", t, ctx)
        assert item(r, 36)["passou"] is (not veta), (k, item(r, 36))
        assert (r["status"] == "descartado") is veta


def test_espaco_menor_que_1R(caso):
    df, t, r = caso
    # um topo relevante (por fechamento) logo acima da entrada, que o preço NÃO superou depois: os 100 candles
    # antes da caixinha ficam limitados a esse nível (o topo do seno vira um platô em `alvo`)
    c = df["close"].to_numpy().copy()
    alvo = r["entrada"] + 0.3 * (r["entrada"] - r["stop_panico"])
    c[200:300] = np.minimum(c[200:300], alvo)
    df2 = montar(c, df["volume"].to_numpy())
    r2 = avaliar(df2, "TST", "acao", t, CTX)
    assert r2["alvo_1"] == pytest.approx(alvo)
    assert r2["espaco_r"] < 1
    assert item(r2, 37)["passou"] is False and r2["status"] == "descartado"


def test_item37_topo_ja_superado_nao_e_trava():
    # pré-registro (item 37): topo antigo que o preço já superou depois (fechou acima) é rompimento feito, não trava
    c = np.r_[np.linspace(50, 80, 100), np.linspace(80, 60, 60),             # topo A = 80 (fechamento)
              np.linspace(60, 90, 80), np.linspace(90, 70, 60),              # supera A; topo B = 90
              np.linspace(70, 75, 100)]
    df = montar(c)
    P = preparar(df, "TST", "acao", CTX)
    t = len(df) - 1
    trv = _travas(P, t, 76.0)
    topos = [v for v, nome in trv if nome == "topo anterior"]
    assert topos and topos[0] == pytest.approx(90.0, abs=0.3)               # B conta; A (80, já superado) não
    # sem a superação, o topo A (o mais próximo) é a trava
    c2 = np.r_[np.linspace(50, 80, 100), np.linspace(80, 60, 60), np.linspace(60, 75, 240)]
    P2 = preparar(montar(c2), "TST", "acao", CTX)
    topos2 = [v for v, nome in _travas(P2, len(c2) - 1, 76.0) if nome == "topo anterior"]
    assert topos2 and topos2[0] == pytest.approx(80.0, abs=0.3)


def test_item37_numero_redondo_no_preco_da_epoca():
    # B1: preço ajustado 4,9 com split 4:1 depois -> preço da época 19,6 -> número redondo da época 20 = 5,0 ajustado
    df = montar(np.linspace(4.0, 4.9, 300))
    sp = pd.DataFrame({"simbolo": ["TST"], "data": [df.index[-1] + pd.Timedelta(days=30)], "fator": [4.0]})
    P = preparar(df, "TST", "acao", Contexto(splits=sp))
    t = len(df) - 1
    red = [(v, n) for v, n in _travas(P, t, 4.9) if n.startswith("número redondo")]
    assert red == [(pytest.approx(5.0), "número redondo 20")]
    # sem tabela de splits: o número redondo da época é desconhecido e não entra
    P0 = preparar(df, "TST", "acao", CTX)
    assert not [n for _, n in _travas(P0, t, 4.9) if n.startswith("número redondo")]


# ------------------------------------------------------------------ stop (itens 43–44)
def test_stop_panico_nunca_na_outra_ponta(caso):
    df, t, r = caso
    cx = r["figura"]["caixinha"]
    meio = cx["fundo"] + 0.5 * (cx["topo"] - cx["fundo"])
    a14 = r["atr14"]
    # o mais curto entre 50% da caixinha e a mínima do candle de ignição, menos o espacinho de 0,1 ATR
    assert r["stop_panico"] == pytest.approx(max(meio, df["low"].iat[-1]) - 0.1 * a14)
    assert r["stop_panico"] > cx["fundo"]
    assert r["stop_tela"] == pytest.approx(max(meio, df["low"].iat[-1]))
    # caixinha finíssima (altura < 0,2 ATR) e candle de ignição furando a caixinha: o espacinho não pode
    # levar o stop para a outra ponta (7.5)
    P = preparar(df, "TST", "acao", CTX)
    P.l = P.l.copy()
    fig = {"tipo": "caixinha", "ini": t - 3, "linha_tf": 100.0, "linha_ant": 100.0,
           "caixinha": {"n": 3, "topo": 100.0, "fundo": 100.0 - 0.05 * a14, "ini": t - 3}}
    P.l[t] = 99.0
    panico, tela, _ = _stops(P, t, fig, entrada=100.5, a14=a14, gat=True)
    assert panico > fig["caixinha"]["fundo"]


# ------------------------------------------------------------------ figura (item 20)
def test_primeira_caixinha_vinda_do_fundo():
    queda = np.linspace(90, 60, 80) + 1.5 * np.sin(np.arange(80) / 3)
    alta = np.linspace(60, 100, 40)                                    # rali reto saindo do fundo (sem pausa)
    c = np.r_[np.full(200, 90.0) + 2 * np.sin(np.arange(200) / 6), queda, alta]
    df = montar(c)
    P = preparar(df, "TST", "acao", CTX)
    t = len(df)
    primeira, fundo = _primeira_caixinha(P, t, t - 3)
    assert fundo is not None and 270 <= fundo <= 285                   # o fundo da perna (perto do mínimo)
    assert primeira is True                                             # 1ª caixinha vinda do fundo: não pega
    # com uma caixinha (pausa de 4 candles) no meio do rali, a caixinha do fim já não é a primeira
    alta2 = np.r_[np.linspace(60, 78, 18), np.full(4, 78.0) + [0.1, -0.1, 0.05, 0.0], np.linspace(79, 96, 18)]
    df2 = montar(np.r_[c[:280], alta2])
    P2 = preparar(df2, "TST", "acao", CTX)
    t2 = len(df2)
    primeira2, _ = _primeira_caixinha(P2, t2, t2 - 3)
    assert primeira2 is False


# ------------------------------------------------------------------ scanner (item 5)
def test_scanner_preco_falso_obv_verdadeiro(caso):
    df, t, r = caso
    P = preparar(df, "TST", "acao", CTX)
    k = int(np.flatnonzero(P.obv_rompe & ~P.preco_rompe)[-1])           # OBV rompeu com o preço sem romper
    assert k <= t and _item5(P, t) is True
    assert item(r, 5)["passou"] is True and item(r, 24)["passou"] is True
    # volume constante: na caixinha o OBV não rompe antes do preço -> fora da lista
    df2 = df.copy()
    df2["volume"] = 2e6
    P2 = preparar(df2, "TST", "acao", CTX)
    assert _item5(P2, t) is False
    r2 = avaliar(df2, "TST", "acao", t, CTX)
    assert item(r2, 5)["passou"] is False and r2["status"] == "descartado"
    assert "OBV não rompeu antes do preço — fora da lista" in r2["vetos"]


def test_scanner_preco_e_obv_juntos_nao_interessa():
    # lateral com volume igual (o OBV só oscila), depois um candle que rompe preço E OBV no mesmo dia (A22 3:21:28)
    c = np.r_[100.0 + 0.5 * (-1.0) ** np.arange(60), [103.0]]
    v = np.r_[np.full(60, 1e6), [5e6]]
    P = preparar(montar(c, v), "TST", "acao", CTX)
    t = 60
    assert P.preco_rompe[t] and P.obv_rompe[t]
    assert not np.any(P.obv_rompe[t - 10:t] & ~P.preco_rompe[t - 10:t])    # o OBV não rompeu antes
    assert _item5(P, t) is False


def test_scanner_preco_rompido_depois_do_obv_sai_da_lista():
    # OBV rompe no dia k (preço não); no dia k+1 o preço rompe o máximo de 20: a partir daí não está mais na lista
    c = np.r_[np.full(60, 100.0) + np.sin(np.arange(60)), [100.9, 101.6, 101.0, 100.9]]
    v = np.full(len(c), 1e6)
    v[60] = 9e6                                                           # dia de alta com volume enorme
    df = montar(c, v)
    P = preparar(df, "TST", "acao", CTX)
    assert P.obv_rompe[60] and not P.preco_rompe[60] and P.preco_rompe[61]
    assert _item5(P, 60) is True and _item5(P, 61) is True                 # no dia do rompimento do preço ainda vale
    assert _item5(P, 62) is False and _item5(P, 63) is False               # depois que o preço rompeu, saiu


# ------------------------------------------------------------------ sem olhar o futuro
def _passeio(n=1400, seed=7):
    rng = np.random.default_rng(seed)
    c = 40 * np.exp(np.cumsum(rng.normal(0.0004, 0.015, n)))
    v = rng.uniform(1e6, 5e6, n) * np.where(np.r_[0, np.diff(c)] > 0, 1.5, 1.0)
    o = np.r_[c[0], c[:-1]] * (1 + rng.normal(0, 0.003, n))
    hi = np.maximum(o, c) * (1 + rng.uniform(0, 0.01, n))
    lo = np.minimum(o, c) * (1 - rng.uniform(0, 0.01, n))
    return pd.DataFrame({"open": o, "high": hi, "low": lo, "close": c, "volume": v},
                        index=pd.bdate_range("2010-01-04", periods=n))


def _chave(r):
    return (r["date"], r["status"], r["figura"]["tipo"], round(r["entrada"], 8),
            None if r["stop_panico"] is None else round(r["stop_panico"], 8),
            tuple((i["n"], i["passou"]) for i in r["itens"]))


def test_sem_olhar_o_futuro():
    df = _passeio()
    corte = 1000
    cheio = varrer(df, "TST", "acao", None, CTX, so_candidatos=False, completo=True)
    assert len(cheio) > 20                                                  # o teste precisa de figuras de verdade
    antes = cheio[cheio["date"] <= df.index[corte]]
    # 1) com a série cortada no candle `corte`, os resultados até ali são idênticos
    cortado = varrer(df.iloc[:corte + 1], "TST", "acao", None, CTX, so_candidatos=False, completo=True)
    assert [_chave(r) for _, r in antes.iterrows()] == [_chave(r) for _, r in cortado.iterrows()]
    # 2) bagunçar o futuro não muda nada antes dele
    df2 = df.copy()
    df2.iloc[corte + 1:, :4] *= np.linspace(0.5, 2.0, len(df) - corte - 1)[:, None]
    mexido = varrer(df2, "TST", "acao", None, CTX, so_candidatos=False, completo=True)
    m_antes = mexido[mexido["date"] <= df.index[corte]]
    assert [_chave(r) for _, r in antes.iterrows()] == [_chave(r) for _, r in m_antes.iterrows()]
    # 3) avaliar(df, t) (que corta a série em t) bate com a varredura
    for _, r in antes.tail(5).iterrows():
        r1 = avaliar(df, "TST", "acao", int(r["t"]), CTX)
        assert _chave(r1) == _chave(r)


def test_prefiltro_nao_perde_entradas():
    df = _passeio(seed=11)
    todos = varrer(df, "TST", "acao", None, CTX, so_candidatos=False, completo=True)
    pre = varrer(df, "TST", "acao", None, CTX, so_candidatos=True, completo=True)
    e_todos = set(todos.loc[todos["status"] == "entrar", "date"]) if len(todos) else set()
    e_pre = set(pre.loc[pre["status"] == "entrar", "date"]) if len(pre) else set()
    assert e_todos == e_pre


def test_armando_um_candle_antes(caso):
    df, t, r = caso
    a = armando(df.iloc[:-1], "TST", "acao", CTX)                         # véspera do rompimento
    assert a is not None and a["status"] in ("armando", "observar")
    assert a["figura"]["linha"] - df["close"].iat[-2] <= a["atr14"]
    assert {24, 25, 26, 27, 28} <= {i["n"] for i in a["itens"]}


# ------------------------------------------------------------------ zigzag por fechamento
def test_zigzag_por_fechamento_ignora_pavio():
    c = np.r_[np.linspace(100, 110, 20), np.linspace(110, 100, 20), np.linspace(100, 112, 20)]
    df = montar(c)
    df.iloc[19, df.columns.get_loc("high")] = 111.5                       # pavio no topo
    zf = zigzag(df, k=1.0, por_fechamento=True)
    zp = zigzag(df, k=1.0)
    fech = set(np.round(df["close"], 6))
    assert len(zf) >= 2 and set(np.round(zf["preco"], 6)) <= fech           # pivôs no preço de fechamento
    assert 111.5 in set(zp["preco"]) and 111.5 not in set(zf["preco"])      # o de pavio pega a máxima
    assert (zf["confirmado_em"] > zf["date"]).all()


# ------------------------------------------------------------------ condução (validacao.simular_trade_ruda)
def _df_trade(closes, highs=None, lows=None, opens=None):
    c = np.asarray(closes, float)
    o = np.r_[c[0], c[:-1]] if opens is None else np.asarray(opens, float)
    h = np.maximum(o, c) + 0.1 if highs is None else np.asarray(highs, float)
    lo = np.minimum(o, c) - 0.1 if lows is None else np.asarray(lows, float)
    return pd.DataFrame({"open": o, "high": h, "low": lo, "close": c, "volume": 1e6},
                        index=pd.bdate_range("2020-01-01", periods=len(c)))


def test_ruda_zero_no_1para1_e_ema5():
    # entra a 100, pânico 98 (R=2); sobe a 102.5 (1:1), depois cai: sai pela EMA5 com lucro, ou no zero
    c = [100, 100, 101, 102.4, 103, 104, 103.5, 101, 99]
    s = simular_trade_ruda(_df_trade(c), 1, 100.0, 98.0, 99.0, custo=0)
    assert s.tipo in ("ema5", "zero") and s.r >= 0
    # se não chega ao 1:1, não há trailing: fechar abaixo da EMA5 não tira, só a tela/pânico
    c2 = [100, 100, 100.8, 100.2, 99.8, 99.6, 99.4, 98.9]
    s2 = simular_trade_ruda(_df_trade(c2), 1, 100.0, 98.0, 99.0, custo=0)
    assert s2.tipo == "tela" and s2.r == pytest.approx((98.9 - 100) / 2)


def test_ruda_gap_contra_e_gap_a_favor():
    c = [100, 100, 95]
    s = simular_trade_ruda(_df_trade(c, opens=[100, 100, 95]), 1, 100.0, 98.0, 99.0, custo=0)
    assert s.tipo == "stop_gap" and s.r == pytest.approx(-2.5)          # abriu abaixo do pânico: sai na abertura
    # gap a favor no dia seguinte -> zero; volta e bate o zero
    o = [100, 100, 101.5, 100.5]
    c2 = [100, 100, 101.0, 99.5]
    lo = [99.9, 99.9, 100.9, 99.4]
    s2 = simular_trade_ruda(_df_trade(c2, opens=o, lows=lo), 1, 100.0, 98.0, 99.0, custo=0)
    assert s2.tipo == "zero" and s2.r == pytest.approx(0.0)


def test_ruda_sai_antes_do_earnings():
    c = [100, 100, 100.5, 100.7, 100.9, 101.0, 101.2]
    df = _df_trade(c)
    e = np.array([df.index[5]], dtype="datetime64[ns]")
    s = simular_trade_ruda(df, 1, 100.0, 98.0, 99.0, earnings=e, custo=0)
    assert s.tipo == "earnings" and s.data == df.index[4]                 # fechamento do pregão anterior


def test_ruda_intradia_mesmo_dia_e_trava():
    c = [100, 99.2, 99.5]
    df = _df_trade(c, highs=[100.1, 100.6, 99.8])
    s = simular_trade_ruda(df, 1, 100.0, 98.0, 99.5, intradia=True, custo=0)
    assert s.tipo == "tela" and s.data == df.index[1]
    sinais = pd.DataFrame({"simbolo": ["A"], "date": [df.index[1]], "saida_data": [s.data], "r": [s.r],
                           "entrada": [100.0], "stop": [98.0]})
    with pytest.raises(ErroValidacao):
        checar_sinais(sinais)                                             # sem a marca de intradiário: travado
    sinais["intradia"] = True
    checar_sinais(sinais)


# ------------------------------------------------------------------ carteira: mão por sinal e limite mensal
def _sinais(n=10, dur=3, r=1.0):
    d = pd.bdate_range("2020-01-06", periods=n)
    return pd.DataFrame({"simbolo": [f"S{i}" for i in range(n)], "date": d, "saida_data": d + pd.offsets.BDay(dur),
                         "r": r, "entrada": 100.0, "stop": 97.0, "setor": [f"x{i}" for i in range(n)]})


def test_carteira_risco_por_sinal():
    s = _sinais(2, dur=1)
    s["risco_pct"] = [0.02, 0.01]
    res = simular_carteira(s, capital=1000, exposicao_max=None, max_pos=4)
    assert res.tomados["risco_val"].iloc[0] == pytest.approx(20.0)
    assert res.tomados["risco_val"].iloc[1] == pytest.approx(0.01 * 1020.0)


def test_carteira_limite_mensal():
    s = _sinais(30, dur=1)
    res = simular_carteira(s, exposicao_max=None, max_pos=4, max_mes=10)
    por_mes = res.tomados.groupby(pd.to_datetime(res.tomados["date"]).dt.to_period("M")).size()
    assert (por_mes <= 10).all() and res.trades < 30
