# Pré-registro — outras formas de sair, mesmo rompimento e mesmo stop curto (16/12/2026)

Escrito antes de rodar qualquer saída nova.

## Pergunta (do Tulyo)

Com os MESMOS rompimentos (screener consenso, run 49844235217) e o MESMO stop curto, alguma forma de sair diferente da
gestão do Rudá dá vantagem?

## Fixo

- Sinais: `_sinais_screener_dev.parquet` (2007–2024, 40.012) e `_sinais_screener_cofre.parquet` (2025–2026, 4.018).
- Entrada: preço de entrada do sinal (fechamento do rompimento); simulação a partir do pregão seguinte.
- **Stop: pânico do Rudá (`stop_panico`), intradiário; abriu abaixo → sai na abertura.** Mediana 2% do preço (~1 ATR).
  Nunca é afrouxado. R = entrada − stop. Custo 0,05% por ponta. R cortado em [−3; +10]. Até 250 pregões.

## As 8 saídas testadas (só estas)

| Código | Saída |
|---|---|
| S1 | alvo fixo em 1R |
| S2 | alvo fixo em 2R |
| S3 | alvo fixo em 3R |
| S4 | stop vai para a entrada (zero) ao atingir 1R; alvo 3R |
| S5 | trailing: stop = maior fechamento desde a entrada − 2 ATR (nunca abaixo do stop inicial) |
| S6 | tempo: sai no fechamento do 10º pregão (se o stop não pegar antes) |
| S7 | metade sai em 1R; a outra metade sai no fechamento abaixo da MM20 |
| S8 | alvo na projeção de 100% da figura (`alvo_figura`) |

Em todas: se stop e alvo caem no mesmo candle, conta o stop (pior caso).

## Base do acaso

Para cada sinal, 5 dias sorteados do mesmo ativo (semente 20261216), com stop na mesma distância em % do preço e a
MESMA saída. Excesso = R médio dos sinais − R médio do acaso.

## Critério

Uma saída só é considerada **com vantagem** se, no dev (2007–2024):
1. R médio ≥ +0,20;
2. IC95 por mês (`ic_por_mes`) com limite inferior > 0;
3. excesso sobre o acaso ≥ +0,15R;

**e**, no cofre (2025–2026), R médio > 0 e excesso > 0.
Como são 8 saídas, a chance de uma passar por sorte é maior; por isso o cofre precisa confirmar.
Se nenhuma passar: com este stop curto, a forma de sair não cria vantagem nestes rompimentos.
