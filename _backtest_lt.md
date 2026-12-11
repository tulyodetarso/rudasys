# Backtest LT do Rudá v2 (LTB compra, LTA venda)

261639 sinais em 523 ativos, 2007-01-03 → 2026-12-07.
Entrada no fechamento; stop de pânico na estrutura; saídas: r = alvo no topo anterior, r_protege = protege no alvo e conduz pela EMA5, r_ema5 = 0x0 em 1R e EMA5.

| direção   | classe    | período     | saída     |   trades |   acerto |      R |
|:----------|:----------|:------------|:----------|---------:|---------:|-------:|
| compra    | A         | dev 07-24   | r         |      354 |    0.407 |  0.182 |
| compra    | A         | dev 07-24   | r_protege |      354 |    0.390 |  0.439 |
| compra    | A         | dev 07-24   | r_ema5    |      354 |    0.449 |  0.334 |
| compra    | A         | cofre 25-26 | r         |       41 |    0.341 |  0.084 |
| compra    | A         | cofre 25-26 | r_protege |       41 |    0.293 | -0.127 |
| compra    | A         | cofre 25-26 | r_ema5    |       41 |    0.366 |  0.063 |
| compra    | B         | dev 07-24   | r         |     1661 |    0.362 |  0.158 |
| compra    | B         | dev 07-24   | r_protege |     1661 |    0.352 |  0.140 |
| compra    | B         | dev 07-24   | r_ema5    |     1661 |    0.448 |  0.047 |
| compra    | B         | cofre 25-26 | r         |      202 |    0.351 |  0.312 |
| compra    | B         | cofre 25-26 | r_protege |      202 |    0.332 |  0.439 |
| compra    | B         | cofre 25-26 | r_ema5    |      202 |    0.386 |  0.162 |
| compra    | descartar | dev 07-24   | r         |    96647 |    0.796 |  0.030 |
| compra    | descartar | dev 07-24   | r_protege |    96647 |    0.334 |  0.051 |
| compra    | descartar | dev 07-24   | r_ema5    |    96647 |    0.522 |  0.118 |
| compra    | descartar | cofre 25-26 | r         |    12152 |    0.779 |  0.019 |
| compra    | descartar | cofre 25-26 | r_protege |    12152 |    0.292 |  0.010 |
| compra    | descartar | cofre 25-26 | r_ema5    |    12152 |    0.480 |  0.052 |
| venda     | A         | dev 07-24   | r         |      447 |    0.260 | -0.255 |
| venda     | A         | dev 07-24   | r_protege |      447 |    0.233 | -0.348 |
| venda     | A         | dev 07-24   | r_ema5    |      447 |    0.275 | -0.282 |
| venda     | A         | cofre 25-26 | r         |       43 |    0.349 |  0.206 |
| venda     | A         | cofre 25-26 | r_protege |       43 |    0.256 |  0.185 |
| venda     | A         | cofre 25-26 | r_ema5    |       43 |    0.279 |  0.001 |
| venda     | B         | dev 07-24   | r         |       98 |    0.286 | -0.285 |
| venda     | B         | dev 07-24   | r_protege |       98 |    0.286 | -0.285 |
| venda     | B         | dev 07-24   | r_ema5    |       98 |    0.480 |  0.033 |
| venda     | B         | cofre 25-26 | r         |       25 |    0.200 | -0.343 |
| venda     | B         | cofre 25-26 | r_protege |       25 |    0.200 | -0.343 |
| venda     | B         | cofre 25-26 | r_ema5    |       25 |    0.520 |  0.085 |
| venda     | descartar | dev 07-24   | r         |   134159 |    0.642 | -0.099 |
| venda     | descartar | dev 07-24   | r_protege |   134159 |    0.262 | -0.148 |
| venda     | descartar | dev 07-24   | r_ema5    |   134159 |    0.360 | -0.216 |
| venda     | descartar | cofre 25-26 | r         |    15810 |    0.674 | -0.082 |
| venda     | descartar | cofre 25-26 | r_protege |    15810 |    0.270 | -0.131 |
| venda     | descartar | cofre 25-26 | r_ema5    |    15810 |    0.382 | -0.186 |
