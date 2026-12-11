"""LT do Rudá v2 (11/12/2026): rompimento de LTB (compra) e perda de LTA (venda).

Só regras que vêm das aulas (tempos nos arquivos docs/aulas/replays_aulas_*.md):
  traçado
    - LT por máximas/mínimas (pavio); horizontais por corpo (A09 5:07, A20 2:49, A16 0:25)
    - começa no primeiro topo, no máximo no segundo (A09 4:01); topo inicial mais alto que o último
    - "furou, voltou, ajusta": só FECHAMENTO acima invalida a linha; pavio que fura não conta (A09 4:05, A16 0:08)
  entrada
    - rompimento por FECHAMENTO fora da linha; ação entra no fechamento (A08 1:20, A22 0:50)
    - "LT só se opera com estrutura (fundo mais alto, mesmo escondido)" (A09 4:21; A10 1:56)
    - não pega esticado: longe da linha, 5+ candles seguidos, sem média no candle (A11 0:54, A12 1:06, A15 0:52)
    - não entra perto de earnings (A22 1:03, A05 2:35)
    - espaço gráfico até a próxima trava; 1º alvo no topo anterior (A08 4:23, A06 35:30, A16 0:26, A23 39:55)
    - OBV não é regra para LT (A10 1:58:59): vai como informação
    - venda em ação só com estrutura de baixa e nunca contra a tendência (A08 13:33, A16 VZ 2:08)
  stop
    - pânico abaixo da estrutura (último fundo mais alto; com gap, abaixo do gap se for mais baixo) (A22 4:39, A05 3:55)
    - stop longe demais não se alarga: não entra (A18 1:36; ~23% citado como absurdo, A08)
  configuração favorita: LT + caixinha (A10 2:38) -> marcada em f_caixinha

A venda roda o MESMO código no gráfico espelhado (preço -> 1/preço; máxima <-> mínima):
uma LTA vira LTB, fundo mais alto vira topo mais baixo, e as regras ficam idênticas, só invertidas.
Sem olhar o futuro: só pivôs confirmados até a véspera.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..indicators import adicionar_padrao
from ..primitives.pivots import zigzag


@dataclass(frozen=True)
class ParamsLT:
    k_pivo_atr: float = 1.5          # swing mínimo para um topo traçar a LT (calibrado na v1, 7/9 exemplos)
    k_fundo_atr: float = 1.5         # zigue-zague para o fundo mais alto (estrutura)
    k_obstaculo_atr: float = 2.0     # topos à esquerda que viram trava/alvo
    duracao_min: int = 15
    duracao_max: int = 250
    toque_tol_atr: float = 0.5
    stop_max_pct: float = 0.12
    risco_min_atr: float = 0.25
    esticado_atr: float = 1.5        # fechou a mais de 1,5 ATR da linha = esticado
    candles_seguidos_max: int = 5
    dist_ema20_max: float = 0.12
    espaco_min: float = 2.0          # backtest 11/12: 1,5R -> +0,33R; 2R -> +0,38R (dev); trava a <2R ~0R
    earnings_dias: int = 7
    caixinha_altura_atr: float = 2.0


def espelhar(df: pd.DataFrame) -> pd.DataFrame:
    """Gráfico invertido: 1/preço; a máxima vira a mínima. Volume igual (o OBV se inverte sozinho)."""
    out = pd.DataFrame(index=df.index)
    out["open"] = 1.0 / df["open"]
    out["close"] = 1.0 / df["close"]
    out["high"] = 1.0 / df["low"]
    out["low"] = 1.0 / df["high"]
    out["volume"] = df["volume"]
    return out


def _linha(i1, p1, i2, p2):
    a = (p2 - p1) / (i2 - i1)
    return lambda i: p1 + a * (i - i1)


def _varrer_compra(df_bruto: pd.DataFrame, usa_volume: bool, p: ParamsLT, desde, earnings,
                   exige_tendencia: bool = False) -> list[dict]:
    df = adicionar_padrao(df_bruto)
    n = len(df)
    if n < 80:
        return []
    pos = {d: i for i, d in enumerate(df.index)}
    tp = zigzag(df, k=p.k_pivo_atr); tp = tp[tp["tipo"] == "topo"]
    fd = zigzag(df, k=p.k_fundo_atr); fd = fd[fd["tipo"] == "fundo"]
    ob = zigzag(df, k=p.k_obstaculo_atr); ob = ob[ob["tipo"] == "topo"]
    t_i = np.array([pos[d] for d in tp["date"]]); t_c = np.array([pos[d] for d in tp["confirmado_em"]]); t_p = tp["preco"].to_numpy(float)
    f_i = np.array([pos[d] for d in fd["date"]]); f_c = np.array([pos[d] for d in fd["confirmado_em"]]); f_p = fd["preco"].to_numpy(float)
    o_i = np.array([pos[d] for d in ob["date"]]); o_c = np.array([pos[d] for d in ob["confirmado_em"]]); o_p = ob["preco"].to_numpy(float)
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    v = df["volume"].to_numpy()
    atr = df["atr14"].to_numpy()
    e5, e10, e20 = df["ema5"].to_numpy(), df["ema10"].to_numpy(), df["ema20"].to_numpy()
    m50, m200 = df["sma50"].to_numpy(), df["sma200"].to_numpy()
    obv = df["obv"].to_numpy()
    ca, cb = np.maximum(o, c), np.minimum(o, c)
    out = []
    t0 = 60 if desde is None else max(60, int(np.searchsorted(df.index.values, np.datetime64(desde))))
    for t in range(t0, n):
        a14 = atr[t - 1]
        if not np.isfinite(a14) or a14 <= 0:
            continue
        vis = (t_c < t) & (t_i >= t - p.duracao_max)
        if vis.sum() < 2:
            continue
        ii, pp = t_i[vis], t_p[vis]
        i2, p2 = ii[-1], pp[-1]
        melhor = None
        for j in range(len(ii) - 2, -1, -1):
            i1, p1 = ii[j], pp[j]
            if p1 <= p2 or t - i1 < p.duracao_min:
                continue
            L = _linha(i1, p1, i2, p2)
            idx = np.arange(i1 + 1, t)
            if np.any(c[idx] > L(idx)):          # já fechou acima antes: a linha não vale
                continue
            if c[t] > L(t) and c[t - 1] <= L(t - 1):
                toques = int(np.sum(np.abs(pp[j:] - L(ii[j:])) <= p.toque_tol_atr * a14))
                melhor = (i1, p1, L, toques)     # fica a linha mais longa (primeiro topo)
        if melhor is None:
            continue
        i1, p1, L, toques = melhor
        nivel = float(L(t))
        entrada = float(c[t])
        recusas, obs = [], []
        # estrutura: fundo mais alto depois do 1º topo da linha
        fv = (f_c < t) & (f_i >= i1)
        fi, fp_ = f_i[fv], f_p[fv]
        estrutura = bool(len(fp_) >= 2 and fp_[-1] > fp_[-2])
        fundo_estr = float(fp_[-1]) if len(fp_) else float(np.min(l[i1:t]))
        if not estrutura:
            # A09 4:21 "estrutura, mesmo escondida": no diário o fundo mais alto muitas vezes não aparece.
            # Backtest 11/12: exigir o fundo mais alto VISÍVEL descartava trades melhores -> vira classe B.
            obs.append("estrutura não visível no diário (fundo mais alto escondido?)")
        # stop de pânico na estrutura; com gap, abaixo do gap se for mais baixo
        base = fundo_estr
        if o[t] > h[t - 1]:
            base = min(base, float(h[t - 1]))
            obs.append("rompeu com gap")
        stop = float(min(base - 0.1 * a14, entrada - p.risco_min_atr * a14))
        risco = entrada - stop
        if risco < 0.5 * a14:
            # 11/12: stops de centavos geravam 'R' absurdos (ex.: 122R) e no real é violinada certa
            recusas.append("stop curto demais (<0,5 ATR): violinada")
        if risco / entrada > p.stop_max_pct:
            recusas.append("stop longe demais (%.0f%%)" % (100 * risco / entrada))
        # esticado
        rompe_atr = (entrada - nivel) / a14
        if rompe_atr > p.esticado_atr:
            recusas.append("rompimento esticado (%.1f ATR da linha)" % rompe_atr)
        seguidos = 0
        for k in range(t, max(0, t - 10), -1):
            if c[k] > c[k - 1]:
                seguidos += 1
            else:
                break
        if seguidos >= p.candles_seguidos_max:
            recusas.append("%d candles seguidos de alta" % seguidos)
        if np.isfinite(e20[t]) and entrada / e20[t] - 1 > p.dist_ema20_max:
            recusas.append("afastado da EMA20")
        if not (l[t] <= 1.01 * max(e5[t], e10[t], e20[t])):
            recusas.append("sem média no candle")
        earn = False
        if earnings is not None and len(earnings):
            d0 = df.index[t]
            earn = bool(((earnings > d0) & (earnings <= d0 + pd.Timedelta(days=p.earnings_dias))).any())
            if earn:
                recusas.append("earnings em até %d dias" % p.earnings_dias)
        # espaço gráfico: topo confirmado à esquerda acima da entrada (o 1º alvo do Rudá)
        ov = (o_c < t) & (o_i >= t - 500)
        acima = o_p[ov][o_p[ov] > entrada * 1.001]
        obstaculo = float(acima.min()) if acima.size else None
        espaco_r = (obstaculo - entrada) / risco if obstaculo else None
        if espaco_r is not None and espaco_r < p.espaco_min:
            recusas.append("sem espaço gráfico (trava a %.1fR)" % espaco_r)
        if obstaculo is None:
            recusas.append("sem topo à esquerda para medir o espaço (1º alvo do Rudá)")
        # LT + caixinha (configuração favorita): corpos dos últimos 3..15 candles numa faixa estreita
        nn = 0
        for k in range(3, 16):
            if ca[t - k:t].max() - cb[t - k:t].min() > p.caixinha_altura_atr * a14:
                break
            nn = k
        tendencia = bool(t >= 20 and np.isfinite(m200[t]) and m200[t] > m200[t - 20])
        obv_alta = bool(obv[t] > np.nanmax(obv[t - 20:t])) if usa_volume else True
        vol_x = float(v[t] / max(1.0, np.nanmean(v[t - 20:t]))) if usa_volume else np.nan
        if exige_tendencia and not tendencia:
            recusas.append("venda contra a tendência (A16 VZ 2:08)")
        if recusas:
            classe = "descartar"
        elif estrutura:
            # 11/12: MM200 subindo NÃO ajudou na LT (a LTB é virada depois de queda). A = estrutura visível.
            classe = "A"
        else:
            classe = "B"
        out.append({
            "date": df.index[t], "t": t, "inicio_lt": df.index[i1], "candles_lt": int(t - i1), "toques": toques,
            "nivel_lt": nivel, "entrada": entrada, "stop": stop, "risco_por_acao": risco,
            "fundo_estrutura": fundo_estr, "obstaculo": obstaculo, "espaco_r": espaco_r,
            "classe_trade": classe, "observacoes": "; ".join(recusas + obs),
            "f_estrutura": float(estrutura), "f_tendencia": float(tendencia), "f_caixinha": float(nn),
            "f_toques": float(toques), "f_rompe_atr": float(rompe_atr), "f_risco_pct": float(risco / entrada),
            "f_risco_atr": float(risco / a14), "f_obv20": float(obv_alta), "f_vol_x": vol_x,
            "f_acima_200": float(entrada > m200[t]) if np.isfinite(m200[t]) else np.nan,
            "f_acima_50": float(entrada > m50[t]) if np.isfinite(m50[t]) else np.nan,
            "f_queda_pct": float(p1 / entrada - 1), "f_earnings": float(earn), "f_seguidos": float(seguidos),
        })
    return out


def varrer_lt(df_bruto: pd.DataFrame, usa_volume: bool = True, p: ParamsLT = ParamsLT(),
              desde=None, earnings=None, lados=("compra", "venda")) -> pd.DataFrame:
    """Sinais de LTB rompida (compra) e LTA perdida (venda), em preços reais.
    Backtest 11/12: venda de AÇÃO na perda de LTA perdeu (dev −0,26R) -> no painel, só compra em ações."""
    partes = []
    if "compra" in lados:
        s = _varrer_compra(df_bruto, usa_volume, p, desde, earnings)
        for x in s:
            x["direcao"] = "compra"
        partes += s
    if "venda" in lados:
        s = _varrer_compra(espelhar(df_bruto), usa_volume, p, desde, earnings, exige_tendencia=True)
        for x in s:
            x["direcao"] = "venda"
            for k in ("nivel_lt", "entrada", "stop", "fundo_estrutura", "obstaculo"):
                if x[k] is not None:
                    x[k] = 1.0 / x[k]
            x["risco_por_acao"] = x["stop"] - x["entrada"]
            x["observacoes"] = (x["observacoes"].replace("sem fundo mais alto", "sem topo mais baixo")
                                .replace("de alta", "de baixa").replace("topo histórico", "fundo histórico")
                                .replace("sem topo à esquerda", "sem fundo à esquerda"))
        partes += s
    if not partes:
        return pd.DataFrame()
    return pd.DataFrame(partes).sort_values(["date", "direcao"]).reset_index(drop=True)


def simular_lt(df: pd.DataFrame, t: int, direcao: str, entrada: float, stop: float, alvo: float | None,
               modo: str = "alvo", horizonte: int = 60, custo: float = 0.0005, ema5=None) -> dict:
    """Saídas do Rudá para LT, em R (risco = entrada até o stop de pânico):
      'alvo'   : 1º alvo no topo anterior (obstáculo) ou stop. (A16 0:26; A14 1:10)
      'protege': no 1º alvo protege no 0x0 e conduz pelo fechamento contra a EMA5 (A25 3:20; A08 34:24)
      'ema5'   : sem alvo; depois de pagar 1R vai ao 0x0 e conduz pela EMA5
    Gap além do stop sai na abertura."""
    s = 1.0 if direcao == "compra" else -1.0
    risco = s * (entrada - stop)
    if not risco > 0:
        return {"r": np.nan, "tipo": "sem_risco", "dias": 0}
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    if ema5 is None:
        ema5 = df["close"].ewm(span=5, adjust=False).mean().to_numpy()
    st = stop
    conduz = False
    fim = min(len(df) - 1, t + horizonte)
    saida, tipo, dias = None, "tempo", 0
    for i in range(t + 1, fim + 1):
        dias = i - t
        lo, hi = (l[i], h[i]) if s > 0 else (-h[i], -l[i])
        oo, cc, stv = s * o[i], s * c[i], s * st
        if oo <= stv:
            saida, tipo = o[i], "stop_gap"; break
        if lo <= stv:
            saida, tipo = st, ("stop" if st == stop else "stop_protegido"); break
        if alvo is not None and modo == "alvo":
            av = s * alvo
            if oo >= av:
                saida, tipo = o[i], "alvo"; break
            if hi >= av:
                saida, tipo = alvo, "alvo"; break
        if modo in ("protege", "ema5"):
            favor = (h[i] - entrada) if s > 0 else (entrada - l[i])
            gatilho = (alvo is not None and favor >= s * (alvo - entrada)) if modo == "protege" else favor >= risco
            if not conduz and gatilho:
                conduz = True
                if s * st < s * entrada:
                    st = entrada
            if conduz and s * c[i] < s * ema5[i]:
                saida, tipo = c[i], "ema5"; break
    if saida is None:
        saida = c[fim]
    r = s * (saida - entrada) / risco - (entrada + saida) * custo / risco
    return {"r": float(r), "tipo": tipo, "dias": int(dias)}
