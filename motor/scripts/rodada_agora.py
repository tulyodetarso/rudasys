"""Rodada de pré-fechamento (~15h20 de NY): o que está rompendo agora, entre as figuras que armavam ontem.

Não grava no histórico, no Supabase nem no paper trading: o candle de hoje ainda está incompleto.
Saída: <saida>/agora.json e <saida>/agora.md (o workflow publica no branch `agora`).

    python scripts/rodada_agora.py --saida /tmp/agora
    python scripts/rodada_agora.py --saida /tmp/agora --simular   # trata o último pregão como se fosse hoje
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.agora import agora, ordenar  # noqa: E402
from rudasys.data.base import padronizar  # noqa: E402
from rudasys.data.yahoo import Yahoo  # noqa: E402
from rudasys.resumo_radar import FORA, NOMES_SELO, pregoes_ate, proximo_balanco  # noqa: E402
from rudasys.universe import carregar  # noqa: E402

NY = "America/New_York"


def baixar(simbolos: list[str]) -> dict[str, pd.DataFrame]:
    import yfinance as yf
    out: dict[str, pd.DataFrame] = {}
    for _ in range(2):                                   # 2ª volta só para quem faltou
        falta = [s for s in simbolos if s not in out]
        for i in range(0, len(falta), 100):
            lote = falta[i:i + 100]
            d = yf.download(lote, period="3y", interval="1d", auto_adjust=False, actions=False, group_by="ticker",
                            threads=True, progress=False)
            for s in lote:
                if s in d.columns.get_level_values(0):
                    x = d[s].rename(columns=str.lower).dropna(subset=["close"])
                    if len(x):
                        out[s] = padronizar(x)
    return out


def hora_do_dado() -> pd.Timestamp | None:
    """Horário (NY) do último negócio do SPY: diz se o pregão está aberto, inclusive em feriado e meio pregão."""
    import yfinance as yf
    d = yf.Ticker("SPY").history(period="1d", interval="1m")
    return None if d.empty else d.index[-1].tz_convert(NY)


def dados_alpaca(ativos, dados: str, ao_vivo: bool):
    """Histórico da rodada da noite + candle de hoje da Alpaca. O Yahoo só entra para quem ficou sem histórico bom."""
    from rudasys.data import alpaca
    from rudasys.data.store import Armazem
    arm = Armazem(dados)
    h = alpaca.hoje([a.simbolo.replace("-", ".") for a in ativos.values()], ao_vivo)
    dfs, reserva = {}, []
    for yh, a in ativos.items():
        s = a.simbolo.replace("-", ".")
        c = h["candles"].get(s)
        if not c:
            continue
        df = alpaca.com_hoje(arm.ler(a), c, h["dia"], h["anterior"], h["fech_ant"].get(s))
        if df is None:
            reserva.append(yh)
        else:
            dfs[yh] = df
    if reserva:
        for yh, x in baixar(reserva).items():
            s = ativos[yh].simbolo.replace("-", ".")
            df = alpaca.com_hoje(x, h["candles"][s], h["dia"], h["anterior"], h["fech_ant"].get(s))
            if df is not None:
                dfs[yh] = df
    vivos = sum(c["ao_vivo"] for c in h["candles"].values())
    print(f"Alpaca: {len(h['candles'])} candles de hoje, {vivos} com preço ao vivo, {len(reserva)} com histórico pelo Yahoo")
    return dfs, h["dia"], h["hora"]


def markdown(r: dict) -> str:
    m = [f"# Rompendo agora — pregão de {r['pregao']}", "", f"status: {r['status']}", f"gerado_em_ny: {r['gerado_em_ny']}",
         f"dado_de_ny: {r['dado_de_ny']}", f"fonte: {r.get('fonte', '—')}", f"ativos: {r['ativos']}", f"faltaram: {r['faltaram']}", ""]
    for est, tit in (("rompendo", "Rompendo agora"), ("quase", "Quase rompendo (até 0,5%)")):
        ls = [x for x in r["linhas"] if x["estado"] == est and x["obv"] != "não" and not x["vetado_balanco"]]
        m += [f"## {tit}, com OBV", ""]
        if not ls:
            m += ["Nenhum.", ""]
            continue
        m += ["| Ativo | Figura | OBV | Selos | Faltando | Nível | Preço | Atenção | Gráfico |", "|---|---|---|---|---|---|---|---|---|"]
        for x in ls:
            falta = ", ".join(NOMES_SELO[k] for k, ok in x["selos"].items() if not ok) or "—"
            at = ", ".join(t for t, ok in (("esticado", x["esticado"]),
                                           ("candle não está cheio", est == "rompendo" and not x["candle_cheio"])) if ok) or "—"
            m.append(f"| {x['simbolo']} | {x['figura']} | {x['obv']} | {x['n_selos']}/4 | {falta} | {x['nivel']:.2f} "
                     f"| {x['preco']:.2f} | {at} | [abrir](https://www.tradingview.com/chart/?symbol={x['simbolo']}) |")
        m.append("")
    sem = sum(x["estado"] == "rompendo" and x["obv"] == "não" for x in r["linhas"])
    vet = sum(x["estado"] == "rompendo" and x["obv"] != "não" and x["vetado_balanco"] for x in r["linhas"])
    return "\n".join(m + [f"Rompendo, mas fora da lista: {sem} sem OBV, {vet} com balanço nos próximos 5 pregões.", ""])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lista", default="universo/diario.csv")
    ap.add_argument("--dados", default="dados")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--simular", action="store_true")
    a = ap.parse_args()
    from rudasys.data import alpaca
    agora_ny = pd.Timestamp.now(tz=NY)
    fonte_yahoo = Yahoo()
    ativos = {}
    for x in carregar(a.lista):
        if x.classe.value == "acao" and x.simbolo not in FORA:
            ativos.setdefault(fonte_yahoo._simbolo(x), x)
    dfs, dado, aberto, fonte = None, None, None, "Yahoo"
    if alpaca.configurada():
        try:
            aberto = alpaca.pregao_aberto()
            if aberto or a.simular:
                dfs, dia, dado = dados_alpaca(ativos, a.dados, ao_vivo=aberto and not a.simular)
            else:
                dado = agora_ny
            fonte = "Alpaca"
        except Exception as e:  # sem Alpaca a lista ainda sai, pelo Yahoo, e a mensagem diz isso
            print(f"!! Alpaca falhou, usando o Yahoo: {type(e).__name__}: {e}")
            dfs, dado, aberto = None, None, None
    if fonte == "Yahoo":
        dado = hora_do_dado()
        aberto = dado is not None and dado.date() == agora_ny.date() and agora_ny - dado < pd.Timedelta(minutes=30) \
            and agora_ny.hour < 16
    status = "simulação" if a.simular else "aberto" if aberto else "fechado"
    r = {"status": status, "fonte": fonte, "gerado_em_ny": f"{agora_ny:%Y-%m-%d %H:%M}",
         "dado_de_ny": f"{dado:%Y-%m-%d %H:%M}" if dado is not None else "—",
         "pregao": (dado if dado is not None else agora_ny).date().isoformat(), "ativos": 0, "faltaram": 0, "linhas": []}
    if status != "fechado":
        hoje = dado.date()
        ef = Path(a.dados) / "_earnings.parquet"
        earn = {k: g["data"].to_numpy() for k, g in pd.read_parquet(ef).groupby("simbolo")} if ef.exists() else {}
        r["balancos_ok"] = bool(earn)
        if dfs is None:
            dfs = baixar(list(ativos))
        for yh, ativo in ativos.items():
            simb = ativo.simbolo.replace("-", ".")
            df = dfs.get(yh)
            if df is None or df.index[-1].date() != hoje:  # sem candle de hoje: não dá para afirmar nada
                r["faltaram"] += 1
                continue
            r["ativos"] += 1
            x = agora(df.tail(700))
            if x:
                b = proximo_balanco(earn.get(simb, earn.get(yh)), hoje)
                n = pregoes_ate(b, hoje)
                r["linhas"].append({"simbolo": simb, **x, "proximo_balanco": b, "vetado_balanco": n is not None and n <= 5})
        r["linhas"] = ordenar(r["linhas"])
        if r["ativos"] < 0.8 * len(ativos):
            r["status"] = "incompleto"
    s = Path(a.saida)
    s.mkdir(parents=True, exist_ok=True)
    (s / "agora.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    (s / "agora.md").write_text(markdown(r), encoding="utf-8")
    print(markdown(r))


if __name__ == "__main__":
    main()
