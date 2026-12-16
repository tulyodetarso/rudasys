# Pré-registro — os 3 setups do Kristjan Kullamägi (Qullamaggie) (16/12/2026)

Escrito antes de rodar. Dados diários (a entrada dele é intradiária; aqui é aproximada e isso está declarado).

## Universo e período

- Ações: S&P 500 (`universo/sp500.csv`) + 999 mid/small caps (`universo/oos_acoes.csv`) — ~1.500.
- Filtros comuns no dia do sinal (só dados até a véspera): volume financeiro médio 20d ≥ US$ 3 mi; preço ≥ US$ 5.
- ADR% = média 20d de (máxima/mínima − 1). Dev = 2008–2024; cofre = 2025–2026.
- Custo 0,10% por ponta (small caps têm spread maior). R cortado em [−3; +10].

## Setup 1 — Rompimento (BO)

No dia t (tudo medido até t−1):
- ADR% ≥ 5%; fechamento > MM50; MM10 > MM20;
- alta anterior: o maior fechamento dos últimos 40 pregões (o pico, entre t−40 e t−10) é ≥ 1,30 × o menor fechamento
  dos 60 pregões antes do pico (perna de +30% ou mais);
- consolidação de 10 a 40 pregões desde o pico (2 a 8 semanas), sem fechar acima do pico;
- aperto: amplitude dos últimos 10 pregões (máx. − mín.) / mín. ≤ 3 × ADR%;
- fundos ascendentes: mínima dos últimos 5 pregões > mínima dos 5 anteriores;
- gatilho: máxima de t > pivô = maior máxima dos últimos 10 pregões. Entrada = max(abertura, pivô) + 0,01%.
- Stop = mínima do dia t (LOD). Só entra se risco entre 0,1 e 1 ADR (regra dele: não comprar esticado demais).

## Setup 2 — Episodic Pivot (EP)

- Gap: abertura de t ≥ 1,10 × fechamento de t−1; volume de t ≥ 3 × média 50d; fechamento de t > abertura de t
  (segurou o gap).
- Entrada = fechamento de t (volume só se conhece no fim do dia; aproximação conservadora). Stop = mínima de t.
- Sem filtro de ADR nem de alta anterior.

## Setup 3 — Short parabólico

- Alta de ≥ 50% em 5 pregões (fechamento t−1 / fechamento t−6) com ≥ 3 altas seguidas até t−1.
- Gatilho: fechamento de t < mínima de t−1 (primeira "rachada"). Vende no fechamento de t. Stop = máxima de t.
- Custo de aluguel não incluído (declarado).

## Saída (igual nos 3, espelhada no short)

- Antes do 3º pregão: só o stop (intradiário; gap além do stop sai na abertura).
- No fechamento do 3º pregão: sai metade; o stop da outra metade vai para o preço de entrada.
- Depois: a outra metade sai no 1º fechamento abaixo da MM10 (acima, no short). Até 250 pregões.
- R = média das duas metades, em múltiplos do risco inicial.

## Controles (acaso)

- C1: 5 dias sorteados da mesma ação (qualquer dia), mesmo stop em % do preço, mesma saída, entrada no fechamento.
- C2 (só BO e EP): 5 dias sorteados da mesma ação entre os dias "fortes" (ADR ≥ 5%, acima da MM50, perna ≥ 30%
  nos 60 dias antes) — separa o que vem do momentum do que vem do setup.
- Semente 20261216.

## Critério (por setup; dev)

1. R médio ≥ +0,20; 2. IC95 por mês > 0; 3. R sem os 5 maiores > 0;
4. excesso sobre o controle ≥ +0,15R (C2 para BO e EP; C1 para o short);
**e** no cofre: R > 0 e excesso > 0. Também reportados: n, acerto, R por ano, conta de US$ 1.000 (risco 1%).
