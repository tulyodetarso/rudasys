"""Exporta do MT5 da Tickmill (aberto e logado) a lista de ativos e os custos.

    python scripts/exportar_mt5.py

Gera:
    universo/tickmill_fichas.csv   -> todos os símbolos: classe, contrato mínimo, spread, swap...
    universo/tickmill_acoes.csv    -> só ações/ETFs negociáveis (o universo do screener)
Mande o tickmill_fichas.csv para o Claude depois de rodar.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.data.mt5 import MT5  # noqa: E402


def main() -> None:
    fichas = MT5().fichas_dos_ativos()
    pasta = Path("universo")
    pasta.mkdir(exist_ok=True)
    fichas.to_csv(pasta / "tickmill_fichas.csv", index=False)

    acoes = fichas[(fichas["classe"] == "acao") & fichas["negociavel"]].copy()
    # símbolo de CFD costuma ter sufixo (ex.: "AAPL.US", "#AAPL"): limpa para o símbolo da bolsa
    acoes["simbolo"] = (acoes["simbolo_corretora"].str.replace(r"^#", "", regex=True)
                        .str.replace(r"\.(US|NAS|NYSE|N|O)$", "", regex=True))
    acoes["classe"] = "acao"
    acoes[["simbolo", "classe", "simbolo_corretora", "descricao"]].to_csv(pasta / "tickmill_acoes.csv", index=False)

    print(f"{len(fichas)} símbolos na corretora; {len(acoes)} ações/ETFs negociáveis.")
    print(fichas["classe"].value_counts().to_string())


if __name__ == "__main__":
    main()
