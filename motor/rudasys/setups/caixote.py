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


@dataclass(frozen=True)
class ParamsCaixote:
    janela_min: int = 10            # candles mínimos da caixa
    janela_max: int = 120
    amplitude_max_atr: float = 8.0  # calibrar
    tolerancia_toque_atr: float = 0.5  # calibrar
    toques_minimos: int = 2         # fixo (Aula 08)
    espaco_toques: int = 3          # toques separados por pelo menos N candles
    rompimento_min_atr: float = 0.1  # fechamento acima do topo por pelo menos isso
    volume_dias: int = 3            # calibrar
    medias_dist_max_atr: float = 1.5  # calibrar
    espaco_min_r: float = 1.0       # fixo
    esticado_ema20_max: float = 0.13  # fixo (Aulas 14/21)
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

    def como_dict(self) -> dict:
        d = asdict(self)
        d.update({f"item_{k}": v for k, v in self.itens.items()})
        del d["itens"]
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
    if volta.size:
        seg = fech[ult_fundo + 1 + volta[0]:]
        fundos = [seg[i] for i in range(1, len(seg) - 1) if seg[i] <= seg[i - 1] and seg[i] <= seg[i + 1]]
        if len(seg) >= 1:
            pivo_50 = (min(fundos) if fundos else seg.min()) >= meio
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
        vol_ok = bool(recente > caixa_media and v[t] > caixa_media)
        # 4) OBV na máxima de 20 dias (inclui hoje)
        obv_ok = bool(df["obv"].iat[t] >= df["obv"].iloc[max(0, t - 19):t + 1].max() - 1e-9)
    else:
        vol_ok = obv_ok = True
        obs.append("forex/commodity: volume e OBV não se aplicam (regra do Rudá)")

    # 5) médias alinhadas e próximas
    e5, e10, e20 = row["ema5"], row["ema10"], row["ema20"]
    medias_ok = bool(e5 > e10 > e20 and abs(row["close"] - e20) <= p.medias_dist_max_atr * atr)
    if np.isfinite(e20) and row["close"] > e20 * (1 + p.esticado_ema20_max):
        medias_ok = False
        obs.append("esticado: mais de 13% acima da EMA20")

    # 6) candle de ignição
    ign_ok = bool(ign.iat[t])

    # 7) entrada, stop técnico (o mais curto entre 50% da caixa e mínima da ignição) e espaço
    entrada = float(row["close"])
    stop = max(meio, float(row["low"]))
    risco = entrada - stop
    acima = obstaculos[obstaculos > entrada * 1.001]
    obstaculo = float(acima.min()) if acima.size else None
    espaco_r = (obstaculo - entrada) / risco if (obstaculo and risco > 0) else None
    espaco_ok = espaco_r is None or espaco_r > p.espaco_min_r
    if espaco_r is None:
        obs.append("sem obstáculo acima no histórico disponível")

    itens = {"faixa": True, "estrutura": pivo_50, "volume": vol_ok, "obv": obv_ok,
             "medias": medias_ok, "ignicao": ign_ok, "espaco": bool(espaco_ok and risco > 0)}
    nota = sum(itens.values())
    if not itens["espaco"] or not pivo_50:
        classe = "descartar"
    elif nota == 7 and pivo_50_50 and (obv_ok or not usa_volume):
        classe = "A"     # OBV junto é portão do trade A (Aulas 08/20)
    elif nota >= 5:
        classe = "B"
    else:
        classe = "descartar"
    perna = cx["perna"]
    tipo = "caixinha" if np.isfinite(perna) and perna <= 2.5 else "caixona"

    return Sinal(date=df.index[t], topo=topo, fundo=fundo, inicio_caixa=df.index[t - L], candles_caixa=L,
                 tipo_caixa=tipo, itens=itens, nota=nota, classe_trade=classe, entrada=entrada, stop=stop,
                 risco_por_acao=risco, obstaculo=obstaculo, espaco_r=espaco_r, observacoes=obs)


def varrer(df_bruto: pd.DataFrame, usa_volume: bool = True, p: ParamsCaixote = ParamsCaixote(),
           desde: pd.Timestamp | None = None) -> pd.DataFrame:
    """Varre o histórico e devolve um sinal por dia de rompimento encontrado."""
    df = adicionar_padrao(df_bruto)
    ign = ignicao(df, p.candle)
    topos_hist = df["high"].rolling(5, center=True).max().eq(df["high"])  # máximas locais
    sinais = []
    inicio = max(p.janela_min + 20, 0)
    for t in range(inicio, len(df)):
        if desde is not None and df.index[t] < desde:
            continue
        # obstáculos: máximas locais confirmadas até t-3 (sem futuro), últimos ~2 anos
        lim = t - 3
        janela = topos_hist.iloc[max(0, lim - 500):lim]
        obst = df["high"].iloc[max(0, lim - 500):lim][janela].to_numpy()
        s = avaliar_dia(df, t, p, usa_volume, ign, obst)
        if s is not None:
            sinais.append(s.como_dict())
    return pd.DataFrame(sinais)
