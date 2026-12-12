# Validação do screener do Rudá — dev 2007–2024

Gerado por `scripts/validar_screener.py --periodo dev` em 2026-12-12 17:47. Sinais de 2007-01-01 a 2024-12-31 (dados cortados antes de 2025-01-01: o cofre não é visto). Regras: `docs/aulas/REGULAMENTO_RUDA.md`, seção 13, com as correções e medidas [I] do pré-registro `docs/diagnostico/pre_registro_calibracao_2026-12-12.md` (código: `rudasys/screener_ruda.py`). Simulação só por `rudasys/validacao.py`.

**Preço da época (B1):** tabela de splits `dados/_splits.parquet` com 1510 splits de 365 ativos (Yahoo). Itens 2 e 37 (número redondo) sobre o preço da época.

**Universo:** acao: 493, commodity: 2, etf: 11, indice: 1 ativos com ao menos um rompimento avaliado. Ações = composição ATUAL do S&P 500 (viés de sobrevivência: quem saiu do índice não está no teste).

**Gestões:** (a) *Rudá* = pânico do item 43, tela do 44 no fechamento, zero no 1:1/1ª trava (50), EMA5 depois do 1:1 (51), sai antes do earnings (52); R = entrada − pânico. (b) *estrutura* = stop no fundo da caixinha/estrutura − 0,1 ATR, alvo = projeção de 100% da figura (`simular_trade`). R líquido de custo (0,05% por ponta), cortado em [−3; +10]. IC95 = bootstrap em blocos mensais (`ic_por_mes`; precisa de ≥ 8 meses com trade, senão '—').

## Frequência: sinais 'entrar' por mês

Meses no período: 216 (2007-01 a 2024-12). Sinais 'entrar': 151.

| Média por mês | Mediana | Mín. | Máx. | Meses sem sinal | Meses com > 10 |
|---:|---:|---:|---:|---:|---:|
| 0.70 | 0 | 0 | 5 | 114 | 0 |

**Critério de frequência do pré-registro (2 a 10 sinais 'entrar' por mês, em média): NÃO PASSA** (média 0.70). Nenhum limite foi mexido por causa disto.

Por ano (sinais 'entrar' e média por mês):

| Ano | Sinais | Por mês |
|---|---:|---:|
| 2007 | 13 | 1.08 |
| 2008 | 8 | 0.67 |
| 2009 | 9 | 0.75 |
| 2010 | 6 | 0.50 |
| 2011 | 9 | 0.75 |
| 2012 | 14 | 1.17 |
| 2013 | 7 | 0.58 |
| 2014 | 4 | 0.33 |
| 2015 | 7 | 0.58 |
| 2016 | 10 | 0.83 |
| 2017 | 10 | 0.83 |
| 2018 | 17 | 1.42 |
| 2019 | 5 | 0.42 |
| 2020 | 8 | 0.67 |
| 2021 | 2 | 0.17 |
| 2022 | 6 | 0.50 |
| 2023 | 11 | 0.92 |
| 2024 | 5 | 0.42 |

## Sinais 'entrar' e resultado por trade

| Período | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---:|---:|---:|---|
| dev 2007–2024 | Rudá | 151 | 21% | -0.09 | [-0.33; +0.17] |
| dev 2007–2024 | estrutura | 151 | 29% | -0.04 | [-0.36; +0.31] |

### Por classe de ativo

| Período | classe_ativo | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| dev 2007–2024 | acao | Rudá | 128 | 23% | -0.08 | [-0.28; +0.12] |
| dev 2007–2024 | acao | estrutura | 128 | 31% | +0.02 | [-0.32; +0.40] |
| dev 2007–2024 | commodity | Rudá | 13 | 15% | +0.07 | [-1.59; +2.38] |
| dev 2007–2024 | commodity | estrutura | 13 | 23% | +0.01 | [-1.04; +1.49] |
| dev 2007–2024 | etf | Rudá | 5 | 0% | -0.37 | — |
| dev 2007–2024 | etf | estrutura | 5 | 20% | -0.73 | — |
| dev 2007–2024 | indice | Rudá | 5 | 20% | -0.35 | — |
| dev 2007–2024 | indice | estrutura | 5 | 0% | -1.09 | — |

### Por figura

| Período | figura | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| dev 2007–2024 | bandeira | Rudá | 3 | 0% | -0.72 | — |
| dev 2007–2024 | bandeira | estrutura | 3 | 33% | -0.02 | — |
| dev 2007–2024 | caixinha | Rudá | 31 | 10% | -0.35 | [-0.75; +0.13] |
| dev 2007–2024 | caixinha | estrutura | 31 | 52% | -0.22 | [-0.53; +0.08] |
| dev 2007–2024 | caixona+caixinha | Rudá | 62 | 26% | -0.06 | [-0.40; +0.29] |
| dev 2007–2024 | caixona+caixinha | estrutura | 62 | 13% | -0.30 | [-0.81; +0.25] |
| dev 2007–2024 | ltb+caixinha | Rudá | 27 | 19% | -0.29 | [-0.62; +0.05] |
| dev 2007–2024 | ltb+caixinha | estrutura | 27 | 26% | +0.13 | [-0.63; +1.16] |
| dev 2007–2024 | triangulo | Rudá | 28 | 29% | +0.40 | [-0.31; +1.34] |
| dev 2007–2024 | triangulo | estrutura | 28 | 43% | +0.59 | [-0.23; +1.50] |

### Mão (item 47)

| Período | mao | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| dev 2007–2024 | meia | Rudá | 151 | 21% | -0.09 | [-0.33; +0.17] |
| dev 2007–2024 | meia | estrutura | 151 | 29% | -0.04 | [-0.36; +0.31] |

### Como saíram (gestão Rudá)

| Saída | Trades | R médio |
|---|---:|---:|
| earnings | 4 | +1.50 |
| ema5 | 29 | +1.90 |
| stop | 49 | -1.07 |
| stop_gap | 10 | -1.82 |
| zero | 56 | -0.06 |
| zero_gap | 3 | -0.19 |

Trades no teto de +10R: Rudá 1, estrutura 1.

## Carteira com US$ 1.000

Risco pela mão do item 47 (2% cheia / 1% meia) sobre o stop da gestão; máx. 4 posições e 10 entradas no mês (item 11); 1 por setor (item 10); no mesmo dia, mão cheia primeiro e depois ordem alfabética. Item 55 (5 stops seguidos, curva × EMA5, drawdown) NÃO aplicado. S&P comprado = SPX na mesma janela da curva da carteira (sem dividendos).

| Período | Gestão | Exposição | Trades | Trades/ano | Acerto | R médio | CAGR | Pior queda | Maior seq. de stops | Capital final | S&P comprado: CAGR | S&P: pior queda | Janela |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| dev 2007–2024 | Rudá | só dinheiro (1,0) | 141 | 7.9 | 21% | -0.11 | -1.0% | -18.9% | 14 | 832 | +8.3% | -56.8% | 2007-01-24 a 2024-11-21 |
| dev 2007–2024 | Rudá | alavancada (sem limite) | 147 | 8.2 | 22% | -0.08 | -0.8% | -17.7% | 14 | 871 | +8.3% | -56.8% | 2007-01-24 a 2024-11-21 |
| dev 2007–2024 | estrutura | só dinheiro (1,0) | 107 | 6.0 | 33% | +0.15 | +0.7% | -15.2% | 7 | 1,143 | +8.2% | -56.8% | 2007-01-24 a 2024-12-31 |
| dev 2007–2024 | estrutura | alavancada (sem limite) | 109 | 6.1 | 32% | +0.13 | +0.6% | -15.9% | 7 | 1,122 | +8.2% | -56.8% | 2007-01-24 a 2024-12-31 |

## Funil: o que vetou os rompimentos

Rompimentos avaliados: 15243; entrar: 151. São os candles com figura disparada que passaram no pré-filtro barato de `varrer` — candle cheio (item 30), preço ≥ $10 (2), scanner de OBV (5) e não esticado (33) — por isso esses quatro itens quase não aparecem abaixo: os candles que falham neles nem chegam a ser avaliados.

| Item | Tipo | Falha (painel) | % dos rompimentos que falham | Veto ÚNICO (seria 'entrar' sem ele) |
|---:|---|---|---:|---:|
| 3 | L | Pouco volume — sem 'ser humano lá dentro' | 2.0% | 1 |
| 4 | L | Ativo que o Rudá não opera (sem estrutura) | 0.3% | 0 |
| 6 | L | Fundo mais baixo — estrutura de baixa | 40.0% | 46 |
| 7 | L | Muito pavio — 'eu odeio' | 7.5% | 11 |
| 8 | L | Porradão de earnings recente | 3.8% | 2 |
| 9 | L | Ativo que fura e volta | 69.7% | 1011 |
| 14 | C | Véspera de payroll/feriado — não abrir | 7.9% | 12 |
| 15 | F | Figura ambígua — 'não gosto' | 11.8% | 34 |
| 18 | F | Caixinha no miolo — purgatório | 0.3% | 0 |
| 19 | F | Sem estrutura — deixa romper e pega o pullback | 7.7% | 1 |
| 20 | F | 1ª caixinha vinda do fundo — não pega | 6.1% | 3 |
| 22 | F | Assimétrico/rompimento cedo — meia mão ou fora | 21.1% | 71 |
| 23 | F | Retração > 38% — não é bandeira | 12.7% | 42 |
| 31 | G | Abriu fora/fechou dentro ou no centavo | 1.3% | 3 |
| 32 | G | Candle sem média — esperar pullback | 24.5% | 40 |
| 33 | V | Esticado > 10% da 50 — 'não opera' | 0.0% | 1 |
| 34 | V | Rompimento cansado — o pullback é regra | 4.8% | 3 |
| 35 | V | Foi direto do 50 do 50 — 'eu não pego' | 9.8% | 45 |
| 36 | V | Earnings em ≤ 2 dias — não monta posição | 5.6% | 11 |
| 37 | V | Sem espaço gráfico até <…> | 43.1% | 116 |
| 38 | V | OBV contra — 'não opere contra o dinheiro' | 22.0% | 24 |
| 39 | V | Volatilidade insana — 'eu não pego' | 1.1% | 0 |
| 40 | V | Rompimento dentro do purgatório | 24.5% | 38 |
| 41 | V | Abriu com gap acima — 'esquece, perdi' | 1.5% | 3 |
| 42 | V | Falhou em cima — não pega o de baixo | 13.0% | 7 |

## Itens que não decidem aqui

- Carteira/conta: 10 e 11 viram regras da carteira (1 por setor; 4 posições; 10 entradas/mês); 55 não aplicado.
- Alertas que nunca vetam: 12 (setor), 13 (mercado confuso), 45 (stop longe).
- Qualidade/mão: 24–28 e 47–49. Mão cheia só com 28 ou 50 do 50 + 24 + 26 (item 47); a divergência IFR/MACD × OBV do item 48 não tem medida no regulamento e não foi mecanizada.
- Condução simulada (gestão Rudá): 43, 44, 46, 50, 51, 52. Não simulados: 53 (sinais de exaustão para 'apertar', discricionários) e 54 (piramidação: a carteira não soma posição).
- 56 (saída de pullback) é lista paralela: só informação, não entra na validação.

## Lista dos sinais 'entrar'

| Data | Ativo | Classe | Figura | Mão | Entrada | Pânico | Espaço | R Rudá (saída) | R estrutura (saída) |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| 2007-01-24 | PRU | acao | caixinha | meia | 88.67 | 88.03 | 2.1R | -1.14 (stop) | +0.84 (alvo) |
| 2007-02-14 | UNP | acao | caixona+caixinha | meia | 26.12 | 25.48 | 37.3R | -1.04 (stop) | -1.02 (stop) |
| 2007-02-14 | XLI | etf | caixona+caixinha | meia | 36.73 | 36.23 | 6.5R | -0.07 (zero) | -1.04 (stop) |
| 2007-02-21 | ETN | acao | caixona+caixinha | meia | 40.39 | 39.57 | 5.7R | -0.05 (zero) | +4.46 (alvo) |
| 2007-03-15 | CI | acao | triangulo | meia | 46.96 | 46.07 | 1.8R | +1.78 (ema5) | +1.42 (alvo) |
| 2007-04-18 | XAUUSD | commodity | caixona+caixinha | meia | 690.11 | 686.37 | 2.6R | -2.38 (stop_gap) | -1.06 (stop) |
| 2007-04-20 | XAUUSD | commodity | caixona+caixinha | meia | 690.11 | 689.48 | 15.7R | -2.87 (stop_gap) | -1.07 (stop) |
| 2007-05-09 | HUBB | acao | caixona+caixinha | meia | 53.56 | 52.61 | 6.8R | +2.41 (ema5) | -1.02 (stop) |
| 2007-05-16 | CVS | acao | caixona+caixinha | meia | 38.12 | 37.44 | 2.8R | -1.06 (stop) | -1.06 (stop_gap) |
| 2007-06-11 | CB | acao | triangulo | meia | 62.34 | 61.15 | 6.4R | +0.38 (ema5) | -1.02 (stop) |
| 2007-06-27 | ADSK | acao | caixona+caixinha | meia | 47.72 | 46.50 | 1.9R | -1.04 (stop) | -1.02 (stop) |
| 2007-08-08 | UDR | acao | caixinha | meia | 24.18 | 23.02 | 2.8R | -1.64 (stop_gap) | -1.03 (stop_gap) |
| 2007-09-18 | STLD | acao | bandeira | meia | 22.35 | 20.91 | 1.3R | -0.02 (zero_gap) | +2.05 (alvo) |
| 2008-03-18 | YUM | acao | ltb+caixinha | meia | 27.10 | 26.17 | 1.0R | -0.03 (zero) | -1.01 (stop) |
| 2008-05-06 | CVX | acao | caixona+caixinha | meia | 96.87 | 94.90 | 1.6R | +1.91 (ema5) | -1.02 (stop) |
| 2008-07-22 | GE | acao | caixinha | meia | 136.58 | 131.86 | 1.5R | -0.03 (zero) | +0.60 (alvo) |
| 2008-07-30 | DE | acao | ltb+caixinha | meia | 73.47 | 70.59 | 1.0R | -1.03 (stop) | -1.01 (stop) |
| 2008-09-11 | FAST | acao | caixona+caixinha | meia | 6.75 | 6.50 | 3.0R | -1.23 (stop_gap) | -1.01 (stop) |
| 2008-09-29 | XAUUSD | commodity | bandeira | meia | 901.11 | 864.22 | 2.1R | -1.02 (stop) | -1.02 (stop) |
| 2008-12-16 | BXP | acao | ltb+caixinha | meia | 61.16 | 54.20 | 1.3R | -1.01 (stop) | -1.00 (stop) |
| 2008-12-16 | PNR | acao | triangulo | meia | 16.74 | 15.74 | 2.2R | -1.02 (stop) | -1.01 (stop) |
| 2009-02-09 | AWK | acao | ltb+caixinha | meia | 21.48 | 20.80 | 1.0R | -1.03 (stop) | -1.02 (stop) |
| 2009-04-15 | AJG | acao | ltb+caixinha | meia | 18.45 | 17.51 | 1.4R | -0.02 (zero) | +2.15 (alvo) |
| 2009-05-18 | PG | acao | triangulo | meia | 52.52 | 50.79 | 1.9R | -0.03 (zero) | -1.02 (stop) |
| 2009-07-14 | DLR | acao | triangulo | meia | 36.99 | 35.36 | 1.4R | +1.28 (ema5) | +7.27 (tempo) |
| 2009-09-17 | SPX | indice | caixinha | meia | 1068.77 | 1059.74 | 20.6R | -1.12 (stop) | -1.04 (stop) |
| 2009-09-22 | SPX | indice | caixinha | meia | 1068.77 | 1064.97 | 49.0R | -1.28 (stop) | -1.05 (stop) |
| 2009-10-15 | XLP | etf | caixinha | meia | 26.23 | 25.95 | 10.3R | -0.09 (zero) | +0.55 (alvo) |
| 2009-10-16 | PM | acao | caixona+caixinha | meia | 50.95 | 49.99 | 5.2R | -0.05 (zero) | -1.03 (stop) |
| 2009-10-22 | D | acao | caixona+caixinha | meia | 35.49 | 34.95 | 1.3R | -1.06 (stop) | -1.03 (stop) |
| 2010-04-19 | HSY | acao | caixinha | meia | 44.31 | 43.72 | 9.6R | -0.07 (zero) | +1.35 (alvo_gap) |
| 2010-06-11 | DLTR | acao | caixinha | meia | 21.02 | 20.66 | 6.4R | -0.06 (zero) | +0.62 (alvo) |
| 2010-07-23 | CLX | acao | caixona+caixinha | meia | 65.43 | 64.68 | 6.1R | -0.23 (zero_gap) | -1.04 (stop) |
| 2010-09-07 | SBAC | acao | caixona+caixinha | meia | 37.28 | 36.50 | 3.5R | -0.05 (zero) | -1.02 (stop) |
| 2010-09-20 | VMRK | acao | caixona+caixinha | meia | 50.48 | 48.87 | 5.9R | -1.03 (stop) | -1.02 (stop) |
| 2010-11-23 | ODFL | acao | caixinha | meia | 6.43 | 6.27 | 1.5R | -0.04 (zero) | +0.76 (alvo) |
| 2011-01-26 | PRU | acao | triangulo | meia | 62.56 | 61.39 | 1.2R | -1.05 (stop) | -1.01 (stop_gap) |
| 2011-02-07 | JKHY | acao | caixinha | meia | 31.12 | 30.53 | 15.1R | +0.77 (ema5) | +0.61 (alvo) |
| 2011-02-25 | VTR | acao | caixona+caixinha | meia | 65.31 | 64.24 | 3.0R | -0.06 (zero) | -1.02 (stop) |
| 2011-02-28 | DOC | acao | caixona+caixinha | meia | 34.61 | 33.75 | 2.1R | -1.04 (stop) | -1.04 (stop_gap) |
| 2011-02-28 | KMB | acao | ltb+caixinha | meia | 63.18 | 62.53 | 1.4R | -1.64 (stop_gap) | -1.05 (stop) |
| 2011-03-29 | WY | acao | triangulo | meia | 24.63 | 24.14 | 1.2R | -0.05 (zero) | -1.01 (stop_gap) |
| 2011-05-25 | NFLX | acao | caixona+caixinha | meia | 3.71 | 3.52 | 3.1R | +0.22 (ema5) | -1.01 (stop) |
| 2011-11-08 | ACGL | acao | caixinha | meia | 12.20 | 11.97 | 4.8R | -1.05 (stop) | -1.11 (stop_gap) |
| 2011-12-22 | IDXX | acao | triangulo | meia | 38.59 | 37.45 | 1.2R | +4.39 (earnings) | +3.81 (alvo) |
| 2012-03-30 | AEE | acao | triangulo | meia | 32.58 | 32.14 | 2.3R | -1.07 (stop) | -1.02 (stop) |
| 2012-03-30 | BG | acao | triangulo | meia | 68.44 | 67.23 | 1.3R | -0.06 (zero) | -1.01 (stop) |
| 2012-05-01 | WRB | acao | caixinha | meia | 11.31 | 11.16 | 3.7R | +1.11 (ema5) | +0.57 (alvo) |
| 2012-06-20 | WMT | acao | caixona+caixinha | meia | 22.84 | 22.57 | 1.8R | -1.08 (stop) | +2.89 (tempo) |
| 2012-06-28 | APA | acao | ltb+caixinha | meia | 85.23 | 83.25 | 1.3R | -0.04 (zero) | -1.02 (stop) |
| 2012-08-21 | SPX | indice | caixona+caixinha | meia | 1419.05 | 1409.60 | 61.5R | -1.15 (stop) | -1.05 (stop) |
| 2012-08-23 | XAUUSD | commodity | triangulo | meia | 1667.21 | 1656.39 | 1.1R | -1.25 (stop_gap) | -1.01 (stop) |
| 2012-09-04 | XAUUSD | commodity | triangulo | meia | 1690.27 | 1685.97 | 22.5R | +10.00 (ema5) | -1.01 (stop) |
| 2012-09-12 | SPX | indice | caixona+caixinha | meia | 1437.93 | 1432.30 | 99.7R | +3.11 (ema5) | -1.14 (stop) |
| 2012-09-13 | AEP | acao | caixona+caixinha | meia | 43.96 | 43.28 | 8.9R | -1.06 (stop) | -1.67 (stop_gap) |
| 2012-09-21 | SPX | indice | caixinha | meia | 1465.78 | 1461.37 | 121.2R | -1.33 (stop) | -1.19 (stop) |
| 2012-10-15 | APTV | acao | triangulo | meia | 27.23 | 26.73 | 12.6R | -1.05 (stop) | -1.02 (stop) |
| 2012-10-15 | MA | acao | caixinha | meia | 47.58 | 47.10 | 5.0R | -0.10 (zero) | -1.03 (stop) |
| 2012-11-23 | COR | acao | caixona+caixinha | meia | 41.38 | 40.75 | 1.1R | +1.36 (ema5) | +3.41 (alvo) |
| 2013-01-22 | IVZ | acao | caixona+caixinha | meia | 27.89 | 27.51 | 5.5R | -1.07 (stop) | -1.03 (stop) |
| 2013-02-22 | CHD | acao | caixona+caixinha | meia | 30.73 | 30.18 | 7.8R | +2.25 (ema5) | -1.02 (stop) |
| 2013-04-02 | WAT | acao | caixona+caixinha | meia | 95.50 | 93.80 | 2.2R | -1.41 (stop_gap) | -1.03 (stop) |
| 2013-04-11 | DVA | acao | caixinha | meia | 63.53 | 62.73 | 45.8R | -1.08 (stop) | -1.04 (stop) |
| 2013-04-16 | NOW | acao | ltb+caixinha | meia | 7.27 | 7.03 | 1.2R | -1.03 (stop) | +1.90 (alvo) |
| 2013-11-13 | PG | acao | caixona+caixinha | meia | 83.50 | 82.35 | 5.7R | +0.92 (ema5) | -1.03 (stop) |
| 2013-12-20 | MET | acao | caixona+caixinha | meia | 47.34 | 46.34 | 6.1R | -0.05 (zero) | -1.02 (stop) |
| 2014-04-08 | XEL | acao | triangulo | meia | 30.90 | 30.17 | 1.2R | -0.04 (zero) | +1.39 (alvo) |
| 2014-06-04 | MDLZ | acao | caixinha | meia | 38.16 | 37.66 | 3.7R | -0.08 (zero) | -1.04 (stop) |
| 2014-06-25 | XLV | etf | caixona+caixinha | meia | 61.15 | 60.40 | 11.7R | -0.08 (zero) | -1.06 (stop) |
| 2014-09-12 | ISRG | acao | triangulo | meia | 53.41 | 52.04 | 1.6R | -1.04 (stop) | +0.38 (tempo) |
| 2015-01-07 | KIM | acao | caixinha | meia | 26.51 | 25.74 | 4.6R | -0.03 (zero) | +0.07 (alvo_gap) |
| 2015-03-20 | KEY | acao | caixona+caixinha | meia | 14.65 | 14.49 | 33.9R | -1.09 (stop) | -1.06 (stop) |
| 2015-04-28 | DVN | acao | triangulo | meia | 67.48 | 66.27 | 2.1R | -0.06 (zero) | -1.01 (stop) |
| 2015-05-04 | STT | acao | triangulo | meia | 78.74 | 77.54 | 1.1R | -1.07 (stop) | -1.57 (stop_gap) |
| 2015-06-26 | DE | acao | caixona+caixinha | meia | 96.44 | 93.43 | 1.2R | -1.03 (stop) | -1.02 (stop) |
| 2015-08-14 | VMC | acao | caixona+caixinha | meia | 97.77 | 96.54 | 1.8R | -0.08 (zero) | -1.03 (stop) |
| 2015-10-06 | WTI | commodity | ltb+caixinha | meia | 47.16 | 45.53 | 1.0R | -0.03 (zero) | -1.01 (stop) |
| 2016-03-04 | GIS | acao | caixona+caixinha | meia | 60.20 | 59.46 | 13.2R | -1.08 (stop) | +3.54 (alvo) |
| 2016-03-29 | AOS | acao | triangulo | meia | 38.38 | 37.49 | 1.8R | -0.04 (zero) | +1.44 (alvo) |
| 2016-03-29 | WRB | acao | ltb+caixinha | meia | 16.34 | 16.10 | 1.2R | +0.72 (ema5) | +4.24 (alvo) |
| 2016-04-18 | EFX | acao | caixona+caixinha | meia | 116.75 | 115.57 | 70.5R | -1.33 (stop_gap) | -1.03 (stop) |
| 2016-05-06 | SPG | acao | caixona+caixinha | meia | 210.82 | 207.43 | 26.3R | -0.06 (zero) | -1.02 (stop) |
| 2016-05-10 | ACN | acao | ltb+caixinha | meia | 116.94 | 115.31 | 51.1R | -0.07 (zero) | +0.72 (alvo) |
| 2016-05-19 | FTNT | acao | triangulo | meia | 6.66 | 6.55 | 1.8R | +1.11 (ema5) | -1.01 (stop) |
| 2016-08-22 | DPZ | acao | caixinha | meia | 150.07 | 147.07 | 16.7R | -0.05 (zero) | +0.13 (alvo) |
| 2016-10-05 | MA | acao | caixona+caixinha | meia | 102.40 | 101.20 | 81.3R | -1.08 (stop) | -1.04 (stop) |
| 2016-12-07 | AIG | acao | caixona+caixinha | meia | 64.92 | 64.12 | 6.4R | +1.56 (ema5) | -1.41 (stop_gap) |
| 2017-01-26 | MSCI | acao | triangulo | meia | 83.51 | 81.86 | 3.9R | -1.05 (stop) | +6.09 (alvo_gap) |
| 2017-02-16 | XAUUSD | commodity | ltb+caixinha | meia | 1239.41 | 1231.85 | 3.2R | -1.16 (stop) | -1.10 (stop_gap) |
| 2017-03-27 | TPR | acao | triangulo | meia | 40.03 | 38.71 | 2.6R | +0.42 (ema5) | +1.64 (alvo) |
| 2017-05-30 | CL | acao | caixona+caixinha | meia | 76.09 | 75.13 | 4.1R | -0.08 (zero) | -1.03 (stop) |
| 2017-06-12 | EG | acao | caixinha | meia | 258.12 | 254.54 | 11.7R | -1.07 (stop) | +0.33 (alvo) |
| 2017-06-15 | KMB | acao | ltb+caixinha | meia | 130.82 | 129.61 | 2.5R | +0.42 (ema5) | -1.04 (stop) |
| 2017-09-18 | VST | acao | caixona+caixinha | meia | 17.99 | 17.66 | 6.0R | +2.35 (ema5) | -1.03 (stop) |
| 2017-10-23 | VST | acao | caixinha | meia | 19.48 | 18.99 | 1.1R | -0.04 (zero) | +0.22 (alvo) |
| 2017-11-10 | TRV | acao | caixinha | meia | 135.54 | 133.39 | 30.0R | -1.06 (stop) | -1.04 (stop) |
| 2017-12-26 | WTI | commodity | caixona+caixinha | meia | 58.96 | 58.22 | 1.4R | +5.86 (ema5) | +6.64 (alvo) |
| 2018-01-26 | XLI | etf | caixinha | meia | 80.66 | 79.89 | 12.2R | -1.50 (stop_gap) | -1.06 (stop) |
| 2018-01-26 | XLP | etf | caixona+caixinha | meia | 58.71 | 58.19 | 2.5R | -0.11 (zero) | -1.05 (stop) |
| 2018-04-11 | WTI | commodity | triangulo | meia | 66.19 | 64.98 | 3.2R | -0.05 (zero) | +1.69 (alvo) |
| 2018-04-17 | EXC | acao | triangulo | meia | 27.87 | 27.50 | 1.8R | -0.08 (zero) | +4.07 (alvo) |
| 2018-04-17 | VEEV | acao | caixinha | meia | 74.41 | 72.14 | 1.5R | -0.03 (zero) | -1.02 (stop) |
| 2018-05-07 | WTI | commodity | bandeira | meia | 70.02 | 69.35 | 15.0R | -1.10 (stop) | -1.08 (stop_gap) |
| 2018-05-23 | CDNS | acao | triangulo | meia | 42.33 | 41.46 | 4.0R | +2.90 (ema5) | +1.94 (alvo) |
| 2018-06-08 | SYY | acao | caixona+caixinha | meia | 66.15 | 65.68 | 8.1R | -0.14 (zero) | -1.04 (stop) |
| 2018-06-15 | HSY | acao | ltb+caixinha | meia | 94.00 | 92.14 | 1.3R | -1.05 (stop) | -1.03 (stop) |
| 2018-06-25 | HSY | acao | ltb+caixinha | meia | 94.20 | 92.60 | 1.0R | -1.06 (stop) | -1.03 (stop) |
| 2018-07-19 | CMI | acao | caixinha | meia | 137.82 | 135.77 | 4.7R | -1.07 (stop) | -1.03 (stop) |
| 2018-07-25 | EMR | acao | ltb+caixinha | meia | 70.20 | 68.72 | 2.1R | +0.91 (earnings) | +2.39 (alvo) |
| 2018-08-27 | BRK.B | acao | ltb+caixinha | meia | 210.51 | 208.31 | 1.1R | -0.10 (zero) | -1.04 (stop) |
| 2018-08-27 | GRMN | acao | caixona+caixinha | meia | 65.72 | 64.92 | 5.4R | +2.68 (ema5) | -1.03 (stop) |
| 2018-09-18 | SHW | acao | caixona+caixinha | meia | 157.66 | 156.05 | 5.6R | -0.10 (zero) | -1.03 (stop) |
| 2018-09-26 | DHR | acao | caixona+caixinha | meia | 96.54 | 95.65 | 90.7R | -0.11 (zero) | -1.04 (stop) |
| 2018-11-30 | XEL | acao | caixona+caixinha | meia | 52.45 | 51.43 | 7.4R | -0.05 (zero) | -1.02 (stop) |
| 2019-03-29 | SYY | acao | ltb+caixinha | meia | 66.76 | 65.98 | 1.0R | -0.09 (zero) | +10.00 (alvo) |
| 2019-05-10 | MKC | acao | caixona+caixinha | meia | 78.33 | 76.68 | 13.1R | -1.05 (stop) | -1.03 (stop) |
| 2019-05-13 | ETR | acao | caixinha | meia | 48.74 | 47.91 | 1.5R | -0.06 (zero) | +0.60 (alvo) |
| 2019-06-28 | XAUUSD | commodity | caixinha | meia | 1418.11 | 1406.94 | 52.1R | -2.95 (stop_gap) | -1.41 (stop_gap) |
| 2019-07-18 | XAUUSD | commodity | caixona+caixinha | meia | 1431.01 | 1418.05 | 43.9R | -1.11 (stop) | -1.05 (stop) |
| 2020-01-09 | VLO | acao | ltb+caixinha | meia | 95.18 | 92.75 | 2.0R | -0.04 (zero) | -1.10 (stop_gap) |
| 2020-01-30 | CPAY | acao | caixona+caixinha | meia | 321.18 | 316.03 | 15.3R | -1.06 (stop) | -1.03 (stop) |
| 2020-01-30 | ETR | acao | caixinha | meia | 65.86 | 64.93 | 36.9R | -0.31 (zero_gap) | +0.43 (alvo) |
| 2020-02-13 | HRL | acao | caixona+caixinha | meia | 48.45 | 47.44 | 1.5R | -0.06 (earnings) | -1.03 (stop) |
| 2020-07-16 | AMGN | acao | caixinha | meia | 255.20 | 249.20 | 7.5R | -0.04 (zero) | -1.02 (stop) |
| 2020-08-14 | ICE | acao | caixona+caixinha | meia | 102.49 | 99.89 | 37.4R | +0.24 (ema5) | -1.02 (stop) |
| 2020-08-21 | IEX | acao | caixona+caixinha | meia | 178.85 | 175.52 | 6.4R | +0.34 (ema5) | -1.02 (stop) |
| 2020-09-16 | WMB | acao | ltb+caixinha | meia | 21.42 | 20.87 | 1.1R | -1.04 (stop) | -1.02 (stop) |
| 2021-04-29 | TJX | acao | caixona+caixinha | meia | 71.42 | 70.01 | 6.1R | -0.05 (zero) | -1.02 (stop) |
| 2021-08-16 | STE | acao | caixona+caixinha | meia | 221.96 | 217.87 | 19.1R | -1.05 (stop) | -1.03 (stop) |
| 2022-03-24 | EXC | acao | caixinha | meia | 44.47 | 43.69 | 7.1R | +4.80 (ema5) | +0.71 (alvo) |
| 2022-08-05 | BBY | acao | triangulo | meia | 76.38 | 74.61 | 1.0R | -0.04 (zero) | -1.01 (stop) |
| 2022-09-19 | FE | acao | triangulo | meia | 41.86 | 40.65 | 5.4R | -1.03 (stop) | -1.02 (stop) |
| 2022-11-04 | XAUUSD | commodity | ltb+caixinha | meia | 1672.81 | 1649.12 | 2.1R | -1.07 (stop) | +2.66 (alvo) |
| 2022-11-30 | PLD | acao | ltb+caixinha | meia | 117.79 | 113.58 | 1.6R | -0.03 (zero) | -1.02 (stop) |
| 2022-12-05 | AIZ | acao | caixinha | meia | 129.55 | 126.64 | 4.8R | -0.04 (zero) | +0.81 (alvo_gap) |
| 2023-01-27 | FRT | acao | triangulo | meia | 111.38 | 109.93 | 1.1R | -1.08 (stop) | -1.01 (stop) |
| 2023-03-03 | ETN | acao | caixona+caixinha | meia | 177.55 | 173.60 | 5.7R | -0.04 (zero) | -1.02 (stop) |
| 2023-06-12 | DXCM | acao | caixona+caixinha | meia | 126.91 | 123.15 | 1.6R | -0.03 (zero) | -1.02 (stop) |
| 2023-07-24 | TJX | acao | caixona+caixinha | meia | 86.59 | 85.31 | 2.7R | -1.07 (stop) | +8.73 (alvo) |
| 2023-08-29 | SBAC | acao | ltb+caixinha | meia | 227.54 | 221.39 | 1.2R | -1.04 (stop) | -1.02 (stop) |
| 2023-11-28 | TSLA | acao | ltb+caixinha | meia | 246.72 | 236.41 | 1.6R | -0.02 (zero) | -1.02 (stop) |
| 2023-12-01 | DRI | acao | ltb+caixinha | meia | 159.91 | 155.96 | 3.1R | +0.77 (earnings) | -1.02 (stop) |
| 2023-12-01 | KHC | acao | ltb+caixinha | meia | 35.52 | 35.02 | 1.0R | +2.07 (ema5) | -1.04 (stop) |
| 2023-12-04 | HII | acao | caixona+caixinha | meia | 242.60 | 237.37 | 2.8R | +1.83 (ema5) | +4.97 (alvo) |
| 2023-12-06 | FAST | acao | caixona+caixinha | meia | 31.07 | 30.48 | 2.0R | -0.05 (zero) | +3.39 (alvo) |
| 2023-12-26 | GD | acao | caixona+caixinha | meia | 256.21 | 253.54 | 16.4R | +0.03 (ema5) | -1.04 (stop) |
| 2024-03-15 | MOS | acao | ltb+caixinha | meia | 32.10 | 31.39 | 1.7R | -0.05 (zero) | -1.02 (stop) |
| 2024-03-15 | TSCO | acao | caixona+caixinha | meia | 51.43 | 50.34 | 7.9R | +0.23 (ema5) | -1.03 (stop) |
| 2024-07-11 | CHTR | acao | triangulo | meia | 304.14 | 293.54 | 1.7R | -0.03 (zero) | +2.09 (tempo) |
| 2024-08-26 | KDP | acao | caixona+caixinha | meia | 36.13 | 35.70 | 6.0R | -0.08 (zero) | -1.03 (stop) |
| 2024-11-20 | NWSA | acao | caixinha | meia | 29.15 | 28.67 | 1.8R | -0.06 (zero) | -1.03 (stop) |
