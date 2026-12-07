# Modelo Resultado — versão 1

119591 rompimentos com resultado (26% deram lucro). Rótulo: R realizado após custos.
Desenvolvimento: até 2024-10-03. Cofre (trancado): 2025-01-01 → 2026-12-04.
Validação: walk-forward anual 2012–2024, embargo de 90 dias.

## Comparação fora da amostra

| modelo              |      IC |   expectativa_todos_R |   expectativa_top30_R |   acerto_top30 |   trades_top30 |
|:--------------------|--------:|----------------------:|----------------------:|---------------:|---------------:|
| linear (baseline)   |   0.203 |                 0.025 |                 0.055 |          0.306 |          24421 |
| lightgbm            |   0.433 |                 0.025 |                 0.022 |          0.423 |          24421 |
| regra do Rudá (A/B) | nan     |                 0.025 |                 0.041 |          0.246 |          32901 |

Leitura: IC 0 = o modelo não ordena nada; 0,05+ já ajuda. 'top30' = os 30% de rompimentos de que o modelo mais gosta (na linha da regra: os que ela classifica como A ou B).

## Teste de permutação (modelo linear)

IC real 0.203 · IC com rótulos embaralhados 0.001 · p-valor 0.048 (sinal real)

## Sharpe deflacionado (melhor modelo, top 30%)

Sharpe por trade 0.025 · limiar por 6 tentativas 0.005 · probabilidade de ser real 100%

## Calibração (LightGBM, fora da amostra)

|   faixa |   r_previsto |   r_real |   acerto |   trades |
|--------:|-------------:|---------:|---------:|---------:|
|       0 |       -1.053 |    0.031 |    0.109 | 8140.000 |
|       1 |       -0.849 |    0.040 |    0.143 | 8140.000 |
|       2 |       -0.708 |    0.037 |    0.169 | 8139.000 |
|       3 |       -0.578 |    0.053 |    0.201 | 8140.000 |
|       4 |       -0.453 |    0.044 |    0.232 | 8140.000 |
|       5 |       -0.332 |    0.014 |    0.262 | 8139.000 |
|       6 |       -0.221 |   -0.012 |    0.308 | 8140.000 |
|       7 |       -0.130 |    0.013 |    0.375 | 8139.000 |
|       8 |       -0.053 |    0.018 |    0.429 | 8140.000 |
|       9 |        0.066 |    0.013 |    0.458 | 8140.000 |

Se 'r_real' sobe junto com 'r_previsto', o modelo ordena bem; se os valores batem, dá para ler ao pé da letra.

## O que mais pesa (SHAP do LightGBM)

|                     |   importancia | efeito               |
|:--------------------|--------------:|:---------------------|
| risco_atr           |        0.1705 | quanto maior, melhor |
| altura_atr          |        0.0856 | quanto maior, pior   |
| risco_pct           |        0.0406 | quanto maior, melhor |
| altura_pct          |        0.0290 | quanto maior, pior   |
| ret_1d_atr          |        0.0211 | quanto maior, melhor |
| incl_sma200         |        0.0194 | quanto maior, melhor |
| candles_desde_fundo |        0.0189 | quanto maior, pior   |
| dist_sma50_pct      |        0.0176 | quanto maior, pior   |
| incl_ema20          |        0.0145 | quanto maior, pior   |
| ignicao             |        0.0116 | quanto maior, melhor |
| obv_incl_caixa      |        0.0104 | quanto maior, pior   |
| gap_atr             |        0.0090 | quanto maior, melhor |
| rompe_atr           |        0.0087 | quanto maior, melhor |
| dist_sma200_pct     |        0.0074 | quanto maior, melhor |
| vol_tendencia_caixa |        0.0067 | misto                |

Cofre continua trancado.
