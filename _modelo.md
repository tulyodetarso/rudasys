# Modelo Resultado — versão 1

119598 rompimentos com resultado (26% deram lucro). Rótulo: R realizado após custos.
Desenvolvimento: até 2024-10-03. Cofre (trancado): 2025-01-01 → 2026-12-04.
Validação: walk-forward anual 2012–2024, embargo de 90 dias.

## Comparação fora da amostra

| modelo              |      IC |   expectativa_todos_R |   expectativa_top30_R |   acerto_top30 |   trades_top30 |
|:--------------------|--------:|----------------------:|----------------------:|---------------:|---------------:|
| linear (baseline)   |   0.203 |                 0.025 |                 0.055 |          0.306 |          24421 |
| lightgbm            |   0.432 |                 0.025 |                 0.013 |          0.421 |          24421 |
| regra do Rudá (A/B) | nan     |                 0.025 |                 0.041 |          0.246 |          32901 |

Leitura: IC 0 = o modelo não ordena nada; 0,05+ já ajuda. 'top30' = os 30% de rompimentos de que o modelo mais gosta (na linha da regra: os que ela classifica como A ou B).

## Teste de permutação (modelo linear)

IC real 0.203 · IC com rótulos embaralhados -0.001 · p-valor 0.048 (sinal real)

## Sharpe deflacionado (melhor modelo, top 30%)

Sharpe por trade 0.025 · limiar por 6 tentativas 0.010 · probabilidade de ser real 99%

## Calibração (LightGBM, fora da amostra)

|   faixa |   r_previsto |   r_real |   acerto |   trades |
|--------:|-------------:|---------:|---------:|---------:|
|       0 |       -1.053 |    0.041 |    0.109 | 8140.000 |
|       1 |       -0.848 |    0.053 |    0.145 | 8140.000 |
|       2 |       -0.710 |   -0.005 |    0.163 | 8139.000 |
|       3 |       -0.581 |    0.068 |    0.203 | 8140.000 |
|       4 |       -0.454 |    0.052 |    0.234 | 8140.000 |
|       5 |       -0.332 |    0.017 |    0.263 | 8139.000 |
|       6 |       -0.221 |    0.005 |    0.312 | 8140.000 |
|       7 |       -0.130 |   -0.004 |    0.371 | 8139.000 |
|       8 |       -0.053 |    0.002 |    0.425 | 8140.000 |
|       9 |        0.065 |    0.023 |    0.461 | 8140.000 |

Se 'r_real' sobe junto com 'r_previsto', o modelo ordena bem; se os valores batem, dá para ler ao pé da letra.

## O que mais pesa (SHAP do LightGBM)

|                     |   importancia | efeito               |
|:--------------------|--------------:|:---------------------|
| risco_atr           |        0.1717 | quanto maior, melhor |
| altura_atr          |        0.0856 | quanto maior, pior   |
| risco_pct           |        0.0405 | quanto maior, melhor |
| altura_pct          |        0.0294 | quanto maior, pior   |
| incl_sma200         |        0.0192 | quanto maior, melhor |
| ret_1d_atr          |        0.0188 | quanto maior, melhor |
| dist_sma50_pct      |        0.0180 | quanto maior, pior   |
| candles_desde_fundo |        0.0180 | quanto maior, pior   |
| incl_ema20          |        0.0144 | quanto maior, pior   |
| obv_incl_caixa      |        0.0100 | quanto maior, pior   |
| ignicao             |        0.0099 | quanto maior, melhor |
| rompe_atr           |        0.0092 | quanto maior, melhor |
| gap_atr             |        0.0085 | quanto maior, melhor |
| perna_media         |        0.0079 | quanto maior, pior   |
| vol_tendencia_caixa |        0.0069 | misto                |

Cofre continua trancado.
