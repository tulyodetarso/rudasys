"""SCREENER DO RUDÁ — implementação do checklist da seção 13 de docs/aulas/REGULAMENTO_RUDA.md (56 itens).

Regra de fidelidade: só entra o que está no regulamento. Onde o regulamento marca [I], usa-se exatamente a medida
proposta lá. Onde o regulamento não dá medida e a detecção da figura precisa de um número, usa-se o parâmetro do
detector que já existia e estava testado (rudasys/setups/*), e isso fica listado em PARAMETROS_HERDADOS.

Uso:
    ctx = Contexto(spx=..., etfs={...}, setor_etf={...}, earnings=..., universo={...})
    r = avaliar(df, "AAPL", "acao", t, ctx)          # dict | None
    sinais = varrer(df, "AAPL", "acao", "2007-01-01", ctx)
    hoje = armando(df, "AAPL", "acao", ctx)

Sem olhar o futuro:
  - o candle t é avaliado no seu fechamento (ação: entrada no fechamento, A05 3:39) ou na superação da máxima
    (commodity/índice sem gap, A23 2:06), usando só dados até t;
  - as figuras são traçadas com dados até t-1 e pivôs CONFIRMADOS até t-1 (zigzag 'confirmado_em');
  - indicadores são causais (EMA/SMA/RMA/OBV acumulado), e as médias semanal/mensal usam a semana/mês em curso
    com o fechamento de t, nunca o fechamento futuro da semana;
  - as únicas datas futuras usadas são calendários conhecidos de antemão: data de earnings (item 36) e feriados
    da bolsa / 1ª sexta do mês (item 14).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
import pandas as pd
from pandas.tseries.holiday import (AbstractHolidayCalendar, GoodFriday, Holiday, USLaborDay,
                                    USMartinLutherKingJr, USMemorialDay, USPresidentsDay,
                                    USThanksgivingDay, nearest_workday, sunday_to_monday)

from .indicators import adicionar_padrao, atr, ema, sma
from .primitives.pivots import zigzag
from .setups.caixa_ruda import ParamsRuda, _caixinha
from .setups.triangulo import ParamsTriangulo, _figura

# ----------------------------------------------------------------------------------------------------------------
# Universo (item 1) e listas
# ----------------------------------------------------------------------------------------------------------------
LISTA_NEGRA = {"GOOG", "GOOGL"}                                   # item 4 (A16 1:40:07)
COMMODITIES_RUDA = {"XAUUSD": "ouro", "WTI": "petróleo"}          # item 1 (A13 1:19:10)
INDICES_RUDA = {"SPX": "S&P 500 (um entre Nasdaq e S&P)", "DJI": "Dow", "US30": "Dow"}
ETFS_SETOR = {"XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"}   # 1.4
CLASSES_COM_GAP = {"acao", "etf"}           # 5.1–5.2: ativo com gap entra no FECHAMENTO
CLASSES_COM_VOLUME = {"acao", "etf"}        # 1.18 [I]: OBV/volume de commodity/índice "não confiável" -> None
TICK = 0.01                                 # item 31: "no centavo" (≥ 1 tick); 5.18 / 11.8: "1–2 centavos"

# Medidas [I] recalibradas pelo pré-registro (docs/diagnostico/pre_registro_calibracao_2026-12-12.md, seção 2),
# por critério que NÃO usa o resultado dos trades (R).
# Item 7: percentil 90 do pavio médio de 20 candles (pavio_medio_20) em todas as ações-dia do universo S&P 500 de
# 2007-01-01 a 2024-12-31 (498 ações, 2.054.823 ações-dia; P10 0,4702, P50 0,5478, P90 0,6248), calculado UMA vez
# por scripts/calibrar_pavio_p90.py sem dados do cofre (2025+). Veta só acima disso ("fora da curva", A23 0:37:04).
PAVIO_P90_UNIVERSO = 0.6248
# Item 9: figuras do próprio screener que romperam por fechamento e voltaram até o stop de pânico (mínima ≤ pânico)
# em ≤ 3 candles; veta com ≥ 2 em 60 pregões (A26 1:28–1:30).
FURA_VOLTA_CANDLES = 3
FURA_VOLTA_JANELA = 60
FURA_VOLTA_MAX = 2

# Parâmetros de DETECÇÃO herdados dos detectores já testados (o regulamento não dá número para eles).
PARAMETROS_HERDADOS = {
    "caixinha_max_candles": 15,          # caixa_ruda.ParamsRuda.caixinha_max
    "caixona_candles": (20, 250),        # caixa_ruda.ParamsRuda.caixona_min / caixona_max
    "caixona_visitas_min": 2,            # caixa_ruda v4: idas separadas aos 15% de cima e de baixo (linha horizontal)
    "caixona_drift_max": 0.5,            # caixa_ruda v4: "retângulo, não rampa"
    "lt_pivo_k_atr": 1.5,                # lt_ruda.ParamsLT.k_pivo_atr (topos por pavio que traçam a LT)
    "lt_duracao": (15, 250),             # lt_ruda.ParamsLT.duracao_min / duracao_max
    "lt_toque_tol_atr": 0.5,             # lt_ruda.ParamsLT.toque_tol_atr
    "triangulo_pivo_k_atr": 1.5,         # triangulo.ParamsTriangulo.k_pivo_atr
    "triangulo_flat_tol_atr": 0.6,       # triangulo.ParamsTriangulo.flat_tol_atr
    "bandeira_mastro_min_atr": 4.0,      # figuras_ruda._bandeiras
    "bandeira_mastro_max_candles": 12,   # figuras_ruda._bandeiras
    "bandeira_janela_topo": 30,          # figuras_ruda._bandeiras
    "travas_lookback": 500,              # comum.Contexto.obstaculo (topos à esquerda)
    "topo_relevante_k_atr": 2.0,         # comum.ParamsComum.k_obstaculo_atr: "topo anterior relevante" (itens 37, 40)
}

# Textos do painel (seção 13: "Painel: passa" / "Painel: falha"). None = sem texto no regulamento.
PAINEL = {
    1: ("L", "No universo", "Fora do universo do Rudá"),
    2: ("L", "Preço ≥ $10", "Penny stock (< $10) — Rudá não opera"),
    3: ("L", "Líquido", "Pouco volume — sem 'ser humano lá dentro'"),
    4: ("L", None, "Ativo que o Rudá não opera (sem estrutura)"),
    5: ("L", "OBV adiantado: dinheiro entrando antes do preço", "OBV não rompeu antes do preço — fora da lista"),
    6: ("L", "Sem fundo mais baixo", "Fundo mais baixo — estrutura de baixa"),
    7: ("L", "Candles limpos", "Muito pavio — 'eu odeio'"),
    8: ("L", "Sem porradão de earnings", "Porradão de earnings recente"),
    9: ("L", "Rompe e não volta", "Ativo que fura e volta"),
    10: ("C", "Setor livre", "Já tem posição no setor — seria 'um trade só'"),
    11: ("C", "Cabe na carteira", "Limite de posições/mês atingido"),
    12: ("C", "Setor rompendo; ação ainda não foi", "Setor esticado — esperar pullback"),
    13: ("C", "Mercado legível", "Mercado confuso — decisão sua (Rudá: 'Tô fora')"),
    14: ("C", "Calendário livre", "Véspera de payroll/feriado — não abrir"),
    15: ("F", "Figura: {tipo}", "Figura ambígua — 'não gosto'"),
    16: ("F", "Traçado por fechamento", "Sem linha horizontal por fechamento — não é caixa"),
    17: ("F", "Caixinha de {nc} candles", "Faixa larga demais — é caixona, não gatilho"),
    18: ("F", "Caixinha no 50 do 50 da caixona", "Caixinha no miolo — purgatório"),
    19: ("F", "Tem estrutura", "Sem estrutura — deixa romper e pega o pullback"),
    20: ("F", "Não é a 1ª caixinha do fundo", "1ª caixinha vinda do fundo — não pega"),
    21: ("F", "LTB válida", "LTB mal ancorada"),
    22: ("F", "Triângulo no último terço", "Assimétrico/rompimento cedo — meia mão ou fora"),
    23: ("F", "Bandeira ≤ 38%", "Retração > 38% — não é bandeira"),
    24: ("A", "Advanced breakout", "OBV junto/atrás do preço — meia mão"),
    25: ("A", "Volume secou e voltou", "Volume sem padrão — demora mais a andar"),
    26: ("A", "Médias guia alinhadas, 50 por baixo", "Médias desalinhadas — meia mão"),
    27: ("A", "Volatilidade apertando", "Volatilidade não comprimiu"),
    28: ("A", "Pivô de pré-rompimento — 'foto tatuada'", None),
    29: ("G", "Rompeu por fechamento", "Não fechou fora — sem gatilho"),
    30: ("G", "Candle cheio", "Candle híbrido — não é de decisão"),
    31: ("G", "Rompimento sem dúvida", "Abriu fora/fechou dentro ou no centavo"),
    32: ("G", "EMA5 dentro do candle", "Candle sem média — esperar pullback"),
    33: ("V", "Não esticado (< 10% da 50)", "Esticado > 10% da 50 — 'não opera'"),
    34: ("V", "Rompimento descansado", "Rompimento cansado — o pullback é regra"),
    35: ("V", "Montou pivô antes", "Foi direto do 50 do 50 — 'eu não pego'"),
    36: ("V", "Sem earnings próximos", "Earnings em ≤ 2 dias — não monta posição"),
    37: ("V", "Espaço ≥ 1R até {trava}", "Sem espaço gráfico até {trava}"),
    38: ("V", "Dinheiro a favor", "OBV contra — 'não opere contra o dinheiro'"),
    39: ("V", "Volatilidade normal", "Volatilidade insana — 'eu não pego'"),
    40: ("V", "Fora do purgatório", "Rompimento dentro do purgatório"),
    41: ("V", None, "Abriu com gap acima — 'esquece, perdi'"),
    42: ("V", None, "Falhou em cima — não pega o de baixo"),
    43: ("S", "Pânico em {preco} (o mais curto)", None),
    44: ("S", "Sai se fechar abaixo de {preco}", None),
    45: ("S", "Stop proporcional", "Stop longe — provável caixona: reduzir mão ou esperar caixinha"),
    46: ("S", None, "Gap contra o stop — zerar na abertura"),
    47: ("M", "Mão cheia (2%) — setup A+", "Meia mão (1%)"),
    48: ("M", None, "Meia mão: {motivo}"),
    49: ("M", "Qtd = {qtd} (risco $ {risco})", "Risco de pânico > 3% — reduzido"),
    50: ("T", "Stop no zero em {preco}", None),
    51: ("T", "Trailing pela EMA5", "Fechou abaixo da 5 — sair"),
    52: ("T", None, "Earnings amanhã — zerar"),
    53: ("T", None, "Sinal de saída: {qual}"),
    54: ("T", "Adição possível em {preco}", "Na cara do alvo — não adiciona"),
    55: ("K", "Conta normal", "Conta em {estado} — mão reduzida"),
    56: ("PB", "Saída de pullback armada — ordem em {preco}", "Sem tendência/IFR fora do 40/sem divergência"),
}
# Itens cuja falha NÃO decide a entrada (alerta, qualidade/mão, ou só para a condução).
NAO_DECIDEM = {10, 11, 12, 13, 24, 25, 26, 27, 28, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56}
# 16/12: versão "consenso com as entradas do Rudá" (pré-registro docs/diagnostico/pre_registro_consenso_2026-12-16.md).
# Itens listados em RUDA_REBAIXADOS (ex.: "5,6,9") passam a ser só informação. Vazio = screener original.
import os as _os
REBAIXADOS = {int(x) for x in _os.environ.get("RUDA_REBAIXADOS", "").split(",") if x.strip()}
ORDEM_FIGURAS = ("caixona+caixinha", "ltb+caixinha", "caixinha", "triangulo", "bandeira")


# ----------------------------------------------------------------------------------------------------------------
# Contexto (passado por parâmetro; nada global)
# ----------------------------------------------------------------------------------------------------------------
@dataclass
class Contexto:
    """spx: SPX diário (OHLC). etfs: {símbolo do ETF: OHLCV}. setor_etf: {ativo: ETF do setor}.
    setor: {ativo: setor}. earnings: DataFrame (simbolo, data). universo: {símbolo: classe} das ações do S&P 500
    (commodities, índices e ETFs de setor do Rudá entram pelas listas fixas). conta: saldo para o item 49."""
    spx: pd.DataFrame | None = None
    etfs: dict = field(default_factory=dict)
    setor_etf: dict = field(default_factory=dict)
    setor: dict = field(default_factory=dict)
    earnings: pd.DataFrame | None = None
    universo: dict | None = None
    conta: float | None = None
    # Bug B1: tabela de splits (simbolo, data, fator), de scripts/baixar_splits.py. Os preços dos parquet são
    # ajustados por split; o preço DA ÉPOCA (itens 2 e 37) = ajustado × produto dos fatores com data > t.
    # None = tabela indisponível: o item 2 fica None (não veta) e o número redondo do item 37 não entra.
    splits: pd.DataFrame | None = None

    def earnings_de(self, simbolo: str) -> np.ndarray:
        if self.earnings is None or self.earnings.empty:
            return np.array([], dtype="datetime64[ns]")
        e = self.earnings.loc[self.earnings["simbolo"] == simbolo, "data"]
        return np.sort(pd.to_datetime(e).dt.normalize().to_numpy(dtype="datetime64[ns]"))

    def fator_epoca(self, simbolo: str, datas: np.ndarray) -> np.ndarray | None:
        """Fator preço da época / preço ajustado em cada data: produto dos fatores de split com data > d.
        None se não há tabela de splits."""
        if self.splits is None:
            return None
        sp = self.splits.loc[self.splits["simbolo"] == simbolo]
        f = np.ones(len(datas))
        if sp.empty:
            return f
        dd = pd.to_datetime(sp["data"]).dt.normalize().to_numpy(dtype="datetime64[ns]")
        for d, fat in zip(dd, sp["fator"].to_numpy(float)):
            if np.isfinite(fat) and fat > 0:
                f[datas < d] *= fat
        return f


# ----------------------------------------------------------------------------------------------------------------
# Calendário da bolsa (item 14) — feriados da NYSE conhecidos de antemão
# ----------------------------------------------------------------------------------------------------------------
class _NYSE(AbstractHolidayCalendar):
    rules = [
        Holiday("Ano Novo", month=1, day=1, observance=sunday_to_monday),   # NYSE não fecha 31/12
        USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
        Holiday("Independência", month=7, day=4, observance=nearest_workday),
        USLaborDay, USThanksgivingDay,
        Holiday("Natal", month=12, day=25, observance=nearest_workday),
    ]


@lru_cache(maxsize=1)
def _feriados() -> np.ndarray:
    return _NYSE().holidays("1990-01-01", "2035-12-31").to_numpy(dtype="datetime64[D]")


def _proximo_pregao(d: np.datetime64) -> np.datetime64:
    return np.busday_offset(np.datetime64(d, "D"), 1, roll="forward", holidays=_feriados())


def _pregoes_ate(d0: np.datetime64, d1: np.datetime64) -> int:
    """Pregões em [d0, d1) — 0 se d1 é o próprio d0."""
    return int(np.busday_count(np.datetime64(d0, "D"), np.datetime64(d1, "D"), holidays=_feriados()))


def _primeira_sexta(d: pd.Timestamp) -> bool:
    return d.weekday() == 4 and d.day <= 7


# ----------------------------------------------------------------------------------------------------------------
# Preparação por ativo (tudo causal; calculado uma vez)
# ----------------------------------------------------------------------------------------------------------------
def pavio_medio_20(df: pd.DataFrame) -> pd.Series:
    """Item 7: média de (pavio superior + pavio inferior) / range dos últimos 20 candles (mín. 15 válidos)."""
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    pav = ((df["high"] - df[["open", "close"]].max(axis=1)) + (df[["open", "close"]].min(axis=1) - df["low"])) / rng
    return pav.rolling(20, min_periods=15).mean()


def _pivos(zz: pd.DataFrame, pos: dict, tipo: str):
    z = zz[zz["tipo"] == tipo]
    return (np.array([pos[d] for d in z["date"]], dtype=int),
            np.array([pos[d] for d in z["confirmado_em"]], dtype=int),
            z["preco"].to_numpy(float))


def _media_tempo_maior(c: pd.Series, regra: str, n: int) -> np.ndarray:
    """EMA n do semanal/mensal sem olhar o futuro: no dia t, os períodos FECHADOS anteriores + o fechamento de t
    como fechamento provisório do período em curso. ([I] tipo da média: EMA, a mesma das médias guia, A21.)"""
    per = c.index.to_period(regra)
    fech = c.groupby(per).last()                          # fechamento de cada período (só usado para os anteriores)
    alfa = 2.0 / (n + 1)
    e_ant = {}                                            # EMA até o período anterior (fechado)
    e = np.nan
    cont = 0
    for p, v in fech.items():
        e_ant[p] = (e, cont)
        e = v if cont == 0 else alfa * v + (1 - alfa) * e
        cont += 1
    out = np.full(len(c), np.nan)
    for i, (p, v) in enumerate(zip(per, c.to_numpy())):
        ea, k = e_ant[p]
        if k + 1 >= n:
            out[i] = alfa * v + (1 - alfa) * ea
    return out


class _Prep:
    def __init__(self, df_bruto: pd.DataFrame, simbolo: str, classe: str, ctx: Contexto):
        df = adicionar_padrao(df_bruto[["open", "high", "low", "close", "volume"]].astype(float))
        self.df, self.simbolo, self.classe, self.ctx = df, simbolo, classe, ctx
        self.n = len(df)
        self.datas = df.index.to_numpy(dtype="datetime64[ns]")
        self.o, self.h, self.l, self.c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
        self.v = df["volume"].to_numpy()
        self.ca, self.cb = np.maximum(self.o, self.c), np.minimum(self.o, self.c)
        self.atr = df["atr14"].to_numpy()
        self.atr5, self.atr20 = atr(df, 5).to_numpy(), atr(df, 20).to_numpy()
        self.e5, self.e10, self.e20 = df["ema5"].to_numpy(), df["ema10"].to_numpy(), df["ema20"].to_numpy()
        self.m50, self.m200 = df["sma50"].to_numpy(), df["sma200"].to_numpy()
        self.m400 = sma(df["close"], 400).to_numpy()
        self.ifr = df["ifr14"].to_numpy()
        self.gap = classe in CLASSES_COM_GAP
        self.usa_volume = classe in CLASSES_COM_VOLUME and not df["volume"].isna().all()
        self.obv = df["obv"].to_numpy() if self.usa_volume else np.full(self.n, np.nan)
        vol = df["volume"]
        self.vol_m20_ant = vol.rolling(20, min_periods=20).mean().shift(1).to_numpy()   # média dos 20 ANTERIORES
        self.vol_m20 = vol.rolling(20, min_periods=20).mean().to_numpy()
        # médias de tempo maior (travas do item 37)
        self.ew20 = _media_tempo_maior(df["close"], "W-FRI", 20)
        self.em10 = _media_tempo_maior(df["close"], "M", 10)
        self.em20 = _media_tempo_maior(df["close"], "M", 20)
        # item 5: rompimentos de 20 (valor de hoje > máximo dos 20 anteriores)
        c = df["close"]
        self.preco_rompe = (c > c.rolling(20, min_periods=20).max().shift(1)).to_numpy()
        if self.usa_volume:
            o_ = df["obv"]
            self.obv_rompe = (o_ > o_.rolling(20, min_periods=20).max().shift(1)).to_numpy()
        else:
            self.obv_rompe = np.zeros(self.n, bool)
        bom = self.obv_rompe & ~self.preco_rompe
        self._cnt_bom = np.cumsum(bom.astype(int))
        ult = np.full(self.n, -1)
        u = -1
        for i in range(self.n):
            if self.preco_rompe[i]:
                u = i
            ult[i] = u
        self._ult_preco_rompe = ult
        # item 7: pavio médio
        self.pavio20 = pavio_medio_20(df).to_numpy()
        # item 42: rompimento (fechou acima do máximo dos 20) que voltou em ≤ 3 candles, com o nível rompido
        nivel20 = c.rolling(20, min_periods=20).max().shift(1).to_numpy()
        falhas, niveis = [], []                # (k do rompimento, índice em que a volta ficou conhecida), nível
        for k in range(1, self.n):
            if self.preco_rompe[k] and not self.preco_rompe[k - 1]:
                for j in range(k + 1, min(self.n, k + 4)):
                    if self.c[j] < nivel20[k]:
                        falhas.append((k, j))
                        niveis.append(nivel20[k])
                        break
        self.falhas = np.array(falhas, dtype=int).reshape(-1, 2)
        self.falhas_nivel = np.array(niveis, dtype=float)
        # pivôs
        pos = {d: i for i, d in enumerate(df.index)}
        zf = zigzag(df, k=1.0, por_fechamento=True)                  # 3.0.7 [I]: ZigZag de fechamentos, 1 ATR
        self.f_i, self.f_c, self.f_p = _pivos(zf, pos, "fundo")
        self.t_i, self.t_c, self.t_p = _pivos(zf, pos, "topo")
        zr = zigzag(df, k=PARAMETROS_HERDADOS["topo_relevante_k_atr"], por_fechamento=True)
        self.r_i, self.r_c, self.r_p = _pivos(zr, pos, "topo")          # topos relevantes por fechamento
        zl = zigzag(df, k=PARAMETROS_HERDADOS["lt_pivo_k_atr"])        # LT por pavio (3.0.2)
        self.lt_ti, self.lt_tc, self.lt_tp = _pivos(zl, pos, "topo")
        self.lt_fi, self.lt_fc, self.lt_fp = _pivos(zl, pos, "fundo")
        # caixinhas de 3 candles (item 20): corpos de 3 candles dentro de 2 ATR
        ca3 = pd.Series(self.ca).rolling(3).max().to_numpy()
        cb3 = pd.Series(self.cb).rolling(3).min().to_numpy()
        self.cx3 = (ca3 - cb3) <= 2.0 * self.atr
        self.earn = ctx.earnings_de(simbolo) if classe == "acao" else np.array([], dtype="datetime64[ns]")
        self.p_cx = ParamsRuda()
        # B1: fator preço da época / preço ajustado (ações e ETFs; commodity/índice não têm split)
        self.fator = ctx.fator_epoca(simbolo, self.datas) if classe in CLASSES_COM_GAP else np.ones(self.n)
        self._eventos: dict[int, tuple] = {}            # item 9: cache de rompimentos por fechamento (t -> evento)

    # pivôs confirmados até `lim` (inclusive)
    def fundos(self, lim: int):
        m = self.f_c <= lim
        return self.f_i[m], self.f_p[m]

    def topos(self, lim: int):
        m = self.t_c <= lim
        return self.t_i[m], self.t_p[m]

    def topos_relevantes(self, lim: int):
        m = self.r_c <= lim
        return self.r_i[m], self.r_p[m]


# ----------------------------------------------------------------------------------------------------------------
# Figuras (seção 3). Cada detector usa só candles < tf e pivôs confirmados até tf-1, e devolve a linha em tf.
# ----------------------------------------------------------------------------------------------------------------
def _caixona(P: _Prep, fim: int, a14: float):
    """Caixona terminando em `fim` (exclusive), traçada por CORPOS (3.0.1 / item 16).
    Altura ≥ 5 ATR ou amplitude 10–25% (3.1 [I] / item 18). Linha horizontal = ≥ 2 visitas separadas aos 15% de
    cima e de baixo, sem rampa (drift) — critério do detector caixa_ruda v4. Fica a MAIOR (A10: o dinheiro está na
    acumulação grande)."""
    lo, hi = PARAMETROS_HERDADOS["caixona_candles"]
    melhor = None
    for L in range(lo, min(hi, fim) + 1, 2):
        a, b = P.ca[fim - L:fim], P.cb[fim - L:fim]
        T, F = a.max(), b.min()
        H = T - F
        if H <= 0:
            continue
        if not (H >= 5 * a14 or 0.10 <= H / T <= 0.25):
            continue
        vt = int(np.sum(np.diff(np.r_[0, (a >= T - 0.15 * H).astype(int)]) == 1))
        vf = int(np.sum(np.diff(np.r_[0, (b <= F + 0.15 * H).astype(int)]) == 1))
        if min(vt, vf) < PARAMETROS_HERDADOS["caixona_visitas_min"]:
            continue
        seg = P.c[fim - L:fim]
        drift = float(np.polyfit(np.arange(L), seg, 1)[0] * L / H)
        if drift > PARAMETROS_HERDADOS["caixona_drift_max"]:
            continue
        melhor = {"ini": fim - L, "n": L, "topo": float(T), "fundo": float(F), "visitas": (vt, vf), "drift": drift}
    return melhor


def _ltb_valida(lt: dict) -> bool:
    """Item 21: começa no 1º ou 2º topo da perna; ≥ 2 toques (os 2 topos que definem a reta, B3)."""
    return bool(lt["anc_ok"] and lt["toques"] >= 2)


def _inicio_perna(c: np.ndarray, ii: np.ndarray, pp: np.ndarray, tf: int) -> int:
    """B3 (pré-registro, item 21): posição (em ii) do 1º topo da perna de queda atual.

    [I] A perna começa no topo mais alto da janela; se depois dele algum FECHAMENTO passou acima da LTB dessa perna
    (a reta do 1º topo que deixa abaixo os topos seguintes já formados até aquele candle), houve um repique que furou
    a LTB anterior: a perna nova começa no topo mais alto DEPOIS desse fechamento, e assim por diante. Não é mais o
    topo mais alto de 250 candles."""
    ini = 0
    while True:
        if ini >= len(ii):
            return len(ii)                          # nenhum topo depois do último rompimento: perna sem topo
        s = ini + int(np.argmax(pp[ini:]))
        i_s, p_s = ii[s], pp[s]
        quebra = None
        incl = None
        for q in range(s + 1, len(ii) + 1):
            if q > s + 1:
                a_q = (pp[q - 1] - p_s) / (ii[q - 1] - i_s)
                incl = a_q if incl is None else max(incl, a_q)    # reta do 1º topo por cima dos topos já formados
            if incl is None:
                continue
            fim_seg = ii[q] if q < len(ii) else tf - 1
            idx = np.arange(ii[q - 1] + 1, fim_seg + 1)
            if len(idx):
                acima = np.flatnonzero(c[idx] > p_s + incl * (idx - i_s))
                if len(acima):
                    quebra = int(idx[acima[0]])
                    break
        if quebra is None:
            return s
        ini = int(np.searchsorted(ii, quebra, side="right"))


def _ltb(P: _Prep, tf: int, a14: float):
    """LTB por máximas (3.0.2), começando no 1º ou 2º topo da perna (3.0.4, item 21).
    Toques: a reta passa, por construção, pelos 2 topos que a definem (o de partida e o último) — são esses os
    ≥ 2 toques do item 21 (documentado no pré-registro, B3); `toques` conta também os topos intermediários a até
    0,5 ATR da reta, só como informação. Só fechamento acima invalida a linha (pavio que fura não conta)."""
    lo, hi = PARAMETROS_HERDADOS["lt_duracao"]
    vis = (P.lt_tc <= tf - 1) & (P.lt_ti >= tf - hi)
    ii, pp = P.lt_ti[vis], P.lt_tp[vis]
    if len(ii) < 2:
        return None
    i2, p2 = ii[-1], pp[-1]
    k_perna = _inicio_perna(P.c, ii, pp, tf)     # B3: 1º topo da perna (não o mais alto de 250 candles)
    escolhida = None
    for j in range(len(ii) - 2, -1, -1):
        i1, p1 = ii[j], pp[j]
        if p1 <= p2 or tf - i1 < lo:
            continue
        a = (p2 - p1) / (i2 - i1)
        idx = np.arange(i1 + 1, tf)
        if np.any(P.c[idx] > p1 + a * (idx - i1)):
            continue
        escolhida = (j, i1, p1, a)               # segue para trás: fica a mais longa
    if escolhida is None:
        return None
    j, i1, p1, a = escolhida
    toques = int(np.sum(np.abs(pp[j:] - (p1 + a * (ii[j:] - i1))) <= PARAMETROS_HERDADOS["lt_toque_tol_atr"] * a14))
    return {"ini": int(i1), "anc_ok": j in (k_perna, k_perna + 1), "toques": toques, "p1": float(p1),
            "inclinacao": float(a), "linha": lambda i, p1=p1, a=a, i1=i1: float(p1 + a * (i - i1))}


def _triangulo(P: _Prep, tf: int, a14: float):
    """Triângulo (3.3) pelo detector triangulo._figura, sem o filtro de simetria dele (o item 22 decide com ±30%)."""
    pt = ParamsTriangulo(simetria_max=1e9)
    vt, vf = P.lt_tc <= tf - 1, P.lt_fc <= tf - 1
    fig = _figura(P.lt_ti[vt], P.lt_tp[vt], P.lt_fi[vf], P.lt_fp[vf], tf, a14, pt, P.c[:tf])
    if fig is None:
        return None
    ini = fig["ini"]
    idx = np.arange(ini + 1, tf)
    if fig["tipo"] == "ascendente":
        nivel = float(np.max(P.ca[ini:tf]))                    # faixa horizontal por corpo (3.3.3)
        linha = lambda i, nv=nivel: nv                          # noqa: E731
    else:
        linha = lambda i, f=fig["up"]: float(f(i))              # noqa: E731
        if np.any(P.c[idx] > fig["up"](idx)):                   # 3.3.7: rompeu e voltou -> já não é triângulo
            return None
    su = float(fig["up"](1) - fig["up"](0))
    sl = float(fig["lo"](1) - fig["lo"](0))
    return {"ini": int(ini), "tipo_tri": fig["tipo"], "terco": fig["terco"], "su": su, "sl": sl,
            "topo_ant": fig["topo_ant"], "lo": fig["lo"], "linha": linha,
            "minimo": float(np.min(P.l[ini:tf]))}


def _bandeira(P: _Prep, tf: int, a14: float):
    """Bandeira/flâmula (3.4), adaptada de figuras_ruda._bandeiras ao regulamento:
    mastro reto = ≥ 70% dos candles com fechamento > anterior e sem fundo no ZigZag de fechamentos (3.4.1 [I], C14);
    correção com 1× a 3× os candles do mastro (3.4.4 [I]); retração e topo histórico ficam para o item 23."""
    if tf < 40:
        return None
    jan = np.arange(max(1, tf - PARAMETROS_HERDADOS["bandeira_janela_topo"]), tf - 1)
    if len(jan) == 0:
        return None
    i1 = int(jan[np.argmax(P.h[jan])])
    H = P.h[i1]
    b = np.arange(max(0, i1 - PARAMETROS_HERDADOS["bandeira_mastro_max_candles"]), i1 + 1)
    i0 = int(b[np.argmin(P.l[b])])
    L0 = P.l[i0]
    n_m = i1 - i0
    if n_m < 2 or (H - L0) < PARAMETROS_HERDADOS["bandeira_mastro_min_atr"] * a14:
        return None
    sobe = np.mean(P.c[i0 + 1:i1 + 1] > P.c[i0:i1])
    fi, _ = P.fundos(tf - 1)
    if sobe < 0.70 or np.any((fi > i0) & (fi < i1)):
        return None
    corr = np.arange(i1 + 1, tf)
    if not (n_m <= len(corr) <= 3 * n_m):
        return None
    Lc = float(np.min(P.l[corr]))
    sl = (P.h[corr] - H) / (corr - i1)
    j = int(corr[np.argmax(sl)])
    a = (P.h[j] - H) / (j - i1)
    linha = lambda i, H=H, a=a, i1=i1: float(H + a * (i - i1))    # noqa: E731
    if np.any(P.c[corr] > H + a * (corr - i1)):
        return None
    return {"ini": int(i0), "i_topo": int(i1), "mastro_topo": float(H), "mastro_base": float(L0),
            "correcao_min": Lc, "retracao": float((H - Lc) / (H - L0)), "linha": linha,
            "topo_historico": bool(H >= np.max(P.h[:i0])) if i0 > 0 else True,
            "tipo_band": "bandeira" if a < 0 else "flamula"}


def _detectar(P: _Prep, tf: int) -> list[dict]:
    """Todas as figuras prontas para romper em tf (traçadas com candles < tf). Linha = nível em tf."""
    if tf < 60 or tf - 1 >= P.n:
        return []
    a14 = P.atr[tf - 1]
    if not np.isfinite(a14) or a14 <= 0:
        return []
    figs = []
    cx = _caixinha(P.ca, P.cb, tf, a14, P.p_cx)
    tri = _triangulo(P, tf, a14)
    if cx is not None:
        nn, cx_a, cx_b = cx
        caixinha = {"n": int(nn), "topo": float(cx_a), "fundo": float(cx_b), "ini": int(tf - nn)}
        cxo = _caixona(P, tf - nn, a14)
        if cxo is not None:
            figs.append({"tipo": "caixona+caixinha", "caixinha": caixinha, "caixona": cxo, "ini": cxo["ini"],
                         "linha_tf": max(cxo["topo"], cx_a), "linha_ant": max(cxo["topo"], cx_a)})
        lt = _ltb(P, tf, a14)
        if lt is not None and tri is not None and tri["tipo_tri"] != "ascendente" and lt["p1"] == tri["topo_ant"]:
            lt = None            # [I] item 15: a LTB é o lado de cima do triângulo (mesmo topo de partida): uma figura só
        if lt is not None and not _ltb_valida(lt):
            lt = None            # B2: LTB reprovada no item 21 sai da leitura; a caixinha é avaliada sozinha/na caixona
        if lt is not None:
            figs.append({"tipo": "ltb+caixinha", "caixinha": caixinha, "lt": lt, "ini": lt["ini"],
                         "linha_tf": max(lt["linha"](tf), cx_a), "linha_ant": max(lt["linha"](tf - 1), cx_a)})
        if cxo is None and lt is None and tri is None:     # caixinha no vértice do triângulo = gatilho do triângulo
            figs.append({"tipo": "caixinha", "caixinha": caixinha, "ini": caixinha["ini"],
                         "linha_tf": cx_a, "linha_ant": cx_a})
    if tri is not None:
        figs.append({"tipo": "triangulo", "tri": tri, "ini": tri["ini"],
                     "linha_tf": tri["linha"](tf), "linha_ant": tri["linha"](tf - 1)})
    band = _bandeira(P, tf, a14)
    if band is not None:
        figs.append({"tipo": "bandeira", "band": band, "ini": band["ini"],
                     "linha_tf": band["linha"](tf), "linha_ant": band["linha"](tf - 1)})
    return figs


def _disparou(P: _Prep, t: int, fig: dict) -> bool:
    """Item 29: ação = fechamento > linha (e não estava acima ontem); sem gap = máxima > linha (superação)."""
    if P.gap:
        return bool(P.c[t] > fig["linha_tf"] and P.c[t - 1] <= fig["linha_ant"])
    return bool(P.h[t] > fig["linha_tf"] and P.h[t - 1] <= fig["linha_ant"] and P.c[t - 1] <= fig["linha_ant"])


# ----------------------------------------------------------------------------------------------------------------
# Avaliação item a item
# ----------------------------------------------------------------------------------------------------------------
class _Itens:
    def __init__(self):
        self.lista: list[dict] = []

    def add(self, n: int, passou, texto: str | None = None, decide: bool | None = None, **fmt):
        tipo, ok, falha = PAINEL[n]
        if texto is None:
            if passou is None:
                texto = "não se aplica"
            else:
                base = ok if passou else falha
                texto = base.format(**fmt) if base else ("passa" if passou else "falha")
        if decide is None:
            decide = n not in NAO_DECIDEM
        if n in REBAIXADOS:
            decide = False
        self.lista.append({"n": n, "tipo": tipo, "passou": passou, "decide": bool(decide and passou is not None),
                           "texto": texto})

    def vetado(self) -> bool:
        return any(i["decide"] and i["passou"] is False for i in self.lista)

    def get(self, n):
        for i in self.lista:
            if i["n"] == n:
                return i["passou"]
        return None


def _item5(P: _Prep, t: int) -> bool:
    """Scanner (1.10/C1): OBV > máx. dos 20 anteriores com fechamento NÃO > máx. dos 20 anteriores, em algum dos
    últimos 10 pregões ([I] 1.10), com o preço sem romper desde então (até a véspera; hoje pode ser o gatilho)."""
    a = max(t - 9, P._ult_preco_rompe[t - 1] + 1, 0)
    if a > t:
        return False
    return bool(P._cnt_bom[t] - (P._cnt_bom[a - 1] if a > 0 else 0) > 0)


def _travas(P: _Prep, t: int, entrada: float) -> list[tuple[float, str]]:
    """Travas do item 37 acima da entrada: topo anterior por fechamento, SMA200/400, 20 semanal, 10/20 mensal,
    número redondo."""
    out = []
    ti, tp = P.topos_relevantes(t - 1)
    m = (ti >= t - PARAMETROS_HERDADOS["travas_lookback"]) & (tp > entrada)
    # pré-registro [decisão de interpretação]: topo que o preço já superou depois (fechou acima dele) não é trava
    for k in np.flatnonzero(m):
        if ti[k] + 1 < t and np.max(P.c[ti[k] + 1:t]) > tp[k]:
            m[k] = False
    if m.any():
        out.append((float(tp[m].min()), "topo anterior"))
    for v, nome in ((P.m200[t], "SMA200"), (P.m400[t], "SMA400"), (P.ew20[t], "20 do semanal"),
                    (P.em10[t], "10 do mensal"), (P.em20[t], "20 do mensal")):
        if np.isfinite(v) and v > entrada:
            out.append((float(v), nome))
    # [I] número redondo (A16 1:00:41): próximo múltiplo de 10^⌊log10(preço)⌋ (ex.: 47 -> 50; 95 -> 100; 230 -> 300)
    # B1: sobre o preço DA ÉPOCA (o que estava na tela), convertido de volta para o preço ajustado das figuras.
    # Sem tabela de splits o número redondo da época é desconhecido e não entra.
    if P.fator is not None:
        f_ = float(P.fator[t])
        ent_ep = entrada * f_
        passo = 10 ** np.floor(np.log10(ent_ep))
        red_ep = float(np.floor(ent_ep / passo) * passo + passo)
        out.append((red_ep / f_, "número redondo %g" % red_ep))
    return sorted(out)


def _evento_rompimento(P: _Prep, k: int):
    """Item 9: se alguma figura do screener rompeu POR FECHAMENTO em k (fechou acima da linha, véspera não),
    devolve o stop de pânico (item 43) desse rompimento; senão None. Usa só dados até k. Guardado em cache."""
    if k in P._eventos:
        return P._eventos[k]
    out = None
    if 61 <= k < P.n:
        a14 = P.atr[k - 1]
        c = P.c
        if np.isfinite(a14) and a14 > 0:
            # condição necessária barata: toda figura com caixinha tem linha ≥ topo da caixinha; triângulo e
            # bandeira são conferidos direto. Só se alguma pode ter rompido é que se detecta tudo.
            pode = False
            cx = _caixinha(P.ca, P.cb, k, a14, P.p_cx)
            if cx is not None and c[k] > cx[1]:
                pode = True
            if not pode:
                tri = _triangulo(P, k, a14)
                pode = tri is not None and c[k] > tri["linha"](k)
            if not pode:
                band = _bandeira(P, k, a14)
                pode = band is not None and c[k] > band["linha"](k)
            if pode:
                disp = [f for f in _detectar(P, k) if c[k] > f["linha_tf"] and c[k - 1] <= f["linha_ant"]]
                if disp:
                    disp.sort(key=lambda f: ORDEM_FIGURAS.index(f["tipo"]))
                    out, _, _ = _stops(P, k, disp[0], float(c[k]), a14, True)
    P._eventos[k] = out
    return out


def _fura_e_volta(P: _Prep, t: int) -> int:
    """Item 9 (pré-registro): rompimentos por fechamento de figuras do screener nos 60 pregões antes de t que
    voltaram até o stop de pânico (mínima ≤ pânico) em ≤ 3 candles, com a volta já conhecida em t (ação: no
    fechamento de t; sem gap, entrada intradiária: até t−1)."""
    lim = t if P.gap else t - 1
    n = 0
    for k in range(max(61, t - FURA_VOLTA_JANELA), t):
        pan = _evento_rompimento(P, k)
        if pan is None:
            continue
        j1 = min(k + FURA_VOLTA_CANDLES, lim, P.n - 1)
        if j1 > k and np.any(P.l[k + 1:j1 + 1] <= pan):
            n += 1
    return n


def _estrutura(P: _Prep, t: int, ini: int) -> bool:
    """Item 19: há fundo mais alto (ZigZag de fechamentos, confirmado até t-1) dentro da figura."""
    fi, fp = P.fundos(t - 1)
    for k in range(1, len(fi)):
        if ini <= fi[k] <= t - 1 and fp[k] > fp[k - 1]:
            return True
    return False


def _primeira_caixinha(P: _Prep, t: int, cx_ini: int) -> tuple[bool, int | None]:
    """Item 20: True se ESTA é a 1ª caixinha depois do fundo da perna.
    [I] fundo da perna = último fundo do ZigZag de fechamentos que ficou abaixo do fundo anterior (onde começou a
    sequência de fundos mais altos). 'Outra caixinha' = ≥ 3 candles com corpos dentro de 2 ATR (régua do item 17)
    inteira entre o fundo e o começo desta."""
    fi, fp = P.fundos(t - 1)
    fi, fp = fi[fi < cx_ini], fp[fi < cx_ini]
    if len(fi) == 0:
        return True, None
    ib = int(fi[0])
    for k in range(len(fi) - 1, 0, -1):
        if fp[k] < fp[k - 1]:
            ib = int(fi[k])
            break
    fim3 = np.arange(ib + 2, cx_ini)                       # janelas de 3 candles [k-2, k] com k < cx_ini
    return (not bool(np.any(P.cx3[fim3]))) if len(fim3) else True, ib


def _avaliar_em(P: _Prep, t: int, completo: bool = True) -> dict | None:
    """Avalia o candle t (gatilho no fechamento/superação de t). Devolve None se nenhuma figura disparou."""
    if t < 61 or t >= P.n:
        return None
    figs = _detectar(P, t)
    disparadas = [f for f in figs if _disparou(P, t, f)]
    if not disparadas:
        return None
    disparadas.sort(key=lambda f: ORDEM_FIGURAS.index(f["tipo"]))
    return _checklist(P, t, disparadas, modo="gatilho", completo=completo)


def _checklist(P: _Prep, t: int, figs: list[dict], modo: str, completo: bool = True) -> dict:
    """Aplica os itens 1..56 na ordem. modo='gatilho' (rompeu em t) ou 'armando' (figura pronta para t+1,
    avaliada no fechamento de t)."""
    fig = figs[0]
    gat = modo == "gatilho"
    tf = t if gat else t + 1                                 # candle em que a linha vale
    a14 = P.atr[tf - 1]
    c, o, h, l = P.c, P.o, P.h, P.l
    d_t = pd.Timestamp(P.datas[t])
    it = _Itens()
    cx = fig.get("caixinha")
    linha = fig["linha_tf"]
    # preço de entrada: ação no fechamento; sem gap, ordem stop na superação da linha (abertura se já abriu acima)
    if gat:
        entrada = float(c[t]) if P.gap else float(max(o[t], linha + TICK))
    else:
        entrada = float(linha + TICK)                        # armando: nível que dispara
    preco_ref = float(c[t]) if (gat and P.gap) else entrada

    def fim(status_forcado=None):
        return _montar(P, t, fig, figs, it, entrada, a14, modo, status_forcado)

    def parar():
        return (not completo) and it.vetado()

    # ---------------- L ----------------
    cls = P.classe
    if cls == "acao":
        no_univ = P.ctx.universo is None or P.simbolo in P.ctx.universo
    elif cls == "etf":
        no_univ = P.simbolo in ETFS_SETOR
    elif cls == "commodity":
        no_univ = P.simbolo in COMMODITIES_RUDA
    elif cls == "indice":
        no_univ = P.simbolo in INDICES_RUDA
    else:
        no_univ = False
    it.add(1, no_univ)
    # B1: preço DA ÉPOCA (sem o ajuste de split futuro); sem tabela de splits -> None (não veta)
    it.add(2, (bool(c[t] * P.fator[t] >= 10) if P.fator is not None else None) if cls == "acao" else None,
           None if (cls != "acao" or P.fator is not None) else "sem tabela de splits: preço da época desconhecido")
    it.add(3, bool(P.vol_m20[t] * 5 >= 1_000_000) if (P.usa_volume and np.isfinite(P.vol_m20[t])) else None)
    it.add(4, P.simbolo.upper() not in LISTA_NEGRA)
    if parar():
        return fim()
    it.add(5, _item5(P, t) if P.usa_volume else None)
    fi, fp = P.fundos(tf - 1)
    it.add(6, bool(fp[-1] >= fp[-2]) if len(fp) >= 2 else None)
    it.add(7, bool(P.pavio20[t] <= PAVIO_P90_UNIVERSO) if np.isfinite(P.pavio20[t]) else None)
    if cls == "acao":
        porrada = False
        for e in P.earn[(P.earn > P.datas[max(0, t - 21)]) & (P.earn <= P.datas[t])]:
            k = int(np.searchsorted(P.datas, e))             # pregão da data do earnings (ou o seguinte)
            for kk in (k, k + 1):                            # [I] reação: no dia ou no pregão seguinte (sem horário)
                if t - 19 <= kk <= t and kk >= 1 and np.isfinite(P.atr[kk - 1]) \
                        and c[kk] - c[kk - 1] < -2 * P.atr[kk - 1]:
                    porrada = True
        it.add(8, not porrada)
    else:
        it.add(8, None)
    n_falhas = _fura_e_volta(P, t)
    it.add(9, n_falhas < FURA_VOLTA_MAX, None if n_falhas < FURA_VOLTA_MAX else
           "Ativo que fura e volta (%d rompimentos de figura voltaram ao pânico em %d pregões)"
           % (n_falhas, FURA_VOLTA_JANELA))
    if parar():
        return fim()
    # ---------------- C ----------------
    it.add(10, None, "posição por setor: decide a carteira (validacao.simular_carteira, 1 por setor)")
    it.add(11, None, "carteira: decide a carteira (máx. 4 posições, < 10 entradas no mês)")
    it.add(*_item12(P, t))
    it.add(*_item13(P, t))
    vespera_payroll = d_t.weekday() == 3 and _primeira_sexta(d_t + pd.Timedelta(days=1))
    prox = pd.Timestamp(_proximo_pregao(P.datas[t]))
    vespera_feriado = (prox - d_t).days >= 4
    it.add(14, not (vespera_payroll or vespera_feriado),
           None if not (vespera_payroll or vespera_feriado) else
           "Véspera de payroll/feriado — não abrir (%s)" % ("payroll" if vespera_payroll else "fim de semana prolongado"))
    if parar():
        return fim()
    # ---------------- F ----------------
    # B2/item 15: duas leituras que dividem a mesma caixinha-gatilho (caixona+caixinha × ltb+caixinha) são uma só
    leituras = {(f_["caixinha"]["ini"], f_["caixinha"]["n"]) if f_.get("caixinha") else ("fig", k_)
                for k_, f_ in enumerate(figs)}
    ambigua = len(leituras) > 1
    it.add(15, not ambigua, None if not ambigua else
           "Figura ambígua — 'não gosto' (%s)" % " × ".join(f_["tipo"] for f_ in figs), tipo=fig["tipo"])
    it.add(16, True, "Traçado por fechamento" + (" (caixa por corpos)" if cx else " (LT por pavio)"))
    it.add(17, True if cx else None, nc=cx["n"] if cx else 0)
    cxo = fig.get("caixona")
    pos_5050 = False
    if cxo:
        F_, T_ = cxo["fundo"], cxo["topo"]
        meio, q3 = F_ + 0.5 * (T_ - F_), F_ + 0.75 * (T_ - F_)
        pos_5050 = cx["fundo"] >= q3
        if cx["fundo"] >= q3:
            it.add(18, True)
        elif cx["fundo"] >= meio:
            it.add(18, True, "Caixinha no 50% da caixona")
        else:
            it.add(18, False)
    else:
        it.add(18, None)
    estrutura = _estrutura(P, tf, fig["ini"])
    if fig["tipo"] == "caixinha":
        # pré-registro: na caixinha pura de 3–15 candles não se exige pivô interno (a caixinha É a estrutura)
        it.add(19, None, "não se exige na caixinha pura: a caixinha é a estrutura de pré-rompimento")
    else:
        it.add(19, estrutura)
    if cx:
        primeira, _ = _primeira_caixinha(P, tf, cx["ini"])
        it.add(20, not primeira)
    else:
        it.add(20, None)
    if fig["tipo"] == "ltb+caixinha":
        lt = fig["lt"]
        it.add(21, _ltb_valida(lt))                 # B2: LTB inválida já saiu da leitura em _detectar
    else:
        it.add(21, None)
    tri_cedo = False
    if fig["tipo"] == "triangulo":
        tri = fig["tri"]
        simetrico_ok = True
        if tri["tipo_tri"] == "simetrico":
            r = abs(tri["su"]) / max(1e-12, abs(tri["sl"]))
            simetrico_ok = 0.7 <= r <= 1.3                 # [I] ±30%
        tri_cedo = tri["terco"] < 0.67                      # [I] 3.3.4
        if not simetrico_ok:
            it.add(22, False, "Assimétrico — 'deixa romper' (V15)")
        elif tri_cedo:
            it.add(22, False, "Rompimento antes do último terço — meia mão (C10)", decide=False)
        else:
            it.add(22, True, "Triângulo %s no último terço" % tri["tipo_tri"])
    else:
        it.add(22, None)
    if fig["tipo"] == "bandeira":
        b = fig["band"]
        if b["topo_historico"]:
            it.add(23, False, "Bandeira em topo — 'a gente não opera' (V16)")
        else:
            it.add(23, b["retracao"] <= 0.382, "Bandeira ≤ 38%% (retração %.0f%%)" % (100 * b["retracao"])
                   if b["retracao"] <= 0.382 else "Retração > 38%% — não é bandeira (%.0f%%)" % (100 * b["retracao"]))
    else:
        it.add(23, None)
    if parar():
        return fim()
    # ---------------- A ----------------
    i24 = _item5(P, t) if P.usa_volume else None
    it.add(24, i24)
    ini = fig["ini"]
    if P.usa_volume and ini >= 50:
        seca = bool(np.nanmean(P.v[ini:tf]) < np.nanmean(P.v[ini - 50:ini]))
        if gat:
            volta = bool(P.v[t] > P.vol_m20_ant[t])
            it.add(25, seca and volta, None if (seca and volta) else
                   "Volume sem padrão — demora mais a andar (%s)" % ("não secou" if not seca else "rompimento sem volume"))
        else:
            it.add(25, seca, "Volume secando na figura" if seca else "Volume não secou na figura")
    else:
        it.add(25, None)
    if fig["tipo"] == "ltb+caixinha":
        it.add(26, None, "Reversão por LTB: aceita média contra (A10 2:06:57)")
        i26 = None
    else:
        meio_fig = _meio_figura(fig, tf)
        alinhadas = bool(P.e5[t] > P.e10[t] > P.e20[t])
        m50_ok = bool(np.isfinite(P.m50[t]) and P.m50[t] <= meio_fig and P.m50[t] >= P.m50[t - 1])
        i26 = alinhadas and m50_ok
        it.add(26, i26)
    i27 = bool(P.atr5[tf - 1] < P.atr20[tf - 1]) if np.isfinite(P.atr20[tf - 1]) else None
    it.add(27, i27)
    segurou = _segurou(P, tf, cxo) if cxo else False
    pico = bool(np.any(P.v[ini:tf] > 2 * P.vol_m20_ant[ini:tf])) if P.usa_volume else False
    i28 = bool(estrutura and segurou and i24 and pico and i26)
    it.add(28, i28, None if i28 else "Sem pivô de pré-rompimento completo (estrutura=%s, segurou 50/75=%s, OBV=%s, "
           "pico de volume=%s, médias=%s)" % (estrutura, segurou, i24, pico, i26))
    # ---------------- G ----------------
    if gat:
        it.add(29, True, "Rompeu por fechamento" if P.gap else "Superou a máxima")
        if P.gap:
            amp = h[t] - l[t]
            cheio = bool(amp > 0 and abs(c[t] - o[t]) >= 0.5 * amp and c[t] > o[t] and c[t] >= l[t] + 2 / 3 * amp)
            it.add(30, cheio)
            # pré-registro: veta só "abriu fora e fechou dentro" (A16 2:11:08) ou fechou "no centavo";
            # abrir fora e fechar fora não é veto
            abriu_fora_fechou_dentro = bool(o[t] > linha and c[t] <= linha)
            sem_duvida = bool(not abriu_fora_fechou_dentro and c[t] - linha >= TICK)
            it.add(31, sem_duvida)
            it.add(32, bool(l[t] <= P.e5[t] <= h[t]))
        else:
            for n in (30, 31, 32):
                it.add(n, None, "não se aplica: entrada intradiária na superação (sem gap)")
    else:
        it.add(29, None, "Armando: fechar acima de %.2f dispara" % linha if P.gap else
               "Armando: superar %.2f dispara" % linha)
        for n in (30, 31, 32):
            it.add(n, None, "avaliado no candle do rompimento")
    if parar():
        return fim()
    # ---------------- V ----------------
    it.add(33, bool(preco_ref <= 1.10 * P.m50[t]) if np.isfinite(P.m50[t]) else None)
    seg = 0
    k = tf - 1
    while k >= 1 and c[k] > c[k - 1] and seg < 10:
        seg += 1
        k -= 1
    it.add(34, seg < 5, None if seg < 5 else "Rompimento cansado — o pullback é regra (%d altas seguidas)" % seg)
    if cxo:
        it.add(35, _montou_pivo(P, tf, cxo))
    else:
        it.add(35, None)
    if cls == "acao":
        fut = P.earn[P.earn >= P.datas[t].astype("datetime64[D]")]
        dist = _pregoes_ate(P.datas[t], fut[0]) if len(fut) else 999
        # gatilho: entra no fechamento de t -> earnings em t, t+1 ou t+2 veta; armando: conta a partir de t+1
        lim = 2 if gat else 3
        it.add(36, dist > lim, None if dist > lim else "Earnings em ≤ 2 dias — não monta posição (%s)" %
               pd.Timestamp(fut[0]).date())
    else:
        it.add(36, None)
    # stops (item 43) antes do espaço (item 37 usa o pânico)
    panico, tela, est = _stops(P, t, fig, entrada, a14, gat)
    travas = _travas(P, t, entrada)
    alvo_1 = travas[0][0] if travas else None
    if panico is not None and entrada > panico:
        R = entrada - panico
        esp = (alvo_1 - entrada) / R if alvo_1 is not None else np.inf
        nome = travas[0][1] if travas else "—"
        it.add(37, bool(esp >= 1.0), trava="%s (%.2f; %.1fR)" % (nome, alvo_1, esp) if alvo_1 else "—")
    else:
        esp = None
        it.add(37, None, "pânico não definido antes do candle de ignição")
    if P.usa_volume:
        ob = P.obv
        a_favor = bool(ob[t] >= ob[t - 5])
        # [I] "fundo mais baixo no OBV": OBV medido nos fundos de preço (ZigZag de fechamentos) da figura;
        # o OBV no último fundo abaixo do OBV no fundo anterior = fundo mais baixo no OBV
        fz, _ = P.fundos(tf - 1)
        fz = fz[(fz >= ini) & (fz <= tf - 1)]
        sem_fundo_baixo = bool(ob[fz[-1]] >= ob[fz[-2]]) if len(fz) >= 2 else True
        it.add(38, a_favor and sem_fundo_baixo, None if a_favor and sem_fundo_baixo else
               "OBV contra — 'não opere contra o dinheiro' (%s)" % ("caindo em 5 pregões" if not a_favor
                                                                     else "fundo mais baixo no OBV na figura"))
    else:
        it.add(38, None)
    if gat and P.gap:
        it.add(39, bool(h[t] - l[t] <= 3 * a14))
    else:
        it.add(39, None, "range do candle de rompimento só é conhecido no fechamento" if not gat else
               "não se aplica: entrada intradiária na superação (sem gap)")
    it.add(40, not _purgatorio(P, t, fig["ini"], entrada, a14))
    if gat and not P.gap:
        abriu_acima = bool(o[t] > linha)
        abriu_alvo = bool(alvo_1 is not None and o[t] >= alvo_1)
        it.add(41, not (abriu_acima or abriu_alvo), None if not (abriu_acima or abriu_alvo) else
               "Abriu com gap acima — 'esquece, perdi'" + (" (abriu na trava)" if abriu_alvo else ""))
    else:
        it.add(41, None, "não se aplica: entrada no fechamento" if P.gap else "avaliado na abertura do gatilho")
    f = P.falhas
    # pré-registro: só conta falha "em cima" = nível rompido acima da linha atual da figura (A23 2:19:15)
    falhou = int(np.sum((f[:, 0] >= t - 19) & (f[:, 0] < t) & (f[:, 1] <= t) & (P.falhas_nivel > linha))) \
        if len(f) else 0
    it.add(42, falhou == 0, "Não falhou em cima nos últimos 20 pregões" if falhou == 0 else None)
    # ---------------- S ----------------
    if panico is not None:
        it.add(43, True, preco="%.2f" % panico)
    else:
        it.add(43, None, "pânico definido no candle de ignição")
    it.add(44, True if tela is not None else None, preco="%.2f" % tela if tela is not None else "—")
    if panico is not None:
        longe = (entrada - panico) > 3 * a14
        it.add(45, not longe)
    else:
        it.add(45, None)
    it.add(46, None, "condução: abriu abaixo do pânico -> zera na abertura (simulação)")
    # ---------------- M ----------------
    cheia = bool(i28 or (pos_5050 and i24 and i26))
    motivos = []
    if i24 is False:
        motivos.append("OBV não adiantado")
    if tri_cedo:
        motivos.append("triângulo antes do último terço")
    alvo_fig = _alvo_figura(P, fig, tf)
    n_travas = sum(1 for v, _ in travas if alvo_fig is not None and entrada < v < alvo_fig)
    if n_travas >= 2:
        motivos.append("%d travas até o alvo" % n_travas)
    if cheia and motivos:
        cheia = False
    it.add(47, cheia)
    it.add(48, not motivos, ("Meia mão: " + "; ".join(motivos)) if motivos else
           "Sem motivo de rebaixa (IFR/MACD × OBV não mecanizado)")
    risco_pct = 0.02 if cheia else 0.01
    if P.ctx.conta and tela is not None and panico is not None and entrada > tela:
        conta = P.ctx.conta
        qtd = int(np.floor(risco_pct * conta / (entrada - tela)))
        reduzido = qtd * (entrada - panico) > 0.03 * conta
        if reduzido:
            qtd = int(np.floor(0.03 * conta / (entrada - panico)))
        it.add(49, not reduzido, None if not reduzido else "Risco de pânico > 3%% — reduzido (qtd %d)" % qtd,
               qtd=qtd, risco="%.2f" % (qtd * (entrada - tela)))
    else:
        it.add(49, None, "sem saldo informado (contexto.conta)")
    # ---------------- T / K / PB ----------------
    if panico is not None:
        it.add(50, True, preco="%.2f" % (entrada + (entrada - panico)))
    else:
        it.add(50, None)
    it.add(51, None, "condução: fechamento < EMA5 depois do 1:1 -> sai (simulação)")
    it.add(52, None, "condução: sai no pregão antes do earnings (simulação)")
    it.add(53, None, "condução: alertas de exaustão/IFR 80/OBV virou — discricionários, não simulados")
    it.add(54, None, "condução: piramidação não simulada")
    it.add(55, None, "conta: estado da curva decide a mão na carteira")
    it.add(*_item56(P, t))
    out = fim()
    out.update({"stop_panico": panico, "stop_tela": tela, "stop_estrutura": est, "alvo_1": alvo_1,
                "trava_1": travas[0][1] if travas else None, "alvo_figura": alvo_fig,
                "espaco_r": (None if esp is None or not np.isfinite(esp) else float(esp)),
                "mao": "cheia" if cheia else "meia", "risco_pct": risco_pct, "n_travas_ate_alvo": n_travas})
    return out


def _montar(P, t, fig, figs, it, entrada, a14, modo, status_forcado=None):
    vetado = it.vetado()
    if modo == "gatilho":
        status = "descartado" if vetado else "entrar"
    else:
        status = "observar" if vetado else "armando"
    if status_forcado:
        status = status_forcado
    return {
        "status": status, "simbolo": P.simbolo, "classe_ativo": P.classe, "date": pd.Timestamp(P.datas[t]), "t": int(t),
        "figura": _figura_publica(P, fig, t if modo == "gatilho" else t + 1),
        "figuras_vistas": [f_["tipo"] for f_ in figs],
        "entrada": float(entrada), "atr14": float(a14),
        "stop_panico": None, "stop_tela": None, "stop_estrutura": None, "alvo_1": None, "trava_1": None,
        "alvo_figura": None, "espaco_r": None, "mao": None, "risco_pct": None,
        "vetos": [i["texto"] for i in it.lista if i["decide"] and i["passou"] is False],
        "itens": it.lista,
    }


def _figura_publica(P, fig, tf) -> dict:
    out = {"tipo": fig["tipo"], "linha": float(fig["linha_tf"]), "inicio": pd.Timestamp(P.datas[fig["ini"]])}
    if fig.get("caixinha"):
        cx = fig["caixinha"]
        out["caixinha"] = {"topo": cx["topo"], "fundo": cx["fundo"], "n": cx["n"],
                           "inicio": pd.Timestamp(P.datas[cx["ini"]])}
    if fig.get("caixona"):
        cxo = fig["caixona"]
        out["topo"], out["fundo"] = cxo["topo"], cxo["fundo"]
        out["caixona"] = {"topo": cxo["topo"], "fundo": cxo["fundo"], "n": cxo["n"]}
    elif fig.get("caixinha"):
        out["topo"], out["fundo"] = fig["caixinha"]["topo"], fig["caixinha"]["fundo"]
    if fig.get("lt"):
        lt = fig["lt"]
        out["lt"] = {"inicio": pd.Timestamp(P.datas[lt["ini"]]), "preco_inicio": lt["p1"],
                     "inclinacao": lt["inclinacao"], "nivel": float(lt["linha"](tf)), "toques": lt["toques"]}
    if fig.get("tri"):
        tri = fig["tri"]
        out.update({"subtipo": tri["tipo_tri"], "terco": tri["terco"], "topo": float(tri["topo_ant"]),
                    "fundo": float(tri["lo"](tf - 1))})
        out["lt"] = {"nivel": float(fig["linha_tf"]), "inclinacao": tri["su"]}
    if fig.get("band"):
        b = fig["band"]
        out.update({"subtipo": b["tipo_band"], "topo": b["mastro_topo"], "fundo": b["correcao_min"],
                    "mastro_base": b["mastro_base"], "retracao": b["retracao"]})
        out["lt"] = {"nivel": float(fig["linha_tf"])}
    return out


def _meio_figura(fig, tf) -> float:
    """Base/50% da figura para o item 26 ('SMA50 abaixo da base (ou do 50%)')."""
    if fig.get("caixona"):
        c = fig["caixona"]
        return c["fundo"] + 0.5 * (c["topo"] - c["fundo"])
    if fig["tipo"] == "triangulo":
        return 0.5 * (fig["linha_tf"] + float(fig["tri"]["lo"](tf)))
    if fig["tipo"] == "bandeira":
        return 0.5 * (fig["linha_tf"] + fig["band"]["correcao_min"])
    cx = fig["caixinha"]
    return cx["fundo"] + 0.5 * (cx["topo"] - cx["fundo"])


def _segurou(P: _Prep, tf: int, cxo: dict) -> bool:
    """4.6 / 3.1.6 [I]: ≥ 1 fechamento tocando a faixa 50–75% da caixona sem fechar abaixo do 50% depois."""
    F_, T_ = cxo["fundo"], cxo["topo"]
    meio, q3 = F_ + 0.5 * (T_ - F_), F_ + 0.75 * (T_ - F_)
    cc = P.c[cxo["ini"]:tf]
    toque = np.flatnonzero((cc >= meio) & (cc <= q3))
    for k in toque:                                         # algum toque depois do qual nunca fechou abaixo do 50%
        if not np.any(cc[k:] < meio):
            return True
    return False


def _montou_pivo(P: _Prep, tf: int, cxo: dict) -> bool | None:
    """Item 35 [I]: há ≥ 1 fundo no ZigZag (fechamentos, confirmado até tf-1) DEPOIS do último toque no 75% e
    antes do rompimento. 'Toque no 75%' = último fechamento ≤ 50 do 50 da caixona."""
    F_, T_ = cxo["fundo"], cxo["topo"]
    q3 = F_ + 0.75 * (T_ - F_)
    cc = P.c[cxo["ini"]:tf]
    toque = np.flatnonzero(cc <= q3)
    if len(toque) == 0:
        return None
    k = cxo["ini"] + int(toque[-1])
    fi, _ = P.fundos(tf - 1)
    return bool(np.any((fi > k) & (fi <= tf - 1)))


def _purgatorio(P: _Prep, t: int, ini: int, entrada: float, a14: float) -> bool:
    """Item 40 [I]: a entrada cai entre ≥ 2 topos antigos por fechamento (anteriores à figura) da mesma região
    que diferem > 1 ATR entre si (faixa sem linha única). [I] 'mesma região' = até 2 ATR da entrada (a régua da
    travessia em 1–2 candles do item 17)."""
    ti, tp = P.topos_relevantes(t - 1)
    m = (ti < ini) & (ti >= t - PARAMETROS_HERDADOS["travas_lookback"]) & (np.abs(tp - entrada) <= 2 * a14)
    z = tp[m]
    if len(z) < 2:
        return False
    return bool(z.max() - z.min() > a14 and z.min() < entrada < z.max())


def _stops(P: _Prep, t: int, fig: dict, entrada: float, a14: float, gat: bool):
    """Item 43: pânico = max(base + 50% da caixinha; mínima do candle de ignição) − 0,1 ATR, nunca na outra ponta.
    Item 44: tela = fechamento < mínima do candle de entrada ou < 50% da caixinha (o que vier primeiro = o mais alto).
    Sem caixinha (triângulo, bandeira), o único lugar do 7.3 é o candle de ignição.
    Também devolve o stop de ESTRUTURA (gestão 'estrutura'): fundo da caixinha / da figura − 0,1 ATR."""
    cx = fig.get("caixinha")
    esp = 0.1 * a14                                         # [I] espacinho
    mid = cx["fundo"] + 0.5 * (cx["topo"] - cx["fundo"]) if cx else None
    if cx:
        est = cx["fundo"] - esp
    elif fig["tipo"] == "triangulo":
        est = min(float(fig["tri"]["lo"](t if gat else t + 1)), float(np.min(P.l[max(fig["ini"], t - 10):t + (0 if gat else 1)]))) - esp
    else:
        est = fig["band"]["correcao_min"] - esp
    if not gat:
        # antes do rompimento o candle de ignição não existe: pânico previsto pelo 50% da caixinha (o mais longe)
        panico = (mid - esp) if cx else None
        if panico is not None and panico <= cx["fundo"]:
            panico = mid
        tela = mid if cx else None
        return panico, tela, float(est)
    ign = float(P.l[t])
    ref = max(mid, ign) if cx else ign
    panico = ref - esp
    if cx and panico <= cx["fundo"]:
        panico = ref                                          # 7.5: nunca na outra ponta da caixinha
    tela = max(ign, mid) if cx else ign
    panico = min(panico, entrada - 1e-9)
    return float(panico), float(tela), float(min(est, panico))


def _alvo_figura(P: _Prep, fig: dict, tf: int) -> float | None:
    """Projeção de 100% da figura a partir da linha rompida (9.4: Fibo de 3 pontas 100%; bandeira a partir da
    mínima da correção)."""
    lin = fig["linha_tf"]
    if fig.get("caixona"):
        c = fig["caixona"]
        return float(max(c["topo"], lin) + (c["topo"] - c["fundo"]))
    if fig["tipo"] == "ltb+caixinha":
        lt = fig["lt"]
        return float(lin + (lt["p1"] - np.min(P.l[lt["ini"]:tf])))
    if fig["tipo"] == "caixinha":
        cx = fig["caixinha"]
        return float(lin + (cx["topo"] - cx["fundo"]))
    if fig["tipo"] == "triangulo":
        tri = fig["tri"]
        return float(lin + (tri["topo_ant"] - tri["minimo"]))
    b = fig["band"]
    return float(b["correcao_min"] + (b["mastro_topo"] - b["mastro_base"]))


def _item12(P: _Prep, t: int):
    etf_sym = P.ctx.setor_etf.get(P.simbolo) if P.classe == "acao" else None
    etf = P.ctx.etfs.get(etf_sym) if etf_sym else None
    if etf is None or etf.empty:
        return (12, None, "sem ETF de setor")
    e = etf.loc[:pd.Timestamp(P.datas[t])]
    if len(e) < 60:
        return (12, None, "ETF do setor sem histórico")
    c = e["close"]
    rompe = (c > c.rolling(20).max().shift(1)).iloc[-10:].any()     # [I] janela do item 5
    esticado = bool(c.iloc[-1] > 1.10 * c.rolling(50).mean().iloc[-1])
    if not rompe:
        return (12, None, "Setor (%s) sem rompimento recente" % etf_sym)
    if esticado:
        return (12, False, "Setor esticado — esperar pullback (%s, alerta)" % etf_sym)
    acao_nao_foi = not bool(P.preco_rompe[max(0, t - 9):t].any())
    return (12, True, "Setor rompendo (%s); ação %s" % (etf_sym, "ainda não foi" if acao_nao_foi else "já foi junto"))


def _item13(P: _Prep, t: int):
    spx = P.ctx.spx
    if spx is None or spx.empty:
        return (13, None, "sem SPX no contexto")
    s = spx.loc[:pd.Timestamp(P.datas[t]), "close"]
    if len(s) < 40:
        return (13, None, "SPX sem histórico")
    lado = np.sign(s - ema(s, 20)).iloc[-11:].to_numpy()
    cruz = int(np.sum(lado[1:] * lado[:-1] < 0))
    return (13, cruz < 3, None if cruz < 3 else "Mercado confuso — decisão sua (Rudá: 'Tô fora') (%d cruzamentos)" % cruz)


def _item56(P: _Prep, t: int):
    """Saída de pullback (lista paralela): só informação aqui; não decide a entrada do rompimento.
    [I] tendência: fechamento > SMA50, SMA50 subindo em 20 pregões, último fundo > anterior; IFR 38–45; divergência
    oculta entre 2 fundos do ZigZag a 5–40 candles (2º mais alto no preço, mais baixo no IFR)."""
    c = P.c
    if t < 70 or not np.isfinite(P.m50[t]) or not np.isfinite(P.ifr[t]):
        return (56, None, "sem histórico")
    fi, fp = P.fundos(t - 1)
    tend = bool(c[t] > P.m50[t] and P.m50[t] > P.m50[t - 20] and len(fp) >= 2 and fp[-1] > fp[-2])
    ifr40 = bool(38 <= P.ifr[t] <= 45)
    div = False
    if len(fi) >= 2 and 5 <= fi[-1] - fi[-2] <= 40:
        div = bool(fp[-1] > fp[-2] and P.ifr[fi[-1]] < P.ifr[fi[-2]])
    ok = tend and ifr40 and div
    return (56, ok, ("Saída de pullback armada — ordem em %.2f (stop %.2f)" % (P.h[t] + TICK, P.l[t])) if ok
            else "Sem tendência/IFR fora do 40/sem divergência")


# ----------------------------------------------------------------------------------------------------------------
# API pública
# ----------------------------------------------------------------------------------------------------------------
def preparar(df: pd.DataFrame, simbolo: str, classe_ativo: str, contexto: Contexto) -> _Prep:
    return _Prep(df, simbolo, classe_ativo, contexto)


def avaliar(df: pd.DataFrame, simbolo: str, classe_ativo: str, t, contexto: Contexto,
            completo: bool = True) -> dict | None:
    """Avalia o candle t (índice inteiro ou data) pelo checklist da seção 13.

    Só usa df até t (o DataFrame é cortado em t antes de qualquer cálculo). Devolve:
      - status 'entrar' | 'descartado' se alguma figura disparou o gatilho em t;
      - status 'armando' | 'observar' se não disparou mas há figura pronta com o preço abaixo da linha a menos de
        1 ATR (armando = nada vetado do que já se sabe; observar = há veto/falha);
      - None se não há figura.
    """
    if not isinstance(t, (int, np.integer)):
        t = int(df.index.get_loc(pd.Timestamp(t)))
    P = _Prep(df.iloc[:t + 1], simbolo, classe_ativo, contexto)
    r = _avaliar_em(P, t, completo=completo)
    if r is not None:
        return r
    return _armando_em(P, t)


def _armando_em(P: _Prep, t: int) -> dict | None:
    if t < 60:
        return None
    figs = [f for f in _detectar(P, t + 1) if f["linha_tf"] >= _ref_preco(P, t)]
    a14 = P.atr[t]
    figs = [f for f in figs if f["linha_tf"] - P.c[t] <= 1.0 * a14]
    if not figs:
        return None
    figs.sort(key=lambda f: ORDEM_FIGURAS.index(f["tipo"]))
    return _checklist(P, t, figs, modo="armando")


def _ref_preco(P: _Prep, t: int) -> float:
    return float(P.c[t]) if P.gap else float(P.h[t])


def armando(df: pd.DataFrame, simbolo: str, classe_ativo: str, contexto: Contexto, t=None) -> dict | None:
    """O que está a um candle do gatilho no candle t (padrão: o último): figura pronta + itens 24–28, preço abaixo
    da linha a menos de 1 ATR. Status 'armando' (nada vetado) ou 'observar' (há veto já conhecido)."""
    if t is None:
        t = len(df) - 1
    elif not isinstance(t, (int, np.integer)):
        t = int(df.index.get_loc(pd.Timestamp(t)))
    P = _Prep(df.iloc[:t + 1], simbolo, classe_ativo, contexto)
    return _armando_em(P, t)


def _prefiltro(P: _Prep, t0: int, so_candidatos: bool) -> np.ndarray:
    """Candles que PODEM disparar 'entrar' (condições necessárias e baratas, vetorizadas)."""
    idx = np.arange(max(61, t0), P.n)
    c, o, h, l = P.c, P.o, P.h, P.l
    if P.gap:
        amp = h - l
        # item 29 + 30: fechou acima do fechamento da véspera menos 1 ATR (linha descendente) e candle cheio
        ok = (c > o) & (amp > 0) & (c - o >= 0.5 * amp) & (c >= l + 2 / 3 * amp)
    else:
        ok = np.r_[False, h[1:] > h[:-1] - P.atr[:-1]]
    if so_candidatos:
        with np.errstate(invalid="ignore"):
            if P.classe == "acao" and P.fator is not None:
                ok &= c * P.fator >= 10                                           # item 2 (preço da época, B1)
            if 33 not in REBAIXADOS:                                              # 16/12: rebaixado não pré-filtra
                ok &= ~(c > 1.10 * P.m50)                                         # item 33 (NaN passa)
        if P.usa_volume and 5 not in REBAIXADOS:                                 # 16/12: rebaixado não pré-filtra
            cnt = P._cnt_bom
            a = np.maximum.reduce([np.arange(P.n) - 9, np.r_[-1, P._ult_preco_rompe[:-1]] + 1, np.zeros(P.n, int)])
            antes = np.where(a > 0, cnt[np.maximum(a - 1, 0)], 0)
            ok &= (cnt - antes) > 0                                               # item 5
    return idx[ok[idx]]


def varrer(df: pd.DataFrame, simbolo: str, classe_ativo: str, desde, contexto: Contexto,
           so_candidatos: bool = True, completo: bool = False) -> pd.DataFrame:
    """Aplica `avaliar` a cada candle desde `desde`, sem olhar o futuro.

    Os indicadores e pivôs são calculados uma vez na série inteira, mas são causais e cada avaliação usa só
    índices ≤ t e pivôs confirmados até t-1 (tests/test_screener.py confere com a série cortada em t).
    so_candidatos=True pula candles que não podem dar 'entrar' por itens baratos (2, 5, 29/30, 33).
    Ação: o pré-filtro do item 30 exige c > o; com o item 31 do pré-registro (abrir fora e fechar fora não veta)
    isso continua necessário, porque o item 30 exige candle de alta.
    completo=False para no primeiro item que veta (mais rápido); True avalia os 56 itens sempre."""
    if len(df) < 80:
        return pd.DataFrame()
    P = _Prep(df, simbolo, classe_ativo, contexto)
    t0 = 0 if desde is None else int(np.searchsorted(P.datas, np.datetime64(pd.Timestamp(desde))))
    out = []
    for t in _prefiltro(P, t0, so_candidatos):
        r = _avaliar_em(P, int(t), completo=completo)
        if r is not None:
            out.append(r)
    return pd.DataFrame(out)
