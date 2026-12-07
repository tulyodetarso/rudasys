"""Detector de rompimento de caixote — versão 1.

Regra de ouro: no dia t, o detector só enxerga candles até t (inclusive o candle
de t, que às 15:55 já está quase formado). Nada do futuro.

Para cada dia t ele procura a MAIOR caixa que terminou em t-1 e verifica se o
candle de t a rompe para cima, depois avalia os 7 itens do checklist do Rudá:

  1 faixa clara            topo e fundo por corpo, >= 2 toques em cada, preço contido
  2 estrutura              último pivô respeitou 50% da caixa; depois 50% do 50%
  3 volume crescente       volume subindo nos dias antes do rompimento (só ações)
  4 OBV confirmando        OBV na máxima de 20 dias (só ações)
  5 médias alinhadas       EMA5 > EMA10 > EMA20, perto do preço
  6 candle de ignição      corpo dominante e bem maior que o normal
  7 entrada/stop/espaço    stop técnico definido e > 1R até o 1º obstáculo

Parâmetros marcados `calibrar` no YAML entram aqui como padrão e serão
ajustados contra os exemplos ouro.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd

from ..indicators import adicionar_padrao
from ..primitives.candles import ParamsCandle, anatomia, ignicao
from ..primitives.pivots import zigzag


@dataclass(frozen=True)
class ParamsCaixote:
    janela_min: int = 10            # candles mínimos da caixa
    janela_max: int = 250          # calibrado (dez/2026)
    amplitude_max_atr: float = 15.0  # calibrado (dez/2026)
    tolerancia_toque_atr: float = 0.5  # calibrar
    toques_minimos: int = 2         # fixo (Aula 08)
    espaco_toques: int = 3          # toques separados por pelo menos N candles
    rompimento_min_atr: float = 0.1  # fechamento acima do topo por pelo menos isso
    volume_dias: int = 3            # calibrar
    volume_x_media: float = 1.3     # calibrar: volume do rompimento vs média da caixa
    medias_dist_max_atr: float = 1.5  # calibrar
    espaco_min_r: float = 1.0       # fixo
    esticado_ema20_max: float = 0.13  # fixo (Aulas 14/21)
    obstaculo_k_atr: float = 2.0      # calibrar: só topos de swing de pelo menos k ATR contam como obstáculo
    estrutura_modo: str = "ultimo"    # "ultimo": o último pivô antes do rompimento segura 50%; "todos": todos seguram
    medias_modo: str = "acima"        # "acima": preço acima de 5/10/20 e 5 > 20; "estrito": 5 > 10 > 20
    risco_min_atr: float = 0.25       # premissa: distância mínima do stop (ruído)
    rompe_max_atr: float = 1.5        # calibrar: fechamento longe demais do topo = rompimento esticado
    portao_topo_historico: bool = True  # Aula 09: topo histórico só com 50%/50% do 50% e MM50 embaixo
    candle: ParamsCandle = field(default_factory=ParamsCandle)


@dataclass
class Sinal:
    date: pd.Timestamp
    topo: float
    fundo: float
    inicio_caixa: pd.Timestamp
    candles_caixa: int
    tipo_caixa: str                 # caixinha | caixona
    itens: dict[str, bool]
    nota: int
    classe_trade: str               # A | B | descartar
    entrada: float
    stop: float
    risco_por_acao: float
    obstaculo: float | None
    espaco_r: float | None
    observacoes: list[str]
    feats: dict[str, float] = field(default_factory=dict)   # a caixa descrita em números (para os modelos)

    def como_dict(self) -> dict:
        d = asdict(self)
        d.update({f"item_{k}": v for k, v in self.itens.items()})
        d.update({f"f_{k}": v for k, v in self.feats.items()})
        del d["itens"], d["feats"]
        d["observacoes"] = "; ".join(self.observacoes)
        return d


def _toques(serie: np.ndarray, outro_lado: np.ndarray, nivel: float, tol: float, espaco: int,
            afastamento: float) -> int:
    """Conta encostadas no nível. Um novo toque só vale se, desde o anterior, o preço
    se afastou do nível pelo menos `afastamento` (foi de verdade para o outro lado da caixa)
    e passaram `espaco` candles. Sem isso, um único topo arredondado contaria como vários."""
    n, ultimo, saiu = 0, -10**9, True
    for i in range(len(serie)):
        if abs(outro_lado[i] - nivel) >= afastamento:
            saiu = True
        if abs(serie[i] - nivel) <= tol and saiu and i - ultimo >= espaco:
            n, ultimo, saiu = n + 1, i, False
    return n


def _perna_media(corpo_alto: np.ndarray, corpo_baixo: np.ndarray, topo: float, fundo: float, tol: float) -> float:
    """Média de candles para ir de um extremo da caixa ao outro (caixinha 1–2, caixona 5–6)."""
    lado = np.where(corpo_alto >= topo - tol, 1, np.where(corpo_baixo <= fundo + tol, -1, 0))
    marcas = [(i, s) for i, s in enumerate(lado) if s != 0]
    pernas, ant = [], None
    for i, s in marcas:
        if ant is not None and s != ant[1]:
            pernas.append(i - ant[0])
        if ant is None or s != ant[1]:
            ant = (i, s)
    return float(np.mean(pernas)) if pernas else float("nan")


def achar_caixa(df: pd.DataFrame, t: int, p: ParamsCaixote) -> dict | None:
    """Maior caixa válida terminando em t-1 (usa só dados até t-1)."""
    atr = df["atr14"].iat[t - 1]
    if not np.isfinite(atr) or t < p.janela_min + 1:
        return None
    alto = df[["open", "close"]].max(axis=1).to_numpy()
    baixo = df[["open", "close"]].min(axis=1).to_numpy()
    tol = p.tolerancia_toque_atr * atr
    melhor = None
    for L in range(p.janela_min, min(p.janela_max, t) + 1):
        a, b = alto[t - L:t], baixo[t - L:t]
        topo, fundo = a.max(), b.min()
        if topo - fundo > p.amplitude_max_atr * atr:
            break  # janelas maiores só ficam mais largas
        afast = 0.5 * (topo - fundo)
        if _toques(a, b, topo, tol, p.espaco_toques, afast) >= p.toques_minimos and \
           _toques(b, a, fundo, tol, p.espaco_toques, afast) >= p.toques_minimos:
            melhor = {"L": L, "topo": float(topo), "fundo": float(fundo), "tol": tol,
                      "perna": _perna_media(a, b, topo, fundo, tol)}
    return melhor


def avaliar_dia(df: pd.DataFrame, t: int, p: ParamsCaixote, usa_volume: bool,
                ign: pd.Series, obstaculos: np.ndarray) -> Sinal | None:
    cx = achar_caixa(df, t, p)
    if cx is None:
        return None
    row = df.iloc[t]
    atr = df["atr14"].iat[t - 1]
    topo, fundo, L = cx["topo"], cx["fundo"], cx["L"]
    if row["close"] < topo + p.rompimento_min_atr * atr:
        return None  # sem rompimento hoje
    if df["close"].iat[t - 1] > topo + cx["tol"]:
        return None  # já tinha rompido ontem: não é o dia do rompimento

    obs: list[str] = []
    meio, q3 = fundo + (topo - fundo) * 0.5, fundo + (topo - fundo) * 0.75
    fech = df["close"].to_numpy()[t - L:t]
    # 2) estrutura: depois que o preço sai do último fundo e volta ao topo, os pullbacks
    #    (fundos locais dos fechamentos) não perdem o 50%; o último pullback segura o 50% do 50%
    alto_c = df[["open", "close"]].max(axis=1).to_numpy()[t - L:t]
    baixo = df[["open", "close"]].min(axis=1).to_numpy()[t - L:t]
    ult_fundo = int(np.where(np.abs(baixo - fundo) <= cx["tol"])[0].max())
    volta = np.where(alto_c[ult_fundo + 1:] >= topo - cx["tol"])[0]
    pivo_50 = pivo_50_50 = False
    fundos: list = []
    if volta.size:
        seg = fech[ult_fundo + 1 + volta[0]:]
        fundos = [seg[i] for i in range(1, len(seg) - 1) if seg[i] <= seg[i - 1] and seg[i] <= seg[i + 1]]
        if p.estrutura_modo == "todos":
            pivo_50 = (min(fundos) if fundos else seg.min()) >= meio
        else:  # Rudá: o pivô de pré-rompimento (o último) não pode perder os 50%
            pivo_50 = (fundos[-1] if fundos else seg.min()) >= meio
        pivo_50_50 = pivo_50 and bool(fundos) and fundos[-1] >= q3 - cx["tol"]
    if not volta.size:
        obs.append("sem pivô: saiu do fundo direto para o rompimento")
    if pivo_50 and not pivo_50_50:
        obs.append("sem 50% do 50%: rompimento esticado, esperar pullback")

    # 3) volume crescente (só ações)
    if usa_volume:
        v = df["volume"].to_numpy()
        recente = v[t - p.volume_dias:t + 1].mean()
        caixa_media = v[t - L:t].mean()
        # apostila: aumento gradativo nos dias anteriores, não só no candle do rompimento
        vol_ok = bool(recente > caixa_media or v[t] > p.volume_x_media * caixa_media)
        # 4) OBV (apostila): já rompeu o topo da congestão OU está em tendência de alta
        obv = df["obv"]
        rompeu = obv.iat[t] >= obv.iloc[t - L:t].max() - 1e-9
        em_alta = obv.iat[t] > obv.iloc[max(0, t - 20):t + 1].mean() and obv.iat[t] > obv.iat[max(0, t - 20)]
        obv_ok = bool(rompeu or em_alta)
    else:
        vol_ok = obv_ok = True
        obs.append("forex/commodity: volume e OBV não se aplicam (regra do Rudá)")

    # 5) médias alinhadas e próximas
    e5, e10, e20 = row["ema5"], row["ema10"], row["ema20"]
    if p.medias_modo == "estrito":
        medias_ok = bool(e5 > e10 > e20 and abs(row["close"] - e20) <= p.medias_dist_max_atr * atr)
    else:  # médias curtas por baixo do preço, apontando para cima, e perto (medido na véspera, antes da ignição)
        perto = abs(df["close"].iat[t - 1] - df["ema20"].iat[t - 1]) <= p.medias_dist_max_atr * atr
        medias_ok = bool(row["close"] > max(e5, e10, e20) and e5 > e20 and perto)
    if np.isfinite(e20) and row["close"] > e20 * (1 + p.esticado_ema20_max):
        medias_ok = False
        obs.append("esticado: mais de 13% acima da EMA20")

    # 6) candle de ignição
    ign_ok = bool(ign.iat[t])

    # 7) entrada, stop técnico (o mais curto entre 50% da caixa e mínima da ignição) e espaço
    entrada = float(row["close"])
    stop = max(meio, float(row["low"]))
    # gap de alta no rompimento: o gap é área de suporte, o stop vai para FORA dele (abaixo da máxima
    # de ontem), não dentro (Aulas: "proteger stop fora do gap"; "gap é área de suporte")
    if row["open"] > df["high"].iat[t - 1]:
        stop = min(stop, float(df["high"].iat[t - 1]))
        obs.append("rompeu com gap: stop abaixo do gap")
    # piso de ruído: stop a menos de 0,25 ATR da entrada é engolido pelo spread/gap (premissa nossa, não do Rudá)
    stop = min(stop, entrada - p.risco_min_atr * atr)
    risco = entrada - stop
    # obstáculo: topo de swing relevante ANTES da caixa, acima de toda a zona da caixa (pavios incluídos)
    teto_caixa = float(df["high"].iloc[t - L:t + 1].max())
    precos = obstaculos[:, 1] if obstaculos.size else obstaculos
    if obstaculos.size:
        precos = precos[(obstaculos[:, 0] < t - L) & (precos > max(entrada * 1.001, teto_caixa))]
    acima = precos
    obstaculo = float(acima.min()) if acima.size else None
    espaco_r = (obstaculo - entrada) / risco if (obstaculo and risco > 0) else None
    espaco_ok = espaco_r is None or espaco_r > p.espaco_min_r
    if espaco_r is None:
        obs.append("sem obstáculo acima no histórico disponível")

    itens = {"faixa": True, "estrutura": pivo_50, "volume": vol_ok, "obv": obv_ok,
             "medias": medias_ok, "ignicao": ign_ok, "espaco": bool(espaco_ok and risco > 0)}
    nota = sum(itens.values())
    # MM50 sustentando os 50% da caixa (checklist da caixinha validado pelo Rudá)
    mm50 = row["sma50"]
    mm50_ok = bool(np.isfinite(mm50) and mm50 <= meio + atr and row["close"] > mm50)
    esticado_rompe = (row["close"] - topo) / atr > p.rompe_max_atr
    if esticado_rompe:
        obs.append("rompimento esticado: fechou longe demais do topo, esperar pullback")
    topo_hist = obstaculo is None
    portao_th = (not p.portao_topo_historico) or (not topo_hist) or mm50_ok
    if topo_hist and not portao_th:
        obs.append("topo histórico sem a MM50 sustentando os 50%: não é setup (Aula 09)")
    if not itens["espaco"] or not pivo_50 or esticado_rompe or not portao_th:
        classe = "descartar"
    elif nota == 7 and pivo_50_50 and (obv_ok or not usa_volume):
        classe = "A"     # OBV junto é portão do trade A (Aulas 08/20)
    elif nota >= 5:
        classe = "B"
    else:
        classe = "descartar"
    perna = cx["perna"]
    tipo = "caixinha" if np.isfinite(perna) and perna <= 2.5 else "caixona"

    feats = descrever(df, t, cx, usa_volume, fundos, ult_fundo, volta, ign, obstaculo, espaco_r, risco)
    feats.update({"pivo_50": float(pivo_50), "pivo_50_50": float(pivo_50_50), "nota": float(nota),
                  "mm50_sustenta": float(mm50_ok), "topo_historico": float(topo_hist)})
    return Sinal(date=df.index[t], topo=topo, fundo=fundo, inicio_caixa=df.index[t - L], candles_caixa=L,
                 tipo_caixa=tipo, itens=itens, nota=nota, classe_trade=classe, entrada=entrada, stop=stop,
                 risco_por_acao=risco, obstaculo=obstaculo, espaco_r=espaco_r, observacoes=obs, feats=feats)


def _incl(serie: pd.Series, t: int, n: int) -> float:
    """Inclinação relativa da série nos últimos n candles (variação % por candle)."""
    a, b = serie.iat[t - n], serie.iat[t]
    return float((b / a - 1) / n) if np.isfinite(a) and a else float("nan")


def descrever(df: pd.DataFrame, t: int, cx: dict, usa_volume: bool, fundos: list, ult_fundo: int,
              volta: np.ndarray, ign: pd.Series, obstaculo: float | None, espaco_r: float | None,
              risco: float) -> dict[str, float]:
    """A caixa em números. Só usa dados até o fechamento de t (o dia do rompimento)."""
    row, atr = df.iloc[t], df["atr14"].iat[t - 1]
    topo, fundo, L = cx["topo"], cx["fundo"], cx["L"]
    alt = topo - fundo
    c = float(row["close"])
    nan = float("nan")
    f: dict[str, float] = {
        "candles": float(L), "altura_atr": alt / atr, "altura_pct": alt / c,
        "perna_media": cx["perna"], "rompe_atr": (c - topo) / atr,
        "risco_pct": risco / c if c else nan, "risco_atr": risco / atr,
        "espaco_r": espaco_r if espaco_r is not None else nan,
        "obstaculo_atr": (obstaculo - c) / atr if obstaculo else nan,
        "sem_obstaculo": float(obstaculo is None),
        "atr_pct": atr / c,
        "ifr14": float(row["ifr14"]),
        "dist_ema20_pct": c / row["ema20"] - 1, "dist_sma50_pct": c / row["sma50"] - 1,
        "dist_sma200_pct": c / row["sma200"] - 1, "dist_ema400_pct": c / row["ema400"] - 1,
        "incl_ema20": _incl(df["ema20"], t, 10), "incl_sma50": _incl(df["sma50"], t, 20),
        "incl_sma200": _incl(df["sma200"], t, 40),
        "medias_alinhadas": float(row["ema5"] > row["ema10"] > row["ema20"]),
        "acima_200": float(c > row["sma200"]) if np.isfinite(row["sma200"]) else nan,
        "ret_60d": c / df["close"].iat[max(0, t - 60)] - 1, "ret_120d": c / df["close"].iat[max(0, t - 120)] - 1,
        "dist_max_252": c / df["high"].iloc[max(0, t - 252):t].max() - 1,
        "ignicao": float(ign.iat[t]),
        "gap_atr": (row["open"] - df["close"].iat[t - 1]) / atr,
        "ret_1d_atr": (c - df["close"].iat[t - 1]) / atr,
    }
    amp = row["high"] - row["low"]
    f["corpo_rel"] = abs(c - row["open"]) / amp if amp > 0 else nan
    f["fecha_no_alto"] = (c - row["low"]) / amp if amp > 0 else nan
    # estrutura: onde ficaram os pullbacks dentro da caixa (0 = fundo, 1 = topo)
    f["pullback_min_pos"] = (min(fundos) - fundo) / alt if fundos and alt > 0 else nan
    f["pullback_ult_pos"] = (fundos[-1] - fundo) / alt if fundos and alt > 0 else nan
    f["n_pullbacks"] = float(len(fundos))
    # velocidade da travessia do último fundo até o rompimento (parabólico = rápido demais)
    f["candles_desde_fundo"] = float(L - ult_fundo)
    f["travessia_atr_por_candle"] = alt / atr / max(1, L - ult_fundo)
    f["sem_pivo"] = float(not volta.size)
    # posição da caixa no contexto (perto da EMA400 = área de fundo)
    if usa_volume:
        v = df["volume"].to_numpy()
        cm = v[t - L:t].mean()
        f["vol_hoje_x_caixa"] = v[t] / cm if cm > 0 else nan
        f["vol_3d_x_caixa"] = v[t - 3:t + 1].mean() / cm if cm > 0 else nan
        ini = v[t - L:t - L // 2].mean()
        f["vol_tendencia_caixa"] = v[t - L // 2:t].mean() / ini - 1 if ini > 0 else nan
        obv = df["obv"]
        f["obv_rompeu_caixa"] = float(obv.iat[t] >= obv.iloc[t - L:t].max())
        f["obv_rompeu_antes"] = float(obv.iloc[t - 5:t].max() >= obv.iloc[t - L:t - 5].max())
        f["obv_incl_caixa"] = float((obv.iat[t - 1] - obv.iat[t - L]) / (df["volume"].iloc[t - L:t].sum() or 1))
    else:
        for k in ("vol_hoje_x_caixa", "vol_3d_x_caixa", "vol_tendencia_caixa", "obv_rompeu_caixa",
                  "obv_rompeu_antes", "obv_incl_caixa"):
            f[k] = nan
    return {k: float(v) for k, v in f.items()}


def varrer(df_bruto: pd.DataFrame, usa_volume: bool = True, p: ParamsCaixote = ParamsCaixote(),
           desde: pd.Timestamp | None = None) -> pd.DataFrame:
    """Varre o histórico e devolve um sinal por dia de rompimento encontrado."""
    df = adicionar_padrao(df_bruto)
    ign = ignicao(df, p.candle)
    zz = zigzag(df, k=p.obstaculo_k_atr)
    zz = zz[zz["tipo"] == "topo"]
    pos = {d: i for i, d in enumerate(df.index)}
    zz_pos = np.array([pos[d] for d in zz["date"]], dtype=float)
    zz_conf = np.array([pos[d] for d in zz["confirmado_em"]], dtype=float)
    zz_preco = zz["preco"].to_numpy(dtype=float)
    sinais = []
    inicio = max(p.janela_min + 20, 0)
    # filtro rápido (condição necessária): o fechamento precisa passar do maior corpo dos
    # últimos janela_min candles, porque o topo de qualquer caixa válida é pelo menos isso
    corpo_alto = df[["open", "close"]].max(axis=1)
    piso = (corpo_alto.rolling(p.janela_min).max().shift() + p.rompimento_min_atr * df["atr14"].shift()).to_numpy()
    fech = df["close"].to_numpy()
    for t in range(inicio, len(df)):
        if desde is not None and df.index[t] < desde:
            continue
        if not fech[t] >= piso[t]:
            continue
        # obstáculos: máximas locais confirmadas até t-3 (sem futuro), últimos ~2 anos
        # só topos já confirmados até ontem (sem olhar o futuro), dos últimos ~2 anos
        m = (zz_conf < t) & (zz_pos >= t - 500)
        obst = np.column_stack([zz_pos[m], zz_preco[m]]) if m.any() else np.empty((0, 2))
        s = avaliar_dia(df, t, p, usa_volume, ign, obst)
        if s is not None:
            sinais.append(s.como_dict())
    return pd.DataFrame(sinais)
