"""Demais setups do Rudá para COMPRA em ações no diário (12/12/2026).

Especificação com tempos das aulas: /home/claude/aulas/regras_setups.md (cópia em docs/aulas/regras_setups.md).
Só entram regras marcadas [R] (ditas por ele). Cada detector acha a figura e o candle de rompimento; as regras
comuns (stop na estrutura, gap, stop mínimo, espaço gráfico, vetos, earnings) vêm de comum.montar_sinal.

  triângulo  : LT pelo pavio, horizontal pelo corpo; fechamento fora, corpo cheio; volume e OBV; último terço = qualidade
  bandeira   : mastro reto (sem pivô), retração <= 38%, correção ~ tempo do mastro; rompe o canal; stop abaixo da
               correção; 1º alvo = topo do mastro (protege), alvo da figura = Fibo de 3 pontas 100%
  cunha      : cunha descendente (as duas linhas caindo, convergindo), candles perdendo amplitude; rompe a linha
               de cima; stop na mínima da cunha; alvo curto (topo anterior)
  pullback   : "saída de pullback": IFR em regime de alta (rompeu 60, não perdeu 40) recuando à região do 40, preço
               acima da 50; entrada 1 centavo acima da máxima (gatilho desloca); stop na mínima, sem pânico;
               espaço >= 80% do risco; pagou o risco -> zero e EMA5. Divergência oculta marcada.
  oco        : OCO invertido e fundo duplo: pescoço pelo corpo mais alto; fechamento acima; stop no 2º fundo
               (OCOI: ombro direito); alvo 100% da figura a partir do pescoço
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..indicators import adicionar_padrao
from ..primitives.pivots import zigzag
from .comum import Contexto, ParamsComum, montar_sinal
from .triangulo import ParamsTriangulo, _figura


def _pivos(df, k):
    pos = {d: i for i, d in enumerate(df.index)}
    zz = zigzag(df, k=k)
    out = {}
    for tipo in ("topo", "fundo"):
        z = zz[zz["tipo"] == tipo]
        out[tipo] = (np.array([pos[d] for d in z["date"]], dtype=int),
                     np.array([pos[d] for d in z["confirmado_em"]], dtype=int),
                     z["preco"].to_numpy(float))
    return out


# ---------------------------------------------------------------- triângulo
def _triangulos(cx: Contexto, desde_t: int, earnings, p=ParamsTriangulo()):
    df = cx.df
    o, h, l, c, v = cx.o, cx.h, cx.l, cx.c, cx.v
    pv = _pivos(df, p.k_pivo_atr)
    (ti, tc, tp), (fi, fc, fp) = pv["topo"], pv["fundo"]
    out = []
    for t in range(max(60, desde_t), len(df)):
        a14 = cx.atr[t - 1]
        if not np.isfinite(a14) or a14 <= 0:
            continue
        vt, vf = tc < t, fc < t
        fig = _figura(ti[vt], tp[vt], fi[vf], fp[vf], t, a14, p, c)
        if fig is None:
            continue
        ini = fig["ini"]
        if fig["tipo"] == "ascendente":
            nivel = float(np.max(np.maximum(o, c)[ini:t])); nivel_ontem = nivel
        else:
            nivel, nivel_ontem = float(fig["up"](t)), float(fig["up"](t - 1))
        amp = h[t] - l[t]
        if not (c[t] > nivel and c[t - 1] <= nivel_ontem and amp > 0 and (c[t] - o[t]) / amp >= p.corpo_min):
            continue
        rec = []
        if v[t] <= np.nanmean(v[t - 20:t]):
            rec.append("volume baixo no rompimento")            # A16; EMN 1:17
        if cx.obv[t] <= cx.obv[max(0, t - 10)]:
            rec.append("OBV não autoriza")                       # "não opere contra o dinheiro"
        fundo_est = float(min(fig["lo"](t), np.min(l[max(ini, t - 10):t])))   # último fundo da figura
        altura = float(fig["topo_ant"] - np.min(l[ini:t]))
        vol_cai = np.nanmean(h[t - 5:t] - l[t - 5:t]) < 0.8 * np.nanmean(h[ini:t] - l[ini:t])
        out.append(montar_sinal(cx, t, "triangulo_" + fig["tipo"], fundo_est, nivel, earnings,
                                extra={"inicio_figura": df.index[ini], "f_terco": fig["terco"], "f_vol_cai": float(vol_cai),
                                       "alvo1": None, "tipo_figura": fig["tipo"]},
                                recusas_figura=rec, alvo_figura=nivel + altura))
    return out


# ---------------------------------------------------------------- bandeira / flâmula
def _bandeiras(cx: Contexto, desde_t: int, earnings, mastro_min_atr=4.0, mastro_max=12, corr_max_fator=3.0):
    df = cx.df
    o, h, l, c = cx.o, cx.h, cx.l, cx.c
    out = []
    ultimo = -99
    for t in range(max(60, desde_t), len(df)):
        a14 = cx.atr[t - 1]
        if not np.isfinite(a14) or a14 <= 0 or t - ultimo < 3:
            continue
        # topo do mastro: máxima mais alta dos últimos 2..30 candles antes de t
        jan = np.arange(max(1, t - 30), t - 1)
        i1 = int(jan[np.argmax(h[jan])])
        H = h[i1]
        # base do mastro: menor mínima nos mastro_max candles antes do topo
        b = np.arange(max(0, i1 - mastro_max), i1 + 1)
        i0 = int(b[np.argmin(l[b])])
        L0 = l[i0]
        n_m = i1 - i0
        if n_m < 2 or (H - L0) < mastro_min_atr * a14:
            continue
        # mastro reto, "não é pivô": sem fechamento abaixo da mínima anterior dentro do mastro (sem zigue-zague)
        if any(c[k] < l[k - 1] for k in range(i0 + 1, i1 + 1)):
            continue
        corr = np.arange(i1 + 1, t)
        if len(corr) < 2 or len(corr) > corr_max_fator * max(n_m, 2):
            continue
        Lc = float(np.min(l[corr]))
        retr = (H - Lc) / (H - L0)
        if retr > 0.5:                                     # 50% "já não é mais bandeira" (A28c 1:51)
            continue
        # canal da correção: linha pelas máximas, do topo do mastro até o topo posterior que a deixa por cima
        sl = (h[corr] - H) / (corr - i1)
        j = int(corr[np.argmax(sl)]); a = (h[j] - H) / (j - i1)
        linha = lambda i: H + a * (i - i1)               # noqa: E731
        if np.any(c[corr] > linha(corr)):
            continue
        if not (c[t] > linha(t) and c[t - 1] <= linha(t - 1)):
            continue
        rec, obs = [], []
        if retr > 0.382:
            obs.append("retração %.0f%% (>38: protege e sai na estrela cadente)" % (100 * retr))
        alvo_fig = Lc + (H - L0)                            # Fibo de 3 pontas 100% (ponto 3 na mínima da correção)
        ultimo = t
        out.append(montar_sinal(cx, t, "bandeira", Lc, float(linha(t)), earnings,
                                extra={"inicio_figura": df.index[i0], "f_retracao": float(retr), "f_mastro_atr": float((H - L0) / a14),
                                       "alvo1": float(H) if H > c[t] * 1.001 else None, "tipo_figura": "bandeira" if a < 0 else "flamula"},
                                recusas_figura=rec, obs_figura=obs, alvo_figura=float(alvo_fig)))
    return out


# ---------------------------------------------------------------- cunha descendente
def _cunhas(cx: Contexto, desde_t: int, earnings, k=1.5, dur_min=15, dur_max=150):
    df = cx.df
    o, h, l, c = cx.o, cx.h, cx.l, cx.c
    pv = _pivos(df, k)
    (ti, tc, tp), (fi, fc, fp) = pv["topo"], pv["fundo"]
    out = []
    for t in range(max(60, desde_t), len(df)):
        a14 = cx.atr[t - 1]
        if not np.isfinite(a14) or a14 <= 0:
            continue
        vt = (tc < t) & (ti >= t - dur_max); vf = (fc < t) & (fi >= t - dur_max)
        TI, TP, FI, FP = ti[vt], tp[vt], fi[vf], fp[vf]
        if len(TI) < 2 or len(FI) < 2:
            continue
        kk = int(np.argmax(TP))
        if kk == len(TI) - 1:
            continue
        s_t = (TP[kk + 1:] - TP[kk]) / (TI[kk + 1:] - TI[kk]); j = kk + 1 + int(np.argmax(s_t))
        su = (TP[j] - TP[kk]) / (TI[j] - TI[kk])
        up = lambda i: TP[kk] + su * (i - TI[kk])         # noqa: E731
        fb = FI >= TI[kk]
        if fb.sum() < 2:
            continue
        FI2, FP2 = FI[fb], FP[fb]
        s_f = (FP2[-1] - FP2[0]) / max(1, FI2[-1] - FI2[0])
        lo = lambda i: FP2[0] + s_f * (i - FI2[0])        # noqa: E731
        ini = int(TI[kk])
        if t - ini < dur_min:
            continue
        # cunha descendente: as duas caem, a de cima cai mais (convergem); triângulo assimétrico (A17 2:59)
        if not (su < 0 and s_f < 0 and su < s_f and abs(su) / abs(s_f) > 2.0):
            continue
        idx = np.arange(ini + 1, t)
        if np.any(c[idx] > up(idx)):
            continue
        if not (c[t] > up(t) and c[t - 1] <= up(t - 1)):
            continue
        rec = []
        amp_ini = np.nanmean(h[ini:ini + 10] - l[ini:ini + 10]); amp_fim = np.nanmean(h[t - 5:t] - l[t - 5:t])
        if not amp_fim < amp_ini:
            rec.append("candles não perderam amplitude (não é deriva)")   # A17 2:51
        fundo_est = float(np.min(l[ini:t]))                            # stop na mínima da cunha (A17 2:50)
        out.append(montar_sinal(cx, t, "cunha", fundo_est, float(up(t)), earnings,
                                extra={"inicio_figura": df.index[ini], "f_vol_x_rompe": float(cx.v[t] / max(1, np.nanmean(cx.v[ini:t]))),
                                       "alvo1": None, "tipo_figura": "cunha"},
                                recusas_figura=rec))
    return out


# ---------------------------------------------------------------- OCO invertido / fundo duplo
def _ocos(cx: Contexto, desde_t: int, earnings, k=1.5, dur_max=200):
    df = cx.df
    o, h, l, c = cx.o, cx.h, cx.l, cx.c
    pv = _pivos(df, k)
    fi, fc, fp = pv["fundo"]
    corpo_a = np.maximum(o, c)
    out = []
    ultimo = -99
    for t in range(max(220, desde_t), len(df)):
        a14 = cx.atr[t - 1]
        if not np.isfinite(a14) or a14 <= 0 or t - ultimo < 5:
            continue
        vf = (fc < t) & (fi >= t - dur_max)
        FI, FP = fi[vf], fp[vf]
        if len(FI) < 2:
            continue
        tipo = None
        if len(FI) >= 3 and FP[-2] < FP[-3] and FP[-2] < FP[-1]:
            tipo, f_ini, cabeca, f_stop = "oco_invertido", FI[-3], FP[-2], FP[-1]     # stop no ombro direito
        elif abs(FP[-1] - FP[-2]) <= 0.75 * a14 and FP[-1] >= FP[-2] - 0.25 * a14:
            tipo, f_ini, cabeca, f_stop = "fundo_duplo", FI[-2], min(FP[-1], FP[-2]), FP[-1]  # "briga no 2º fundo"
        if tipo is None:
            continue
        pesc = float(np.max(corpo_a[f_ini:t]))            # pescoço pelo corpo mais alto (A06 6:20)
        if not (c[t] > pesc and c[t - 1] <= pesc):
            continue
        rec = []
        # reversão de baixa: tem que haver tendência de baixa antes (preço abaixo da 200 no fundo)
        if not (np.isfinite(cx.m200[FI[-1]]) and l[FI[-1]] < cx.m200[FI[-1]]):
            rec.append("sem tendência de baixa antes (não é reversão)")
        ultimo = t
        out.append(montar_sinal(cx, t, tipo, float(f_stop), pesc, earnings,
                                extra={"inicio_figura": df.index[int(f_ini)], "alvo1": None, "tipo_figura": tipo},
                                recusas_figura=rec, alvo_figura=pesc + (pesc - cabeca)))
    return out


# ---------------------------------------------------------------- saída de pullback / divergência oculta
def _pullbacks(cx: Contexto, desde_t: int, earnings, k_fundo=1.0, espaco_min=0.8, max_desloca=3):
    df = cx.df
    o, h, l, c = cx.o, cx.h, cx.l, cx.c
    ifr = df["ifr14"].to_numpy()
    n = len(df)
    # regime de alta pelo IFR: rompeu 60 e não perdeu 40 depois (A22 3:54; 4:42)
    reg = np.zeros(n, bool); estado = False
    for i in range(n):
        if ifr[i] >= 60:
            estado = True
        elif ifr[i] < 40:
            estado = False
        reg[i] = estado
    pv = _pivos(df, k_fundo)
    fi, fc, fp = pv["fundo"]
    out = []
    t = max(220, desde_t)
    while t < n - 2:
        a14 = cx.atr[t - 1]
        ok = (np.isfinite(a14) and reg[t] and 40 <= ifr[t] <= 47 and c[t] > cx.m50[t]
              and c[t] < c[t - 1])                         # candle de recuo, IFR na região do 40, acima da 50
        if not ok:
            t += 1
            continue
        # gatilho: 1-2 centavos acima da máxima; se não aciona, desloca para a máxima do candle seguinte
        gat, fundo = h[t] + 0.01, l[t]
        entrou = None
        for d in range(1, max_desloca + 1):
            i = t + d
            if i >= n:
                break
            if l[i] < fundo and not (h[i] >= gat):
                break                                     # perdeu o fundo: cancela (A23 2:19)
            if h[i] >= gat:
                entrou = (i, float(max(o[i], gat)))
                break
            gat, fundo = h[i] + 0.01, min(fundo, l[i])
        if entrou is None:
            t += 1
            continue
        i, entrada = entrou
        stop = float(fundo - 0.01)                       # stop na mínima, sem pânico (A23 2:20)
        risco = entrada - stop
        rec = []
        if not (np.isfinite(a14) and risco >= 0.5 * a14):
            rec.append("stop curto demais (<0,5 ATR)")
        if risco / entrada > 0.12:
            rec.append("stop longe demais")
        obst = cx.obstaculo(i, entrada)
        esp = (obst - entrada) / risco if obst else None
        if obst is None:
            rec.append("sem topo à esquerda")
        elif esp < espaco_min:
            rec.append("sem espaço para levar ao zero (%.1fR)" % esp)   # A24 2:18
        earn = False
        if earnings is not None and len(earnings):
            d0 = df.index[i]
            earn = bool(((earnings > d0) & (earnings <= d0 + pd.Timedelta(days=7))).any())
            if earn:
                rec.append("earnings em até 7 dias")
        # divergência oculta: fundo do preço mais alto com IFR fazendo fundo mais baixo (A22 4:47)
        fv = fc < t
        div = False
        if fv.sum() >= 1:
            j = fi[fv][-1]
            div = bool(l[t] > l[j] and ifr[t] < ifr[j])
        out.append({
            "date": df.index[i], "t": i, "setup": "pullback", "direcao": "compra", "entrada": entrada, "stop": stop,
            "risco_por_acao": risco, "nivel": float(gat), "fundo_estrutura": float(fundo), "obstaculo": obst,
            "espaco_r": esp, "alvo_figura": None, "alvo1": None, "tipo_figura": "div_oculta" if div else "pullback_ifr40",
            "gatilho_protege": entrada + risco,          # pagou o risco -> zero (A23 2:24)
            "classe_trade": "descartar" if rec else "A", "observacoes": "; ".join(rec),
            "f_div_oculta": float(div), "f_ifr": float(ifr[t]), "f_tendencia": float(cx.m200[t] > cx.m200[t - 20]),
            "f_risco_atr": float(risco / a14) if np.isfinite(a14) else np.nan, "f_risco_pct": float(risco / entrada),
            "f_obv20": float(cx.obv[t] > np.nanmax(cx.obv[t - 20:t])), "f_earnings": float(earn),
            "inicio_figura": df.index[t],
        })
        t = i + 1
    return out


DETECTORES = {"triangulo": _triangulos, "bandeira": _bandeiras, "cunha": _cunhas, "oco": _ocos, "pullback": _pullbacks}


def varrer_figuras(df_bruto: pd.DataFrame, desde=None, earnings=None, setups=tuple(DETECTORES),
                   p: ParamsComum = ParamsComum(espaco_min=1.5)) -> pd.DataFrame:
    df = adicionar_padrao(df_bruto)
    if len(df) < 260:
        return pd.DataFrame()
    cx = Contexto(df, p)
    desde_t = 0 if desde is None else int(np.searchsorted(df.index.values, np.datetime64(desde)))
    sinais = []
    for nome in setups:
        sinais += DETECTORES[nome](cx, desde_t, earnings)
    if not sinais:
        return pd.DataFrame()
    return pd.DataFrame(sinais).sort_values(["date", "setup"]).reset_index(drop=True)


# ---------------------------------------------------------------- retângulo grande (caixona) — 12/12
def _retangulos(cx: Contexto, desde_t: int, earnings, L_min=40, L_max=500, passo=5,
                alt_min=0.08, alt_max=0.45, toques_topo=3, toques_fundo=2, drift_max=0.5):
    """A caixa dos exemplos do Tulyo (NVDA ago/23-jan/24, MA 2021-23, CBRE 2022-23) e do Rudá (A09 5:07, A20 2:49):
    linhas horizontais pelos CORPOS; vários toques em cima e embaixo, espalhados; sem rampa; rompimento por fechamento.
    Escolhe a MAIOR caixa limpa que termina na véspera do rompimento."""
    df = cx.df
    o, h, l, c = cx.o, cx.h, cx.l, cx.c
    ca, cb = np.maximum(o, c), np.minimum(o, c)
    n = len(df)
    out = []
    ultimo_a = -99
    for t in range(max(L_min + 5, desde_t), n):
        a14 = cx.atr[t - 1]
        if not np.isfinite(a14) or a14 <= 0 or t - ultimo_a < 15:   # um sinal por rompimento
            continue
        # gatilho barato primeiro: fechou acima do maior corpo dos últimos L_min candles
        if not (c[t] > ca[t - L_min:t].max() and c[t - 1] <= ca[t - L_min:t].max()):
            continue
        melhor = None
        for L in range(L_min, min(L_max, t - 1) + 1, passo):
            i0 = t - L
            T = ca[i0:t].max(); F = cb[i0:t].min(); H = T - F
            if H <= 0 or not (alt_min <= H / T <= alt_max):
                continue
            if not (c[t] > T and c[t - 1] <= T):
                continue
            perto_t = (ca[i0:t] >= T - 0.15 * H).astype(int)
            perto_f = (cb[i0:t] <= F + 0.15 * H).astype(int)
            vt = int(np.sum(np.diff(np.r_[0, perto_t]) == 1)); vf = int(np.sum(np.diff(np.r_[0, perto_f]) == 1))
            if vt < toques_topo or vf < toques_fundo:
                continue
            it = np.flatnonzero(perto_t); jf = np.flatnonzero(perto_f)
            if (it[-1] - it[0]) < 0.5 * L or (jf[-1] - jf[0]) < 0.3 * L:     # toques espalhados pela caixa
                continue
            seg = c[i0:t]
            drift = float(np.polyfit(np.arange(L), seg, 1)[0] * L / H)
            if abs(drift) > drift_max:
                continue
            melhor = (L, T, F, H, vt, vf, drift)            # segue: fica a MAIOR
        if melhor is None:
            continue
        L, T, F, H, vt, vf, drift = melhor
        i0 = t - L
        # stop na estrutura: fundo anterior (menor mínima dos últimos 10 candles), dentro da metade de cima
        fundo_est = float(np.min(l[t - 10:t]))
        nn = 0
        for k in range(3, 16):
            if ca[t - k:t].max() - cb[t - k:t].min() > 2.0 * a14:
                break
            nn = k
        cx_pos = float((np.min(cb[t - nn:t]) - F) / H) if nn else np.nan
        rec = []
        sig = montar_sinal(cx, t, "retangulo", fundo_est, float(T), earnings,
                                extra={"inicio_figura": df.index[i0], "candles_caixa": L, "topo": float(T), "fundo": float(F),
                                       "f_altura_pct": float(H / T), "f_toques_topo": float(vt), "f_toques_fundo": float(vf),
                                       "f_drift": drift, "f_caixinha": float(nn), "f_caixinha_pos": cx_pos,
                                       "alvo1": None, "tipo_figura": "retangulo"},
                                recusas_figura=rec, alvo_figura=float(T + H), projecao_sem_obstaculo=True)
        if sig["classe_trade"] == "A":
            ultimo_a = t
        out.append(sig)
    return out


DETECTORES["retangulo"] = _retangulos


# ---------------------------------------------------------------- VCP / caixona com caixinha no topo — 16/12
def _vcps(cx: Contexto, desde_t: int, earnings, k=1.5, dur_min=15, dur_max=250):
    """Regra geométrica do VCP (stock-pattern, B. Thadikaran, GPL-3 — reescrita, não copiada), no traçado do Rudá.

        A ≈ C (topos da caixa pelos CORPOS)          A        C
        B = fundo mais baixo da figura                 \\      /\\    rompe
        D = fundo mais alto depois de C (caixinha)      \\    /  \\  /
        rompimento: FECHAMENTO acima de max(A, C)        \\  /    \\/ D
                                                          \\/ B
    É a 'caixona com a caixinha no topo' do Rudá: fundos subindo dentro da caixa, apertando antes de romper.
    Stop: estrutura = D (último fundo); alvo: 100% da figura (nível + altura nível−B). Vetos comuns em montar_sinal.
    """
    df = cx.df
    o, h, l, c, v = cx.o, cx.h, cx.l, cx.c, cx.v
    pos = {d: i for i, d in enumerate(df.index)}
    zz = zigzag(df, k=k, por_corpo=True)
    zi = np.array([pos[d] for d in zz["date"]], dtype=int)
    zc = np.array([pos[d] for d in zz["confirmado_em"]], dtype=int)
    zt, zp = zz["tipo"].to_numpy(), zz["preco"].to_numpy(float)
    out, ultimo = [], -99
    for t in range(max(dur_min + 5, desde_t), len(df)):
        a14 = cx.atr[t - 1]
        if not np.isfinite(a14) or a14 <= 0 or t - ultimo < 15:
            continue
        vis = np.where(zc < t)[0]
        if len(vis) < 4:
            continue
        q = vis[-4:] if zt[vis[-1]] == "fundo" else vis[-5:-1]
        if len(q) < 4 or list(zt[q]) != ["topo", "fundo", "topo", "fundo"]:
            continue
        (ia, ib, ic, idd), (A, B, C, D) = zi[q], zp[q]
        if not (dur_min <= t - ia <= dur_max):
            continue
        barra = float(np.median(h[ia:ic + 1] - l[ia:ic + 1]))
        if C > A and C - A >= 0.5 * barra:
            continue
        if not (abs(A - C) <= barra and D - B >= 0.8 * barra and B < min(A, C, D) and D < min(A, C)):
            continue
        nivel = float(max(A, C))
        if np.any(c[ic + 1:t] > nivel) or np.any(c[idd + 1:t] < D):
            continue                                   # nível já rompido ou caixinha perdida antes de hoje
        amp = h[t] - l[t]
        if not (c[t] > nivel and c[t - 1] <= nivel and amp > 0):
            continue
        rec = []
        if v[t] <= np.nanmean(v[t - 20:t]):
            rec.append("volume baixo no rompimento")
        if cx.obv[t] <= cx.obv[max(0, t - 10)]:
            rec.append("OBV não autoriza")
        out.append(montar_sinal(cx, t, "vcp", float(D), nivel, earnings,
                                extra={"inicio_figura": df.index[ia], "topo_caixa": nivel, "fundo_caixa": float(B),
                                       "fundo_caixinha": float(D), "tipo_figura": "vcp"},
                                recusas_figura=rec, alvo_figura=nivel + (nivel - float(B)),
                                projecao_sem_obstaculo=True))
        ultimo = t
    return out


DETECTORES["vcp"] = _vcps
