"""Testes das correções B1–B4, B6 e das medidas [I] do pré-registro
(docs/diagnostico/pre_registro_calibracao_2026-12-12.md)."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import rudasys.screener_ruda as sr
from rudasys.screener_ruda import (PAVIO_P90_UNIVERSO, Contexto, _avaliar_em, _detectar, _evento_rompimento,
                                   _fura_e_volta, _inicio_perna, avaliar, preparar, varrer)
from rudasys.validacao import simular_trade_ruda

from test_screener import CTX, _df_trade, cenario_caixinha, item


@pytest.fixture(scope="module")
def caso():
    df = cenario_caixinha()
    t = len(df) - 1
    return df, t, avaliar(df, "TST", "acao", t, CTX)


# ------------------------------------------------------------------ B1: preço da época (item 2)
def test_b1_item2_no_preco_da_epoca(caso):
    df, t, r = caso
    assert r["status"] == "entrar"
    assert item(r, 2)["passou"] is None                                   # sem tabela de splits: não veta
    # grupamento 1:10 DEPOIS de t: o preço da época era 1/10 do ajustado (~7) -> penny stock
    depois = pd.DataFrame({"simbolo": ["TST"], "data": [df.index[-1] + pd.Timedelta(days=10)], "fator": [0.1]})
    r1 = avaliar(df, "TST", "acao", t, Contexto(splits=depois))
    assert item(r1, 2)["passou"] is False and r1["status"] == "descartado"
    # o mesmo grupamento ANTES de t já está no preço da época (fator 1 em t) -> passa
    antes = depois.assign(data=[df.index[10]])
    r2 = avaliar(df, "TST", "acao", t, Contexto(splits=antes))
    assert item(r2, 2)["passou"] is True and r2["status"] == "entrar"
    # ação de outro símbolo na tabela não muda nada
    r3 = avaliar(df, "TST", "acao", t, Contexto(splits=depois.assign(simbolo=["OUTRA"])))
    assert item(r3, 2)["passou"] is True
    # o pré-filtro de varrer usa o mesmo preço da época (não perde nem inventa 'entrar')
    v = varrer(df, "TST", "acao", None, Contexto(splits=depois), so_candidatos=True)
    assert v.empty or not (v["status"] == "entrar").any()
    v2 = varrer(df, "TST", "acao", None, Contexto(splits=antes), so_candidatos=True)
    assert (v2["status"] == "entrar").any()


# ------------------------------------------------------------------ B2: LTB inválida sai; item 15
def _ltb_fake(anc_ok, nivel):
    return {"ini": 100, "anc_ok": anc_ok, "toques": 2, "p1": 999.0, "inclinacao": -0.01,
            "linha": lambda i, nv=nivel: nv}


def test_b2_ltb_invalida_cai_para_caixinha(caso, monkeypatch):
    df, t, r = caso
    P = preparar(df, "TST", "acao", CTX)
    nivel = r["figura"]["linha"] - 0.5
    monkeypatch.setattr(sr, "_ltb", lambda P_, tf, a14: _ltb_fake(False, nivel))
    tipos = [f["tipo"] for f in _detectar(P, t)]
    assert "ltb+caixinha" not in tipos and "caixinha" in tipos          # a caixinha é avaliada sozinha
    r1 = _avaliar_em(P, t)
    assert r1["figura"]["tipo"] == "caixinha" and item(r1, 21)["passou"] is None
    monkeypatch.setattr(sr, "_ltb", lambda P_, tf, a14: _ltb_fake(True, nivel))
    tipos = [f["tipo"] for f in _detectar(P, t)]
    assert "ltb+caixinha" in tipos and "caixinha" not in tipos
    assert item(_avaliar_em(P, t), 21)["passou"] is True


def test_item15_mesma_caixinha_nao_e_ambigua(caso, monkeypatch):
    df, t, r = caso
    P = preparar(df, "TST", "acao", CTX)
    linha = r["figura"]["linha"]
    cxo = {"ini": t - 60, "n": 53, "topo": linha - 0.2, "fundo": linha - 8.0, "visitas": (2, 2), "drift": 0.0}
    monkeypatch.setattr(sr, "_caixona", lambda P_, fim, a14: dict(cxo))
    monkeypatch.setattr(sr, "_ltb", lambda P_, tf, a14: _ltb_fake(True, linha - 0.5))
    r1 = _avaliar_em(P, t)
    assert r1["figuras_vistas"] == ["caixona+caixinha", "ltb+caixinha"]
    assert item(r1, 15)["passou"] is True                               # mesma caixinha-gatilho: uma leitura
    # duas caixinhas diferentes continuam ambíguas
    figs = _detectar(P, t)
    figs[1] = dict(figs[1], caixinha=dict(figs[1]["caixinha"], ini=figs[1]["caixinha"]["ini"] - 1))
    r2 = sr._checklist(P, t, figs, modo="gatilho")
    assert item(r2, 15)["passou"] is False


# ------------------------------------------------------------------ B3: 1º topo da perna
def test_b3_inicio_da_perna():
    c = np.full(120, 40.0)
    ii = np.array([10, 30, 50])
    pp = np.array([100.0, 90.0, 80.0])
    assert _inicio_perna(c, ii, pp, 120) == 0                           # nenhuma LTB furada: perna desde o topo 100
    # repique: fechamento acima da LTB (100 -> 90 -> 80, -0,5 por candle; em 60 vale 75) e nova perna
    c2 = c.copy()
    c2[60] = 78.0
    ii2 = np.r_[ii, [70, 90]]
    pp2 = np.r_[pp, [85.0, 82.0]]
    assert _inicio_perna(c2, ii2, pp2, 120) == 3                        # 1º topo da perna nova = 85 (em 70)
    # fechamento entre o 1º e o 2º topo não fura nada (ainda não há reta)
    c3 = c.copy()
    c3[20] = 99.0
    assert _inicio_perna(c3, ii, pp, 120) == 0
    # rompeu depois do último topo: perna sem topo
    c4 = c.copy()
    c4[100] = 79.0
    assert _inicio_perna(c4, ii, pp, 120) == len(ii)


# ------------------------------------------------------------------ B4: funil por `decide`
def test_b4_funil_conta_so_o_que_decide():
    spec = importlib.util.spec_from_file_location(
        "validar_screener", Path(__file__).resolve().parents[1] / "scripts" / "validar_screener.py")
    vs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vs)
    V = pd.DataFrame({"status": ["entrar", "descartado"], "i22": [0.0, 1.0], "v22": [0.0, 0.0],
                      "i7": [1.0, 0.0], "v7": [0.0, 1.0]})
    linhas = "\n".join(vs._funil(V))
    assert "| 7 |" in linhas and "| 22 |" not in linhas                 # triângulo cedo (meia mão) não é veto


# ------------------------------------------------------------------ B6: pânico no dia da entrada intradiária
def test_b6_intradia_minima_no_panico_e_stop():
    df = _df_trade([100, 99.6, 101], highs=[100.1, 100.6, 101.2], lows=[99.9, 97.5, 99.5])
    s = simular_trade_ruda(df, 1, 100.0, 98.0, 99.0, intradia=True, custo=0)
    assert s.tipo == "stop" and s.data == df.index[1] and s.r == pytest.approx(-1.0)
    # ação (entrada no fechamento): a mínima do dia é anterior à entrada e não conta
    s2 = simular_trade_ruda(df, 1, 99.6, 98.0, 99.0, intradia=False, custo=0)
    assert s2.data > df.index[1]


# ------------------------------------------------------------------ item 7: P90 do universo
def test_item7_veta_so_acima_do_p90(caso):
    df, t, r = caso
    assert 0.6 < PAVIO_P90_UNIVERSO < 0.65
    P = preparar(df, "TST", "acao", CTX)
    P.pavio20 = P.pavio20.copy()
    P.pavio20[t] = 0.55                                                 # vetava com 0,5; mediana do universo
    assert item(_avaliar_em(P, t), 7)["passou"] is True
    P.pavio20[t] = PAVIO_P90_UNIVERSO + 0.01
    r2 = _avaliar_em(P, t)
    assert item(r2, 7)["passou"] is False and r2["status"] == "descartado"


# ------------------------------------------------------------------ item 9: figura que rompe e volta ao pânico
def test_item9_conta_rompimentos_de_figura_que_voltam_ao_panico(caso):
    df, t, r = caso
    P = preparar(df, "TST", "acao", CTX)
    assert _evento_rompimento(P, t) == pytest.approx(r["stop_panico"])  # o próprio rompimento de t é um evento
    P2 = preparar(df, "TST", "acao", CTX)
    P2.l = P2.l.copy()
    for k in range(t - 61, t):
        P2._eventos[k] = None
    k1, k2, k3 = t - 50, t - 30, t - 10
    for k in (k1, k2, k3):
        P2._eventos[k] = float(P2.l[k]) + 5.0                            # pânico bem acima das mínimas seguintes
    P2.l[k1 + 1:k1 + 4] = np.maximum(P2.l[k1 + 1:k1 + 4], P2._eventos[k1] + 1)    # k1 volta só no 4º candle
    P2.l[k1 + 4] = P2._eventos[k1] - 1
    assert _fura_e_volta(P2, t) == 2                                     # k2 e k3 contam; k1 não (> 3 candles)
    r2 = _avaliar_em(P2, t)
    assert item(r2, 9)["passou"] is False and r2["status"] == "descartado"
    P2._eventos[k2] = None
    assert _fura_e_volta(P2, t) == 1
    # no cenário real, com menos de 2 voltas ao pânico, o item passa
    P3 = preparar(df, "TST", "acao", CTX)
    assert _fura_e_volta(P3, t) < 2 and item(r, 9)["passou"] is True


# ------------------------------------------------------------------ item 42: só falha "em cima"
def test_item42_so_falha_acima_da_linha(caso):
    df, t, r = caso
    linha = r["figura"]["linha"]
    for nivel, passa in ((linha - 1.0, True), (linha + 1.0, False)):
        P = preparar(df, "TST", "acao", CTX)
        P.falhas = np.array([[t - 8, t - 6]])
        P.falhas_nivel = np.array([nivel])
        r1 = _avaliar_em(P, t)
        assert item(r1, 42)["passou"] is passa


# ------------------------------------------------------------------ item 19: caixinha pura não exige pivô
def test_item19_nao_exigido_na_caixinha_pura(caso, monkeypatch):
    df, t, r = caso
    assert r["figura"]["tipo"] == "caixinha" and item(r, 19)["passou"] is None
    monkeypatch.setattr(sr, "_estrutura", lambda P_, t_, ini: False)
    P = preparar(df, "TST", "acao", CTX)
    assert _avaliar_em(P, t)["status"] == "entrar"                      # sem pivô interno e entra
    # LTB+caixinha continua exigindo estrutura
    monkeypatch.setattr(sr, "_ltb", lambda P_, tf, a14: _ltb_fake(True, r["figura"]["linha"] - 0.5))
    r2 = _avaliar_em(P, t)
    assert r2["figura"]["tipo"] == "ltb+caixinha" and item(r2, 19)["passou"] is False


# ------------------------------------------------------------------ item 31: só "abriu fora e fechou dentro"
def test_item31_abriu_fora_fechou_fora_nao_veta(caso):
    df, t, r = caso
    L = r["figura"]["linha"]
    df2 = df.copy()
    for k, v in (("open", L + 0.02), ("close", L + 0.4), ("high", L + 0.45), ("low", L + 0.01)):
        df2.iloc[-1, df2.columns.get_loc(k)] = v
    r2 = avaliar(df2, "TST", "acao", t, CTX)
    assert item(r2, 31)["passou"] is True
    P = preparar(df, "TST", "acao", CTX)
    P.o, P.c = P.o.copy(), P.c.copy()
    P.o[t], P.c[t] = L + 0.05, L + 0.005                                  # fechou "no centavo"
    fig = _detectar(P, t)[0]
    assert item(sr._checklist(P, t, [fig], modo="gatilho"), 31)["passou"] is False
