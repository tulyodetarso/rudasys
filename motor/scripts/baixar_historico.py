"""Baixa o histórico diário de uma lista de ativos e guarda em dados/.

Exemplos (rodar na pasta do projeto):
    python scripts/baixar_historico.py --lista universo/exemplos_ouro.csv
    python scripts/baixar_historico.py --lista universo/exemplos_ouro.csv --desde 2005-01-01
    python scripts/baixar_historico.py --lista universo/meus.csv --fonte massive   (ações, chave na env)

Ao final, imprime um resumo e salva o relatório de qualidade em dados/_qualidade.csv.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.data.quality import checar  # noqa: E402
from rudasys.data.store import Armazem  # noqa: E402
from rudasys.universe import carregar  # noqa: E402


def fonte_por_nome(nome: str):
    if nome == "yahoo":
        from rudasys.data.yahoo import Yahoo
        return Yahoo()
    if nome == "massive":
        from rudasys.data.massive import Massive
        return Massive()
    if nome == "mt5":
        from rudasys.data.mt5 import MT5
        return MT5()
    raise SystemExit(f"fonte desconhecida: {nome}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lista", required=True)
    ap.add_argument("--fonte", default="yahoo", choices=["yahoo", "massive", "mt5"])
    ap.add_argument("--desde", default="2005-01-01")
    ap.add_argument("--ate", default=date.today().isoformat())
    ap.add_argument("--dados", default="dados")
    a = ap.parse_args()

    fonte = fonte_por_nome(a.fonte)
    arm = Armazem(a.dados)
    inicio, fim = date.fromisoformat(a.desde), date.fromisoformat(a.ate)

    relatorios, resumo = [], []
    for ativo in carregar(a.lista):
        if not fonte.suporta(ativo):
            print(f"  -- {ativo.simbolo}: {a.fonte} não cobre {ativo.classe.value}, pulei")
            continue
        try:
            df = fonte.historico_diario(ativo, inicio, fim)
        except Exception as e:  # segue para o próximo ativo
            print(f"  !! {ativo.simbolo}: erro {e}")
            resumo.append({"simbolo": ativo.simbolo, "candles": 0, "problemas": f"erro: {e}"})
            continue
        if df.empty:
            print(f"  !! {ativo.simbolo}: nada retornado")
            resumo.append({"simbolo": ativo.simbolo, "candles": 0, "problemas": "vazio"})
            continue
        tudo = arm.salvar(ativo, df, fonte.nome)
        prob = checar(tudo, ativo.classe)
        prob.insert(0, "simbolo", ativo.simbolo)
        relatorios.append(prob)
        print(f"  ok {ativo.simbolo:8s} {tudo.index.min().date()} → {tudo.index.max().date()} "
              f"({len(tudo)} candles, {len(prob)} alertas)")
        resumo.append({"simbolo": ativo.simbolo, "candles": len(tudo), "problemas": len(prob)})

    if relatorios:
        pd.concat(relatorios).to_csv(Path(a.dados) / "_qualidade.csv", index=False)
    print("\nResumo salvo. Alertas de qualidade em", Path(a.dados) / "_qualidade.csv")


if __name__ == "__main__":
    main()
