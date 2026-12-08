# Carteira simulada (como o Rudá opera)

Período de desenvolvimento: 2008-01-01 → 2024-10-03 (cofre de 2025 em diante segue trancado). Só ações.
Regras: até 5 posições, 1 por setor, risco 2% (A) / 1% (B), MME5 na curva de capital baixa a mão.
Cobertura dos dados: setor 93% dos sinais, earnings 99% (sem dado = não filtra).

## As 12 melhores combinações

| setup         | filtro                     | classes   | saída             |   sinais |   trades |   trades_ano |   acerto |   expectativa_R |   retorno_total |   ao_ano |   pior_queda |
|:--------------|:---------------------------|:----------|:------------------|---------:|---------:|-------------:|---------:|----------------:|----------------:|---------:|-------------:|
| caixote       | mercado                    | A e B     | alvo fixo         |    29369 |     1672 |      109.014 |    0.285 |           0.110 |           1.819 |    0.070 |       -0.466 |
| caixote + LTB | mercado                    | A e B     | gestão Rudá       |    52327 |     1462 |       95.322 |    0.252 |           0.058 |           1.237 |    0.054 |       -0.511 |
| caixote + LTB | sem filtro                 | só A      | gestão Rudá       |    11102 |     1595 |       95.238 |    0.248 |           0.058 |           1.219 |    0.049 |       -0.528 |
| caixote       | mercado + setor + earnings | só A      | alvo fixo         |     1037 |      582 |       38.055 |    0.316 |           0.052 |           0.798 |    0.039 |       -0.479 |
| LTB           | mercado + setor + earnings | A e B     | alvo fixo         |    15850 |     1257 |       81.956 |    0.368 |           0.080 |           0.503 |    0.027 |       -0.437 |
| caixote + LTB | sem filtro                 | só A      | gestão + pirâmide |    11102 |     1595 |       95.238 |    0.248 |           0.053 |           0.498 |    0.024 |       -0.571 |
| caixote       | mercado                    | só A      | alvo fixo         |     1498 |      800 |       52.309 |    0.311 |           0.025 |           0.399 |    0.022 |       -0.564 |
| caixote + LTB | mercado                    | A e B     | gestão + pirâmide |    52327 |     1462 |       95.322 |    0.250 |           0.043 |           0.393 |    0.022 |       -0.525 |
| LTB           | mercado                    | A e B     | gestão Rudá       |    22958 |     1316 |       85.803 |    0.244 |           0.067 |           0.344 |    0.019 |       -0.567 |
| caixote + LTB | mercado                    | A e B     | alvo fixo         |    52327 |     1462 |       95.322 |    0.338 |           0.022 |           0.344 |    0.019 |       -0.506 |
| caixote + LTB | earnings                   | A e B     | gestão + pirâmide |    66061 |     2015 |      120.297 |    0.245 |           0.055 |           0.376 |    0.019 |       -0.539 |
| caixote + LTB | earnings                   | A e B     | gestão Rudá       |    66061 |     2015 |      120.297 |    0.245 |           0.044 |           0.361 |    0.019 |       -0.504 |

## Tudo

| setup         | filtro                     | classes   | saída             |   sinais |   trades |   trades_ano |   acerto |   expectativa_R |   retorno_total |   ao_ano |   pior_queda |
|:--------------|:---------------------------|:----------|:------------------|---------:|---------:|-------------:|---------:|----------------:|----------------:|---------:|-------------:|
| caixote       | sem filtro                 | A e B     | alvo fixo         |    39265 |     2382 |      142.208 |    0.268 |           0.022 |           0.312 |    0.016 |       -0.556 |
| caixote       | sem filtro                 | A e B     | gestão Rudá       |    39265 |     2382 |      142.208 |    0.252 |           0.000 |          -0.468 |   -0.037 |       -0.634 |
| caixote       | sem filtro                 | A e B     | gestão + pirâmide |    39265 |     2382 |      142.208 |    0.251 |           0.001 |          -0.379 |   -0.028 |       -0.645 |
| caixote       | sem filtro                 | só A      | alvo fixo         |     1911 |     1030 |       61.583 |    0.289 |          -0.007 |           0.049 |    0.003 |       -0.597 |
| caixote       | sem filtro                 | só A      | gestão Rudá       |     1911 |     1030 |       61.583 |    0.240 |          -0.025 |          -0.599 |   -0.053 |       -0.785 |
| caixote       | sem filtro                 | só A      | gestão + pirâmide |     1911 |     1030 |       61.583 |    0.240 |          -0.038 |          -0.618 |   -0.056 |       -0.796 |
| caixote       | mercado                    | A e B     | alvo fixo         |    29369 |     1672 |      109.014 |    0.285 |           0.110 |           1.819 |    0.070 |       -0.466 |
| caixote       | mercado                    | A e B     | gestão Rudá       |    29369 |     1672 |      109.014 |    0.263 |           0.048 |           0.006 |    0.000 |       -0.639 |
| caixote       | mercado                    | A e B     | gestão + pirâmide |    29369 |     1672 |      109.014 |    0.263 |           0.035 |          -0.247 |   -0.018 |       -0.668 |
| caixote       | mercado                    | só A      | alvo fixo         |     1498 |      800 |       52.309 |    0.311 |           0.025 |           0.399 |    0.022 |       -0.564 |
| caixote       | mercado                    | só A      | gestão Rudá       |     1498 |      800 |       52.309 |    0.249 |          -0.010 |          -0.541 |   -0.050 |       -0.767 |
| caixote       | mercado                    | só A      | gestão + pirâmide |     1498 |      800 |       52.309 |    0.249 |          -0.018 |          -0.519 |   -0.047 |       -0.744 |
| caixote       | setor                      | A e B     | alvo fixo         |    27202 |     1941 |      115.879 |    0.267 |           0.013 |          -0.280 |   -0.019 |       -0.591 |
| caixote       | setor                      | A e B     | gestão Rudá       |    27202 |     1941 |      115.879 |    0.260 |          -0.005 |          -0.664 |   -0.063 |       -0.749 |
| caixote       | setor                      | A e B     | gestão + pirâmide |    27202 |     1941 |      115.879 |    0.260 |          -0.006 |          -0.729 |   -0.075 |       -0.801 |
| caixote       | setor                      | só A      | alvo fixo         |     1394 |      765 |       45.828 |    0.293 |          -0.019 |          -0.161 |   -0.010 |       -0.628 |
| caixote       | setor                      | só A      | gestão Rudá       |     1394 |      765 |       45.828 |    0.238 |          -0.056 |          -0.548 |   -0.047 |       -0.767 |
| caixote       | setor                      | só A      | gestão + pirâmide |     1394 |      765 |       45.828 |    0.238 |          -0.077 |          -0.622 |   -0.057 |       -0.799 |
| caixote       | earnings                   | A e B     | alvo fixo         |    35018 |     2318 |      138.387 |    0.259 |          -0.001 |          -0.369 |   -0.027 |       -0.642 |
| caixote       | earnings                   | A e B     | gestão Rudá       |    35018 |     2318 |      138.387 |    0.254 |           0.024 |           0.053 |    0.003 |       -0.674 |
| caixote       | earnings                   | A e B     | gestão + pirâmide |    35018 |     2318 |      138.387 |    0.254 |           0.031 |           0.120 |    0.007 |       -0.700 |
| caixote       | earnings                   | só A      | alvo fixo         |     1656 |      929 |       55.544 |    0.294 |           0.006 |           0.043 |    0.003 |       -0.548 |
| caixote       | earnings                   | só A      | gestão Rudá       |     1656 |      929 |       55.544 |    0.242 |          -0.024 |          -0.527 |   -0.044 |       -0.715 |
| caixote       | earnings                   | só A      | gestão + pirâmide |     1656 |      929 |       55.544 |    0.242 |          -0.040 |          -0.629 |   -0.058 |       -0.783 |
| caixote       | mercado + setor + earnings | A e B     | alvo fixo         |    20453 |     1655 |      107.906 |    0.245 |          -0.027 |          -0.511 |   -0.046 |       -0.776 |
| caixote       | mercado + setor + earnings | A e B     | gestão Rudá       |    20453 |     1655 |      107.906 |    0.236 |          -0.110 |          -0.795 |   -0.098 |       -0.812 |
| caixote       | mercado + setor + earnings | A e B     | gestão + pirâmide |    20453 |     1655 |      107.906 |    0.236 |          -0.128 |          -0.853 |   -0.118 |       -0.865 |
| caixote       | mercado + setor + earnings | só A      | alvo fixo         |     1037 |      582 |       38.055 |    0.316 |           0.052 |           0.798 |    0.039 |       -0.479 |
| caixote       | mercado + setor + earnings | só A      | gestão Rudá       |     1037 |      582 |       38.055 |    0.249 |          -0.027 |          -0.373 |   -0.030 |       -0.635 |
| caixote       | mercado + setor + earnings | só A      | gestão + pirâmide |     1037 |      582 |       38.055 |    0.249 |          -0.049 |          -0.449 |   -0.038 |       -0.671 |
| LTB           | sem filtro                 | A e B     | alvo fixo         |    34961 |     1800 |      107.479 |    0.384 |          -0.011 |          -0.362 |   -0.026 |       -0.514 |
| LTB           | sem filtro                 | A e B     | gestão Rudá       |    34961 |     1800 |      107.479 |    0.239 |           0.074 |           0.270 |    0.014 |       -0.541 |
| LTB           | sem filtro                 | A e B     | gestão + pirâmide |    34961 |     1800 |      107.479 |    0.238 |           0.080 |          -0.082 |   -0.005 |       -0.552 |
| LTB           | sem filtro                 | só A      | alvo fixo         |     9191 |     1485 |       88.670 |    0.394 |          -0.055 |          -0.966 |   -0.183 |       -0.971 |
| LTB           | sem filtro                 | só A      | gestão Rudá       |     9191 |     1485 |       88.670 |    0.240 |           0.006 |          -0.974 |   -0.196 |       -0.986 |
| LTB           | sem filtro                 | só A      | gestão + pirâmide |     9191 |     1485 |       88.670 |    0.240 |          -0.006 |          -0.984 |   -0.220 |       -0.992 |
| LTB           | mercado                    | A e B     | alvo fixo         |    22958 |     1316 |       85.803 |    0.387 |           0.002 |          -0.092 |   -0.006 |       -0.575 |
| LTB           | mercado                    | A e B     | gestão Rudá       |    22958 |     1316 |       85.803 |    0.244 |           0.067 |           0.344 |    0.019 |       -0.567 |
| LTB           | mercado                    | A e B     | gestão + pirâmide |    22958 |     1316 |       85.803 |    0.244 |           0.047 |          -0.067 |   -0.005 |       -0.582 |
| LTB           | mercado                    | só A      | alvo fixo         |     6054 |     1116 |       72.763 |    0.386 |          -0.083 |          -0.973 |   -0.209 |       -0.979 |
| LTB           | mercado                    | só A      | gestão Rudá       |     6054 |     1116 |       72.763 |    0.238 |          -0.014 |          -0.985 |   -0.239 |       -0.990 |
| LTB           | mercado                    | só A      | gestão + pirâmide |     6054 |     1116 |       72.763 |    0.238 |          -0.020 |          -0.991 |   -0.265 |       -0.994 |
| LTB           | setor                      | A e B     | alvo fixo         |    22984 |     1516 |       90.610 |    0.357 |           0.020 |          -0.076 |   -0.005 |       -0.304 |
| LTB           | setor                      | A e B     | gestão Rudá       |    22984 |     1516 |       90.610 |    0.214 |          -0.028 |          -0.375 |   -0.028 |       -0.600 |
| LTB           | setor                      | A e B     | gestão + pirâmide |    22984 |     1516 |       90.610 |    0.214 |          -0.035 |          -0.450 |   -0.035 |       -0.612 |
| LTB           | setor                      | só A      | alvo fixo         |     6049 |     1131 |       67.621 |    0.389 |          -0.053 |          -0.833 |   -0.101 |       -0.909 |
| LTB           | setor                      | só A      | gestão Rudá       |     6049 |     1131 |       67.621 |    0.235 |          -0.025 |          -0.954 |   -0.168 |       -0.965 |
| LTB           | setor                      | só A      | gestão + pirâmide |     6049 |     1131 |       67.621 |    0.235 |          -0.047 |          -0.964 |   -0.181 |       -0.972 |
| LTB           | earnings                   | A e B     | alvo fixo         |    31043 |     1851 |      110.524 |    0.372 |          -0.038 |          -0.951 |   -0.165 |       -0.962 |
| LTB           | earnings                   | A e B     | gestão Rudá       |    31043 |     1851 |      110.524 |    0.235 |           0.011 |          -0.961 |   -0.176 |       -0.984 |
| LTB           | earnings                   | A e B     | gestão + pirâmide |    31043 |     1851 |      110.524 |    0.234 |           0.000 |          -0.972 |   -0.192 |       -0.987 |
| LTB           | earnings                   | só A      | alvo fixo         |     7875 |     1438 |       85.864 |    0.392 |          -0.042 |          -0.946 |   -0.160 |       -0.957 |
| LTB           | earnings                   | só A      | gestão Rudá       |     7875 |     1438 |       85.864 |    0.243 |           0.024 |          -0.925 |   -0.143 |       -0.965 |
| LTB           | earnings                   | só A      | gestão + pirâmide |     7875 |     1438 |       85.864 |    0.243 |           0.012 |          -0.939 |   -0.154 |       -0.973 |
| LTB           | mercado + setor + earnings | A e B     | alvo fixo         |    15850 |     1257 |       81.956 |    0.368 |           0.080 |           0.503 |    0.027 |       -0.437 |
| LTB           | mercado + setor + earnings | A e B     | gestão Rudá       |    15850 |     1257 |       81.956 |    0.222 |          -0.011 |          -0.192 |   -0.014 |       -0.514 |
| LTB           | mercado + setor + earnings | A e B     | gestão + pirâmide |    15850 |     1257 |       81.956 |    0.222 |          -0.037 |          -0.349 |   -0.028 |       -0.500 |
| LTB           | mercado + setor + earnings | só A      | alvo fixo         |     3963 |      929 |       60.571 |    0.372 |          -0.079 |          -0.578 |   -0.055 |       -0.736 |
| LTB           | mercado + setor + earnings | só A      | gestão Rudá       |     3963 |      929 |       60.571 |    0.221 |          -0.065 |          -0.583 |   -0.055 |       -0.719 |
| LTB           | mercado + setor + earnings | só A      | gestão + pirâmide |     3963 |      929 |       60.571 |    0.221 |          -0.083 |          -0.610 |   -0.060 |       -0.744 |
| caixote + LTB | sem filtro                 | A e B     | alvo fixo         |    74226 |     2125 |      126.864 |    0.327 |          -0.007 |          -0.292 |   -0.020 |       -0.582 |
| caixote + LTB | sem filtro                 | A e B     | gestão Rudá       |    74226 |     2125 |      126.864 |    0.245 |           0.023 |          -0.207 |   -0.014 |       -0.585 |
| caixote + LTB | sem filtro                 | A e B     | gestão + pirâmide |    74226 |     2125 |      126.864 |    0.243 |           0.022 |          -0.371 |   -0.027 |       -0.602 |
| caixote + LTB | sem filtro                 | só A      | alvo fixo         |    11102 |     1595 |       95.238 |    0.367 |           0.005 |          -0.089 |   -0.006 |       -0.540 |
| caixote + LTB | sem filtro                 | só A      | gestão Rudá       |    11102 |     1595 |       95.238 |    0.248 |           0.058 |           1.219 |    0.049 |       -0.528 |
| caixote + LTB | sem filtro                 | só A      | gestão + pirâmide |    11102 |     1595 |       95.238 |    0.248 |           0.053 |           0.498 |    0.024 |       -0.571 |
| caixote + LTB | mercado                    | A e B     | alvo fixo         |    52327 |     1462 |       95.322 |    0.338 |           0.022 |           0.344 |    0.019 |       -0.506 |
| caixote + LTB | mercado                    | A e B     | gestão Rudá       |    52327 |     1462 |       95.322 |    0.252 |           0.058 |           1.237 |    0.054 |       -0.511 |
| caixote + LTB | mercado                    | A e B     | gestão + pirâmide |    52327 |     1462 |       95.322 |    0.250 |           0.043 |           0.393 |    0.022 |       -0.525 |
| caixote + LTB | mercado                    | só A      | alvo fixo         |     7552 |     1181 |       77.001 |    0.355 |          -0.033 |          -0.601 |   -0.058 |       -0.721 |
| caixote + LTB | mercado                    | só A      | gestão Rudá       |     7552 |     1181 |       77.001 |    0.241 |           0.015 |          -0.160 |   -0.011 |       -0.677 |
| caixote + LTB | mercado                    | só A      | gestão + pirâmide |     7552 |     1181 |       77.001 |    0.241 |           0.009 |          -0.415 |   -0.034 |       -0.769 |
| caixote + LTB | setor                      | A e B     | alvo fixo         |    50186 |     1752 |      104.596 |    0.315 |          -0.016 |          -0.930 |   -0.147 |       -0.958 |
| caixote + LTB | setor                      | A e B     | gestão Rudá       |    50186 |     1752 |      104.596 |    0.232 |          -0.062 |          -0.993 |   -0.255 |       -0.995 |
| caixote + LTB | setor                      | A e B     | gestão + pirâmide |    50186 |     1752 |      104.596 |    0.230 |          -0.081 |          -0.989 |   -0.238 |       -0.992 |
| caixote + LTB | setor                      | só A      | alvo fixo         |     7443 |     1259 |       75.274 |    0.357 |          -0.056 |          -0.731 |   -0.076 |       -0.774 |
| caixote + LTB | setor                      | só A      | gestão Rudá       |     7443 |     1259 |       75.274 |    0.232 |          -0.053 |          -0.795 |   -0.090 |       -0.848 |
| caixote + LTB | setor                      | só A      | gestão + pirâmide |     7443 |     1259 |       75.274 |    0.232 |          -0.052 |          -0.818 |   -0.097 |       -0.884 |
| caixote + LTB | earnings                   | A e B     | alvo fixo         |    66061 |     2015 |      120.297 |    0.326 |           0.001 |          -0.274 |   -0.019 |       -0.455 |
| caixote + LTB | earnings                   | A e B     | gestão Rudá       |    66061 |     2015 |      120.297 |    0.245 |           0.044 |           0.361 |    0.019 |       -0.504 |
| caixote + LTB | earnings                   | A e B     | gestão + pirâmide |    66061 |     2015 |      120.297 |    0.245 |           0.055 |           0.376 |    0.019 |       -0.539 |
| caixote + LTB | earnings                   | só A      | alvo fixo         |     9531 |     1535 |       91.656 |    0.367 |          -0.016 |          -0.922 |   -0.141 |       -0.976 |
| caixote + LTB | earnings                   | só A      | gestão Rudá       |     9531 |     1535 |       91.656 |    0.251 |           0.053 |          -0.776 |   -0.085 |       -0.972 |
| caixote + LTB | earnings                   | só A      | gestão + pirâmide |     9531 |     1535 |       91.656 |    0.250 |           0.057 |          -0.832 |   -0.101 |       -0.982 |
| caixote + LTB | mercado + setor + earnings | A e B     | alvo fixo         |    36303 |     1408 |       91.801 |    0.311 |          -0.018 |          -0.553 |   -0.051 |       -0.796 |
| caixote + LTB | mercado + setor + earnings | A e B     | gestão Rudá       |    36303 |     1408 |       91.801 |    0.227 |          -0.011 |          -0.128 |   -0.009 |       -0.701 |
| caixote + LTB | mercado + setor + earnings | A e B     | gestão + pirâmide |    36303 |     1408 |       91.801 |    0.226 |          -0.011 |          -0.242 |   -0.018 |       -0.728 |
| caixote + LTB | mercado + setor + earnings | só A      | alvo fixo         |     5000 |      968 |       63.114 |    0.361 |          -0.054 |          -0.500 |   -0.044 |       -0.745 |
| caixote + LTB | mercado + setor + earnings | só A      | gestão Rudá       |     5000 |      968 |       63.114 |    0.238 |          -0.027 |          -0.908 |   -0.144 |       -0.954 |
| caixote + LTB | mercado + setor + earnings | só A      | gestão + pirâmide |     5000 |      968 |       63.114 |    0.238 |          -0.016 |          -0.914 |   -0.148 |       -0.961 |
