"""Resumo público da rodada diária, para um agente (Claude/Duet) ler sem login.

Gera dois arquivos na pasta de dados:
    _radar_do_dia.json  — todas as linhas do dia (sinais + radar), com o próximo balanço de cada ativo
    _radar_do_dia.md    — a mesma coisa em tabelas legíveis

O workflow publica os dois no branch `radar` do repositório (público), em:
    https://raw.githubusercontent.com/tulyodetarso/rudasys/radar/radar_do_dia.md
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd


def proximo_balanco(datas, hoje: date) -> str | None:
    if datas is None or len(datas) == 0:
        return None
    futuras = sorted(pd.Timestamp(d).date() for d in datas if pd.Timestamp(d).date() >= hoje)
    return futuras[0].isoformat() if futuras else None


def pregoes_ate(d: str | None, hoje: date) -> int | None:
    if not d:
        return None
    return int(np.busday_count(hoje, date.fromisoformat(d)))


def _n(v, casas=2):
    return "—" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.{casas}f}"


def escrever(linhas: list[dict], earn: dict, hoje: date, pasta: str | Path, execucao: dict) -> None:
    pasta = Path(pasta)
    for x in linhas:
        b = proximo_balanco(earn.get(x["simbolo"]), hoje)
        x["proximo_balanco"] = b
        x["pregoes_ate_balanco"] = pregoes_ate(b, hoje)
        x["vetado_balanco"] = x["pregoes_ate_balanco"] is not None and x["pregoes_ate_balanco"] <= 5

    corte = (pd.Timestamp(hoje) - pd.offsets.BDay(3)).date().isoformat()
    recentes = [x for x in linhas if (x.get("data") or "") >= corte]
    sinais = [x for x in recentes if not x["setup"].startswith("radar_") and x.get("classe_trade") in ("A", "B")]
    radar = [x for x in recentes if x["setup"].startswith("radar_")]
    ordem_c = {"A": 0, "B": 1}
    sinais.sort(key=lambda x: (ordem_c.get(x["classe_trade"], 9), -(x.get("nota") or 0)))
    radar.sort(key=lambda x: x["itens"].get("dist_pct", 99) if isinstance(x.get("itens"), dict) else 99)

    (pasta / "_radar_do_dia.json").write_text(json.dumps(
        {"gerado_em": pd.Timestamp.utcnow().isoformat(), "pregao": hoje.isoformat(), "execucao": execucao,
         "sinais": sinais, "radar": radar}, ensure_ascii=False, default=str, indent=1), encoding="utf-8")

    m = [f"# Radar rudasys — pregão de {hoje.isoformat()}", "",
         f"Gerado em {pd.Timestamp.utcnow():%Y-%m-%d %H:%M} UTC. Ativos varridos: {execucao.get('ativos', 0)}. "
         f"Erros: {len(execucao.get('erros', []))}.", "",
         "Vetado = balanço nos próximos 5 pregões (regra do Rudá). Só ações e só compra.", "",
         "## Sinais do motor (rompimento / pullback / armando, últimos 3 pregões)", ""]
    if sinais:
        m += ["| Ativo | Setup | Data | Fase | Classe | Nota | Topo | Fundo | Espaço (R) | Próx. balanço | Vetado | Observações |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for x in sinais:
            m.append(f"| {x['simbolo']} | {x['setup']} | {x['data']} | {x['fase']} | {x['classe_trade']} | {x.get('nota') or '—'} "
                     f"| {_n(x.get('topo'))} | {_n(x.get('fundo'))} | {_n(x.get('espaco_r'), 1)} | {x['proximo_balanco'] or '—'} "
                     f"| {'SIM' if x['vetado_balanco'] else 'não'} | {(x.get('observacoes') or '').replace('|', '/')} |")
    else:
        m.append("Nenhum sinal A ou B.")
    m += ["", "## Radar — figuras armando perto de romper (lista de observação)", ""]
    if radar:
        m += ["| Ativo | Figura | Data | Nível de rompimento | Fundo | Candles | Próx. balanço | Vetado | Leitura |",
              "|---|---|---|---|---|---|---|---|---|"]
        for x in radar:
            m.append(f"| {x['simbolo']} | {x['tipo_caixa']} | {x['data']} | {_n(x.get('topo'))} | {_n(x.get('fundo'))} "
                     f"| {x.get('candles_caixa') or '—'} | {x['proximo_balanco'] or '—'} | {'SIM' if x['vetado_balanco'] else 'não'} "
                     f"| {(x.get('observacoes') or '').replace('|', '/')} |")
    else:
        m.append("Nenhuma figura armando.")
    (pasta / "_radar_do_dia.md").write_text("\n".join(m) + "\n", encoding="utf-8")
