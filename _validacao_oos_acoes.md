# Teste fora da amostra — acao

Base: dados/_base_oos.parquet. Sinais A: 351; fora pelo filtro de liquidez: 117; trades simulados: 233; descartados por preço faltando: 1.

## Por trade

- Trades 233 · acerto 31% · R médio -0.006 · IC95 por mês [-0.27; +0.28] · mediana -1.02
- Sem os 5 maiores: -0.167
- Entradas ao acaso (mesmas ações, mesmo stop/alvo em %): R médio +0.090 (n=4668) → excesso -0.096

| Período | Trades | R médio |
|---|---:|---:|
| 2007–2012 | 65 | -0.209 |
| 2013–2018 | 54 | +0.628 |
| 2019–2026 | 114 | -0.190 |

## Conta de US$ 1.000 (risco 2%, até 5 posições, 1 por setor)

| Ano | Só dinheiro | Alavancada | Trades | Acerto |
|---|---:|---:|---:|---:|
| 2008 | 983 | 983 | 3 | 33% |
| 2009 | 902 | 902 | 7 | 14% |
| 2010 | 913 | 888 | 13 | 23% |
| 2011 | 997 | 990 | 3 | 33% |
| 2012 | 996 | 966 | 9 | 33% |
| 2013 | 1124 | 1289 | 9 | 56% |
| 2014 | 959 | 959 | 2 | 0% |
| 2015 | 992 | 992 | 4 | 25% |
| 2016 | 1076 | 1046 | 8 | 50% |
| 2017 | 1195 | 1253 | 9 | 67% |
| 2018 | 990 | 967 | 8 | 12% |
| 2019 | 1110 | 1072 | 7 | 57% |
| 2020 | 979 | 975 | 8 | 38% |
| 2021 | 757 | 751 | 18 | 11% |
| 2022 | 984 | 984 | 7 | 43% |
| 2023 | 894 | 895 | 16 | 25% |
| 2024 | 1032 | 1042 | 8 | 50% |
| 2025 | 987 | 1059 | 13 | 31% |
| 2026 | 979 | 979 | 8 | 25% |

Contínuo 2008→2026 (só dinheiro): US$ 839, -0.9% ao ano, pior queda -41%, 152 trades.

Contínuo 2008→2026 (alavancada): US$ 873, -0.7% ao ano, pior queda -42%, 172 trades.

## Critério pré-registrado

- R médio ≥ +0,20: NÃO PASSOU
- IC95 acima de zero: NÃO PASSOU
- sem os 5 maiores > 0: NÃO PASSOU
- excesso sobre o acaso ≥ +0,15: NÃO PASSOU

**Veredito: REPROVADA** (precisa passar nos 4).