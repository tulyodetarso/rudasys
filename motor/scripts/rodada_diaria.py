"""Rodada diária do motor (roda sozinha no GitHub Actions depois do fechamento de NY).

1. Atualiza os candles diários da lista de ativos (Yahoo, grátis).
2. Caixa do Rudá v5 (classe A = retângulo + espaço + MM200 subindo + volume >= 1,3x): rompimentos e
   pullbacks dos últimos dias + o que está ARMANDO hoje
   (caixona com caixinha de pré-rompimento, ou LT + caixinha, encostados no gatilho).
3. Publica no Supabase: ativos, últimos 300 candles de cada um e os sinais.

    python scripts/rodada_diaria.py --lista universo/exemplos_ouro.csv --dias 10
Sem SUPABASE_URL/SUPABASE_SECRET_KEY, só calcula e salva localmente (modo ensaio).
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.data.quality import checar  # noqa: E402
from rudasys.data.store import Armazem  # noqa: E402
from rudasys.data.yahoo import Yahoo  # noqa: E402
from rudasys.setups.caixa_ruda import armando_ruda, varrer_ruda  # noqa: E402
from rudasys.setups.ltb import armando_ltb  # noqa: E402
from rudasys.radar import linhas_radar, radar  # noqa: E402
from rudasys.universe import carregar  # noqa: E402
from rudasys.publicar import linhas_sinais_v3  # noqa: E402
from rudasys import resumo_radar  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lista", default="universo/exemplos_ouro.csv")
    ap.add_argument("--dias", type=int, default=10, help="procura rompimentos nos últimos N dias")
    ap.add_argument("--desde", default="2005-01-01", help="início do histórico no primeiro download")
    ap.add_argument("--dados", default="dados")
    a = ap.parse_args()

    publicar = bool(os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_SECRET_KEY"))
    sb = None
    if publicar:
        from rudasys.publicar import Supabase, linhas_candles
        sb = Supabase()
        execucao = sb.inserir("execucoes", {"tarefa": "rodada_diaria"})

    fonte, arm = Yahoo(), Armazem(a.dados)
    hoje = date.today()
    corte = pd.Timestamp(hoje - timedelta(days=a.dias))
    resumo = {"ativos": 0, "sinais": 0, "erros": []}
    pregao = None  # 19/12: data do último candle das ações; date.today() é UTC e vira o dia na rodada da madrugada
    todas: list[dict] = []  # 17/12: resumo público para o agente (branch radar)

    earn = {}
    ef = Path(a.dados) / "_earnings.parquet"
    if ef.exists():
        e = pd.read_parquet(ef)
        earn = {k: g["data"].to_numpy() for k, g in e.groupby("simbolo")}

    for ativo in carregar(a.lista):
        try:
            atual = arm.ler(ativo)
            inicio = (atual.index.max() - pd.Timedelta(days=10)).date() if len(atual) else date.fromisoformat(a.desde)
            novo = fonte.historico_diario(ativo, inicio, hoje)
            df = arm.salvar(ativo, novo, fonte.nome) if not novo.empty else atual
            if len(df) < 60:
                resumo["erros"].append(f"{ativo.simbolo}: poucos candles")
                continue
            graves = checar(df.tail(300), ativo.classe)
            graves = graves[graves["tipo"].isin(["ohlc_incoerente", "preco_nao_positivo", "preco_faltando"])]
            base = df[["open", "high", "low", "close", "volume"]].tail(700)
            uv = ativo.classe.usa_volume
            rom = varrer_ruda(base, usa_volume=uv, desde=corte, earnings=earn.get(ativo.simbolo))
            lista = rom.to_dict("records") if not rom.empty else []
            for f in (armando_ruda, armando_ltb):
                r = f(base, usa_volume=uv)
                if r:
                    lista.append(r)
            # 12/12: a regra A (caixa + volume) foi testada só em ações; nos outros mercados fica como observação
            if ativo.classe.value != "acao":
                for x in lista:
                    if x.get("classe_trade") == "A":
                        x["classe_trade"] = "B"
                        x["observacoes"] = ((x.get("observacoes") or "") + "; fora do teste (só ações): só observar").lstrip("; ")
            sinais = lista
            resumo["ativos"] += 1
            resumo["sinais"] += len(sinais)
            print(f"  {ativo.simbolo:8s} {df.index.max().date()}  sinais: {len(sinais)}  alertas graves: {len(graves)}")
            todas.extend(linhas_sinais_v3(ativo.simbolo, sinais))
            if sb:
                sb.upsert("ativos", [{"simbolo": ativo.simbolo, "classe": ativo.classe.value}], "simbolo")
                sb.upsert("candles", linhas_candles(ativo.simbolo, df), "simbolo,data")
                # armando é de hoje: substitui o de ontem do mesmo ativo/setup ao virar rompimento ou sumir
                sb.upsert("sinais", linhas_sinais_v3(ativo.simbolo, sinais), "simbolo,setup,data")
            # 16/12: radar (lista de observação: figura armando, sem entrada/stop) — só ações
            if ativo.classe.value == "acao":
                ult = df.index.max().date()
                pregao = ult if pregao is None else max(pregao, ult)
                rad = radar(base)
                resumo["radar"] = resumo.get("radar", 0) + len(rad)
                todas.extend(linhas_radar(ativo.simbolo, rad))
                if sb and rad:
                    sb.upsert("sinais", linhas_radar(ativo.simbolo, rad), "simbolo,setup,data")
        except Exception as e:  # um ativo com problema não derruba a rodada
            resumo["erros"].append(f"{ativo.simbolo}: {type(e).__name__}: {e}"[:200])
            print(f"  !! {ativo.simbolo}: {e}")

    print(f"\nativos: {resumo['ativos']}  sinais: {resumo['sinais']}  radar: {resumo.get('radar', 0)}  erros: {len(resumo['erros'])}")
    try:
        resumo_radar.escrever(todas, earn, pregao or hoje, a.dados, resumo)
        print("resumo do agente: dados/_radar_do_dia.md")
    except Exception as e:  # o resumo nunca derruba a rodada
        print(f"  !! resumo do agente: {e}")
    if sb:
        sb.atualizar("execucoes", {"id": execucao["id"]},
                     {"fim": pd.Timestamp.utcnow().isoformat(), "ok": not resumo["erros"], "resumo": resumo})
    else:
        print("(modo ensaio: SUPABASE_URL/SUPABASE_SECRET_KEY não definidos, nada publicado)")


if __name__ == "__main__":
    main()
