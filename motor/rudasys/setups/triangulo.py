"""Setup: triângulos (Aula 16 + replays de EMN, LLY, FFIV, HD, DTE, ADT, IBM, VZ).

Identificação (A16 0:16–0:42):
  - simétrico: topos descendo e fundos subindo com o MESMO ângulo ("essencial e mandatório");
    ângulos diferentes = cunha (CCI 0:52) -> não é triângulo;
  - ascendente: faixa horizontal em cima + LTA; descendente: faixa horizontal embaixo + LTB;
  - LT por pavio; faixa horizontal por fechamento; traçar até o vértice e dividir em terços.
"Armando" (o que o Rudá olha ANTES de romper):
  1. preço no ÚLTIMO TERÇO (0:10:49); 2. volatilidade caindo, candles menores ("a mola", LLY 2:12:15);
  3. volume secando dentro da figura (0:20:55); 4. OBV apontando/rompendo antes (EMN 1:16; CCI 0:53).
Gatilho: candle que FECHA fora, corpo cheio, sem dúvida (EMN 1:17); abriu fora e fechou dentro não vale.
Stop: tela = fechamento abaixo do candle; pânico = um candle abaixo (IBM 2:00). Alvo 1 = topo anterior.
Não opera: antes do último terço; ângulos diferentes; sem espaço; earnings perto; volume baixo no rompimento.
Aqui: só rompimentos de COMPRA (o sistema opera ações compradas).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..indicators import adicionar_padrao
from ..primitives.pivots import zigzag


@dataclass(frozen=True)
class ParamsTriangulo:
    k_pivo_atr: float = 1.5
    duracao_min: int = 15
    duracao_max: int = 250
    flat_tol_atr: float = 0.6        # quanto uma faixa "horizontal" pode inclinar no período, em ATR
    simetria_max: float = 2.0        # razão entre os ângulos para ainda ser simétrico
    terco_final: float = 2 / 3
    corpo_min: float = 0.5
    armando_dist_atr: float = 1.0


def _figura(ti, tp, fi, fp, t, atr, p, c=None):
    """Linha de cima: do MAIOR topo da janela até o último topo depois dele (como o Rudá: começa no 1º topo).
    Linha de baixo: do MENOR fundo (a partir de pouco antes do maior topo) até o último fundo depois dele.
    Nenhum fechamento pode ter passado das linhas depois de começarem."""
    jan = ti >= t - p.duracao_max
    ti, tp = ti[jan], tp[jan]
    if len(ti) < 2:
        return None
    k = int(np.argmax(tp))
    if k == len(ti) - 1:
        return None
    # 2º ponto: o topo posterior que deixa a linha por CIMA de todos os outros (envoltória)
    sl_t = (tp[k + 1:] - tp[k]) / (ti[k + 1:] - ti[k])
    j = k + 1 + int(np.argmax(sl_t))
    a1, pa1, a2, pa2 = ti[k], tp[k], ti[j], tp[j]
    jb = fi >= a1 - 30
    fi, fp = fi[jb], fp[jb]
    if len(fi) < 2:
        return None
    m = int(np.argmin(fp))
    if m == len(fi) - 1:
        return None
    sl_f = (fp[m + 1:] - fp[m]) / (fi[m + 1:] - fi[m])
    j2 = m + 1 + int(np.argmin(sl_f))
    b1, pb1, b2, pb2 = fi[m], fp[m], fi[j2], fp[j2]
    ini = min(a1, b1)
    if t - ini < p.duracao_min:
        return None
    su = (pa2 - pa1) / (a2 - a1)
    sl = (pb2 - pb1) / (b2 - b1)
    up = lambda i: pa2 + su * (i - a2)      # noqa: E731
    lo = lambda i: pb2 + sl * (i - b2)      # noqa: E731
    if c is not None:
        idx_u = np.arange(a1 + 1, t)
        idx_l = np.arange(b1 + 1, t)
        if (c[idx_u] > up(idx_u) + 0.1 * atr).any() or (c[idx_l] < lo(idx_l) - 0.1 * atr).any():
            return None
    dur = t - ini
    cima_flat = abs(su) * dur <= p.flat_tol_atr * atr
    baixo_flat = abs(sl) * dur <= p.flat_tol_atr * atr
    if cima_flat and sl > 0 and not baixo_flat:
        tipo = "ascendente"
    elif baixo_flat and su < 0 and not cima_flat:
        tipo = "descendente"
    elif su < 0 < sl and not cima_flat and not baixo_flat:
        r = abs(su) / abs(sl)
        tipo = "simetrico" if 1 / p.simetria_max <= r <= p.simetria_max else "cunha"
    else:
        return None
    if tipo == "cunha" or su - sl >= 0:
        return None
    apice = (pb2 - sl * b2 - pa2 + su * a2) / (su - sl)     # onde as duas linhas se encontram
    terco = (t - ini) / max(1e-9, apice - ini)
    return {"tipo": tipo, "ini": int(ini), "up": up, "lo": lo, "apice": float(apice), "terco": float(terco),
            "topo_ant": float(pa1), "fundo": float(pb2)}


def varrer_triangulo(df_bruto: pd.DataFrame, usa_volume: bool = True, p: ParamsTriangulo = ParamsTriangulo(),
                     desde: pd.Timestamp | None = None, earnings: np.ndarray | None = None,
                     armando: bool = False) -> pd.DataFrame:
    df = adicionar_padrao(df_bruto)
    n = len(df)
    pos = {d: i for i, d in enumerate(df.index)}
    zz = zigzag(df, k=p.k_pivo_atr)
    tps, fds = zz[zz["tipo"] == "topo"], zz[zz["tipo"] == "fundo"]
    t_i = np.array([pos[d] for d in tps["date"]]); t_c = np.array([pos[d] for d in tps["confirmado_em"]]); t_p = tps["preco"].to_numpy(float)
    f_i = np.array([pos[d] for d in fds["date"]]); f_c = np.array([pos[d] for d in fds["confirmado_em"]]); f_p = fds["preco"].to_numpy(float)
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    v = df["volume"].to_numpy()
    atr = df["atr14"].to_numpy()
    obv = df["obv"].to_numpy()
    datas = df.index.to_numpy()
    sinais = []
    faixa = range(n - 1, n) if armando else range(60, n)
    for t in faixa:
        if desde is not None and df.index[t] < desde and not armando:
            continue
        a14 = atr[t - 1]
        if not np.isfinite(a14):
            continue
        vt, vf = t_c < t, f_c < t
        fig = _figura(t_i[vt], t_p[vt], f_i[vf], f_p[vf], t, a14, p, c)
        if fig is None:
            continue
        nivel = fig["up"](t)
        if fig["tipo"] == "ascendente":    # faixa horizontal: vale o FECHAMENTO dos candles do topo
            nivel = float(np.max(np.maximum(o, c)[fig["ini"]:t]))
        ini = fig["ini"]
        # sinais de "armando"
        vol_cai = np.nanmean(h[t - 5:t] - l[t - 5:t]) < 0.8 * np.nanmean(h[ini:t] - l[ini:t])
        volume_seca = (np.nanmean(v[t - 10:t]) < np.nanmean(v[ini:t])) if usa_volume else True
        obv_lider = (obv[t] >= np.nanmax(obv[max(ini, t - 20):t + 1]) - 1e-9) if usa_volume else True
        obv_alta = (obv[t] > obv[max(0, t - 10)]) if usa_volume else True
        ultimo_terco = fig["terco"] >= p.terco_final
        if armando:
            if c[t] <= nivel and nivel - c[t] <= p.armando_dist_atr * a14 and ultimo_terco:
                classe = "A" if (vol_cai and obv_lider) else ("B" if obv_alta else "descartar")
                sinais.append(_linha(df, t, fig, nivel, "armando", classe, c, l, a14, vol_cai, volume_seca,
                                     obv_lider, ultimo_terco, earn=False))
            continue
        # rompimento de compra: fecha acima, corpo cheio, não estava acima ontem
        amp = h[t] - l[t]
        corpo_ok = amp > 0 and (c[t] - o[t]) / amp >= p.corpo_min
        nivel_ontem = nivel if fig["tipo"] == "ascendente" else fig["up"](t - 1)
        if not (c[t] > nivel and c[t - 1] <= nivel_ontem and corpo_ok):
            continue
        earn = False
        if earnings is not None and len(earnings):
            earn = bool(((earnings >= datas[t]) & (earnings <= datas[t] + np.timedelta64(7, "D"))).any())
        vol_rompe = (v[t] > np.nanmean(v[t - 20:t])) if usa_volume else True
        recusas = []
        if not ultimo_terco:
            recusas.append("rompeu antes do último terço")
        if not vol_rompe:
            recusas.append("volume baixo no rompimento")
        if usa_volume and not obv_alta:
            recusas.append("OBV não autoriza")
        if earn:
            recusas.append("earnings nos próximos 7 dias")
        classe = "descartar" if recusas else ("A" if (vol_cai and obv_lider) else "B")
        s = _linha(df, t, fig, nivel, "rompimento", classe, c, l, a14, vol_cai, volume_seca, obv_lider,
                   ultimo_terco, earn)
        s["observacoes"] = "; ".join(recusas)
        sinais.append(s)
    return pd.DataFrame(sinais)


def _linha(df, t, fig, nivel, tipo_entrada, classe, c, l, a14, vol_cai, volume_seca, obv_lider, ultimo_terco, earn):
    if tipo_entrada == "armando":
        entrada = float(nivel)
        tela = float(l[t] - 0.1 * a14)
    else:
        entrada = float(c[t])
        tela = float(l[t] - 0.1 * a14)                      # fechamento abaixo do candle
    tela = min(tela, entrada - 0.25 * a14)
    panico = float(min(l[t - 1], l[t]) - 0.2 * a14)          # "um candle abaixo"
    return {"date": df.index[t], "setup": "triangulo", "entrada_tipo": tipo_entrada, "classe_trade": classe,
            "tipo_caixa": fig["tipo"], "topo": float(nivel), "fundo": float(fig["fundo"]),
            "inicio_caixa": df.index[fig["ini"]], "candles_caixa": int(t - fig["ini"]),
            "entrada": entrada, "stop": tela, "panico": panico, "risco_por_acao": float(entrada - tela),
            "alvo1": fig["topo_ant"], "obstaculo": None, "espaco_r": None,
            "nota": int(vol_cai) + int(volume_seca) + int(obv_lider) + int(ultimo_terco),
            "observacoes": ("armando: fechar acima de %.2f dispara" % entrada) if tipo_entrada == "armando" else "",
            "f_terco": fig["terco"], "f_vol_cai": float(vol_cai), "f_volume_seca": float(volume_seca),
            "f_obv_lider": float(obv_lider), "f_earnings": float(earn)}


def armando_triangulo(df_bruto: pd.DataFrame, usa_volume: bool = True, p: ParamsTriangulo = ParamsTriangulo()) -> dict | None:
    s = varrer_triangulo(df_bruto, usa_volume, p, armando=True)
    return None if s.empty else s.iloc[-1].to_dict()
