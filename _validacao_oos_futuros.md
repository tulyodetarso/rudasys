# Teste fora da amostra — commodity, indice

Base: dados/_base_oos.parquet. Sinais A: 75; fora pelo filtro de liquidez: 0; trades simulados: 75; descartados por preço faltando: 0.

## Por trade

- Trades 75 · acerto 21% · R médio -0.080 · IC95 por mês [-0.65; +0.62] · mediana -1.02
- Sem os 5 maiores: -0.688
- Entradas ao acaso (mesmas ações, mesmo stop/alvo em %): R médio +0.005 (n=1500) → excesso -0.084

| Período | Trades | R médio |
|---|---:|---:|
| 2007–2012 | 35 | -0.374 |
| 2013–2018 | 15 | +0.103 |
| 2019–2026 | 25 | +0.222 |

## Conta de US$ 1.000 (risco 2%, até 5 posições, 1 por setor)

| Ano | Só dinheiro | Alavancada | Trades | Acerto |
|---|---:|---:|---:|---:|
| 2008 | 989 | 989 | 3 | 33% |
| 2009 | 967 | 941 | 6 | 33% |
| 2010 | 961 | 1090 | 7 | 29% |
| 2011 | 972 | 959 | 2 | 0% |
| 2012 | 971 | 939 | 2 | 0% |
| 2013 | 976 | 959 | 2 | 0% |
| 2014 | 1000 | 1000 | 0 | — |
| 2015 | 989 | 979 | 1 | 0% |
| 2016 | 947 | 1076 | 3 | 0% |
| 2017 | 1047 | 1019 | 3 | 33% |
| 2018 | 1019 | 1019 | 1 | 100% |
| 2019 | 926 | 842 | 6 | 0% |
| 2020 | 1105 | 1200 | 1 | 100% |
| 2021 | 1031 | 1019 | 4 | 25% |
| 2022 | 967 | 967 | 2 | 50% |
| 2023 | 1000 | 940 | 0 | nan% |
| 2024 | 993 | 1146 | 1 | 0% |
| 2025 | 1024 | 1024 | 1 | 100% |
| 2026 | 933 | 932 | 3 | 0% |

Contínuo 2008→2026 (só dinheiro): US$ 872, -0.7% ao ano, pior queda -18%, 43 trades.

Contínuo 2008→2026 (alavancada): US$ 1038, +0.2% ao ano, pior queda -26%, 55 trades.