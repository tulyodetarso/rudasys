"""Radar do Rudá: ações com figura ARMANDO, perto de romper para cima (16/12/2026).

Lista de observação, não sinal: não dá entrada, stop nem alvo. Mostra a figura, o nível que, se romper, dispara, a
distância até ele e os sinais de qualidade que o Rudá olha. A decisão é do trader.

Figuras (todas de compra):
  - caixinha  (5–20 candles) e caixona (20–120 candles), traçadas pelos FECHAMENTOS (corpos), "deitadas"
    (deriva ≤ 50% da altura), com ≥ 2 toques no topo e o preço encostado no topo sem ter fechado acima;
  - LTB: linha pelos PAVIOS ligando ≥ 2 topos descendentes (zigzag 1,5 ATR), intacta (nenhum fechamento acima),
    preço encostado na linha;
  - triângulo ascendente: os 2 últimos topos no mesmo nível (≤ 0,5 ATR) e os 2 últimos fundos subindo.
"Encostado" = até 0,5 ATR ou 2% abaixo do nível (o que for maior).

Qualidade (informação, não filtro): OBV liderando (OBV acima da máxima dos 20 dias anteriores com o preço ainda
abaixo da sua — o scanner do curso), acima da MM200, MM200 subindo, volume secando na figura.
Filtros duros: só ações, preço ≥ US$ 10, volume financeiro médio de 20 dias ≥ US$ 5 milhões.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from rudasys.primitives.pivots import zigzag


def _base(df: pd.DataFrame) -> dict:
    o, h, l, c, v = (df[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).rolling(14, min_periods=14).mean().to_numpy()
    mm200 = pd.Series(c).rolling(200, min_periods=200).mean().to_numpy()
    obv = np.cumsum(np.sign(np.r_[0, np.diff(c)]) * v)
    return {"o": o, "h": h, "l": l, "c": c, "v": v, "atr": atr, "mm200": mm200, "obv": obv}


def _encostado(nivel: float, preco: float, atr: float) -> bool:
    return preco <= nivel and (nivel - preco) <= max(0.5 * atr, 0.02 * nivel)


def _caixa(B: dict, t: int, lmin: int, lmax: int) -> dict | None:
    """A maior caixa válida terminando em t (inclusive), por fechamentos."""
    c, atr = B["c"], B["atr"][t]
    melhor = None
    for L in range(lmin, lmax + 1):
        if t - L < 0:
            break
        w = c[t - L:t]                                            # a caixa são os L candles ANTES de hoje
        topo, fundo = float(w.max()), float(w.min())
        alt = topo - fundo
        if alt <= 0 or c[t] > topo or c[t] < fundo:              # hoje ainda dentro da caixa (não rompeu)
            continue
        if L > 20 and alt > 0.30 * fundo:                        # caixona: no máximo 30% de altura
            continue
        if L <= 20 and alt > 3 * atr:                             # caixinha: no máximo 3 ATR
            continue
        x = np.arange(L)
        deriva = abs(np.polyfit(x, w, 1)[0] * (L - 1)) / alt
        if deriva > 0.5:
            continue
        perto = np.where(w >= topo - 0.25 * atr)[0]              # toques no topo, separados por ≥ 3 candles
        toques, ult = 0, -99
        for i in perto:
            if i - ult >= 3:
                toques += 1; ult = i
        if toques < 2:
            continue
        if not _encostado(topo, c[t], atr):
            continue
        melhor = {"nivel": topo, "fundo": fundo, "candles": L, "toques": toques, "deriva": round(float(deriva), 2),
                  "altura_pct": round(alt / fundo * 100, 1), "inicio": int(t - L), "fim": int(t - 1)}
    return melhor


def _ltb(df: pd.DataFrame, B: dict, t: int) -> dict | None:
    c, h, atr = B["c"], B["h"], B["atr"][t]
    pos = {d: i for i, d in enumerate(df.index)}
    zz = zigzag(df.iloc[:t + 1], k=1.5)
    zz = zz[(zz["tipo"] == "topo")]
    if len(zz) < 2:
        return None
    zi = np.array([pos[d] for d in zz["date"]]); zc = np.array([pos[d] for d in zz["confirmado_em"]])
    zp = zz["preco"].to_numpy(float)
    ok = (zc <= t) & (zi >= t - 250)
    zi, zp = zi[ok], zp[ok]
    melhor = None
    for j in range(len(zi) - 1, 0, -1):                          # B = topo mais recente possível
        for i in range(j - 1, -1, -1):                           # A = topo anterior mais alto
            a, b = zi[i], zi[j]
            if zp[i] <= zp[j] or b - a < 10:
                continue
            m = (zp[j] - zp[i]) / (b - a)
            linha = lambda k: zp[i] + m * (k - a)
            ks = np.arange(a, t + 1)
            if np.any(c[ks] > linha(ks) + 1e-9):                 # linha furada por fechamento
                continue
            lt = float(linha(t))
            if not _encostado(lt, c[t], atr):
                continue
            toques = 2 + int(sum(1 for q in range(len(zi)) if q not in (i, j) and zi[q] > a and abs(zp[q] - linha(zi[q])) <= 0.5 * atr))
            melhor = {"nivel": lt, "fundo": float(np.min(B["l"][a:t + 1])), "candles": int(t - a + 1), "toques": toques,
                      "inicio": int(a), "linha": [(int(a), float(zp[i])), (int(b), float(zp[j])), (int(t), lt)]}
            break
        if melhor:
            break
    return melhor


def _triangulo(df: pd.DataFrame, B: dict, t: int) -> dict | None:
    c, atr = B["c"], B["atr"][t]
    pos = {d: i for i, d in enumerate(df.index)}
    zz = zigzag(df.iloc[:t + 1], k=1.5, por_fechamento=True)
    zz = zz[[pos[d] <= t for d in zz["confirmado_em"]]]
    tops, funds = zz[zz["tipo"] == "topo"].tail(2), zz[zz["tipo"] == "fundo"].tail(2)
    if len(tops) < 2 or len(funds) < 2:
        return None
    t1, t2 = tops["preco"].to_numpy(float); f1, f2 = funds["preco"].to_numpy(float)
    i0 = min(pos[tops["date"].iloc[0]], pos[funds["date"].iloc[0]])
    if t - i0 > 120 or abs(t2 - t1) > 0.5 * atr or not f2 > f1:
        return None
    nivel = max(t1, t2)
    if np.any(c[pos[tops["date"].iloc[1]] + 1:t + 1] > nivel) or not _encostado(nivel, c[t], atr):
        return None
    pf1, pf2 = pos[funds["date"].iloc[0]], pos[funds["date"].iloc[1]]
    lta_t = f1 + (f2 - f1) / (pf2 - pf1) * (t - pf1) if pf2 > pf1 else f2
    return {"nivel": float(nivel), "fundo": float(f2), "candles": int(t - i0 + 1), "toques": 2, "inicio": int(i0),
            "linha": [(int(pos[tops["date"].iloc[0]]), float(nivel)), (int(t), float(nivel))],
            "lta": [(int(pf1), float(f1)), (int(pf2), float(f2)), (int(t), float(lta_t))]}


def radar(df: pd.DataFrame) -> list[dict]:
    """Figuras armando no último candle de `df` (OHLCV diário, ação)."""
    df = df[["open", "high", "low", "close", "volume"]].dropna()
    if len(df) < 220:
        return []
    B = _base(df)
    t = len(df) - 1
    c, v, atr = B["c"], B["v"], B["atr"][t]
    if not (np.isfinite(atr) and atr > 0 and c[t] >= 10 and np.mean(c[t - 19:t + 1] * v[t - 19:t + 1]) >= 5e6):
        return []
    obv = B["obv"]
    qual = {
        "obv_lidera": bool(obv[t] > np.max(obv[t - 20:t]) and c[t] <= np.max(c[t - 20:t])),
        "acima_mm200": bool(c[t] > B["mm200"][t]),
        "mm200_subindo": bool(B["mm200"][t] > B["mm200"][t - 20]),
    }
    figuras = []
    cxn = _caixa(B, t, 21, 120)
    cxi = _caixa(B, t, 5, 20)
    if cxn and cxi:
        figuras.append(("caixona + caixinha", {**cxi, "caixona_topo": cxn["nivel"], "caixona_candles": cxn["candles"],
                                                "caixona": cxn}))
    elif cxn:
        figuras.append(("caixona", cxn))
    elif cxi:
        figuras.append(("caixinha", cxi))
    lt = _ltb(df, B, t)
    if lt:
        figuras.append(("LTB", lt))
    tri = _triangulo(df, B, t)
    if tri:
        figuras.append(("triângulo", tri))
    out = []
    for nome, f in figuras:
        L = f["candles"]
        vol_fig = np.mean(v[t - min(L, 10) + 1:t + 1]); vol_antes = np.mean(v[max(0, t - L - 20):t - L + 1] if t - L > 0 else v[:1])
        dist = f["nivel"] - c[t]
        d = lambda i: df.index[int(i)].date().isoformat()
        geo = {}
        if "fim" in f:
            geo["caixas"] = [{"de": d(f["inicio"]), "ate": d(f["fim"]), "topo": round(f["nivel"], 4), "fundo": round(f["fundo"], 4)}]
            if "caixona" in f:
                cx = f["caixona"]
                geo["caixas"].insert(0, {"de": d(cx["inicio"]), "ate": d(cx["fim"]), "topo": round(cx["nivel"], 4),
                                         "fundo": round(cx["fundo"], 4)})
        if "linha" in f:
            geo["linha"] = [{"data": d(i), "preco": round(p_, 4)} for i, p_ in f["linha"]]
        if "lta" in f:
            geo["lta"] = [{"data": d(i), "preco": round(p_, 4)} for i, p_ in f["lta"]]
        out.append({"figura": nome, "geo": geo, "nivel": round(f["nivel"], 2), "fundo": round(f["fundo"], 2), "candles": L,
                    "toques": f["toques"], "dist_atr": round(dist / atr, 2), "dist_pct": round(dist / c[t] * 100, 2),
                    "fechamento": round(float(c[t]), 2), "volume_secando": bool(vol_fig < vol_antes),
                    "inicio": df.index[int(f.get("inicio", t - L))], **{k: f[k] for k in ("deriva", "altura_pct",
                    "caixona_topo", "caixona_candles") if k in f}, **qual, "data": df.index[t]})
    return out


SETUP = {"caixinha": "radar_caixinha", "caixona": "radar_caixona", "caixona + caixinha": "radar_caixona_caixinha",
         "LTB": "radar_ltb", "triângulo": "radar_triangulo"}


def linhas_radar(simbolo: str, itens: list[dict]) -> list[dict]:
    """Formato da tabela `sinais` (setup radar_*, fase 'armando', sem entrada/stop)."""
    out = []
    for x in itens:
        det = {k: (v.date().isoformat() if isinstance(v, pd.Timestamp) else v.item() if isinstance(v, np.generic) else v)
               for k, v in x.items()
               if k not in ("data", "nivel", "fundo", "candles", "inicio")}
        qual = [s for s, ok in (("OBV liderando", x["obv_lidera"]), ("acima da MM200", x["acima_mm200"]),
                                ("MM200 subindo", x["mm200_subindo"]), ("volume secando", x["volume_secando"])) if ok]
        out.append({"simbolo": simbolo, "setup": SETUP[x["figura"]], "data": x["data"].date().isoformat(),
                    "fase": "armando", "topo": x["nivel"], "fundo": x["fundo"],
                    "inicio_caixa": pd.Timestamp(x["inicio"]).date().isoformat(), "candles_caixa": x["candles"],
                    "tipo_caixa": x["figura"], "classe_trade": None, "entrada": None, "stop": None,
                    "risco_por_acao": None, "itens": det,
                    "observacoes": f"{x['figura']} a {x['dist_pct']:.1f}% ({x['dist_atr']:.2f} ATR) do rompimento; "
                                   + (", ".join(qual) if qual else "sem sinais de qualidade")})
    return out
