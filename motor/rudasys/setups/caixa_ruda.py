"""Setup "caixa do Rudá" (v3) — refeito a partir dos REPLAYS candle a candle das aulas 07–15, 22 e 25.

O que mudou em relação ao caixote v1 (rudasys/setups/caixote.py):
  - DOIS níveis de caixa. "Caixinha de 2–3 candles sozinha é gatilho, não contexto" (A10 0:20–0:26):
      * CAIXONA = o contexto: acumulação grande, traçada por abertura/fechamento, amplitude típica ~20% (A10 0:17);
      * CAIXINHA = o "pivô de pré-rompimento": >= 3 candles, um dentro do outro (A09 26:20), na parte de cima
        da caixona, segurando os 50% e de preferência o "50% do 50%" (75%) (A12 48:30; A08 3:43 "mão cheia").
  - Gatilho: fechamento acima do topo da caixona saindo da caixinha (ação entra no fechamento, A08 2:39).
  - Sem caixinha em cima (rompeu direto/esticado) -> NÃO entra no rompimento: "O pullback é regra" (A11 0:54;
    A12 37:21; A08 2:34). Entrada no pullback = superação da máxima do candle de pullback (A10 0:19).
  - Recusas dos replays: rompimento a ~10% da MM50 ("precipitado", A14 0:29); 5–6 candles seguidos
    ("rompimento cansado", A11 0:54); afastado >7% da EMA20 (A15 0:58); sem média no candle (A15 0:52);
    sem espaço até a trava (A08 4:23); earnings à frente (A22 3:26); OBV que não aponta para cima (A10 2:30).
  - Classe A ("mão cheia", 2%): caixinha no 50% do 50% + MM50 embaixo + OBV rompendo (advanced breakout).
    Classe B (1%): estrutura no 50% sem todo o resto ("OBV que não rompe topo = meia mão", A08 21:39).
Tudo sem olhar o futuro: só dados até o fechamento do dia t.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..indicators import adicionar_padrao
from ..primitives.pivots import zigzag
from .ltb import varrer_ltb


@dataclass(frozen=True)
class ParamsRuda:
    caixinha_min: int = 3
    caixinha_max: int = 15
    caixinha_altura_atr: float = 2.0        # calibrar: caixinha apertada ("um dentro do outro")
    caixona_min: int = 20
    caixona_max: int = 250
    caixona_altura_max: float = 0.35        # ~20% típico (A10); aceita até 35%
    caixona_altura_min: float = 0.06
    toque_tol_atr: float = 0.6
    dist_mm50_max: float = 0.15             # A14 0:29 (10% era para a 1ª caixinha vinda do fundo; NVDA jan/24, que ele operou, estava a ~11%)
    dist_ema20_max: float = 0.12            # A15 0:58 fala de 7% para APERTAR/ZERAR após o rompimento; na entrada usamos 12%
    candles_seguidos_max: int = 5           # A11 0:54
    pullback_janela: int = 10               # dias para o pullback acontecer depois de um rompimento sem estrutura
    obstaculo_k_atr: float = 2.0
    drift_max: float = 0.5           # v4: inclinação máxima dentro da caixa (em alturas)
    visitas_min: int = 2             # v4: idas separadas ao topo e ao fundo
    espaco_min: float = 1.5          # v4: espaço até o obstáculo, em R
    volume_min_x: float = 1.3        # v5: volume do rompimento x média de 20


def _toques(serie, outro, nivel, tol, afast):
    n, saiu = 0, True
    for i in range(len(serie)):
        if abs(outro[i] - nivel) >= afast:
            saiu = True
        if abs(serie[i] - nivel) <= tol and saiu:
            n, saiu = n + 1, False
    return n


def _caixinha(ca, cb, t, atr, p):
    """Maior caixinha (3..15 candles) terminando em t-1, com corpos dentro de caixinha_altura_atr."""
    melhor = None
    for n in range(p.caixinha_min, p.caixinha_max + 1):
        if t - n < 1:
            break
        a, b = ca[t - n:t].max(), cb[t - n:t].min()
        if a - b > p.caixinha_altura_atr * atr:
            break
        melhor = (n, a, b)
    return melhor


def _caixona(ca, cb, fim, atr, p):
    """Maior caixona (20..250 candles) terminando em `fim` (exclusive), corpos, 2+ toques em cima e embaixo."""
    melhor = None
    for L in range(p.caixona_min, min(p.caixona_max, fim) + 1, 2):
        a, b = ca[fim - L:fim], cb[fim - L:fim]
        T, F = a.max(), b.min()
        alt = (T - F) / T
        if alt > p.caixona_altura_max:
            break
        if alt < p.caixona_altura_min:
            continue
        af = 0.5 * (T - F)
        if _toques(a, b, T, p.toque_tol_atr * atr, af) >= 2 and _toques(b, a, F, p.toque_tol_atr * atr, af) >= 2:
            melhor = (L, T, F)
    return melhor


def varrer_ruda(df_bruto: pd.DataFrame, usa_volume: bool = True, p: ParamsRuda = ParamsRuda(),
                desde: pd.Timestamp | None = None, earnings: np.ndarray | None = None) -> pd.DataFrame:
    df = adicionar_padrao(df_bruto)
    n = len(df)
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    ca, cb = np.maximum(o, c), np.minimum(o, c)
    atr = df["atr14"].to_numpy()
    e5, e10, e20 = df["ema5"].to_numpy(), df["ema10"].to_numpy(), df["ema20"].to_numpy()
    m50, m200 = df["sma50"].to_numpy(), df["sma200"].to_numpy()
    obv = df["obv"].to_numpy()
    pos = {d: i for i, d in enumerate(df.index)}
    zz = zigzag(df, k=p.obstaculo_k_atr)
    zz = zz[zz["tipo"] == "topo"]
    zt = np.array([pos[d] for d in zz["date"]]); zc = np.array([pos[d] for d in zz["confirmado_em"]]); zp = zz["preco"].to_numpy(float)
    datas = df.index.to_numpy()
    # configuração favorita (A10 2:38): LT rompida + caixinha. Dias em que uma LTB COM estrutura foi rompida:
    lt = varrer_ltb(df_bruto, usa_volume, desde=desde)
    lt_dias = set()
    if not lt.empty:
        for d in lt.loc[lt["item_estrutura"], "date"]:
            i = pos.get(d)
            if i is not None:
                lt_dias.update(range(i, i + 6))       # LT rompida nos últimos 5 dias
    sinais = []
    pendentes: list[dict] = []          # rompimentos sem estrutura esperando o pullback
    for t in range(60, n):
        if desde is not None and df.index[t] < desde:
            continue
        a14 = atr[t - 1]
        if not np.isfinite(a14) or not np.isfinite(m50[t]):
            continue
        # ---------- entradas no pullback (rompimentos anteriores sem estrutura) ----------
        ainda = []
        for pe in pendentes:
            if t - pe["t"] > p.pullback_janela or c[t] < pe["meio"]:
                continue                                   # passou do prazo ou perdeu o 50%: desiste
            if pe.get("pb") is None:
                if c[t] < c[t - 1]:                        # primeiro candle de pullback
                    pe["pb"] = t
                ainda.append(pe)
                continue
            gatilho = h[pe["pb"]] if t > pe["pb"] else None
            if gatilho is not None and c[t] > gatilho:     # superou a máxima do candle de pullback
                sinais.append(_sinal(df, t, "pullback", pe["T"], pe["F"], pe["cx_a"], pe["cx_b"], pe["L"], pe["n"],
                                     usa_volume, p, zt, zc, zp, earnings, datas, extra={"t_rompeu": pe["t"]}))
                continue
            if l[t] < l[pe["pb"]]:
                pe["pb"] = t                               # o pullback continuou: o candle de referência anda
            ainda.append(pe)
        pendentes = ainda
        # ---------- rompimento ----------
        cx = _caixinha(ca, cb, t, a14, p)
        cxo = None
        if cx is not None:
            nn, cx_a, cx_b = cx
            cxo = _caixona(ca, cb, t - nn, a14, p)
        if cxo is None and cx is not None and t in lt_dias:
            nn, cx_a, cx_b = cx
            if c[t] > cx_a and c[t - 1] <= cx_a:
                sinais.append(_sinal(df, t, "caixinha+LTB", cx_a, cx_b, cx_a, cx_b, nn, 0, usa_volume, p,
                                     zt, zc, zp, earnings, datas))
                continue
        if cxo is None:
            # sem caixinha: talvez rompimento direto de uma caixona (vai para a fila do pullback)
            cxo2 = _caixona(ca, cb, t, a14, p)
            if cxo2 is not None:
                L, T, F = cxo2
                if c[t] > T and c[t - 1] <= T:
                    pendentes.append({"t": t, "T": T, "F": F, "meio": F + 0.5 * (T - F), "cx_a": T, "cx_b": F,
                                      "L": L, "n": 0})
            continue
        L, T, F = cxo
        topo_ref = max(T, cx_a)
        if not (c[t] > topo_ref and c[t - 1] <= topo_ref):
            continue
        meio, q3 = F + 0.5 * (T - F), F + 0.75 * (T - F)
        if cx_b < meio:
            # caixinha não está na metade de cima: rompeu sem estrutura -> espera pullback
            pendentes.append({"t": t, "T": T, "F": F, "meio": meio, "cx_a": cx_a, "cx_b": cx_b, "L": L, "n": nn})
            continue
        sinais.append(_sinal(df, t, "rompimento", T, F, cx_a, cx_b, L, nn, usa_volume, p, zt, zc, zp, earnings, datas))
    return pd.DataFrame([s for s in sinais if s is not None])


def _sinal(df, t, entrada_tipo, T, F, cx_a, cx_b, L, nn, usa_volume, p, zt, zc, zp, earnings, datas, extra=None):
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    atr = df["atr14"].to_numpy()
    row = df.iloc[t]
    a14 = atr[t - 1]
    entrada = float(c[t])
    meio, q3 = F + 0.5 * (T - F), F + 0.75 * (T - F)
    obs = []
    # stops (A08 4:21; A11 1:00; A25 3:10): tela = fechar abaixo do candle de rompimento (com um espacinho);
    # pânico = abaixo de 50% da caixinha, no máximo o dobro do stop de tela
    tela = float(l[t] - 0.1 * a14)
    if entrada_tipo == "pullback":
        tela = float(min(l[t], l[t - 1]) - 0.1 * a14)
    if o[t] > h[t - 1]:
        tela = min(tela, float(h[t - 1]))              # gap: stop fora do gap
        obs.append("gap")
    # DECISÃO 08/12 (Tulyo + teste): operar pelo STOP DE PÂNICO na estrutura = abaixo do fundo da caixinha
    # (o pivô de pré-rompimento). O stop curto do candle tirava trades que depois pagavam: nas entradas do Rudá
    # nos replays, o acerto foi de 73% para 91% e o resultado em R de risco máximo de +1,56 para +1,43;
    # no universo, de -0,04R para ~0/+0,02R. A posição é dimensionada por esse stop (risco 2% A / 1% B).
    tela_candle = tela
    # v4 (11/12): com gap, o stop vai abaixo do gap OU da caixinha, o que estiver mais baixo (o fundo anterior)
    base_estr = min(float(h[t - 1]), float(cx_b)) if o[t] > h[t - 1] else float(cx_b)
    estrutura = float(base_estr - 0.1 * a14) if entrada_tipo != "pullback" else float(min(l[t], l[t - 1]) - 0.1 * a14)
    panico = min(estrutura, entrada - 0.25 * a14)
    tela = panico
    risco = entrada - tela
    obs.append("stop no fundo da caixinha (pânico); o candle de rompimento fica só como alerta: %.2f" % tela_candle)
    # recusas dos replays
    seguidos = 0
    for k in range(t, max(t - 10, 0), -1):
        if c[k] > c[k - 1]:
            seguidos += 1
        else:
            break
    dist_m50 = entrada / row["sma50"] - 1
    dist_e20 = entrada / row["ema20"] - 1
    tem_media = l[t] <= 1.01 * max(row["ema5"], row["ema10"], row["ema20"])
    obv = df["obv"].to_numpy()
    obv_alta = obv[t] > obv[max(0, t - 10)]
    ini = max(0, t - max(L + nn, 10))
    # OBV e volume exatamente como no screener da pasta do curso (Screener_OBV_Price_action.ipynb):
    # "rompimento" = valor de hoje acima da MÁXIMA dos 20 pregões anteriores (preço pelo fechamento, OBV idem)
    v = df["volume"].to_numpy()
    obv20 = bool(obv[t] > np.nanmax(obv[t - 20:t]))                      # OBV rompe junto com o preço
    obv_lider = any(obv[k] > np.nanmax(obv[k - 20:k]) and c[k] <= np.nanmax(c[k - 20:k])
                    for k in range(max(21, t - 5), t))                   # OBV rompeu ANTES (advanced breakout)
    vol_x = float(v[t] / max(1.0, np.nanmean(v[t - 20:t])))              # volume do rompimento x média de 20
    obv_rompeu = obv[t] >= np.nanmax(obv[ini:t])                          # OBV no topo da acumulação
    obv_antes = obv_lider or np.nanmax(obv[max(0, t - 5):t]) >= np.nanmax(obv[ini:max(ini + 1, t - 5)])
    mm50_ok = bool(row["sma50"] <= meio + a14 and entrada > row["sma50"])
    vis = (zc < t) & (zt >= t - 500) & (zt < ini)
    acima = zp[vis][zp[vis] > max(entrada * 1.001, float(h[ini:t + 1].max()))]
    obstaculo = float(acima.min()) if acima.size else None
    espaco_r = (obstaculo - entrada) / risco if obstaculo else None
    # v4 (11/12): a caixa tem que ser RETÂNGULO, não rampa. drift = subida dos fechamentos dentro da caixa
    # em alturas da caixa (regressão); visitas = idas separadas do corpo aos 15% de cima e de baixo.
    i0c = max(0, t - L - nn)
    seg = c[i0c:t]
    H = float(T - F)
    drift = float(np.polyfit(np.arange(len(seg)), seg, 1)[0] * len(seg) / H) if len(seg) >= 5 and H > 0 else np.nan
    corpo_a = np.maximum(o[i0c:t], c[i0c:t]); corpo_b = np.minimum(o[i0c:t], c[i0c:t])
    vis_topo = int(np.sum(np.diff(np.r_[0, (corpo_a >= T - 0.15 * H).astype(int)]) == 1))
    vis_fundo = int(np.sum(np.diff(np.r_[0, (corpo_b <= F + 0.15 * H).astype(int)]) == 1))
    retangulo = bool(np.isfinite(drift) and drift <= p.drift_max and min(vis_topo, vis_fundo) >= p.visitas_min)
    earn = False
    if earnings is not None and len(earnings):
        d0 = datas[t]
        earn = bool(((earnings >= d0) & (earnings <= d0 + np.timedelta64(7, "D"))).any())
    recusas = []
    if dist_m50 > p.dist_mm50_max:
        obs.append("longe da MM50")
    if dist_e20 > p.dist_ema20_max:
        recusas.append("afastado da EMA20")
    if seguidos >= p.candles_seguidos_max:
        recusas.append("rompimento cansado (candles seguidos)")
    if not tem_media:
        recusas.append("sem média no candle (esticado)")
    if not retangulo:
        recusas.append("não é retângulo (rampa %.2f, toques %d/%d)" % (drift, vis_topo, vis_fundo))
    # A23 39:55 COO: "Tenho espaço até o 60" / "Tem espaço gráfico" -> obstáculo à esquerda a >= 1,5R
    if espaco_r is not None and espaco_r < p.espaco_min:
        recusas.append("sem espaço gráfico (obstáculo a %.1fR)" % espaco_r)
    if espaco_r is None:
        # backtest v4 (11/12): topo histórico ganhava até 2024 (+0,18R) e perdeu no cofre 2025-26
        # (−0,33R, n=716, IC todo negativo). A28c: topo histórico "muito difícil". Fica de fora.
        # Mas A05/A06: no swing, comprar topo com estrutura pode -> classe B (meia mão, 1%), nunca A.
        obs.append("topo histórico: meia mão (depende do regime; perdeu em 2008/11/15/18/22/25)")
    if usa_volume and not obv_alta:
        recusas.append("OBV não aponta para cima")
    if earn:
        recusas.append("earnings nos próximos 7 dias")
    if not (entrada > row["sma200"]) and np.isfinite(row["sma200"]):
        obs.append("abaixo da 200")
    estrutura_5050 = cx_b >= q3 - 0.25 * a14
    # A08 21:39: OBV que não rompe topo = meia mão; A08 21–23: OBV rompendo junto e SEM volume = fraco (1%);
    # OBV rompendo antes = advanced breakout = mais força. Volume é acelerador (A22).
    advanced = (obv_lider or (obv20 and vol_x >= 1.5) or obv_rompeu) if usa_volume else True
    if usa_volume:
        if obv_lider:
            obs.append("OBV rompeu a máxima de 20 antes do preço (advanced breakout)")
        elif obv20:
            obs.append("OBV rompe junto" + (" com volume alto" if vol_x >= 1.5 else ", sem volume (fraco)"))
        else:
            obs.append("OBV não rompeu a máxima de 20 (meia mão)")
    if recusas:
        classe = "descartar"
    elif espaco_r is not None and t >= 20 and df["sma200"].iat[t] > df["sma200"].iat[t - 20] \
            and (not usa_volume or vol_x >= p.volume_min_x):
        # v5 (12/12): + volume >= 1,3x a média no rompimento (A16; "não opere contra o dinheiro").
        # Caixa A com volume: dev +0,62R (n=194, acerto 43%), cofre +0,37R (n=11). Sem o filtro: +0,34R.
        # A05 (Dow): terciária a favor da secundária; A06: "rompeu sem tendência, trava". MM200 subindo:
        # dev 2007-24 +0,30R (IC95 por mês +0,09..+0,52), cofre 25-26 +0,38R (n=70). Sem isso: +0,06R.
        # v4: classe A = retângulo + espaço gráfico + stop na estrutura (dev +0,20R, cofre 2025-26 +0,37R)
        classe = "A"
    else:
        # B = só OBSERVAR: na carteira, somar B levou a queda a −70% e o cofre 25-26 a −0,17R (11/12)
        classe = "B"
        if espaco_r is not None and usa_volume and vol_x < p.volume_min_x:
            obs.append("volume do rompimento %.1fx (< %.1fx): só observar" % (vol_x, p.volume_min_x))
        obs.append("classe B: só observar (não somou na carteira)")
    d = {
        "date": df.index[t], "setup": "caixa_ruda", "entrada_tipo": entrada_tipo, "classe_trade": classe,
        "topo": float(T), "fundo": float(F), "caixinha_topo": float(cx_a), "caixinha_fundo": float(cx_b),
        "inicio_caixa": df.index[max(0, t - L - nn)], "candles_caixa": int(L), "candles_caixinha": int(nn),
        "entrada": entrada, "stop": tela, "panico": float(panico), "risco_por_acao": risco,
        "alvo": float(T + (T - F)),                 # alvo testado: 100% da altura da caixa a partir do topo
        "obstaculo": obstaculo, "espaco_r": espaco_r, "observacoes": "; ".join(recusas + obs),
        "nota": int(estrutura_5050) + int(mm50_ok) + int(advanced) + int(not recusas),
        "f_altura_pct": float((T - F) / T), "f_candles": float(L), "f_caixinha_pos": float((cx_b - F) / (T - F)),
        "f_5050": float(estrutura_5050), "f_mm50": float(mm50_ok), "f_obv_advanced": float(advanced),
        "f_dist_mm50": float(dist_m50), "f_dist_ema20": float(dist_e20), "f_seguidos": float(seguidos),
        "f_risco_pct": float(risco / entrada), "f_risco_atr": float(risco / a14), "f_acima_200": float(entrada > row["sma200"]),
        "f_pullback": float(entrada_tipo == "pullback"), "f_earnings": float(earn),
        "f_obv20": float(obv20) if usa_volume else np.nan, "f_obv_lider": float(obv_lider) if usa_volume else np.nan,
        "f_vol_x": vol_x if usa_volume else np.nan,
        "f_drift": drift, "f_vis_topo": float(vis_topo), "f_vis_fundo": float(vis_fundo),
    }
    if extra:
        d.update(extra)
    return d


def armando_ruda(df_bruto: pd.DataFrame, usa_volume: bool = True, p: ParamsRuda = ParamsRuda(),
                 dist_max_atr: float = 1.5) -> dict | None:
    """O possível rompimento que está por vir (fase 'armando'), no último candle disponível.

    É o que o Rudá procura ANTES de romper (A12 48:30 "pivô de pré-rompimento"; A22 3:21 screener
    "OBV rompendo a máxima de 20 dias com o preço ainda abaixo da sua"):
      - caixona de contexto;
      - caixinha de >= 3 candles na metade de cima, segurando os 50% (idealmente o 50% do 50%),
        encostada no topo (a menos de dist_max_atr ATR), ainda SEM ter fechado acima;
      - MM50 por baixo; OBV apontando para cima (OBV na máxima antes do preço = advanced breakout).
    Devolve o plano: gatilho (fechar acima do topo), stop de tela previsto e o de pânico.
    """
    df = adicionar_padrao(df_bruto)
    t = len(df)                      # caixinha termina no último candle (t-1)
    if t < 80:
        return None
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    ca, cb = np.maximum(o, c), np.minimum(o, c)
    atr = df["atr14"].to_numpy()
    a14 = atr[-1]
    cx = _caixinha(ca, cb, t, a14, p)
    if cx is None:
        return None
    nn, cx_a, cx_b = cx
    cxo = _caixona(ca, cb, t - nn, a14, p)
    if cxo is None:
        return None
    L, T, F = cxo
    topo = max(T, cx_a)
    meio, q3 = F + 0.5 * (T - F), F + 0.75 * (T - F)
    if c[-1] > topo or cx_b < meio or topo - c[-1] > dist_max_atr * a14:
        return None
    # v4: só alerta se a caixona for RETÂNGULO (não rampa) e tiver espaço gráfico até o obstáculo
    i0c = max(0, t - L - nn); seg = c[i0c:t]; H = float(T - F)
    drift = float(np.polyfit(np.arange(len(seg)), seg, 1)[0] * len(seg) / H) if len(seg) >= 5 and H > 0 else np.nan
    vt = int(np.sum(np.diff(np.r_[0, (ca[i0c:t] >= T - 0.15 * H).astype(int)]) == 1))
    vf = int(np.sum(np.diff(np.r_[0, (cb[i0c:t] <= F + 0.15 * H).astype(int)]) == 1))
    if not (np.isfinite(drift) and drift <= p.drift_max and min(vt, vf) >= p.visitas_min):
        return None
    zz = zigzag(df, k=p.obstaculo_k_atr)
    stop_prev = float(cx_b - 0.1 * a14)
    tops = [float(x) for x in zz.loc[zz["tipo"] == "topo", "preco"].to_numpy()[-60:]] if "tipo" in zz else []
    acima = [x for x in tops if x > topo * 1.001]
    obst = min(acima) if acima else None
    espaco = (obst - topo) / (topo - stop_prev) if obst and topo > stop_prev else None
    if espaco is not None and espaco < p.espaco_min:
        return None
    row = df.iloc[-1]
    obv = df["obv"].to_numpy()
    # screener do curso: OBV acima da máxima dos 20 anteriores com o preço AINDA abaixo da sua (advanced)
    obv_lider = bool(obv[-1] > np.nanmax(obv[-21:-1]) and c[-1] <= np.nanmax(c[-21:-1])) if usa_volume else True
    obv_alta = bool(obv[-1] > obv[-10]) if usa_volume else True
    mm50_ok = bool(row["sma50"] <= meio + a14 and c[-1] > row["sma50"])
    estrutura_5050 = cx_b >= q3 - 0.25 * a14
    nota = int(estrutura_5050) + int(mm50_ok) + int(obv_lider) + int(obv_alta)
    # v5: mesma régua da classe A do rompimento (retângulo + espaço até obstáculo + MM200 subindo);
    # o volume só se confere no candle do rompimento
    tend = bool(np.isfinite(row["sma200"]) and len(df) > 20 and row["sma200"] > df["sma200"].iat[-21])
    classe = "A" if (espaco is not None and tend) else "B"
    gatilho = float(topo)
    tela_prevista = float(l[-1] - 0.1 * a14)        # vai virar a mínima do candle de rompimento
    panico = stop_prev                               # v4: stop na estrutura (fundo da caixinha)
    obs = ["espaço gráfico %.1fR" % espaco if espaco is not None else "sem obstáculo à esquerda (topo histórico): só observar",
           "no rompimento: precisa de volume >= %.1fx a média" % p.volume_min_x]
    if not tend:
        obs.append("MM200 não está subindo: só observar")
    if obv_lider and usa_volume:
        obs.append("OBV na máxima antes do preço (advanced breakout, screener do curso)")
    if not obv_alta:
        obs.append("OBV não aponta para cima")
    return {
        "date": df.index[-1], "setup": "caixa_ruda", "entrada_tipo": "armando", "classe_trade": classe,
        "topo": float(T), "fundo": float(F), "caixinha_topo": float(cx_a), "caixinha_fundo": float(cx_b),
        "inicio_caixa": df.index[max(0, t - L - nn)], "candles_caixa": int(L), "candles_caixinha": int(nn),
        "entrada": gatilho, "stop": float(min(cx_b - 0.1 * a14, gatilho - 0.25 * a14)), "panico": float(min(cx_b - 0.1 * a14, gatilho - 0.25 * a14)),
        "risco_por_acao": float(gatilho - min(cx_b - 0.1 * a14, gatilho - 0.25 * a14)),
        "obstaculo": obst, "espaco_r": espaco, "nota": nota, "alvo": float(T + (T - F)),
        "distancia_pct": float(gatilho / c[-1] - 1),
        "observacoes": "; ".join(["armando: fechar acima de %.2f dispara" % gatilho] + obs),
    }
