"""Backtest fiel do caixote e o rótulo do Modelo Resultado (triple barrier em R).

Regras de saída (aulas / apostila do Rudá):
  - stop técnico (do sinal). Se o dia abre abaixo do stop (gap), sai na abertura.
  - alvo = projeção de 100% da altura da caixa a partir do topo (alvo 100%).
  - invalidação: fechamento de volta dentro da congestão -> saída no fechamento.
  - limite de tempo (horizonte) -> sai no fechamento do último dia.
Se stop e alvo cabem no mesmo candle, conta stop (conservador).
Custos: % por lado sobre o preço (spread/comissão), descontado do resultado em R.

Entrada: fechamento do dia do rompimento (aproxima a entrada das 15:55 de NY).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ParamsSaida:
    horizonte: int = 60          # candles
    alvo_mult: float = 1.0       # 100% da altura da caixa
    # 11/12: era True = fechou abaixo do topo, saía (um stop de tela escondido no topo da caixa).
    # Tirava ~40% dos trades no reteste normal. O Rudá sai pelo stop (pânico), não pelo reteste.
    invalidacao: bool = False
    custo_pct: float = 0.0005    # por lado (ações ~0,05%; ajustar por classe)


def resultado(df: pd.DataFrame, t: int, entrada: float, stop: float, topo: float, fundo: float,
              p: ParamsSaida = ParamsSaida()) -> dict:
    risco = entrada - stop
    if not (risco > 0):
        return {"tipo_saida": "sem_risco", "r": np.nan}
    alvo = topo + (topo - fundo) * p.alvo_mult
    if alvo <= entrada:
        # o próprio candle de rompimento já passou do alvo de 100%: rompimento esticado, o Rudá não entra
        return {"tipo_saida": "esticado_alem_do_alvo", "r": np.nan, "alvo": float(alvo)}
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    mfe = mae = 0.0
    saida, tipo, dias = None, "tempo", 0
    fim = min(len(df) - 1, t + p.horizonte)
    for i in range(t + 1, fim + 1):
        dias = i - t
        if o[i] <= stop:
            saida, tipo = o[i], "stop_gap"
        elif l[i] <= stop:
            saida, tipo = stop, "stop"
        elif o[i] >= alvo:
            saida, tipo = o[i], "alvo"
        elif h[i] >= alvo:
            saida, tipo = alvo, "alvo"
        mfe = max(mfe, (min(h[i], alvo) - entrada) / risco)
        mae = min(mae, (max(l[i], stop) - entrada) / risco)
        if saida is not None:
            break
        if p.invalidacao and c[i] < topo:
            saida, tipo = c[i], "invalidou"
            break
    if saida is None:
        if fim <= t:
            return {"tipo_saida": "sem_futuro", "r": np.nan}
        saida = c[fim]
        if fim < t + p.horizonte:
            tipo = "em_aberto"   # o histórico acabou antes do horizonte
    r_bruto = (saida - entrada) / risco
    custo_r = (entrada + saida) * p.custo_pct / risco
    return {"tipo_saida": tipo, "saida": float(saida), "dias": dias, "alvo": float(alvo),
            "r_bruto": float(r_bruto), "r": float(r_bruto - custo_r), "mfe_r": float(mfe), "mae_r": float(mae)}


def resumo(trades: pd.DataFrame, por: str | list[str] = "classe_trade") -> pd.DataFrame:
    """Expectativa, acerto, payoff e fator de lucro por grupo (só trades fechados)."""
    t = trades[trades["r"].notna() & (trades["tipo_saida"] != "em_aberto")]

    def stats(g: pd.DataFrame) -> pd.Series:
        r = g["r"]
        ganhos, perdas = r[r > 0], r[r <= 0]
        return pd.Series({
            "trades": len(r), "acerto": (r > 0).mean(), "expectativa_r": r.mean(),
            "mediana_r": r.median(), "payoff": ganhos.mean() / -perdas.mean() if len(perdas) and perdas.mean() < 0 else np.nan,
            "fator_lucro": ganhos.sum() / -perdas.sum() if perdas.sum() < 0 else np.nan,
            "pior_r": r.min(), "melhor_r": r.max(), "dias_medio": g["dias"].mean(),
        })
    return t.groupby(por).apply(stats, include_groups=False)


def monte_carlo(r: np.ndarray, risco_pct: float, trades_por_ano: int, anos: int = 1,
                caminhos: int = 5000, semente: int = 7) -> dict:
    """Sorteia sequências de trades (com reposição) e mede retorno e pior queda (drawdown).
    Serve para DIMENSIONAR o risco: com essa expectativa e esse % por trade, quão fundo
    a conta pode cair num ano ruim?"""
    r = np.asarray(r, dtype=float)
    r = r[np.isfinite(r)]
    if r.size < 20:
        return {}
    rng = np.random.default_rng(semente)
    n = trades_por_ano * anos
    amostra = rng.choice(r, size=(caminhos, n), replace=True)
    curva = np.cumprod(1 + amostra * risco_pct, axis=1)
    pico = np.maximum.accumulate(np.concatenate([np.ones((caminhos, 1)), curva], axis=1), axis=1)[:, 1:]
    dd = (curva / pico - 1).min(axis=1)
    ret = curva[:, -1] - 1
    # pior sequência de perdas seguidas
    perdas = amostra <= 0
    seq = np.zeros(caminhos, dtype=int)
    atual = np.zeros(caminhos, dtype=int)
    for j in range(n):
        atual = np.where(perdas[:, j], atual + 1, 0)
        seq = np.maximum(seq, atual)
    q = lambda x, p: float(np.percentile(x, p))  # noqa: E731
    return {"risco_pct": risco_pct, "trades_por_ano": trades_por_ano,
            "retorno_mediano": q(ret, 50), "retorno_p5": q(ret, 5), "retorno_p95": q(ret, 95),
            "dd_mediano": q(dd, 50), "dd_p95": q(dd, 5), "prob_perder_ano": float((ret < 0).mean()),
            "seq_perdas_p95": q(seq, 95)}


# ---------------------------------------------------------------------------
# Gestão do Rudá (regras das aulas, aba Aulas > "Para o sistema"):
#  - sem parciais ("parcial reduz muito o resultado": 62 x 97 x 160 no mesmo trade);
#  - invalidação: fechou de volta dentro da caixa antes do trade andar = sai;
#  - stop no 0x0 é obrigatório quando o trade paga 3:1;
#  - trailing só depois que o movimento começa, pelos pivôs (fundos confirmados) e
#    o stop só se move em área positiva;
#  - limite de devolução: de 6:1 aceita sair no 4:1 (devolve no máximo 1/3 do ganho);
#  - saída por estagnação (o Rudá não deu número: premissa de 15 candles sem máxima nova abaixo de 1R);
#  - piramidação: +50% da mão no rompimento de cada nova caixinha, só se o novo preço médio
#    permite stop no 0x0 (nunca transformar trade positivo em negativo); no máximo 2 adições.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ParamsGestao:
    horizonte: int = 250
    zero_a_zero_r: float = 3.0
    devolucao_max: float = 1 / 3
    devolucao_a_partir_r: float = 3.0
    estagnacao_candles: int = 15
    estagnacao_abaixo_r: float = 1.0
    piramidar: bool = False
    adicao: float = 0.5
    max_adicoes: int = 2
    caixinha_min: int = 3
    caixinha_max: int = 10
    caixinha_altura_atr: float = 1.5
    custo_pct: float = 0.0005


def gestao(df: pd.DataFrame, t: int, entrada: float, stop: float, topo: float,
           fundos_pivo: np.ndarray, conf_pivo: np.ndarray, p: ParamsGestao = ParamsGestao()) -> dict:
    """Conduz o trade dia a dia como o Rudá. fundos_pivo/conf_pivo: preço e índice de confirmação
    dos fundos de pivô (zigzag), para o trailing não olhar o futuro."""
    r0 = entrada - stop
    if not (r0 > 0):
        return {"g_tipo": "sem_risco", "g_r": np.nan}
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    atr = df["atr14"].to_numpy()
    corpo_a = np.maximum(o, c)
    corpo_b = np.minimum(o, c)
    unidades = [(entrada, 1.0)]
    stp, pico, dia_pico, movido, adicoes = stop, entrada, t, False, 0
    fim = min(len(df) - 1, t + p.horizonte)
    saida, tipo, dias = None, "tempo", 0
    for i in range(t + 1, fim + 1):
        dias = i - t
        if o[i] <= stp:
            saida, tipo = o[i], "stop_gap"
        elif l[i] <= stp:
            saida, tipo = stp, ("stop" if not movido else "trailing")
        if saida is not None:
            break
        if h[i] > pico:
            pico, dia_pico = h[i], i
        ganho_pico_r = (pico - entrada) / r0
        # invalidação (antes de proteger): fechou de volta dentro da caixa
        if not movido and c[i] < topo:
            saida, tipo = c[i], "invalidou"
            break
        # estagnação
        if i - dia_pico >= p.estagnacao_candles and (c[i] - entrada) / r0 < p.estagnacao_abaixo_r:
            saida, tipo = c[i], "estagnou"
            break
        novo = stp
        if ganho_pico_r >= p.zero_a_zero_r:
            novo = max(novo, entrada)                                   # 0x0 obrigatório no 3:1
            novo = max(novo, entrada + (pico - entrada) * (1 - p.devolucao_max))  # devolve no máx 1/3
        if novo >= entrada or movido:
            # trailing pelo último fundo de pivô já confirmado (só em área positiva)
            ok = conf_pivo < i
            if ok.any():
                ultimo = fundos_pivo[ok][-1]
                if ultimo > max(novo, entrada) and ultimo < c[i]:
                    novo = ultimo
        if novo > stp:
            stp, movido = novo, movido or novo >= entrada
        # piramidação: rompimento de nova caixinha, com stop da posição toda no 0x0 ou acima
        if p.piramidar and movido and adicoes < p.max_adicoes and i - t > p.caixinha_min:
            for n in range(p.caixinha_min, p.caixinha_max + 1):
                if i - n <= t:
                    break
                cx_a, cx_b = corpo_a[i - n:i].max(), corpo_b[i - n:i].min()
                if cx_a - cx_b > p.caixinha_altura_atr * atr[i - 1]:
                    break
                if c[i] > cx_a + 0.1 * atr[i - 1] and c[i - 1] <= cx_a:
                    novas = unidades + [(c[i], p.adicao)]
                    qtd = sum(q for _, q in novas)
                    medio = sum(px * q for px, q in novas) / qtd
                    novo_stop = max(stp, cx_b)
                    if novo_stop >= medio:   # posição inteira protegida no 0x0
                        unidades, stp, adicoes = novas, novo_stop, adicoes + 1
                    break
    if saida is None:
        saida = c[fim]
        if fim < t + p.horizonte:
            tipo = "em_aberto"
    bruto = sum((saida - px) * q for px, q in unidades) / r0
    custo = sum((px + saida) * q for px, q in unidades) * p.custo_pct / r0
    return {"g_tipo": tipo, "g_r": float(bruto - custo), "g_dias": dias, "g_pico_r": float((pico - entrada) / r0),
            "g_adicoes": adicoes}


# ---------------------------------------------------------------------------
# Gestão v2 — STOP EM DUAS CAMADAS, como o Rudá descreve (Aulas 08, 10, 24, 26, 27):
#  - stop de PÂNICO (intraday, ordem na corretora): na estrutura, mais abaixo
#    (caixote: 50% da caixa; LTB: o fundo mais alto), no máximo a 2R ("o dobro do normal"). 1R = stop técnico.
#  - stop de TELA (só no FECHAMENTO): "a operação só acaba em fechamento abaixo do nível";
#    fechou de volta dentro da caixa / abaixo da LT = rompimento falhou, sai; e o "candle que não pode voltar"
#    (o candle do rompimento): fechou abaixo da mínima dele, sai.
#  - entrada no fechamento do candle do rompimento (últimos 5 minutos): o gap do dia seguinte já é a favor.
#  - stop só se move em área positiva: trailing pelo último fundo de zigue-zague (fechamento abaixo dele = sai);
#  - 0x0 obrigatório ao pagar 3:1; devolve no máximo 1/3 do ganho;
#  - "depois de ~5 candles sem romper, aperte ou saia": sem máxima nova acima do candle do rompimento
#    em 5 candles e ainda abaixo de 0,5R -> sai no fechamento.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ParamsGestao2:
    horizonte: int = 250
    zero_a_zero_r: float = 3.0
    devolucao_max: float = 1 / 3
    estagnacao_candles: int = 5
    estagnacao_abaixo_r: float = 0.5
    piramidar: bool = False
    adicao: float = 0.5
    max_adicoes: int = 2
    caixinha_min: int = 3
    caixinha_max: int = 10
    caixinha_altura_atr: float = 1.5
    custo_pct: float = 0.0005


def gestao2(df: pd.DataFrame, t: int, entrada: float, panico: float, nivel: float,
            fundos_pivo: np.ndarray, conf_pivo: np.ndarray, p: ParamsGestao2 = ParamsGestao2(),
            stop_tecnico: float | None = None) -> dict:
    # 1R = distância até o stop técnico (o "normal"); o pânico fica no máximo a 2R ("o dobro do normal", Aula 26)
    r0 = entrada - (stop_tecnico if stop_tecnico is not None else panico)
    if r0 > 0:
        panico = max(panico, entrada - 2 * r0)
    if not (r0 > 0):
        return {"g_tipo": "sem_risco", "g_r": np.nan}
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    atr = df["atr14"].to_numpy()
    corpo_a, corpo_b = np.maximum(o, c), np.minimum(o, c)
    nao_volta = l[t]                  # mínima do candle do rompimento
    unidades = [(entrada, 1.0)]
    pan, tela, pico, movido, adicoes = panico, nao_volta, entrada, False, 0
    fim = min(len(df) - 1, t + p.horizonte)
    saida, tipo, dias = None, "tempo", 0
    for i in range(t + 1, fim + 1):
        dias = i - t
        # 1) pânico: ordem real, intraday
        if o[i] <= pan:
            saida, tipo = o[i], "panico_gap"
        elif l[i] <= pan:
            saida, tipo = pan, "panico"
        if saida is not None:
            break
        pico = max(pico, h[i])
        # 2) stop de tela: só no fechamento
        if c[i] < nivel and not movido:
            saida, tipo = c[i], "fechou_dentro"
            break
        if c[i] < tela:
            saida, tipo = c[i], ("tela" if not movido else "trailing")
            break
        # 3) estagnação
        if dias >= p.estagnacao_candles and pico <= h[t] and (c[i] - entrada) / r0 < p.estagnacao_abaixo_r:
            saida, tipo = c[i], "estagnou"
            break
        # 4) condução: só em área positiva
        if c[i] > entrada:
            novo = tela
            ok = conf_pivo <= i
            if ok.any():
                f = fundos_pivo[ok][-1]
                if f < c[i]:
                    novo = max(novo, f)
            if (pico - entrada) / r0 >= p.zero_a_zero_r:
                novo = max(novo, entrada, entrada + (pico - entrada) * (1 - p.devolucao_max))
            if novo > tela:
                tela = novo
                movido = movido or tela >= entrada
                pan = max(pan, tela - atr[i])      # o pânico acompanha, uma camada abaixo
        # 5) piramidação: nova caixinha rompida, posição inteira no 0x0
        if p.piramidar and movido and adicoes < p.max_adicoes:
            for n in range(p.caixinha_min, p.caixinha_max + 1):
                if i - n <= t:
                    break
                cx_a, cx_b = corpo_a[i - n:i].max(), corpo_b[i - n:i].min()
                if cx_a - cx_b > p.caixinha_altura_atr * atr[i - 1]:
                    break
                if c[i] > cx_a + 0.1 * atr[i - 1] and c[i - 1] <= cx_a:
                    novas = unidades + [(c[i], p.adicao)]
                    medio = sum(px * q for px, q in novas) / sum(q for _, q in novas)
                    novo_tela = max(tela, l[i])          # o candle que confirmou a nova caixinha não pode voltar
                    if novo_tela >= medio:
                        unidades, tela, adicoes = novas, novo_tela, adicoes + 1
                        pan = max(pan, cx_b)
                    break
    if saida is None:
        saida = c[fim]
        if fim < t + p.horizonte:
            tipo = "em_aberto"
    bruto = sum((saida - px) * q for px, q in unidades) / r0
    custo = sum((px + saida) * q for px, q in unidades) * p.custo_pct / r0
    return {"g_tipo": tipo, "g_r": float(bruto - custo), "g_dias": dias, "g_pico_r": float((pico - entrada) / r0),
            "g_adicoes": adicoes, "g_risco_pct": float(r0 / entrada)}


# ---------------------------------------------------------------------------
# Gestão v3 — pelos REPLAYS (A08, A10, A11, A13, A22, A25):
#  - stop de TELA = fechar abaixo do candle de rompimento (com espacinho). Só no fechamento.
#  - stop de PÂNICO = intraday, abaixo de 50% da caixinha, no máximo 2x o de tela ("o dobro do seu stop").
#  - zero a zero: gap a favor no dia seguinte, ou já pagando 1:1 ("1:1 ou 1º alvo -> zero a zero", A11 0:42;
#    "gap a favor leva stop para o zero", A22 0:50).
#  - "sem trailing antes do movimento começar" (A25 3:12). Depois: trailing preferido = fechamento abaixo da EMA5
#    (A25 3:20; A22 1:41), ou pelo fundo do último zigue-zague (A11 0:48).
#  - 5 candles sem romper a máxima do candle de entrada: "aperta... já é saída" (A08 44:29, 1:50).
#  - devolve no máximo 1/3 do ganho depois de 3:1 (A09 3:16).
#  - zera antes do earnings (A08 4:26; A22 1:03).
#  - piramidação: rompimento de nova caixinha com estrutura, +50%, só se a posição toda fica no 0x0 (A08 35:30).
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ParamsGestao3:
    horizonte: int = 250
    trailing: str = "ema5"          # ema5 | pivo | ema20
    zero_a_zero_r: float = 1.0
    devolucao_apos_r: float = 3.0
    devolucao_max: float = 1 / 3
    candles_sem_romper: int = 5
    piramidar: bool = False
    custo_pct: float = 0.0005


def gestao3(df: pd.DataFrame, t: int, entrada: float, tela: float, panico: float,
            fundos_pivo: np.ndarray, conf_pivo: np.ndarray, earnings: np.ndarray | None = None,
            p: ParamsGestao3 = ParamsGestao3()) -> dict:
    r0 = entrada - tela
    if not (r0 > 0):
        return {"g3_tipo": "sem_risco", "g3_r": np.nan}
    panico = max(min(panico, tela), entrada - 2 * r0)
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    e5, e20, atr = df["ema5"].to_numpy(), df["ema20"].to_numpy(), df["atr14"].to_numpy()
    ca, cb = np.maximum(o, c), np.minimum(o, c)
    datas = df.index.to_numpy()
    unidades = [(entrada, 1.0)]
    stp, pan, pico, comecou, adicoes = tela, panico, h[t], False, 0
    fim = min(len(df) - 1, t + p.horizonte)
    saida, tipo, dias = None, "tempo", 0
    for i in range(t + 1, fim + 1):
        dias = i - t
        if o[i] <= pan:
            saida, tipo = o[i], "panico_gap"
            break
        if l[i] <= pan:
            saida, tipo = pan, "panico"
            break
        if i == t + 1 and o[i] > h[t]:
            comecou = True                                     # gap a favor
        pico = max(pico, h[i])
        ganho_r = (c[i] - entrada) / r0
        if ganho_r >= p.zero_a_zero_r:
            comecou = True
        if comecou:
            stp = max(stp, entrada)
        if (pico - entrada) / r0 >= p.devolucao_apos_r:
            stp = max(stp, entrada + (pico - entrada) * (1 - p.devolucao_max))
        # saídas por fechamento
        if c[i] < stp:
            saida, tipo = c[i], ("tela" if stp < entrada else ("zero_a_zero" if stp == entrada else "protegido"))
            break
        if comecou:
            if p.trailing == "ema5" and c[i] < e5[i]:
                saida, tipo = c[i], "perdeu_ema5"
                break
            if p.trailing == "ema20" and c[i] < e20[i]:
                saida, tipo = c[i], "perdeu_ema20"
                break
            if p.trailing == "pivo":
                ok = conf_pivo <= i
                if ok.any():
                    f = fundos_pivo[ok][-1]
                    if f < c[i] and f > stp:
                        stp = f
        if not comecou and dias >= p.candles_sem_romper and pico <= h[t]:
            saida, tipo = c[i], "nao_rompeu_5"
            break
        if earnings is not None and len(earnings) and i + 1 <= fim:
            amanha = datas[i + 1] if i + 1 < len(datas) else datas[i]
            if ((earnings > datas[i]) & (earnings <= amanha)).any():
                saida, tipo = c[i], "antes_earnings"
                break
        if p.piramidar and comecou and adicoes < 2:
            for n in range(3, 11):
                if i - n <= t:
                    break
                a, b = ca[i - n:i].max(), cb[i - n:i].min()
                if a - b > 2.0 * atr[i - 1]:
                    break
                if c[i] > a and c[i - 1] <= a:
                    novas = unidades + [(c[i], 0.5)]
                    medio = sum(px * q for px, q in novas) / sum(q for _, q in novas)
                    novo = max(stp, l[i] - 0.1 * atr[i - 1])
                    if novo >= medio:
                        unidades, stp, adicoes = novas, novo, adicoes + 1
                        pan = max(pan, b)
                    break
    if saida is None:
        saida = c[fim]
        if fim < t + p.horizonte:
            tipo = "em_aberto"
    bruto = sum((saida - px) * q for px, q in unidades) / r0
    custo = sum((px + saida) * q for px, q in unidades) * p.custo_pct / r0
    return {"g3_tipo": tipo, "g3_r": float(bruto - custo), "g3_dias": dias, "g3_pico_r": float((pico - entrada) / r0),
            "g3_adicoes": adicoes}
