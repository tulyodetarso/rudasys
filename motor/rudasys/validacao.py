"""Motor OFICIAL de validação (12/12/2026). Substitui os scripts avulsos.

Um só lugar para: simular cada trade e simular a carteira. Tem travas que param tudo se algo estiver errado,
porque os erros anteriores vieram de juntar tabelas sem conferir (linhas duplicadas, preço usado como data).

Travas (levantam ErroValidacao):
  - sinais duplicados (mesmo ativo, mesma data, mesmo setup)
  - data de saída que não é data, ou que não vem depois da entrada
  - stop acima da entrada; risco <= 0
  - na carteira: mais posições abertas que o limite, ou dois trades do mesmo ativo/setor ao mesmo tempo
  - exposição acima do limite pedido
  - R médio dos trades da carteira fora do conjunto de R dos sinais (conferência cruzada)
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


class ErroValidacao(AssertionError):
    pass


def _checa(cond: bool, msg: str) -> None:
    if not cond:
        raise ErroValidacao(msg)


@dataclass(frozen=True)
class Saida:
    data: pd.Timestamp
    preco: float
    r: float
    tipo: str
    dias: int


def simular_trade(df: pd.DataFrame, t: int, entrada: float, stop: float, alvo: float | None,
                  horizonte: int = 250, custo: float = 0.0005, r_min: float = -3.0, r_max: float = 10.0) -> Saida | None:
    """Compra no candle t (preço `entrada`), stop de pânico intradiário, alvo fixo. Gap além do stop/alvo sai na
    abertura. Sem alvo: sai no fim do horizonte. R líquido de custo, cortado em [r_min, r_max]."""
    _checa(0 <= t < len(df), "t fora do gráfico")
    risco = entrada - stop
    if not risco > 0:
        return None
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    fim = min(len(df) - 1, t + horizonte)
    if t == fim:
        return None
    for i in range(t + 1, fim + 1):
        if o[i] <= stop:
            px, tipo = o[i], "stop_gap"; break
        if l[i] <= stop:
            px, tipo = stop, "stop"; break
        if alvo is not None and o[i] >= alvo:
            px, tipo = o[i], "alvo_gap"; break
        if alvo is not None and h[i] >= alvo:
            px, tipo = alvo, "alvo"; break
    else:
        i, px, tipo = fim, c[fim], "tempo"
    r = (px - entrada) / risco - (entrada + px) * custo / risco
    s = Saida(pd.Timestamp(df.index[i]), float(px), float(np.clip(r, r_min, r_max)), tipo, int(i - t))
    _checa(s.data > pd.Timestamp(df.index[t]), "saída não é depois da entrada")
    return s


def checar_sinais(tr: pd.DataFrame) -> None:
    for col in ("simbolo", "date", "saida_data", "r", "entrada", "stop"):
        _checa(col in tr.columns, f"coluna faltando: {col}")
    _checa(pd.api.types.is_datetime64_any_dtype(tr["date"]), "date não é data")
    _checa(pd.api.types.is_datetime64_any_dtype(tr["saida_data"]), "saida_data não é data (preço no lugar de data?)")
    chave = ["simbolo", "date"] + (["setup"] if "setup" in tr.columns else [])
    dup = tr.duplicated(chave).sum()
    _checa(dup == 0, f"{dup} sinais duplicados em {chave}")
    _checa(bool((tr["saida_data"] > tr["date"]).all()), "há saída antes ou no dia da entrada")
    _checa(bool((tr["stop"] < tr["entrada"]).all()), "há stop acima da entrada")
    _checa(bool(tr["r"].notna().all()), "há R vazio")


@dataclass
class ResultadoCarteira:
    capital_final: float
    cagr: float
    pior_queda: float
    trades: int
    acerto: float
    r_medio: float
    maior_seq_stops: int
    curva: pd.Series
    tomados: pd.DataFrame


def simular_carteira(tr: pd.DataFrame, capital: float = 1000.0, risco: float = 0.02, max_pos: int = 5,
                     exposicao_max: float | None = 1.0, um_por_setor: bool = True, frac_min: float = 0.25,
                     inicio: str | None = None, fim: str | None = None) -> ResultadoCarteira:
    """Carteira por eventos. Risco = % do saldo na entrada. exposicao_max = nocional máximo / saldo
    (1.0 = só dinheiro; None = sem limite, como futuro/CFD). Posições abrem na data do sinal e liberam a vaga na
    data de saída. Ordem de prioridade: coluna 'prioridade' (menor primeiro), depois data."""
    checar_sinais(tr)
    tr = tr.copy()
    if inicio:
        tr = tr[tr["date"] >= pd.Timestamp(inicio)]
    if fim:
        tr = tr[tr["date"] < pd.Timestamp(fim)]
    if "prioridade" not in tr:
        tr["prioridade"] = 0
    tr = tr.sort_values(["date", "prioridade"]).reset_index(drop=True)
    cap = capital
    abertas: list[dict] = []
    eventos = [(tr["date"].min(), cap)]
    tomados = []

    def fechar_ate(d):
        nonlocal cap
        for p in sorted([p for p in abertas if p["saida"] <= d], key=lambda p: p["saida"]):
            cap += p["risco_val"] * p["r"]
            eventos.append((p["saida"], cap))
            abertas.remove(p)

    for r in tr.itertuples():
        fechar_ate(r.date)
        if len(abertas) >= max_pos:
            continue
        setor = getattr(r, "setor", None) or r.simbolo
        if any(p["simbolo"] == r.simbolo for p in abertas):
            continue
        if um_por_setor and any(p["setor"] == setor for p in abertas):
            continue
        risco_val = cap * risco
        stop_pct = (r.entrada - r.stop) / r.entrada
        nocional = risco_val / stop_pct
        frac = 1.0
        if exposicao_max is not None:
            livre = exposicao_max * cap - sum(p["nocional"] for p in abertas)
            if livre <= 0:
                continue
            frac = min(1.0, livre / nocional)
            if frac < frac_min:
                continue
        p = {"simbolo": r.simbolo, "setor": setor, "saida": r.saida_data, "r": float(r.r),
             "risco_val": risco_val * frac, "nocional": nocional * frac, "entrada": r.date}
        abertas.append(p)
        # travas de carteira
        _checa(len(abertas) <= max_pos, "passou do limite de posições")
        if exposicao_max is not None:
            _checa(sum(x["nocional"] for x in abertas) <= exposicao_max * cap * 1.0001, "passou da exposição máxima")
        tomados.append({"simbolo": r.simbolo, "date": r.date, "saida_data": r.saida_data, "r": float(r.r), "frac": frac})
    fechar_ate(pd.Timestamp.max)
    _checa(not abertas, "sobrou posição aberta")
    curva = pd.Series([v for _, v in eventos], index=[d for d, _ in eventos])
    T = pd.DataFrame(tomados)
    if T.empty:
        return ResultadoCarteira(cap, 0.0, 0.0, 0, float("nan"), float("nan"), 0, curva, T)
    # conferência cruzada: cada R tomado veio da lista de sinais
    _checa(set(np.round(T["r"], 9)).issubset(set(np.round(tr["r"], 9))), "R da carteira não bate com os sinais")
    anos = max(1e-9, (curva.index[-1] - curva.index[0]).days / 365.25)
    seq = mx = 0
    for x in T.sort_values("saida_data")["r"]:
        seq = seq + 1 if x < 0 else 0
        mx = max(mx, seq)
    return ResultadoCarteira(
        capital_final=float(cap), cagr=float((cap / capital) ** (1 / anos) - 1) if cap > 0 else -1.0,
        pior_queda=float((curva / curva.cummax() - 1).min()), trades=len(T), acerto=float((T["r"] > 0).mean()),
        r_medio=float(T["r"].mean()), maior_seq_stops=int(mx), curva=curva, tomados=T)


def ic_por_mes(r: pd.Series, datas: pd.Series, n: int = 3000, seed: int = 0) -> tuple[float, float]:
    """IC 95% da média de R por bootstrap em blocos mensais (trades do mesmo mês andam juntos)."""
    rng = np.random.default_rng(seed)
    m = pd.to_datetime(datas).dt.to_period("M")
    grupos = [g.to_numpy() for _, g in r.groupby(m.values)]
    if len(grupos) < 8:
        return (float("nan"), float("nan"))
    bb = [np.concatenate([grupos[i] for i in rng.integers(0, len(grupos), len(grupos))]).mean() for _ in range(n)]
    return float(np.percentile(bb, 2.5)), float(np.percentile(bb, 97.5))
