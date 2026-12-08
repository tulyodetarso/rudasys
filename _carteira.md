# Carteira simulada (como o Rudá opera)

Período de desenvolvimento: 2008-01-01 → 2024-10-03 (cofre de 2025 em diante segue trancado). Só ações.
Regras: até 5 posições, 1 por setor, risco 2% (A) / 1% (B), MME5 na curva de capital baixa a mão.
Cobertura dos dados: setor 93% dos sinais, earnings 99% (sem dado = não filtra).

## As 12 melhores combinações

| setup         | filtro                     | classes   | saída                  |   sinais |   trades |   trades_ano |   acerto |   expectativa_R |   retorno_total |   ao_ano |   pior_queda |
|:--------------|:---------------------------|:----------|:-----------------------|---------:|---------:|-------------:|---------:|----------------:|----------------:|---------:|-------------:|
| caixote v1    | mercado + setor + earnings | só A      | EMA5 / 2 camadas       |     1038 |      578 |       37.794 |    0.317 |           0.105 |           0.899 |    0.043 |       -0.540 |
| caixote v1    | mercado + setor + earnings | só A      | + pirâmide             |     1038 |      578 |       37.794 |    0.311 |           0.120 |           0.884 |    0.042 |       -0.506 |
| caixa Rudá v3 | sem filtro                 | A e B     | trailing pivô / antiga |    65820 |     2746 |      163.939 |    0.333 |           0.061 |           0.977 |    0.042 |       -0.860 |
| caixa Rudá v3 | earnings                   | A e B     | trailing pivô / antiga |    65820 |     2746 |      163.939 |    0.333 |           0.061 |           0.977 |    0.042 |       -0.860 |
| caixa Rudá v3 | mercado                    | A e B     | trailing pivô / antiga |    48030 |     1938 |      126.357 |    0.317 |           0.053 |           0.798 |    0.039 |       -0.858 |
| LTB           | mercado + setor + earnings | A e B     | EMA5 / 2 camadas       |    15979 |     1302 |       84.890 |    0.266 |           0.093 |           0.767 |    0.038 |       -0.487 |
| LTB           | sem filtro                 | A e B     | trailing pivô / antiga |    35365 |     2136 |      127.542 |    0.245 |           0.083 |           0.810 |    0.036 |       -0.514 |
| caixote v1    | mercado                    | só A      | EMA5 / 2 camadas       |     1499 |      775 |       50.675 |    0.303 |           0.070 |           0.692 |    0.035 |       -0.661 |
| caixa Rudá v3 | mercado                    | só A      | trailing pivô / antiga |     5850 |     1469 |       95.796 |    0.311 |           0.057 |           0.624 |    0.032 |       -0.897 |
| caixote v1    | mercado                    | só A      | + pirâmide             |     1499 |      775 |       50.675 |    0.299 |           0.079 |           0.526 |    0.028 |       -0.699 |
| caixote v1    | mercado + setor + earnings | só A      | trailing pivô / antiga |     1038 |      578 |       37.794 |    0.266 |           0.051 |           0.497 |    0.027 |       -0.549 |
| LTB           | mercado + setor + earnings | A e B     | + pirâmide             |    15979 |     1302 |       84.890 |    0.266 |           0.097 |           0.450 |    0.025 |       -0.576 |

## Tudo

| setup         | filtro                     | classes   | saída                  |   sinais |   trades |   trades_ano |   acerto |   expectativa_R |   retorno_total |   ao_ano |   pior_queda |
|:--------------|:---------------------------|:----------|:-----------------------|---------:|---------:|-------------:|---------:|----------------:|----------------:|---------:|-------------:|
| caixa Rudá v3 | sem filtro                 | A e B     | alvo fixo              |    65820 |     2746 |      163.939 |    0.315 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | sem filtro                 | A e B     | trailing pivô / antiga |    65820 |     2746 |      163.939 |    0.333 |           0.061 |           0.977 |    0.042 |       -0.860 |
| caixa Rudá v3 | sem filtro                 | A e B     | EMA5 / 2 camadas       |    65820 |     2746 |      163.939 |    0.402 |           0.036 |           0.426 |    0.021 |       -0.889 |
| caixa Rudá v3 | sem filtro                 | A e B     | + pirâmide             |    65820 |     2746 |      163.939 |    0.374 |           0.019 |          -0.132 |   -0.008 |       -0.946 |
| caixa Rudá v3 | sem filtro                 | só A      | alvo fixo              |     7603 |     1917 |      114.465 |    0.283 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | sem filtro                 | só A      | trailing pivô / antiga |     7603 |     1917 |      114.465 |    0.307 |           0.012 |          -0.556 |   -0.047 |       -0.947 |
| caixa Rudá v3 | sem filtro                 | só A      | EMA5 / 2 camadas       |     7603 |     1917 |      114.465 |    0.374 |          -0.010 |          -0.708 |   -0.071 |       -0.952 |
| caixa Rudá v3 | sem filtro                 | só A      | + pirâmide             |     7603 |     1917 |      114.465 |    0.338 |          -0.020 |          -0.866 |   -0.113 |       -0.975 |
| caixa Rudá v3 | mercado                    | A e B     | alvo fixo              |    48030 |     1938 |      126.357 |    0.314 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | mercado                    | A e B     | trailing pivô / antiga |    48030 |     1938 |      126.357 |    0.317 |           0.053 |           0.798 |    0.039 |       -0.858 |
| caixa Rudá v3 | mercado                    | A e B     | EMA5 / 2 camadas       |    48030 |     1938 |      126.357 |    0.395 |           0.028 |          -0.080 |   -0.005 |       -0.878 |
| caixa Rudá v3 | mercado                    | A e B     | + pirâmide             |    48030 |     1938 |      126.357 |    0.366 |           0.009 |          -0.398 |   -0.033 |       -0.926 |
| caixa Rudá v3 | mercado                    | só A      | alvo fixo              |     5850 |     1469 |       95.796 |    0.291 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | mercado                    | só A      | trailing pivô / antiga |     5850 |     1469 |       95.796 |    0.311 |           0.057 |           0.624 |    0.032 |       -0.897 |
| caixa Rudá v3 | mercado                    | só A      | EMA5 / 2 camadas       |     5850 |     1469 |       95.796 |    0.383 |           0.041 |           0.174 |    0.011 |       -0.896 |
| caixa Rudá v3 | mercado                    | só A      | + pirâmide             |     5850 |     1469 |       95.796 |    0.345 |           0.038 |          -0.348 |   -0.027 |       -0.919 |
| caixa Rudá v3 | setor                      | A e B     | alvo fixo              |    46300 |     2199 |      131.282 |    0.304 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | setor                      | A e B     | trailing pivô / antiga |    46300 |     2199 |      131.282 |    0.317 |          -0.016 |          -0.593 |   -0.052 |       -0.799 |
| caixa Rudá v3 | setor                      | A e B     | EMA5 / 2 camadas       |    46300 |     2199 |      131.282 |    0.392 |          -0.022 |          -0.788 |   -0.088 |       -0.865 |
| caixa Rudá v3 | setor                      | A e B     | + pirâmide             |    46300 |     2199 |      131.282 |    0.363 |          -0.066 |          -0.897 |   -0.127 |       -0.945 |
| caixa Rudá v3 | setor                      | só A      | alvo fixo              |     5824 |     1500 |       89.566 |    0.270 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | setor                      | só A      | trailing pivô / antiga |     5824 |     1500 |       89.566 |    0.303 |          -0.029 |          -0.366 |   -0.027 |       -0.787 |
| caixa Rudá v3 | setor                      | só A      | EMA5 / 2 camadas       |     5824 |     1500 |       89.566 |    0.375 |          -0.046 |          -0.713 |   -0.072 |       -0.881 |
| caixa Rudá v3 | setor                      | só A      | + pirâmide             |     5824 |     1500 |       89.566 |    0.341 |          -0.067 |          -0.846 |   -0.106 |       -0.941 |
| caixa Rudá v3 | earnings                   | A e B     | alvo fixo              |    65820 |     2746 |      163.939 |    0.315 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | earnings                   | A e B     | trailing pivô / antiga |    65820 |     2746 |      163.939 |    0.333 |           0.061 |           0.977 |    0.042 |       -0.860 |
| caixa Rudá v3 | earnings                   | A e B     | EMA5 / 2 camadas       |    65820 |     2746 |      163.939 |    0.402 |           0.036 |           0.426 |    0.021 |       -0.889 |
| caixa Rudá v3 | earnings                   | A e B     | + pirâmide             |    65820 |     2746 |      163.939 |    0.374 |           0.019 |          -0.132 |   -0.008 |       -0.946 |
| caixa Rudá v3 | earnings                   | só A      | alvo fixo              |     7603 |     1917 |      114.465 |    0.283 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | earnings                   | só A      | trailing pivô / antiga |     7603 |     1917 |      114.465 |    0.307 |           0.012 |          -0.556 |   -0.047 |       -0.947 |
| caixa Rudá v3 | earnings                   | só A      | EMA5 / 2 camadas       |     7603 |     1917 |      114.465 |    0.374 |          -0.010 |          -0.708 |   -0.071 |       -0.952 |
| caixa Rudá v3 | earnings                   | só A      | + pirâmide             |     7603 |     1917 |      114.465 |    0.338 |          -0.020 |          -0.866 |   -0.113 |       -0.975 |
| caixa Rudá v3 | mercado + setor + earnings | A e B     | alvo fixo              |    38075 |     1787 |      116.512 |    0.304 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | mercado + setor + earnings | A e B     | trailing pivô / antiga |    38075 |     1787 |      116.512 |    0.310 |          -0.034 |          -0.654 |   -0.067 |       -0.842 |
| caixa Rudá v3 | mercado + setor + earnings | A e B     | EMA5 / 2 camadas       |    38075 |     1787 |      116.512 |    0.389 |          -0.035 |          -0.756 |   -0.088 |       -0.879 |
| caixa Rudá v3 | mercado + setor + earnings | A e B     | + pirâmide             |    38075 |     1787 |      116.512 |    0.360 |          -0.065 |          -0.848 |   -0.116 |       -0.917 |
| caixa Rudá v3 | mercado + setor + earnings | só A      | alvo fixo              |     4844 |     1270 |       82.819 |    0.272 |         nan     |         nan     |   -1.000 |      nan     |
| caixa Rudá v3 | mercado + setor + earnings | só A      | trailing pivô / antiga |     4844 |     1270 |       82.819 |    0.302 |          -0.027 |          -0.393 |   -0.032 |       -0.887 |
| caixa Rudá v3 | mercado + setor + earnings | só A      | EMA5 / 2 camadas       |     4844 |     1270 |       82.819 |    0.374 |          -0.035 |          -0.554 |   -0.051 |       -0.882 |
| caixa Rudá v3 | mercado + setor + earnings | só A      | + pirâmide             |     4844 |     1270 |       82.819 |    0.339 |          -0.055 |          -0.760 |   -0.089 |       -0.928 |
| caixote v1    | sem filtro                 | A e B     | alvo fixo              |    39280 |     2348 |      140.178 |    0.253 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | sem filtro                 | A e B     | trailing pivô / antiga |    39280 |     2348 |      140.178 |    0.240 |          -0.024 |          -0.522 |   -0.043 |       -0.534 |
| caixote v1    | sem filtro                 | A e B     | EMA5 / 2 camadas       |    39280 |     2348 |      140.178 |    0.286 |           0.029 |          -0.040 |   -0.002 |       -0.573 |
| caixote v1    | sem filtro                 | A e B     | + pirâmide             |    39280 |     2348 |      140.178 |    0.277 |           0.011 |          -0.493 |   -0.040 |       -0.673 |
| caixote v1    | sem filtro                 | só A      | alvo fixo              |     1912 |     1023 |       61.164 |    0.298 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | sem filtro                 | só A      | trailing pivô / antiga |     1912 |     1023 |       61.164 |    0.250 |           0.005 |           0.090 |    0.005 |       -0.613 |
| caixote v1    | sem filtro                 | só A      | EMA5 / 2 camadas       |     1912 |     1023 |       61.164 |    0.280 |          -0.022 |          -0.419 |   -0.032 |       -0.736 |
| caixote v1    | sem filtro                 | só A      | + pirâmide             |     1912 |     1023 |       61.164 |    0.275 |          -0.058 |          -0.673 |   -0.065 |       -0.874 |
| caixote v1    | mercado                    | A e B     | alvo fixo              |    29382 |     1675 |      109.210 |    0.268 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | mercado                    | A e B     | trailing pivô / antiga |    29382 |     1675 |      109.210 |    0.238 |          -0.075 |          -0.687 |   -0.073 |       -0.696 |
| caixote v1    | mercado                    | A e B     | EMA5 / 2 camadas       |    29382 |     1675 |      109.210 |    0.295 |          -0.016 |          -0.451 |   -0.038 |       -0.666 |
| caixote v1    | mercado                    | A e B     | + pirâmide             |    29382 |     1675 |      109.210 |    0.288 |          -0.010 |          -0.417 |   -0.035 |       -0.647 |
| caixote v1    | mercado                    | só A      | alvo fixo              |     1499 |      775 |       50.675 |    0.323 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | mercado                    | só A      | trailing pivô / antiga |     1499 |      775 |       50.675 |    0.262 |           0.049 |           0.286 |    0.017 |       -0.623 |
| caixote v1    | mercado                    | só A      | EMA5 / 2 camadas       |     1499 |      775 |       50.675 |    0.303 |           0.070 |           0.692 |    0.035 |       -0.661 |
| caixote v1    | mercado                    | só A      | + pirâmide             |     1499 |      775 |       50.675 |    0.299 |           0.079 |           0.526 |    0.028 |       -0.699 |
| caixote v1    | setor                      | A e B     | alvo fixo              |    27212 |     1917 |      114.447 |    0.258 |          -0.033 |          -0.580 |   -0.051 |       -0.733 |
| caixote v1    | setor                      | A e B     | trailing pivô / antiga |    27212 |     1917 |      114.447 |    0.247 |          -0.057 |          -0.729 |   -0.075 |       -0.797 |
| caixote v1    | setor                      | A e B     | EMA5 / 2 camadas       |    27212 |     1917 |      114.447 |    0.300 |          -0.015 |          -0.727 |   -0.075 |       -0.800 |
| caixote v1    | setor                      | A e B     | + pirâmide             |    27212 |     1917 |      114.447 |    0.292 |          -0.050 |          -0.851 |   -0.108 |       -0.888 |
| caixote v1    | setor                      | só A      | alvo fixo              |     1395 |      767 |       45.948 |    0.312 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | setor                      | só A      | trailing pivô / antiga |     1395 |      767 |       45.948 |    0.252 |          -0.007 |           0.170 |    0.009 |       -0.667 |
| caixote v1    | setor                      | só A      | EMA5 / 2 camadas       |     1395 |      767 |       45.948 |    0.304 |           0.007 |          -0.122 |   -0.008 |       -0.632 |
| caixote v1    | setor                      | só A      | + pirâmide             |     1395 |      767 |       45.948 |    0.304 |           0.002 |          -0.027 |   -0.002 |       -0.664 |
| caixote v1    | earnings                   | A e B     | alvo fixo              |    35031 |     2301 |      137.372 |    0.254 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | earnings                   | A e B     | trailing pivô / antiga |    35031 |     2301 |      137.372 |    0.245 |          -0.023 |          -0.527 |   -0.044 |       -0.669 |
| caixote v1    | earnings                   | A e B     | EMA5 / 2 camadas       |    35031 |     2301 |      137.372 |    0.291 |           0.013 |          -0.335 |   -0.024 |       -0.678 |
| caixote v1    | earnings                   | A e B     | + pirâmide             |    35031 |     2301 |      137.372 |    0.279 |          -0.008 |          -0.534 |   -0.045 |       -0.731 |
| caixote v1    | earnings                   | só A      | alvo fixo              |     1657 |      932 |       55.723 |    0.308 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | earnings                   | só A      | trailing pivô / antiga |     1657 |      932 |       55.723 |    0.261 |           0.034 |           0.401 |    0.020 |       -0.454 |
| caixote v1    | earnings                   | só A      | EMA5 / 2 camadas       |     1657 |      932 |       55.723 |    0.286 |          -0.013 |          -0.281 |   -0.020 |       -0.658 |
| caixote v1    | earnings                   | só A      | + pirâmide             |     1657 |      932 |       55.723 |    0.279 |          -0.045 |          -0.571 |   -0.049 |       -0.831 |
| caixote v1    | mercado + setor + earnings | A e B     | alvo fixo              |    20462 |     1555 |      101.386 |    0.248 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | mercado + setor + earnings | A e B     | trailing pivô / antiga |    20462 |     1555 |      101.386 |    0.227 |          -0.105 |          -0.745 |   -0.085 |       -0.805 |
| caixote v1    | mercado + setor + earnings | A e B     | EMA5 / 2 camadas       |    20462 |     1555 |      101.386 |    0.274 |          -0.045 |          -0.567 |   -0.053 |       -0.787 |
| caixote v1    | mercado + setor + earnings | A e B     | + pirâmide             |    20462 |     1555 |      101.386 |    0.270 |          -0.094 |          -0.795 |   -0.098 |       -0.838 |
| caixote v1    | mercado + setor + earnings | só A      | alvo fixo              |     1038 |      578 |       37.794 |    0.336 |         nan     |         nan     |   -1.000 |      nan     |
| caixote v1    | mercado + setor + earnings | só A      | trailing pivô / antiga |     1038 |      578 |       37.794 |    0.266 |           0.051 |           0.497 |    0.027 |       -0.549 |
| caixote v1    | mercado + setor + earnings | só A      | EMA5 / 2 camadas       |     1038 |      578 |       37.794 |    0.317 |           0.105 |           0.899 |    0.043 |       -0.540 |
| caixote v1    | mercado + setor + earnings | só A      | + pirâmide             |     1038 |      578 |       37.794 |    0.311 |           0.120 |           0.884 |    0.042 |       -0.506 |
| LTB           | sem filtro                 | A e B     | alvo fixo              |    35365 |     2136 |      127.542 |    0.380 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | sem filtro                 | A e B     | trailing pivô / antiga |    35365 |     2136 |      127.542 |    0.245 |           0.083 |           0.810 |    0.036 |       -0.514 |
| LTB           | sem filtro                 | A e B     | EMA5 / 2 camadas       |    35365 |     2136 |      127.542 |    0.262 |           0.026 |          -0.479 |   -0.038 |       -0.649 |
| LTB           | sem filtro                 | A e B     | + pirâmide             |    35365 |     2136 |      127.542 |    0.258 |          -0.008 |          -0.859 |   -0.111 |       -0.872 |
| LTB           | sem filtro                 | só A      | alvo fixo              |     9283 |     1760 |      105.091 |    0.388 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | sem filtro                 | só A      | trailing pivô / antiga |     9283 |     1760 |      105.091 |    0.239 |           0.043 |           0.054 |    0.003 |       -0.641 |
| LTB           | sem filtro                 | só A      | EMA5 / 2 camadas       |     9283 |     1760 |      105.091 |    0.265 |           0.005 |          -0.425 |   -0.033 |       -0.686 |
| LTB           | sem filtro                 | só A      | + pirâmide             |     9283 |     1760 |      105.091 |    0.262 |          -0.035 |          -0.772 |   -0.084 |       -0.791 |
| LTB           | mercado                    | A e B     | alvo fixo              |    23178 |     1545 |      100.734 |    0.379 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | mercado                    | A e B     | trailing pivô / antiga |    23178 |     1545 |      100.734 |    0.244 |           0.054 |           0.231 |    0.014 |       -0.718 |
| LTB           | mercado                    | A e B     | EMA5 / 2 camadas       |    23178 |     1545 |      100.734 |    0.258 |           0.014 |          -0.484 |   -0.042 |       -0.774 |
| LTB           | mercado                    | A e B     | + pirâmide             |    23178 |     1545 |      100.734 |    0.256 |          -0.029 |          -0.811 |   -0.103 |       -0.828 |
| LTB           | mercado                    | só A      | alvo fixo              |     6108 |     1297 |       84.564 |    0.383 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | mercado                    | só A      | trailing pivô / antiga |     6108 |     1297 |       84.564 |    0.238 |           0.033 |          -0.156 |   -0.011 |       -0.544 |
| LTB           | mercado                    | só A      | EMA5 / 2 camadas       |     6108 |     1297 |       84.564 |    0.273 |          -0.013 |          -0.500 |   -0.044 |       -0.702 |
| LTB           | mercado                    | só A      | + pirâmide             |     6108 |     1297 |       84.564 |    0.267 |          -0.071 |          -0.785 |   -0.095 |       -0.820 |
| LTB           | setor                      | A e B     | alvo fixo              |    23205 |     1692 |      101.130 |    0.355 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | setor                      | A e B     | trailing pivô / antiga |    23205 |     1692 |      101.130 |    0.225 |          -0.012 |          -0.927 |   -0.145 |       -0.979 |
| LTB           | setor                      | A e B     | EMA5 / 2 camadas       |    23205 |     1692 |      101.130 |    0.259 |           0.040 |           0.276 |    0.015 |       -0.581 |
| LTB           | setor                      | A e B     | + pirâmide             |    23205 |     1692 |      101.130 |    0.257 |           0.018 |          -0.345 |   -0.025 |       -0.677 |
| LTB           | setor                      | só A      | alvo fixo              |     6114 |     1334 |       79.758 |    0.391 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | setor                      | só A      | trailing pivô / antiga |     6114 |     1334 |       79.758 |    0.233 |           0.009 |           0.018 |    0.001 |       -0.677 |
| LTB           | setor                      | só A      | EMA5 / 2 camadas       |     6114 |     1334 |       79.758 |    0.268 |          -0.014 |          -0.425 |   -0.033 |       -0.679 |
| LTB           | setor                      | só A      | + pirâmide             |     6114 |     1334 |       79.758 |    0.266 |          -0.027 |          -0.613 |   -0.055 |       -0.728 |
| LTB           | earnings                   | A e B     | alvo fixo              |    31374 |     2112 |      126.109 |    0.372 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | earnings                   | A e B     | trailing pivô / antiga |    31374 |     2112 |      126.109 |    0.243 |           0.092 |           0.461 |    0.023 |       -0.722 |
| LTB           | earnings                   | A e B     | EMA5 / 2 camadas       |    31374 |     2112 |      126.109 |    0.260 |           0.063 |          -0.044 |   -0.003 |       -0.591 |
| LTB           | earnings                   | A e B     | + pirâmide             |    31374 |     2112 |      126.109 |    0.256 |           0.047 |          -0.575 |   -0.050 |       -0.730 |
| LTB           | earnings                   | só A      | alvo fixo              |     7939 |     1704 |      101.747 |    0.380 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | earnings                   | só A      | trailing pivô / antiga |     7939 |     1704 |      101.747 |    0.234 |           0.049 |           0.479 |    0.024 |       -0.650 |
| LTB           | earnings                   | só A      | EMA5 / 2 camadas       |     7939 |     1704 |      101.747 |    0.255 |           0.008 |          -0.347 |   -0.025 |       -0.666 |
| LTB           | earnings                   | só A      | + pirâmide             |     7939 |     1704 |      101.747 |    0.252 |          -0.033 |          -0.703 |   -0.070 |       -0.729 |
| LTB           | mercado + setor + earnings | A e B     | alvo fixo              |    15979 |     1302 |       84.890 |    0.370 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | mercado + setor + earnings | A e B     | trailing pivô / antiga |    15979 |     1302 |       84.890 |    0.237 |           0.058 |          -0.873 |   -0.126 |       -0.960 |
| LTB           | mercado + setor + earnings | A e B     | EMA5 / 2 camadas       |    15979 |     1302 |       84.890 |    0.266 |           0.093 |           0.767 |    0.038 |       -0.487 |
| LTB           | mercado + setor + earnings | A e B     | + pirâmide             |    15979 |     1302 |       84.890 |    0.266 |           0.097 |           0.450 |    0.025 |       -0.576 |
| LTB           | mercado + setor + earnings | só A      | alvo fixo              |     3996 |     1058 |       68.982 |    0.376 |         nan     |         nan     |   -1.000 |      nan     |
| LTB           | mercado + setor + earnings | só A      | trailing pivô / antiga |     3996 |     1058 |       68.982 |    0.226 |           0.027 |           0.112 |    0.007 |       -0.494 |
| LTB           | mercado + setor + earnings | só A      | EMA5 / 2 camadas       |     3996 |     1058 |       68.982 |    0.257 |          -0.019 |          -0.362 |   -0.029 |       -0.675 |
| LTB           | mercado + setor + earnings | só A      | + pirâmide             |     3996 |     1058 |       68.982 |    0.254 |          -0.046 |          -0.653 |   -0.067 |       -0.819 |
