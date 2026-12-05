"""Zonas de suporte e resistência, do jeito que o Rudá ensina:

  - zona, não linha: faixa entre o corpo e o pavio (Aula 08; decisão: nível no corpo,
    pavio = tolerância);
  - 2 a 3 testes bastam; topo/fundo isolado NÃO vira zona (Aula 08) — serve só de
    referência de stop/alvo (Aula 14);
  - só dados do lado esquerdo (nada do futuro).

Versão inicial: agrupa pivôs confirmados cujos níveis de corpo ficam a menos de
`tolerancia_atr` ATRs entre si. O limiar será calibrado.
"""
from __future__ import annotations

import pandas as pd

from .pivots import visiveis_em


def zonas(pivos_corpo: pd.DataFrame, pivos_pavio: pd.DataFrame, atr_no_dia: float, dia: pd.Timestamp,
          tolerancia_atr: float = 0.5, min_toques: int = 2) -> pd.DataFrame:
    """Zonas válidas no fechamento de `dia`.

    pivos_corpo / pivos_pavio: saídas de zigzag(por_corpo=True/False) no mesmo ativo.
    Devolve: nivel (corpo), borda (pavio extremo), toques, primeiro, ultimo, tipo_dominante.
    """
    pc = visiveis_em(pivos_corpo, dia).sort_values("preco").reset_index(drop=True)
    if pc.empty or atr_no_dia != atr_no_dia:  # NaN
        return pd.DataFrame(columns=["nivel", "borda_inf", "borda_sup", "toques", "primeiro", "ultimo", "tipo_dominante"])
    pp = visiveis_em(pivos_pavio, dia).set_index("date")["preco"]

    tol = tolerancia_atr * atr_no_dia
    grupos, atual = [], [0]
    for i in range(1, len(pc)):
        if pc.loc[i, "preco"] - pc.loc[atual[-1], "preco"] <= tol:
            atual.append(i)
        else:
            grupos.append(atual)
            atual = [i]
    grupos.append(atual)

    linhas = []
    for g in grupos:
        sub = pc.loc[g]
        if len(sub) < min_toques:
            continue  # isolado: não é zona
        pavios = pp.reindex(sub["date"]).dropna()
        precos = pd.concat([sub["preco"], pavios])
        linhas.append({
            "nivel": float(sub["preco"].median()),
            "borda_inf": float(precos.min()),
            "borda_sup": float(precos.max()),
            "toques": int(len(sub)),
            "primeiro": sub["date"].min(),
            "ultimo": sub["date"].max(),
            "tipo_dominante": sub["tipo"].mode().iat[0],
        })
    return pd.DataFrame(linhas)
