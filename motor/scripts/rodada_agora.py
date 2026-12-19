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


def precos_ao_vivo(ativos: dict, dfs: dict, dados: str, hoje, agora_ny, simular: bool) -> tuple[dict[str, pd.DataFrame], int]:
    """{yh: df com o preço do Tiingo}, só para quem tem figura armada e OBV. Nunca vai para o arquivo público."""
    from rudasys.agora import estado_obv
    from rudasys.data import tiingo
    from rudasys.data.store import Armazem
    from rudasys.radar import radar
    arm, hist, pedir = Armazem(dados), {}, []
    for yh, a in ativos.items():
        df = dfs.get(yh)
        bom = df is not None and df.index[-1].date() == hoje
        ontem = (df.iloc[:-1] if bom else arm.ler(a)).tail(700)
        ontem = ontem[ontem.index < pd.Timestamp(hoje)]
        if len(ontem) < 221 or not radar(ontem):
            continue
        ref = df.tail(700) if bom else ontem
        if estado_obv(ref["close"].to_numpy(float), ref["volume"].to_numpy(float)) == "não":
            continue
        pedir.append(yh)
        if not bom:
            hist[yh] = ontem
    simb = {yh: ativos[yh].simbolo.replace("-", ".") for yh in pedir}
    q = tiingo.cotacoes(list(simb.values())) if pedir else {}
    out = {}
    for yh, s in simb.items():
        if not tiingo.vale(q.get(s), agora_ny, hoje, None if simular else 10):
            continue
        d = tiingo.candle_de_reserva(hist[yh], q[s], hoje) if yh in hist else tiingo.com_preco(dfs[yh], q[s])
        if d is not None:
            out[yh] = d
    print(f"Tiingo: {len(out)} de {len(pedir)} ações com preço ao vivo ({len(hist)} sem Yahoo)")
    return out, len(pedir)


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
    ap.add_argument("--privado", help="arquivo com os preços do Tiingo, só para o Telegram; fora da pasta publicada")
    ap.add_argument("--simular", action="store_true")
    a = ap.parse_args()
    from rudasys.data import tiingo
    agora_ny = pd.Timestamp.now(tz=NY)
    conversor = Yahoo()
    ativos = {}
    for x in carregar(a.lista):
        if x.classe.value == "acao" and x.simbolo not in FORA:
            ativos.setdefault(conversor._simbolo(x), x)
    dado = hora_do_dado()
    if dado is None and tiingo.configurado():  # Yahoo fora do ar: o SPY do Tiingo diz se há negócio agora
        try:
            q = tiingo.cotacoes(["SPY"]).get("SPY")
            dado = q["hora"] if q else None
        except RuntimeError as e:
            print(f"!! {e}")
    aberto = dado is not None and dado.date() == agora_ny.date() and agora_ny - dado < pd.Timedelta(minutes=30) \
        and agora_ny.hour < 16
    status = "simulação" if a.simular else "aberto" if aberto else "fechado"
    base = {"status": status, "gerado_em_ny": f"{agora_ny:%Y-%m-%d %H:%M}",
            "dado_de_ny": f"{dado:%Y-%m-%d %H:%M}" if dado is not None else "—",
            "pregao": (dado if dado is not None else agora_ny).date().isoformat()}
    publico = {**base, "fonte": "Yahoo", "ativos": 0, "faltaram": 0, "linhas": []}
    privado = publico
    if status != "fechado":
        hoje = dado.date()
        ef = Path(a.dados) / "_earnings.parquet"
        earn = {k: g["data"].to_numpy() for k, g in pd.read_parquet(ef).groupby("simbolo")} if ef.exists() else {}

        def linha(yh: str, df: pd.DataFrame) -> dict | None:
            simb = ativos[yh].simbolo.replace("-", ".")
            x = agora(df.tail(700))
            if not x:
                return None
            b = proximo_balanco(earn.get(simb, earn.get(yh)), hoje)
            n = pregoes_ate(b, hoje)
            return {"simbolo": simb, **x, "proximo_balanco": b, "vetado_balanco": n is not None and n <= 5}

        dfs = {yh: d for yh, d in baixar(list(ativos)).items() if d.index[-1].date() == hoje}
        do_yahoo = {yh: linha(yh, d) for yh, d in dfs.items()}
        publico.update(balancos_ok=bool(earn), ativos=len(dfs), faltaram=len(ativos) - len(dfs),
                       linhas=ordenar([x for x in do_yahoo.values() if x]))
        privado = dict(publico)
        vivos: dict = {}
        if tiingo.configurado():
            try:
                vivos, pedidos = precos_ao_vivo(ativos, dfs, a.dados, hoje, agora_ny, a.simular)
                if vivos and len(vivos) >= 0.8 * pedidos:
                    juntas = {**do_yahoo, **{yh: linha(yh, d) for yh, d in vivos.items()}}
                    privado.update(fonte="Tiingo", linhas=ordenar([{**x, "ao_vivo": yh in vivos} for yh, x in juntas.items() if x]))
                    if not a.simular:
                        privado["dado_de_ny"] = base["gerado_em_ny"]
            except RuntimeError as e:  # a lista ainda sai, com os preços do Yahoo, e a mensagem avisa
                print(f"!! {e}; a lista sai com os preços do Yahoo")
        if len(set(dfs) | set(vivos)) < 0.8 * len(ativos) and privado.get("fonte") != "Tiingo":
            privado["status"] = "incompleto"
        if len(dfs) < 0.8 * len(ativos):
            publico["status"] = "incompleto"
    s = Path(a.saida)
    s.mkdir(parents=True, exist_ok=True)
    (s / "agora.json").write_text(json.dumps(publico, ensure_ascii=False, indent=1), encoding="utf-8")
    (s / "agora.md").write_text(markdown(publico), encoding="utf-8")
    if a.privado:
        Path(a.privado).write_text(json.dumps(privado, ensure_ascii=False), encoding="utf-8")
    print(markdown(publico))


if __name__ == "__main__":
    main()
