# Carteira simulada (como o Rudá opera)

Período de desenvolvimento: 2008-01-01 → 2024-10-03 (cofre de 2025 em diante segue trancado). Só ações.
Regras: até 5 posições, 1 por setor, risco 2% (A) / 1% (B), MME5 na curva de capital baixa a mão.
Cobertura dos dados: setor 93% dos sinais, earnings 99% (sem dado = não filtra).

## As 12 melhores combinações

| setup         | filtro                     | classes   | saída            |   sinais |   trades |   trades_ano |   acerto |   expectativa_R |   retorno_total |   ao_ano |   pior_queda |
|:--------------|:---------------------------|:----------|:-----------------|---------:|---------:|-------------:|---------:|----------------:|----------------:|---------:|-------------:|
| caixote       | mercado + setor + earnings | só A      | alvo fixo        |     1037 |      577 |       37.728 |    0.336 |           0.134 |           2.100 |    0.077 |       -0.424 |
| LTB           | earnings                   | A e B     | gestão antiga    |    31043 |     2120 |      126.587 |    0.244 |           0.119 |           2.043 |    0.069 |       -0.517 |
| caixote       | earnings                   | só A      | alvo fixo        |     1656 |      931 |       55.663 |    0.308 |           0.071 |           1.922 |    0.066 |       -0.403 |
| caixote + LTB | sem filtro                 | A e B     | gestão antiga    |    74226 |     2236 |      133.491 |    0.250 |           0.038 |           1.787 |    0.063 |       -0.548 |
| caixote + LTB | mercado + setor + earnings | só A      | gestão antiga    |     5000 |     1097 |       71.524 |    0.242 |           0.053 |           1.429 |    0.060 |       -0.406 |
| caixote       | mercado                    | só A      | alvo fixo        |     1498 |      774 |       50.609 |    0.323 |           0.074 |           1.349 |    0.057 |       -0.531 |
| LTB           | sem filtro                 | A e B     | gestão antiga    |    34961 |     2125 |      126.885 |    0.249 |           0.093 |           1.528 |    0.057 |       -0.482 |
| caixote + LTB | earnings                   | só A      | gestão antiga    |     9531 |     1720 |      102.702 |    0.246 |           0.059 |           1.399 |    0.054 |       -0.619 |
| caixote + LTB | earnings                   | A e B     | gestão 2 camadas |    66061 |     2251 |      134.387 |    0.279 |           0.062 |           1.214 |    0.049 |       -0.579 |
| LTB           | mercado + setor + earnings | A e B     | gestão 2 camadas |    15850 |     1305 |       85.086 |    0.267 |           0.100 |           0.966 |    0.045 |       -0.419 |
| caixote       | setor                      | só A      | alvo fixo        |     1394 |      766 |       45.888 |    0.312 |           0.049 |           1.035 |    0.043 |       -0.477 |
| caixote       | sem filtro                 | só A      | alvo fixo        |     1911 |     1022 |       61.104 |    0.298 |           0.032 |           1.036 |    0.043 |       -0.455 |

## Tudo

| setup         | filtro                     | classes   | saída                |   sinais |   trades |   trades_ano |   acerto |   expectativa_R |   retorno_total |   ao_ano |   pior_queda |
|:--------------|:---------------------------|:----------|:---------------------|---------:|---------:|-------------:|---------:|----------------:|----------------:|---------:|-------------:|
| caixote       | sem filtro                 | A e B     | alvo fixo            |    39265 |     2349 |      140.237 |    0.252 |           0.026 |           0.043 |    0.003 |       -0.442 |
| caixote       | sem filtro                 | A e B     | gestão antiga        |    39265 |     2349 |      140.237 |    0.240 |          -0.023 |          -0.543 |   -0.046 |       -0.555 |
| caixote       | sem filtro                 | A e B     | gestão 2 camadas     |    39265 |     2349 |      140.237 |    0.286 |           0.024 |          -0.174 |   -0.011 |       -0.573 |
| caixote       | sem filtro                 | A e B     | 2 camadas + pirâmide |    39265 |     2349 |      140.237 |    0.276 |           0.006 |          -0.536 |   -0.045 |       -0.707 |
| caixote       | sem filtro                 | só A      | alvo fixo            |     1911 |     1022 |       61.104 |    0.298 |           0.032 |           1.036 |    0.043 |       -0.455 |
| caixote       | sem filtro                 | só A      | gestão antiga        |     1911 |     1022 |       61.104 |    0.250 |           0.006 |           0.113 |    0.006 |       -0.605 |
| caixote       | sem filtro                 | só A      | gestão 2 camadas     |     1911 |     1022 |       61.104 |    0.280 |          -0.021 |          -0.418 |   -0.032 |       -0.736 |
| caixote       | sem filtro                 | só A      | 2 camadas + pirâmide |     1911 |     1022 |       61.104 |    0.275 |          -0.057 |          -0.672 |   -0.064 |       -0.873 |
| caixote       | mercado                    | A e B     | alvo fixo            |    29369 |     1675 |      109.210 |    0.268 |           0.054 |           0.079 |    0.005 |       -0.519 |
| caixote       | mercado                    | A e B     | gestão antiga        |    29369 |     1675 |      109.210 |    0.238 |          -0.075 |          -0.689 |   -0.073 |       -0.697 |
| caixote       | mercado                    | A e B     | gestão 2 camadas     |    29369 |     1675 |      109.210 |    0.295 |          -0.016 |          -0.446 |   -0.038 |       -0.663 |
| caixote       | mercado                    | A e B     | 2 camadas + pirâmide |    29369 |     1675 |      109.210 |    0.288 |          -0.010 |          -0.412 |   -0.034 |       -0.647 |
| caixote       | mercado                    | só A      | alvo fixo            |     1498 |      774 |       50.609 |    0.323 |           0.074 |           1.349 |    0.057 |       -0.531 |
| caixote       | mercado                    | só A      | gestão antiga        |     1498 |      774 |       50.609 |    0.262 |           0.050 |           0.311 |    0.018 |       -0.621 |
| caixote       | mercado                    | só A      | gestão 2 camadas     |     1498 |      774 |       50.609 |    0.304 |           0.071 |           0.713 |    0.036 |       -0.657 |
| caixote       | mercado                    | só A      | 2 camadas + pirâmide |     1498 |      774 |       50.609 |    0.300 |           0.080 |           0.531 |    0.028 |       -0.698 |
| caixote       | setor                      | A e B     | alvo fixo            |    27202 |     1917 |      114.447 |    0.258 |          -0.033 |          -0.580 |   -0.051 |       -0.733 |
| caixote       | setor                      | A e B     | gestão antiga        |    27202 |     1917 |      114.447 |    0.247 |          -0.057 |          -0.729 |   -0.075 |       -0.797 |
| caixote       | setor                      | A e B     | gestão 2 camadas     |    27202 |     1917 |      114.447 |    0.300 |          -0.015 |          -0.727 |   -0.075 |       -0.800 |
| caixote       | setor                      | A e B     | 2 camadas + pirâmide |    27202 |     1917 |      114.447 |    0.292 |          -0.050 |          -0.851 |   -0.108 |       -0.888 |
| caixote       | setor                      | só A      | alvo fixo            |     1394 |      766 |       45.888 |    0.312 |           0.049 |           1.035 |    0.043 |       -0.477 |
| caixote       | setor                      | só A      | gestão antiga        |     1394 |      766 |       45.888 |    0.252 |          -0.006 |           0.181 |    0.010 |       -0.664 |
| caixote       | setor                      | só A      | gestão 2 camadas     |     1394 |      766 |       45.888 |    0.304 |           0.007 |          -0.117 |   -0.007 |       -0.630 |
| caixote       | setor                      | só A      | 2 camadas + pirâmide |     1394 |      766 |       45.888 |    0.304 |           0.003 |          -0.021 |   -0.001 |       -0.662 |
| caixote       | earnings                   | A e B     | alvo fixo            |    35018 |     2301 |      137.372 |    0.254 |           0.005 |          -0.222 |   -0.015 |       -0.510 |
| caixote       | earnings                   | A e B     | gestão antiga        |    35018 |     2301 |      137.372 |    0.245 |          -0.023 |          -0.527 |   -0.044 |       -0.669 |
| caixote       | earnings                   | A e B     | gestão 2 camadas     |    35018 |     2301 |      137.372 |    0.291 |           0.013 |          -0.330 |   -0.024 |       -0.678 |
| caixote       | earnings                   | A e B     | 2 camadas + pirâmide |    35018 |     2301 |      137.372 |    0.279 |          -0.007 |          -0.529 |   -0.044 |       -0.731 |
| caixote       | earnings                   | só A      | alvo fixo            |     1656 |      931 |       55.663 |    0.308 |           0.071 |           1.922 |    0.066 |       -0.403 |
| caixote       | earnings                   | só A      | gestão antiga        |     1656 |      931 |       55.663 |    0.261 |           0.035 |           0.431 |    0.022 |       -0.449 |
| caixote       | earnings                   | só A      | gestão 2 camadas     |     1656 |      931 |       55.663 |    0.287 |          -0.012 |          -0.279 |   -0.019 |       -0.657 |
| caixote       | earnings                   | só A      | 2 camadas + pirâmide |     1656 |      931 |       55.663 |    0.279 |          -0.044 |          -0.570 |   -0.049 |       -0.831 |
| caixote       | mercado + setor + earnings | A e B     | alvo fixo            |    20453 |     1555 |      101.386 |    0.248 |          -0.066 |          -0.429 |   -0.036 |       -0.747 |
| caixote       | mercado + setor + earnings | A e B     | gestão antiga        |    20453 |     1555 |      101.386 |    0.227 |          -0.105 |          -0.744 |   -0.085 |       -0.804 |
| caixote       | mercado + setor + earnings | A e B     | gestão 2 camadas     |    20453 |     1555 |      101.386 |    0.274 |          -0.046 |          -0.567 |   -0.053 |       -0.787 |
| caixote       | mercado + setor + earnings | A e B     | 2 camadas + pirâmide |    20453 |     1555 |      101.386 |    0.270 |          -0.094 |          -0.795 |   -0.098 |       -0.838 |
| caixote       | mercado + setor + earnings | só A      | alvo fixo            |     1037 |      577 |       37.728 |    0.336 |           0.134 |           2.100 |    0.077 |       -0.424 |
| caixote       | mercado + setor + earnings | só A      | gestão antiga        |     1037 |      577 |       37.728 |    0.267 |           0.052 |           0.512 |    0.027 |       -0.544 |
| caixote       | mercado + setor + earnings | só A      | gestão 2 camadas     |     1037 |      577 |       37.728 |    0.317 |           0.107 |           0.911 |    0.043 |       -0.538 |
| caixote       | mercado + setor + earnings | só A      | 2 camadas + pirâmide |     1037 |      577 |       37.728 |    0.312 |           0.121 |           0.896 |    0.043 |       -0.503 |
| LTB           | sem filtro                 | A e B     | alvo fixo            |    34961 |     2125 |      126.885 |    0.384 |           0.033 |           0.003 |    0.000 |       -0.533 |
| LTB           | sem filtro                 | A e B     | gestão antiga        |    34961 |     2125 |      126.885 |    0.249 |           0.093 |           1.528 |    0.057 |       -0.482 |
| LTB           | sem filtro                 | A e B     | gestão 2 camadas     |    34961 |     2125 |      126.885 |    0.266 |           0.035 |          -0.159 |   -0.010 |       -0.526 |
| LTB           | sem filtro                 | A e B     | 2 camadas + pirâmide |    34961 |     2125 |      126.885 |    0.264 |          -0.005 |          -0.847 |   -0.106 |       -0.863 |
| LTB           | sem filtro                 | só A      | alvo fixo            |     9191 |     1759 |      105.031 |    0.391 |          -0.012 |          -0.405 |   -0.031 |       -0.518 |
| LTB           | sem filtro                 | só A      | gestão antiga        |     9191 |     1759 |      105.031 |    0.242 |           0.046 |           0.169 |    0.009 |       -0.597 |
| LTB           | sem filtro                 | só A      | gestão 2 camadas     |     9191 |     1759 |      105.031 |    0.264 |           0.008 |          -0.171 |   -0.011 |       -0.653 |
| LTB           | sem filtro                 | só A      | 2 camadas + pirâmide |     9191 |     1759 |      105.031 |    0.262 |          -0.023 |          -0.622 |   -0.056 |       -0.676 |
| LTB           | mercado                    | A e B     | alvo fixo            |    22958 |     1556 |      101.451 |    0.379 |           0.012 |          -0.221 |   -0.016 |       -0.691 |
| LTB           | mercado                    | A e B     | gestão antiga        |    22958 |     1556 |      101.451 |    0.241 |           0.049 |           0.330 |    0.019 |       -0.745 |
| LTB           | mercado                    | A e B     | gestão 2 camadas     |    22958 |     1556 |      101.451 |    0.256 |           0.022 |          -0.338 |   -0.027 |       -0.774 |
| LTB           | mercado                    | A e B     | 2 camadas + pirâmide |    22958 |     1556 |      101.451 |    0.256 |          -0.024 |          -0.766 |   -0.090 |       -0.817 |
| LTB           | mercado                    | só A      | alvo fixo            |     6054 |     1289 |       84.043 |    0.390 |          -0.024 |          -0.465 |   -0.040 |       -0.641 |
| LTB           | mercado                    | só A      | gestão antiga        |     6054 |     1289 |       84.043 |    0.241 |           0.042 |          -0.140 |   -0.010 |       -0.533 |
| LTB           | mercado                    | só A      | gestão 2 camadas     |     6054 |     1289 |       84.043 |    0.275 |          -0.007 |          -0.340 |   -0.027 |       -0.690 |
| LTB           | mercado                    | só A      | 2 camadas + pirâmide |     6054 |     1289 |       84.043 |    0.269 |          -0.053 |          -0.681 |   -0.072 |       -0.820 |
| LTB           | setor                      | A e B     | alvo fixo            |    22984 |     1690 |      101.010 |    0.356 |          -0.009 |          -0.689 |   -0.067 |       -0.761 |
| LTB           | setor                      | A e B     | gestão antiga        |    22984 |     1690 |      101.010 |    0.224 |          -0.014 |          -0.938 |   -0.153 |       -0.981 |
| LTB           | setor                      | A e B     | gestão 2 camadas     |    22984 |     1690 |      101.010 |    0.258 |           0.041 |           0.261 |    0.014 |       -0.554 |
| LTB           | setor                      | A e B     | 2 camadas + pirâmide |    22984 |     1690 |      101.010 |    0.257 |           0.030 |          -0.227 |   -0.015 |       -0.657 |
| LTB           | setor                      | só A      | alvo fixo            |     6049 |     1333 |       79.699 |    0.395 |          -0.018 |          -0.430 |   -0.033 |       -0.591 |
| LTB           | setor                      | só A      | gestão antiga        |     6049 |     1333 |       79.699 |    0.237 |           0.022 |           0.129 |    0.007 |       -0.668 |
| LTB           | setor                      | só A      | gestão 2 camadas     |     6049 |     1333 |       79.699 |    0.269 |          -0.004 |          -0.403 |   -0.030 |       -0.704 |
| LTB           | setor                      | só A      | 2 camadas + pirâmide |     6049 |     1333 |       79.699 |    0.267 |          -0.020 |          -0.587 |   -0.051 |       -0.758 |
| LTB           | earnings                   | A e B     | alvo fixo            |    31043 |     2120 |      126.587 |    0.375 |           0.031 |          -0.179 |   -0.012 |       -0.613 |
| LTB           | earnings                   | A e B     | gestão antiga        |    31043 |     2120 |      126.587 |    0.244 |           0.119 |           2.043 |    0.069 |       -0.517 |
| LTB           | earnings                   | A e B     | gestão 2 camadas     |    31043 |     2120 |      126.587 |    0.260 |           0.061 |           0.067 |    0.004 |       -0.591 |
| LTB           | earnings                   | A e B     | 2 camadas + pirâmide |    31043 |     2120 |      126.587 |    0.257 |           0.038 |          -0.576 |   -0.050 |       -0.734 |
| LTB           | earnings                   | só A      | alvo fixo            |     7875 |     1704 |      101.747 |    0.384 |          -0.013 |          -0.371 |   -0.027 |       -0.543 |
| LTB           | earnings                   | só A      | gestão antiga        |     7875 |     1704 |      101.747 |    0.237 |           0.055 |           0.994 |    0.042 |       -0.590 |
| LTB           | earnings                   | só A      | gestão 2 camadas     |     7875 |     1704 |      101.747 |    0.255 |           0.008 |          -0.259 |   -0.018 |       -0.652 |
| LTB           | earnings                   | só A      | 2 camadas + pirâmide |     7875 |     1704 |      101.747 |    0.253 |          -0.031 |          -0.673 |   -0.065 |       -0.700 |
| LTB           | mercado + setor + earnings | A e B     | alvo fixo            |    15850 |     1305 |       85.086 |    0.373 |           0.056 |          -0.886 |   -0.132 |       -0.963 |
| LTB           | mercado + setor + earnings | A e B     | gestão antiga        |    15850 |     1305 |       85.086 |    0.236 |           0.057 |          -0.884 |   -0.131 |       -0.960 |
| LTB           | mercado + setor + earnings | A e B     | gestão 2 camadas     |    15850 |     1305 |       85.086 |    0.267 |           0.100 |           0.966 |    0.045 |       -0.419 |
| LTB           | mercado + setor + earnings | A e B     | 2 camadas + pirâmide |    15850 |     1305 |       85.086 |    0.267 |           0.106 |           0.863 |    0.041 |       -0.524 |
| LTB           | mercado + setor + earnings | só A      | alvo fixo            |     3963 |     1059 |       69.047 |    0.378 |          -0.026 |          -0.385 |   -0.031 |       -0.659 |
| LTB           | mercado + setor + earnings | só A      | gestão antiga        |     3963 |     1059 |       69.047 |    0.227 |           0.027 |           0.142 |    0.009 |       -0.483 |
| LTB           | mercado + setor + earnings | só A      | gestão 2 camadas     |     3963 |     1059 |       69.047 |    0.256 |          -0.018 |          -0.327 |   -0.025 |       -0.654 |
| LTB           | mercado + setor + earnings | só A      | 2 camadas + pirâmide |     3963 |     1059 |       69.047 |    0.253 |          -0.040 |          -0.586 |   -0.056 |       -0.797 |
| caixote + LTB | sem filtro                 | A e B     | alvo fixo            |    74226 |     2236 |      133.491 |    0.336 |           0.004 |           0.287 |    0.015 |       -0.559 |
| caixote + LTB | sem filtro                 | A e B     | gestão antiga        |    74226 |     2236 |      133.491 |    0.250 |           0.038 |           1.787 |    0.063 |       -0.548 |
| caixote + LTB | sem filtro                 | A e B     | gestão 2 camadas     |    74226 |     2236 |      133.491 |    0.282 |           0.030 |           0.301 |    0.016 |       -0.572 |
| caixote + LTB | sem filtro                 | A e B     | 2 camadas + pirâmide |    74226 |     2236 |      133.491 |    0.274 |           0.021 |          -0.574 |   -0.050 |       -0.732 |
| caixote + LTB | sem filtro                 | só A      | alvo fixo            |    11102 |     1787 |      106.703 |    0.376 |           0.014 |           0.624 |    0.029 |       -0.511 |
| caixote + LTB | sem filtro                 | só A      | gestão antiga        |    11102 |     1787 |      106.703 |    0.246 |           0.038 |           0.384 |    0.020 |       -0.693 |
| caixote + LTB | sem filtro                 | só A      | gestão 2 camadas     |    11102 |     1787 |      106.703 |    0.272 |           0.013 |          -0.102 |   -0.006 |       -0.597 |
| caixote + LTB | sem filtro                 | só A      | 2 camadas + pirâmide |    11102 |     1787 |      106.703 |    0.268 |          -0.012 |          -0.678 |   -0.065 |       -0.758 |
| caixote + LTB | mercado                    | A e B     | alvo fixo            |    52327 |     1598 |      104.189 |    0.334 |           0.003 |          -0.052 |   -0.004 |       -0.564 |
| caixote + LTB | mercado                    | A e B     | gestão antiga        |    52327 |     1598 |      104.189 |    0.243 |          -0.020 |          -0.375 |   -0.030 |       -0.644 |
| caixote + LTB | mercado                    | A e B     | gestão 2 camadas     |    52327 |     1598 |      104.189 |    0.280 |           0.015 |          -0.277 |   -0.021 |       -0.640 |
| caixote + LTB | mercado                    | A e B     | 2 camadas + pirâmide |    52327 |     1598 |      104.189 |    0.273 |          -0.003 |          -0.546 |   -0.050 |       -0.744 |
| caixote + LTB | mercado                    | só A      | alvo fixo            |     7552 |     1294 |       84.369 |    0.369 |           0.019 |           0.409 |    0.023 |       -0.585 |
| caixote + LTB | mercado                    | só A      | gestão antiga        |     7552 |     1294 |       84.369 |    0.243 |           0.031 |          -0.018 |   -0.001 |       -0.630 |
| caixote + LTB | mercado                    | só A      | gestão 2 camadas     |     7552 |     1294 |       84.369 |    0.280 |           0.034 |          -0.023 |   -0.002 |       -0.699 |
| caixote + LTB | mercado                    | só A      | 2 camadas + pirâmide |     7552 |     1294 |       84.369 |    0.273 |          -0.007 |          -0.556 |   -0.052 |       -0.769 |
| caixote + LTB | setor                      | A e B     | alvo fixo            |    50186 |     1757 |      104.894 |    0.339 |          -0.018 |          -0.940 |   -0.155 |       -0.948 |
| caixote + LTB | setor                      | A e B     | gestão antiga        |    50186 |     1757 |      104.894 |    0.247 |          -0.023 |          -0.955 |   -0.169 |       -0.966 |
| caixote + LTB | setor                      | A e B     | gestão 2 camadas     |    50186 |     1757 |      104.894 |    0.285 |           0.001 |          -0.425 |   -0.033 |       -0.472 |
| caixote + LTB | setor                      | A e B     | 2 camadas + pirâmide |    50186 |     1757 |      104.894 |    0.287 |          -0.032 |          -0.627 |   -0.057 |       -0.654 |
| caixote + LTB | setor                      | só A      | alvo fixo            |     7443 |     1385 |       82.808 |    0.366 |          -0.020 |          -0.405 |   -0.031 |       -0.642 |
| caixote + LTB | setor                      | só A      | gestão antiga        |     7443 |     1385 |       82.808 |    0.230 |          -0.004 |          -0.407 |   -0.031 |       -0.675 |
| caixote + LTB | setor                      | só A      | gestão 2 camadas     |     7443 |     1385 |       82.808 |    0.268 |          -0.026 |          -0.653 |   -0.061 |       -0.675 |
| caixote + LTB | setor                      | só A      | 2 camadas + pirâmide |     7443 |     1385 |       82.808 |    0.267 |          -0.053 |          -0.793 |   -0.090 |       -0.804 |
| caixote + LTB | earnings                   | A e B     | alvo fixo            |    66061 |     2251 |      134.387 |    0.327 |           0.011 |          -0.902 |   -0.130 |       -0.967 |
| caixote + LTB | earnings                   | A e B     | gestão antiga        |    66061 |     2251 |      134.387 |    0.245 |           0.055 |          -0.940 |   -0.154 |       -0.995 |
| caixote + LTB | earnings                   | A e B     | gestão 2 camadas     |    66061 |     2251 |      134.387 |    0.279 |           0.062 |           1.214 |    0.049 |       -0.579 |
| caixote + LTB | earnings                   | A e B     | 2 camadas + pirâmide |    66061 |     2251 |      134.387 |    0.272 |           0.064 |           0.697 |    0.032 |       -0.651 |
| caixote + LTB | earnings                   | só A      | alvo fixo            |     9531 |     1720 |      102.702 |    0.367 |           0.010 |           0.143 |    0.008 |       -0.485 |
| caixote + LTB | earnings                   | só A      | gestão antiga        |     9531 |     1720 |      102.702 |    0.246 |           0.059 |           1.399 |    0.054 |       -0.619 |
| caixote + LTB | earnings                   | só A      | gestão 2 camadas     |     9531 |     1720 |      102.702 |    0.262 |           0.034 |           0.331 |    0.017 |       -0.665 |
| caixote + LTB | earnings                   | só A      | 2 camadas + pirâmide |     9531 |     1720 |      102.702 |    0.261 |           0.013 |          -0.287 |   -0.020 |       -0.717 |
| caixote + LTB | mercado + setor + earnings | A e B     | alvo fixo            |    36303 |     1425 |       92.910 |    0.313 |          -0.061 |          -0.945 |   -0.172 |       -0.964 |
| caixote + LTB | mercado + setor + earnings | A e B     | gestão antiga        |    36303 |     1425 |       92.910 |    0.226 |          -0.070 |          -0.864 |   -0.122 |       -0.938 |
| caixote + LTB | mercado + setor + earnings | A e B     | gestão 2 camadas     |    36303 |     1425 |       92.910 |    0.263 |           0.004 |          -0.138 |   -0.010 |       -0.540 |
| caixote + LTB | mercado + setor + earnings | A e B     | 2 camadas + pirâmide |    36303 |     1425 |       92.910 |    0.255 |          -0.017 |          -0.406 |   -0.033 |       -0.668 |
| caixote + LTB | mercado + setor + earnings | só A      | alvo fixo            |     5000 |     1097 |       71.524 |    0.375 |           0.023 |           0.550 |    0.029 |       -0.501 |
| caixote + LTB | mercado + setor + earnings | só A      | gestão antiga        |     5000 |     1097 |       71.524 |    0.242 |           0.053 |           1.429 |    0.060 |       -0.406 |
| caixote + LTB | mercado + setor + earnings | só A      | gestão 2 camadas     |     5000 |     1097 |       71.524 |    0.268 |           0.004 |           0.028 |    0.002 |       -0.584 |
| caixote + LTB | mercado + setor + earnings | só A      | 2 camadas + pirâmide |     5000 |     1097 |       71.524 |    0.265 |          -0.009 |          -0.087 |   -0.006 |       -0.634 |
