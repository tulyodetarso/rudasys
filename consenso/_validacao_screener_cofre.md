# Validação do screener do Rudá — cofre 2025–fim

Gerado por `scripts/validar_screener.py --periodo cofre` em 2026-12-16 16:07. Sinais de 2025-01-01 a 2026-12-09. Regras: `docs/aulas/REGULAMENTO_RUDA.md`, seção 13, com as correções e medidas [I] do pré-registro `docs/diagnostico/pre_registro_calibracao_2026-12-12.md` (código: `rudasys/screener_ruda.py`). Simulação só por `rudasys/validacao.py`.

**Preço da época (B1):** tabela de splits `dados/_splits.parquet` com 1510 splits de 365 ativos (Yahoo). Itens 2 e 37 (número redondo) sobre o preço da época.

**Universo:** acao: 418, commodity: 2, etf: 11, indice: 1 ativos com ao menos um rompimento avaliado. Ações = composição ATUAL do S&P 500 (viés de sobrevivência: quem saiu do índice não está no teste).

**Gestões:** (a) *Rudá* = pânico do item 43, tela do 44 no fechamento, zero no 1:1/1ª trava (50), EMA5 depois do 1:1 (51), sai antes do earnings (52); R = entrada − pânico. (b) *estrutura* = stop no fundo da caixinha/estrutura − 0,1 ATR, alvo = projeção de 100% da figura (`simular_trade`). R líquido de custo (0,05% por ponta), cortado em [−3; +10]. IC95 = bootstrap em blocos mensais (`ic_por_mes`; precisa de ≥ 8 meses com trade, senão '—').

## Frequência: sinais 'entrar' por mês

Meses no período: 24 (2025-01 a 2026-12). Sinais 'entrar': 511.

| Média por mês | Mediana | Mín. | Máx. | Meses sem sinal | Meses com > 10 |
|---:|---:|---:|---:|---:|---:|
| 21.29 | 20 | 3 | 44 | 0 | 20 |

**Critério de frequência do pré-registro (2 a 10 sinais 'entrar' por mês, em média): NÃO PASSA** (média 21.29). Nenhum limite foi mexido por causa disto.

Por ano (sinais 'entrar' e média por mês):

| Ano | Sinais | Por mês |
|---|---:|---:|
| 2025 | 322 | 26.83 |
| 2026 | 189 | 15.75 |

## Sinais 'entrar' e resultado por trade

| Período | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---:|---:|---:|---|
| cofre 2025–fim | Rudá | 511 | 22% | -0.02 | [-0.13; +0.10] |
| cofre 2025–fim | estrutura | 511 | 43% | +0.16 | [-0.01; +0.33] |

### Por classe de ativo

| Período | classe_ativo | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| cofre 2025–fim | acao | Rudá | 471 | 22% | -0.05 | [-0.15; +0.08] |
| cofre 2025–fim | acao | estrutura | 471 | 42% | +0.12 | [-0.05; +0.30] |
| cofre 2025–fim | commodity | Rudá | 12 | 25% | +1.30 | [-0.74; +3.58] |
| cofre 2025–fim | commodity | estrutura | 12 | 75% | +1.44 | [+0.33; +2.39] |
| cofre 2025–fim | etf | Rudá | 14 | 43% | +0.49 | [-0.31; +1.02] |
| cofre 2025–fim | etf | estrutura | 14 | 64% | +0.82 | [+0.06; +1.41] |
| cofre 2025–fim | indice | Rudá | 14 | 0% | -0.77 | [-1.03; -0.51] |
| cofre 2025–fim | indice | estrutura | 14 | 29% | -0.41 | [-1.05; +0.32] |

### Por figura

| Período | figura | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| cofre 2025–fim | bandeira | Rudá | 5 | 40% | +0.20 | — |
| cofre 2025–fim | bandeira | estrutura | 5 | 60% | +0.83 | — |
| cofre 2025–fim | caixinha | Rudá | 146 | 26% | +0.05 | [-0.22; +0.34] |
| cofre 2025–fim | caixinha | estrutura | 146 | 73% | +0.13 | [+0.00; +0.27] |
| cofre 2025–fim | caixona+caixinha | Rudá | 54 | 11% | -0.45 | [-0.61; -0.26] |
| cofre 2025–fim | caixona+caixinha | estrutura | 54 | 13% | -0.41 | [-0.86; +0.12] |
| cofre 2025–fim | ltb+caixinha | Rudá | 57 | 25% | -0.02 | [-0.21; +0.18] |
| cofre 2025–fim | ltb+caixinha | estrutura | 57 | 37% | +0.54 | [-0.06; +1.10] |
| cofre 2025–fim | triangulo | Rudá | 249 | 20% | +0.03 | [-0.13; +0.20] |
| cofre 2025–fim | triangulo | estrutura | 249 | 33% | +0.20 | [-0.06; +0.48] |

### Mão (item 47)

| Período | mao | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| cofre 2025–fim | meia | Rudá | 511 | 22% | -0.02 | [-0.13; +0.10] |
| cofre 2025–fim | meia | estrutura | 511 | 43% | +0.16 | [-0.01; +0.33] |

### Como saíram (gestão Rudá)

| Saída | Trades | R médio |
|---|---:|---:|
| earnings | 29 | +1.65 |
| ema5 | 91 | +1.50 |
| stop | 136 | -1.05 |
| stop_gap | 14 | -1.43 |
| tela | 4 | -0.96 |
| zero | 202 | -0.05 |
| zero_gap | 35 | -0.52 |

Trades no teto de +10R: Rudá 1, estrutura 2.

## Carteira com US$ 1.000

Risco pela mão do item 47 (2% cheia / 1% meia) sobre o stop da gestão; máx. 4 posições e 10 entradas no mês (item 11); 1 por setor (item 10); no mesmo dia, mão cheia primeiro e depois ordem alfabética. Item 55 (5 stops seguidos, curva × EMA5, drawdown) NÃO aplicado. S&P comprado = SPX na mesma janela da curva da carteira (sem dividendos).

| Período | Gestão | Exposição | Trades | Trades/ano | Acerto | R médio | CAGR | Pior queda | Maior seq. de stops | Capital final | S&P comprado: CAGR | S&P: pior queda | Janela |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| cofre 2025–fim | Rudá | só dinheiro (1,0) | 208 | 107.6 | 21% | -0.02 | -1.1% | -15.1% | 24 | 980 | +9.2% | -18.9% | 2025-01-03 a 2026-12-10 |
| cofre 2025–fim | Rudá | alavancada (sem limite) | 216 | 111.7 | 21% | -0.04 | -5.0% | -14.9% | 15 | 905 | +9.2% | -18.9% | 2025-01-03 a 2026-12-10 |
| cofre 2025–fim | estrutura | só dinheiro (1,0) | 54 | 27.9 | 48% | +0.43 | +12.1% | -5.1% | 5 | 1,248 | +9.4% | -18.9% | 2025-01-03 a 2026-12-11 |
| cofre 2025–fim | estrutura | alavancada (sem limite) | 54 | 27.9 | 48% | +0.43 | +12.1% | -5.1% | 5 | 1,248 | +9.4% | -18.9% | 2025-01-03 a 2026-12-11 |

## Funil: o que vetou os rompimentos

Rompimentos avaliados: 1479; entrar: 511. São os candles com figura disparada que passaram no pré-filtro barato de `varrer` — candle cheio (item 30), preço ≥ $10 (2), scanner de OBV (5) e não esticado (33) — por isso esses quatro itens quase não aparecem abaixo: os candles que falham neles nem chegam a ser avaliados.

| Item | Tipo | Falha (painel) | % dos rompimentos que falham | Veto ÚNICO (seria 'entrar' sem ele) |
|---:|---|---|---:|---:|
| 3 | L | Pouco volume — sem 'ser humano lá dentro' | 0.4% | 3 |
| 4 | L | Ativo que o Rudá não opera (sem estrutura) | 0.2% | 3 |
| 7 | L | Muito pavio — 'eu odeio' | 7.3% | 52 |
| 8 | L | Porradão de earnings recente | 4.7% | 22 |
| 14 | C | Véspera de payroll/feriado — não abrir | 5.7% | 33 |
| 15 | F | Figura ambígua — 'não gosto' | 11.0% | 68 |
| 18 | F | Caixinha no miolo — purgatório | 0.5% | 0 |
| 19 | F | Sem estrutura — deixa romper e pega o pullback | 10.3% | 51 |
| 20 | F | 1ª caixinha vinda do fundo — não pega | 5.5% | 25 |
| 23 | F | Retração > 38% — não é bandeira | 16.8% | 124 |
| 31 | G | Abriu fora/fechou dentro ou no centavo | 0.5% | 4 |
| 34 | V | Rompimento cansado — o pullback é regra | 5.5% | 42 |
| 35 | V | Foi direto do 50 do 50 — 'eu não pego' | 8.7% | 54 |
| 36 | V | Earnings em ≤ 2 dias — não monta posição | 5.5% | 27 |
| 39 | V | Volatilidade insana — 'eu não pego' | 1.6% | 7 |
| 41 | V | Abriu com gap acima — 'esquece, perdi' | 1.7% | 7 |
| 42 | V | Falhou em cima — não pega o de baixo | 12.4% | 82 |

## Itens que não decidem aqui

- Carteira/conta: 10 e 11 viram regras da carteira (1 por setor; 4 posições; 10 entradas/mês); 55 não aplicado.
- Alertas que nunca vetam: 12 (setor), 13 (mercado confuso), 45 (stop longe).
- Qualidade/mão: 24–28 e 47–49. Mão cheia só com 28 ou 50 do 50 + 24 + 26 (item 47); a divergência IFR/MACD × OBV do item 48 não tem medida no regulamento e não foi mecanizada.
- Condução simulada (gestão Rudá): 43, 44, 46, 50, 51, 52. Não simulados: 53 (sinais de exaustão para 'apertar', discricionários) e 54 (piramidação: a carteira não soma posição).
- 56 (saída de pullback) é lista paralela: só informação, não entra na validação.

## Lista dos sinais 'entrar'

| Data | Ativo | Classe | Figura | Mão | Entrada | Pânico | Espaço | R Rudá (saída) | R estrutura (saída) |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| 2025-01-03 | FFIV | acao | triangulo | meia | 254.36 | 251.28 | 2.9R | -0.08 (zero) | +6.13 (alvo_gap) |
| 2025-01-03 | ISRG | acao | triangulo | meia | 535.29 | 524.28 | 1.4R | -0.36 (ema5) | +3.06 (alvo_gap) |
| 2025-01-03 | VRT | acao | triangulo | meia | 125.67 | 118.53 | 2.2R | -0.02 (zero) | -1.01 (stop) |
| 2025-01-06 | FFIV | acao | caixinha | meia | 259.70 | 253.91 | 0.6R | -1.04 (stop) | +0.46 (alvo) |
| 2025-01-06 | GLW | acao | caixinha | meia | 48.34 | 47.49 | 1.7R | -0.06 (zero) | -1.02 (stop) |
| 2025-01-06 | ISRG | acao | caixinha | meia | 542.37 | 531.07 | 0.7R | -0.05 (zero) | +0.61 (alvo) |
| 2025-01-06 | KLAC | acao | ltb+caixinha | meia | 69.03 | 67.17 | 0.5R | -0.05 (zero_gap) | +0.96 (alvo) |
| 2025-01-07 | GEHC | acao | triangulo | meia | 83.37 | 81.29 | 0.1R | -0.04 (zero) | -1.04 (stop_gap) |
| 2025-01-07 | UAL | acao | triangulo | meia | 101.21 | 97.79 | 0.4R | +1.77 (earnings) | -1.01 (stop) |
| 2025-01-08 | DVN | acao | caixinha | meia | 35.15 | 34.27 | 3.0R | +1.75 (ema5) | +0.57 (alvo_gap) |
| 2025-01-10 | WTI | commodity | triangulo | meia | 77.29 | 73.86 | 0.0R | -0.02 (zero) | -1.01 (stop) |
| 2025-01-13 | RTX | acao | ltb+caixinha | meia | 117.74 | 115.39 | 2.9R | +3.06 (earnings) | +3.70 (alvo) |
| 2025-01-14 | CFG | acao | triangulo | meia | 45.70 | 44.44 | 2.2R | +0.83 (earnings) | -1.01 (stop) |
| 2025-01-14 | COF | acao | ltb+caixinha | meia | 184.72 | 180.68 | 1.8R | +1.50 (earnings) | +2.39 (alvo) |
| 2025-01-14 | FTV | acao | ltb+caixinha | meia | 58.29 | 57.43 | 2.1R | -0.07 (zero) | -1.02 (stop) |
| 2025-01-14 | IP | acao | triangulo | meia | 55.42 | 53.65 | 2.3R | -0.03 (zero) | -1.02 (stop) |
| 2025-01-14 | WELL | acao | ltb+caixinha | meia | 126.87 | 125.46 | 8.8R | -0.09 (zero) | +5.27 (alvo_gap) |
| 2025-01-15 | AXP | acao | triangulo | meia | 312.32 | 303.60 | 10.1R | +1.52 (earnings) | -1.01 (stop) |
| 2025-01-15 | GL | acao | caixinha | meia | 116.18 | 114.28 | 6.4R | +1.09 (ema5) | +0.19 (alvo) |
| 2025-01-15 | QCOM | acao | triangulo | meia | 164.41 | 161.66 | 4.1R | -1.06 (stop) | -1.01 (stop) |
| 2025-01-16 | BR | acao | triangulo | meia | 231.04 | 227.28 | 1.4R | +1.14 (ema5) | -1.02 (stop) |
| 2025-01-16 | DTE | acao | triangulo | meia | 122.99 | 120.07 | 1.1R | -1.04 (stop) | -1.02 (stop) |
| 2025-01-16 | EXC | acao | triangulo | meia | 39.34 | 37.83 | 0.1R | -0.03 (zero) | +1.90 (alvo) |
| 2025-01-16 | EXPE | acao | triangulo | meia | 188.67 | 184.49 | 0.3R | -0.05 (zero) | -1.02 (stop) |
| 2025-01-16 | KKR | acao | triangulo | meia | 153.24 | 150.36 | 3.3R | +2.71 (ema5) | -1.01 (stop) |
| 2025-01-16 | PPL | acao | caixinha | meia | 33.17 | 32.10 | 1.7R | +1.23 (earnings) | +0.23 (alvo) |
| 2025-01-16 | PWR | acao | triangulo | meia | 336.19 | 328.64 | 0.8R | -2.86 (zero_gap) | -1.01 (stop) |
| 2025-01-21 | FTNT | acao | caixinha | meia | 97.20 | 94.57 | 0.8R | -0.04 (zero) | +0.48 (alvo) |
| 2025-01-21 | KEYS | acao | triangulo | meia | 170.97 | 166.68 | 0.4R | -0.63 (zero_gap) | -1.01 (stop) |
| 2025-01-21 | LDOS | acao | caixinha | meia | 160.58 | 155.37 | 7.6R | -1.03 (stop) | -1.01 (stop) |
| 2025-01-22 | TTWO | acao | caixinha | meia | 187.99 | 184.04 | 0.3R | -1.24 (stop_gap) | -1.03 (stop) |
| 2025-01-27 | CHD | acao | ltb+caixinha | meia | 109.39 | 107.36 | 1.4R | -1.05 (stop) | -1.03 (stop) |
| 2025-01-27 | EXC | acao | triangulo | meia | 40.70 | 39.57 | 0.2R | -1.04 (stop) | +1.41 (alvo) |
| 2025-01-27 | F | acao | triangulo | meia | 10.38 | 10.08 | 0.5R | -1.03 (stop) | -1.04 (stop_gap) |
| 2025-01-27 | FISV | acao | triangulo | meia | 213.13 | 207.14 | 1.6R | -0.04 (zero) | +1.53 (alvo) |
| 2025-01-27 | HD | acao | caixinha | meia | 424.87 | 413.26 | 0.6R | -1.04 (stop) | -1.02 (stop) |
| 2025-01-27 | MAR | acao | caixinha | meia | 288.05 | 280.91 | 0.6R | -0.22 (zero_gap) | +0.37 (alvo) |
| 2025-01-27 | MCD | acao | caixinha | meia | 293.09 | 285.36 | 0.9R | -1.04 (stop) | +0.14 (alvo) |
| 2025-01-27 | XEL | acao | caixinha | meia | 67.99 | 66.74 | 1.6R | -1.05 (stop) | -1.03 (stop) |
| 2025-01-28 | STT | acao | caixinha | meia | 100.40 | 99.05 | 0.3R | -0.69 (zero_gap) | -1.03 (stop) |
| 2025-01-29 | TTWO | acao | caixinha | meia | 190.09 | 186.49 | 0.1R | -0.06 (zero_gap) | +0.84 (alvo_gap) |
| 2025-01-30 | FTV | acao | triangulo | meia | 61.51 | 60.89 | 5.6R | -2.45 (zero_gap) | -1.01 (stop) |
| 2025-01-30 | PNW | acao | triangulo | meia | 87.13 | 86.42 | 4.0R | -1.12 (stop) | +1.66 (tempo) |
| 2025-01-31 | CIEN | acao | caixinha | meia | 87.14 | 84.30 | 1.0R | -1.34 (stop_gap) | +0.54 (alvo_gap) |
| 2025-02-03 | D | acao | triangulo | meia | 56.32 | 54.78 | 2.2R | -1.04 (stop) | -1.02 (stop) |
| 2025-02-04 | EXE | acao | caixinha | meia | 103.95 | 102.02 | 2.0R | -0.05 (zero) | +0.90 (alvo_gap) |
| 2025-02-05 | DXCM | acao | ltb+caixinha | meia | 88.78 | 86.76 | 0.5R | -1.04 (stop) | -1.02 (stop) |
| 2025-02-05 | PODD | acao | caixinha | meia | 284.70 | 278.87 | 2.1R | -0.93 (tela) | +0.07 (alvo) |
| 2025-02-05 | VEEV | acao | triangulo | meia | 239.29 | 230.62 | 1.3R | -1.03 (stop) | -1.12 (stop_gap) |
| 2025-02-07 | BRO | acao | triangulo | meia | 108.58 | 107.24 | 3.6R | +6.92 (ema5) | +2.30 (alvo) |
| 2025-02-10 | SO | acao | triangulo | meia | 85.51 | 84.02 | 0.7R | -0.09 (zero_gap) | +2.77 (alvo) |
| 2025-02-11 | TSN | acao | ltb+caixinha | meia | 58.77 | 57.56 | 0.0R | -1.05 (stop) | +1.50 (alvo) |
| 2025-02-13 | PG | acao | bandeira | meia | 171.02 | 168.88 | 4.1R | -1.08 (stop) | -1.03 (stop) |
| 2025-02-13 | XAUUSD | commodity | caixinha | meia | 2937.01 | 2921.61 | 4.1R | -1.19 (stop) | -1.04 (stop) |
| 2025-02-13 | XEL | acao | caixinha | meia | 68.40 | 67.13 | 1.3R | -0.05 (zero) | +0.60 (alvo) |
| 2025-02-18 | CMI | acao | triangulo | meia | 379.13 | 371.03 | 0.5R | -0.05 (zero) | -1.01 (stop) |
| 2025-02-18 | MPC | acao | triangulo | meia | 159.03 | 155.43 | 0.2R | -1.04 (stop) | -1.01 (stop) |
| 2025-02-18 | TPL | acao | ltb+caixinha | meia | 470.28 | 457.42 | 0.2R | -0.04 (zero) | -1.02 (stop) |
| 2025-02-19 | XAUUSD | commodity | triangulo | meia | 2961.18 | 2929.16 | 1.2R | -1.09 (stop) | +2.66 (alvo) |
| 2025-02-20 | MO | acao | ltb+caixinha | meia | 54.33 | 52.90 | 2.4R | +0.33 (ema5) | +3.06 (alvo) |
| 2025-02-21 | D | acao | triangulo | meia | 57.43 | 55.88 | 1.5R | -0.04 (zero) | -1.01 (stop) |
| 2025-02-25 | REG | acao | ltb+caixinha | meia | 75.45 | 74.16 | 0.4R | -0.06 (zero) | -1.02 (stop) |
| 2025-02-28 | BNY | acao | caixinha | meia | 88.95 | 87.15 | 0.6R | -0.05 (zero) | -1.03 (stop) |
| 2025-02-28 | CNP | acao | caixinha | meia | 34.38 | 33.83 | 10.2R | -1.06 (stop) | -1.03 (stop) |
| 2025-02-28 | GL | acao | caixinha | meia | 127.43 | 124.03 | 0.3R | -0.04 (zero) | +0.19 (alvo) |
| 2025-03-03 | MO | acao | ltb+caixinha | meia | 57.31 | 55.69 | 0.3R | -0.04 (zero) | -1.42 (stop_gap) |
| 2025-03-05 | ROP | acao | caixona+caixinha | meia | 593.81 | 580.97 | 0.5R | -1.05 (stop) | -1.02 (stop) |
| 2025-03-07 | CSGP | acao | triangulo | meia | 79.39 | 75.58 | 0.1R | -0.02 (zero) | -1.01 (stop) |
| 2025-03-07 | HCA | acao | triangulo | meia | 330.15 | 318.19 | 0.2R | -0.03 (zero) | +3.50 (alvo_gap) |
| 2025-03-07 | KHC | acao | bandeira | meia | 32.18 | 30.74 | 0.3R | -0.06 (zero_gap) | -1.02 (stop) |
| 2025-03-10 | CME | acao | caixinha | meia | 262.28 | 254.33 | 4.7R | -0.03 (zero) | +0.16 (alvo) |
| 2025-03-10 | MCK | acao | caixona+caixinha | meia | 658.84 | 632.00 | 1.5R | +0.88 (ema5) | +3.59 (alvo) |
| 2025-03-14 | ACGL | acao | ltb+caixinha | meia | 92.57 | 90.00 | 0.2R | -0.04 (zero) | -1.02 (stop) |
| 2025-03-14 | ALL | acao | triangulo | meia | 207.49 | 200.73 | 0.1R | -0.03 (zero) | -1.01 (stop) |
| 2025-03-17 | AEE | acao | caixinha | meia | 100.73 | 98.85 | 1.6R | -1.05 (stop) | -1.03 (stop) |
| 2025-03-17 | GL | acao | caixinha | meia | 127.62 | 124.30 | 0.3R | -0.04 (zero) | +0.81 (alvo) |
| 2025-03-17 | HIG | acao | triangulo | meia | 120.46 | 117.98 | 1.3R | +1.15 (ema5) | -1.01 (stop) |
| 2025-03-17 | RTX | acao | caixinha | meia | 132.05 | 129.73 | 0.8R | -0.06 (zero) | +0.15 (alvo) |
| 2025-03-19 | FANG | acao | caixinha | meia | 157.60 | 154.69 | 2.3R | +0.85 (ema5) | +0.54 (alvo) |
| 2025-03-19 | SPX | indice | caixinha | meia | 5705.38 | 5612.39 | 0.4R | -1.06 (stop) | -1.03 (stop) |
| 2025-03-20 | COP | acao | caixinha | meia | 102.31 | 100.56 | 1.8R | -0.06 (zero) | -1.02 (stop) |
| 2025-03-20 | FANG | acao | caixinha | meia | 158.48 | 155.46 | 1.9R | +0.53 (ema5) | +0.70 (alvo) |
| 2025-03-20 | GL | acao | caixinha | meia | 128.60 | 125.72 | 24.8R | -0.04 (zero) | +0.67 (alvo) |
| 2025-03-21 | BMY | acao | caixinha | meia | 61.07 | 59.72 | 1.5R | -1.04 (stop) | -1.03 (stop) |
| 2025-03-24 | HOOD | acao | caixinha | meia | 48.36 | 45.70 | 0.6R | -1.02 (stop) | -1.12 (stop_gap) |
| 2025-03-24 | MLM | acao | ltb+caixinha | meia | 490.69 | 478.84 | 0.8R | -1.04 (stop) | -1.02 (stop) |
| 2025-03-25 | NOC | acao | triangulo | meia | 506.62 | 494.79 | 2.3R | -0.04 (zero) | -1.01 (stop) |
| 2025-03-25 | TTWO | acao | triangulo | meia | 217.95 | 210.98 | 11.8R | -1.03 (stop) | -1.01 (stop) |
| 2025-03-27 | DLTR | acao | triangulo | meia | 76.95 | 69.71 | 0.3R | -0.01 (zero) | +1.89 (tempo) |
| 2025-03-27 | MRSH | acao | caixona+caixinha | meia | 243.41 | 238.30 | 11.1R | -1.05 (stop) | -1.02 (stop) |
| 2025-03-27 | NEM | acao | triangulo | meia | 48.39 | 47.52 | 1.8R | -0.06 (zero) | -1.01 (stop) |
| 2025-03-27 | XAUUSD | commodity | caixinha | meia | 3058.01 | 3022.55 | 26.6R | -1.09 (stop) | +0.90 (alvo) |
| 2025-03-28 | PPL | acao | triangulo | meia | 35.71 | 35.00 | 6.0R | -0.05 (zero) | -1.02 (stop) |
| 2025-03-31 | EVRG | acao | triangulo | meia | 68.95 | 68.06 | 0.6R | -0.08 (zero) | -1.02 (stop) |
| 2025-03-31 | FOXA | acao | caixinha | meia | 56.60 | 54.46 | 0.7R | -1.03 (stop) | -1.01 (stop) |
| 2025-04-01 | KR | acao | caixinha | meia | 68.14 | 66.77 | 1.4R | -0.05 (zero) | +0.48 (alvo) |
| 2025-04-02 | ADP | acao | caixinha | meia | 307.23 | 303.20 | 2.8R | -1.08 (stop) | -1.03 (stop) |
| 2025-04-02 | BKR | acao | triangulo | meia | 44.92 | 43.90 | 3.8R | -2.59 (stop_gap) | -1.01 (stop) |
| 2025-04-02 | BRK.B | acao | caixona+caixinha | meia | 537.72 | 529.87 | 7.9R | -1.35 (stop_gap) | -1.11 (stop_gap) |
| 2025-04-02 | FOXA | acao | caixinha | meia | 57.04 | 55.54 | 0.6R | -1.04 (stop) | -1.02 (stop) |
| 2025-04-02 | INTU | acao | triangulo | meia | 620.91 | 603.33 | 0.3R | -1.03 (stop) | -1.01 (stop) |
| 2025-04-02 | KMI | acao | triangulo | meia | 28.92 | 28.30 | 1.7R | -1.75 (stop_gap) | -1.01 (stop) |
| 2025-04-02 | LIN | acao | triangulo | meia | 469.74 | 461.65 | 2.1R | -1.06 (stop) | -1.02 (stop) |
| 2025-04-09 | APP | acao | caixinha | meia | 274.96 | 230.67 | 0.5R | -1.01 (stop) | +0.92 (alvo_gap) |
| 2025-04-09 | ARES | acao | caixinha | meia | 142.37 | 121.72 | 0.1R | +0.70 (earnings) | +0.21 (alvo) |
| 2025-04-09 | GRMN | acao | caixinha | meia | 192.71 | 180.48 | 0.1R | -0.11 (zero_gap) | +0.60 (alvo) |
| 2025-04-09 | P | acao | caixinha | meia | 44.70 | 38.40 | 0.6R | +1.69 (ema5) | +0.08 (alvo) |
| 2025-04-11 | CNP | acao | caixinha | meia | 36.58 | 35.74 | 0.9R | -0.04 (zero) | +0.48 (alvo) |
| 2025-04-11 | VMC | acao | ltb+caixinha | meia | 242.30 | 231.85 | 0.1R | -0.02 (zero) | +1.34 (alvo) |
| 2025-04-14 | CNP | acao | caixinha | meia | 37.23 | 36.34 | 0.1R | -0.04 (zero_gap) | +0.33 (alvo) |
| 2025-04-22 | MCD | acao | triangulo | meia | 319.08 | 310.40 | 0.3R | -0.20 (zero_gap) | -1.01 (stop) |
| 2025-04-24 | ARES | acao | caixinha | meia | 152.97 | 144.27 | 0.3R | -0.02 (zero) | +0.46 (alvo) |
| 2025-04-24 | JCI | acao | triangulo | meia | 80.36 | 77.67 | 1.5R | +3.11 (earnings) | +2.15 (alvo_gap) |
| 2025-04-24 | SPX | indice | triangulo | meia | 5471.54 | 5354.78 | 1.5R | -0.05 (zero) | +2.42 (alvo) |
| 2025-04-24 | TPR | acao | triangulo | meia | 68.30 | 66.25 | 0.8R | -0.03 (zero) | +3.07 (alvo) |
| 2025-04-24 | WDC | acao | caixinha | meia | 40.17 | 37.97 | 1.6R | +0.19 (earnings) | +0.46 (alvo_gap) |
| 2025-04-24 | XLK | etf | triangulo | meia | 102.71 | 99.42 | 0.2R | -0.03 (zero) | +2.37 (alvo) |
| 2025-04-25 | ARES | acao | caixinha | meia | 153.88 | 149.94 | 0.4R | -0.26 (zero_gap) | +1.10 (alvo_gap) |
| 2025-04-25 | XLK | etf | caixinha | meia | 104.24 | 101.89 | 0.4R | +4.39 (ema5) | +0.96 (alvo_gap) |
| 2025-04-29 | IFF | acao | caixinha | meia | 77.55 | 76.17 | 1.8R | +1.10 (earnings) | -1.01 (stop) |
| 2025-04-29 | XLK | etf | caixinha | meia | 104.55 | 103.18 | 0.5R | -1.57 (stop_gap) | +0.81 (alvo) |
| 2025-04-30 | BNY | acao | triangulo | meia | 80.41 | 77.50 | 1.7R | +2.89 (ema5) | +2.73 (alvo_gap) |
| 2025-04-30 | XLK | etf | caixinha | meia | 104.99 | 101.53 | 0.1R | +2.76 (ema5) | +1.31 (alvo_gap) |
| 2025-05-05 | EXE | acao | triangulo | meia | 108.35 | 104.94 | 1.6R | +2.03 (ema5) | -1.01 (stop) |
| 2025-05-07 | FOX | acao | ltb+caixinha | meia | 47.32 | 46.12 | 2.2R | -0.54 (earnings) | +2.53 (alvo) |
| 2025-05-07 | ROST | acao | ltb+caixinha | meia | 143.03 | 140.09 | 0.3R | -0.05 (zero) | -1.08 (stop_gap) |
| 2025-05-12 | BG | acao | triangulo | meia | 80.15 | 78.15 | 0.4R | -0.04 (zero) | +4.08 (alvo) |
| 2025-05-13 | IBM | acao | triangulo | meia | 258.59 | 252.15 | 1.0R | +0.31 (ema5) | -1.01 (stop) |
| 2025-05-13 | TPL | acao | triangulo | meia | 459.55 | 446.93 | 0.3R | -0.04 (zero) | -1.07 (stop_gap) |
| 2025-05-15 | KMI | acao | triangulo | meia | 28.00 | 27.13 | 1.1R | -1.03 (stop) | -1.01 (stop) |
| 2025-05-16 | AIG | acao | caixinha | meia | 84.33 | 82.96 | 2.5R | -1.06 (stop) | +0.59 (alvo) |
| 2025-05-16 | AJG | acao | triangulo | meia | 342.24 | 337.00 | 0.1R | -0.07 (zero) | -1.01 (stop) |
| 2025-05-16 | FAST | acao | triangulo | meia | 41.51 | 40.70 | 0.8R | -1.05 (stop) | +1.24 (alvo) |
| 2025-05-16 | MCK | acao | caixona+caixinha | meia | 724.18 | 704.73 | 3.9R | -0.04 (zero) | -1.01 (stop) |
| 2025-05-16 | MMM | acao | triangulo | meia | 153.11 | 148.52 | 0.1R | -0.21 (zero_gap) | -0.30 (tempo) |
| 2025-05-19 | FIS | acao | triangulo | meia | 80.98 | 78.94 | 1.2R | -1.07 (stop_gap) | -1.01 (stop) |
| 2025-05-19 | ROL | acao | caixona+caixinha | meia | 57.43 | 56.58 | 3.0R | -1.07 (stop) | -1.02 (stop) |
| 2025-05-21 | CBOE | acao | caixinha | meia | 228.23 | 223.81 | 1.4R | -1.05 (stop) | -1.02 (stop) |
| 2025-05-29 | NSC | acao | ltb+caixinha | meia | 246.30 | 242.14 | 3.2R | -1.06 (stop) | +7.23 (alvo) |
| 2025-06-02 | L | acao | caixinha | meia | 89.67 | 88.11 | 0.2R | -1.06 (stop) | -1.03 (stop) |
| 2025-06-02 | PGR | acao | triangulo | meia | 288.74 | 281.01 | 0.3R | -1.04 (stop) | -1.02 (stop) |
| 2025-06-02 | ROL | acao | caixona+caixinha | meia | 58.58 | 57.39 | 1.2R | -0.05 (zero) | -1.03 (stop) |
| 2025-06-03 | HST | acao | triangulo | meia | 15.67 | 15.24 | 0.2R | -0.50 (ema5) | +5.67 (alvo) |
| 2025-06-03 | XLB | etf | caixinha | meia | 43.87 | 43.02 | 0.0R | -0.05 (zero) | +0.59 (alvo) |
| 2025-06-06 | MRNA | acao | triangulo | meia | 27.46 | 25.96 | 0.7R | -0.02 (zero) | -1.01 (stop) |
| 2025-06-09 | HRL | acao | triangulo | meia | 31.19 | 30.46 | 0.3R | -0.04 (zero) | -1.01 (stop) |
| 2025-06-12 | COR | acao | triangulo | meia | 295.04 | 286.86 | 0.6R | -0.04 (zero) | -1.01 (stop) |
| 2025-06-12 | XAUUSD | commodity | triangulo | meia | 3414.45 | 3351.42 | 0.1R | -0.05 (zero) | +2.81 (alvo) |
| 2025-06-13 | LMT | acao | triangulo | meia | 486.45 | 472.26 | 1.0R | -1.03 (stop) | -1.45 (stop_gap) |
| 2025-06-16 | SPX | indice | caixinha | meia | 6049.39 | 5996.72 | 1.8R | -1.11 (stop) | +0.89 (alvo) |
| 2025-06-16 | TTWO | acao | caixona+caixinha | meia | 238.60 | 230.14 | 7.3R | -1.03 (stop) | -1.02 (stop) |
| 2025-06-23 | EVRG | acao | triangulo | meia | 68.47 | 67.29 | 1.0R | -0.06 (zero) | +2.13 (alvo) |
| 2025-06-23 | F | acao | triangulo | meia | 10.75 | 10.52 | 0.2R | -0.05 (zero) | +10.00 (alvo) |
| 2025-06-23 | FOXA | acao | triangulo | meia | 56.08 | 54.44 | 0.3R | -0.03 (zero) | +2.74 (alvo) |
| 2025-06-23 | L | acao | ltb+caixinha | meia | 90.67 | 88.68 | 0.7R | -0.05 (zero) | +0.72 (alvo) |
| 2025-06-23 | NI | acao | triangulo | meia | 40.51 | 39.59 | 0.1R | -0.18 (zero_gap) | -1.02 (stop) |
| 2025-06-23 | PM | acao | caixinha | meia | 184.95 | 182.99 | 7.7R | -1.09 (stop) | -1.03 (stop) |
| 2025-06-23 | PNC | acao | triangulo | meia | 180.75 | 175.83 | 0.8R | -0.04 (zero) | +2.05 (tempo) |
| 2025-06-23 | SYY | acao | triangulo | meia | 75.91 | 74.56 | 0.9R | -0.06 (zero) | +2.68 (alvo) |
| 2025-06-23 | URI | acao | triangulo | meia | 716.57 | 691.98 | 0.4R | +3.29 (ema5) | +10.00 (alvo) |
| 2025-06-24 | INTC | acao | triangulo | meia | 22.55 | 21.24 | 0.0R | -0.13 (zero_gap) | -1.01 (stop) |
| 2025-06-24 | PNR | acao | triangulo | meia | 101.23 | 99.68 | 2.7R | -0.07 (zero) | -1.10 (stop_gap) |
| 2025-06-27 | GRMN | acao | triangulo | meia | 208.36 | 204.05 | 0.4R | +1.75 (ema5) | -1.02 (stop) |
| 2025-06-27 | TDG | acao | caixona+caixinha | meia | 1499.17 | 1470.04 | 17.2R | -0.05 (zero) | -1.02 (stop) |
| 2025-06-30 | L | acao | triangulo | meia | 91.66 | 90.08 | 0.3R | -0.06 (zero) | +3.15 (alvo) |
| 2025-06-30 | MCK | acao | caixinha | meia | 732.78 | 720.40 | 5.4R | -1.06 (stop) | -1.03 (stop) |
| 2025-06-30 | TYL | acao | triangulo | meia | 592.84 | 577.80 | 0.5R | -1.04 (stop) | -1.02 (stop) |
| 2025-07-01 | CSGP | acao | bandeira | meia | 81.91 | 79.77 | 0.6R | +0.98 (ema5) | +3.00 (alvo) |
| 2025-07-01 | CTSH | acao | triangulo | meia | 80.44 | 77.74 | 0.5R | -1.03 (stop) | -1.01 (stop) |
| 2025-07-01 | DHI | acao | ltb+caixinha | meia | 133.90 | 127.65 | 0.0R | -0.02 (zero) | +2.59 (tempo) |
| 2025-07-01 | EXPE | acao | ltb+caixinha | meia | 174.04 | 166.89 | 0.4R | +0.67 (ema5) | +5.96 (alvo) |
| 2025-07-01 | GRMN | acao | caixinha | meia | 211.13 | 205.74 | 5.7R | +0.89 (ema5) | +0.35 (alvo_gap) |
| 2025-07-01 | LH | acao | caixona+caixinha | meia | 264.26 | 260.55 | 9.6R | -1.07 (stop) | -1.03 (stop) |
| 2025-07-01 | MDT | acao | triangulo | meia | 88.75 | 86.57 | 0.6R | -0.04 (zero) | +3.60 (alvo) |
| 2025-07-01 | MRK | acao | ltb+caixinha | meia | 81.81 | 79.70 | 0.9R | -0.04 (zero) | -1.02 (stop) |
| 2025-07-01 | PPG | acao | caixinha | meia | 116.41 | 113.55 | 0.1R | -0.04 (zero) | +0.26 (alvo_gap) |
| 2025-07-01 | ROP | acao | ltb+caixinha | meia | 572.71 | 565.08 | 1.3R | -1.07 (stop) | -1.03 (stop) |
| 2025-07-01 | SBUX | acao | triangulo | meia | 94.92 | 91.30 | 0.2R | -0.03 (zero) | -1.02 (stop) |
| 2025-07-01 | SYY | acao | triangulo | meia | 77.36 | 75.19 | 1.2R | +1.34 (earnings) | +2.11 (alvo) |
| 2025-07-08 | HRL | acao | triangulo | meia | 31.10 | 30.24 | 0.1R | -0.05 (zero_gap) | -1.02 (stop) |
| 2025-07-10 | FE | acao | ltb+caixinha | meia | 40.53 | 40.05 | 0.5R | -0.29 (zero_gap) | +4.21 (alvo) |
| 2025-07-10 | PNW | acao | ltb+caixinha | meia | 91.34 | 89.54 | 0.7R | +0.24 (ema5) | -1.03 (stop) |
| 2025-07-10 | SO | acao | triangulo | meia | 93.26 | 91.32 | 0.5R | +0.49 (ema5) | +0.16 (tempo) |
| 2025-07-10 | SPX | indice | caixinha | meia | 6279.36 | 6245.64 | 21.4R | -1.19 (stop) | +0.88 (alvo) |
| 2025-07-14 | KIM | acao | triangulo | meia | 21.71 | 21.28 | 1.3R | -0.05 (zero) | -1.08 (stop_gap) |
| 2025-07-16 | J | acao | triangulo | meia | 137.73 | 133.39 | 0.6R | +0.81 (ema5) | -1.02 (stop) |
| 2025-07-16 | SJM | acao | caixinha | meia | 107.60 | 103.84 | 0.9R | -0.03 (zero) | +0.12 (alvo) |
| 2025-07-17 | ARES | acao | caixona+caixinha | meia | 183.17 | 177.90 | 2.9R | -0.03 (zero) | -1.02 (stop) |
| 2025-07-17 | CNP | acao | triangulo | meia | 36.50 | 35.89 | 4.1R | +0.95 (ema5) | +3.95 (alvo) |
| 2025-07-17 | SPX | indice | caixinha | meia | 6295.30 | 6256.73 | 18.3R | -0.16 (zero) | +0.92 (alvo_gap) |
| 2025-07-17 | XYL | acao | caixinha | meia | 132.46 | 130.21 | 2.2R | -1.06 (stop) | +1.24 (alvo_gap) |
| 2025-07-18 | CNP | acao | caixinha | meia | 37.24 | 36.53 | 2.6R | -0.05 (zero) | +0.31 (alvo) |
| 2025-07-18 | NI | acao | triangulo | meia | 40.90 | 40.21 | 0.5R | +0.48 (ema5) | -1.02 (stop) |
| 2025-07-21 | TJX | acao | triangulo | meia | 124.94 | 122.13 | 3.6R | +2.69 (ema5) | +3.50 (alvo_gap) |
| 2025-07-22 | AWK | acao | triangulo | meia | 144.91 | 141.84 | 1.4R | -1.05 (stop) | -1.02 (stop) |
| 2025-07-22 | JNJ | acao | triangulo | meia | 167.93 | 164.44 | 1.7R | -0.05 (zero) | +1.77 (alvo) |
| 2025-07-22 | KIM | acao | triangulo | meia | 22.07 | 21.53 | 0.3R | -0.04 (zero) | -1.02 (stop) |
| 2025-07-22 | SBUX | acao | triangulo | meia | 96.94 | 92.63 | 0.7R | -0.02 (zero) | -1.01 (stop) |
| 2025-07-22 | SPG | acao | triangulo | meia | 165.57 | 163.15 | 0.5R | -0.07 (zero) | +8.16 (alvo) |
| 2025-07-23 | CPAY | acao | triangulo | meia | 344.14 | 331.76 | 0.1R | -1.03 (stop) | -1.11 (stop_gap) |
| 2025-07-23 | JCI | acao | caixinha | meia | 110.13 | 108.52 | 55.9R | +0.80 (earnings) | +0.48 (alvo) |
| 2025-07-23 | SW | acao | ltb+caixinha | meia | 47.81 | 46.64 | 0.2R | -0.04 (zero) | -1.02 (stop) |
| 2025-07-25 | DXCM | acao | caixona+caixinha | meia | 88.99 | 86.49 | 0.1R | -0.04 (zero) | -1.01 (stop) |
| 2025-07-25 | SPG | acao | caixinha | meia | 167.11 | 164.01 | 0.6R | -1.05 (stop) | -1.03 (stop) |
| 2025-07-25 | XLF | etf | caixona+caixinha | meia | 53.44 | 52.93 | 12.9R | -1.10 (stop) | -1.05 (stop) |
| 2025-07-28 | P | acao | triangulo | meia | 59.40 | 57.57 | 0.3R | -0.03 (zero) | +6.12 (alvo) |
| 2025-08-04 | DTE | acao | triangulo | meia | 140.80 | 138.68 | 27.9R | -1.07 (stop) | -1.01 (stop) |
| 2025-08-04 | L | acao | caixinha | meia | 92.82 | 91.01 | 4.0R | +0.93 (ema5) | +0.67 (alvo) |
| 2025-08-06 | KR | acao | triangulo | meia | 73.73 | 71.22 | 0.1R | -0.03 (zero) | -1.01 (stop) |
| 2025-08-08 | MDT | acao | triangulo | meia | 92.88 | 91.05 | 0.0R | -0.07 (zero_gap) | -1.07 (stop_gap) |
| 2025-08-12 | APA | acao | triangulo | meia | 20.44 | 19.76 | 0.1R | -0.03 (zero_gap) | +6.04 (alvo) |
| 2025-08-12 | COF | acao | triangulo | meia | 216.73 | 209.05 | 0.5R | -0.03 (zero) | -1.02 (stop) |
| 2025-08-13 | AIZ | acao | triangulo | meia | 213.59 | 208.12 | 0.2R | -0.38 (zero_gap) | +1.72 (alvo) |
| 2025-08-13 | CNC | acao | caixinha | meia | 27.07 | 26.09 | 3.0R | +1.60 (ema5) | +0.35 (alvo_gap) |
| 2025-08-14 | STT | acao | caixona+caixinha | meia | 113.60 | 110.75 | 30.3R | -0.04 (zero) | -1.02 (stop) |
| 2025-08-15 | CNC | acao | caixinha | meia | 28.49 | 27.63 | 1.8R | -0.03 (zero) | +0.12 (alvo) |
| 2025-08-15 | O | acao | triangulo | meia | 58.48 | 57.74 | 0.3R | +0.52 (ema5) | +1.59 (tempo) |
| 2025-08-18 | UBER | acao | triangulo | meia | 93.98 | 91.62 | 1.5R | -0.04 (zero) | -1.01 (stop) |
| 2025-08-19 | MO | acao | caixinha | meia | 66.56 | 65.65 | 3.8R | +0.46 (ema5) | +0.44 (alvo) |
| 2025-08-22 | BF.B | acao | triangulo | meia | 31.26 | 30.49 | 3.6R | -1.04 (stop) | -1.02 (stop) |
| 2025-08-22 | MPC | acao | caixinha | meia | 170.88 | 164.71 | 1.8R | +1.50 (ema5) | +0.16 (alvo) |
| 2025-08-22 | SPX | indice | caixona+caixinha | meia | 6477.39 | 6404.40 | 7.2R | -1.09 (stop) | -1.06 (stop) |
| 2025-08-26 | BNY | acao | caixinha | meia | 104.59 | 102.37 | 43.0R | +0.36 (ema5) | +0.62 (alvo) |
| 2025-08-26 | PNR | acao | triangulo | meia | 109.17 | 107.56 | 0.0R | -0.07 (zero) | -1.02 (stop) |
| 2025-08-27 | SPX | indice | caixona+caixinha | meia | 6477.39 | 6452.49 | 21.0R | -0.26 (zero) | -1.06 (stop) |
| 2025-09-02 | FOXA | acao | caixona+caixinha | meia | 61.05 | 59.08 | 4.5R | -1.03 (stop) | -1.02 (stop) |
| 2025-09-05 | FOXA | acao | caixona+caixinha | meia | 61.50 | 60.37 | 7.5R | -1.68 (zero_gap) | -1.02 (stop) |
| 2025-09-05 | PG | acao | ltb+caixinha | meia | 160.02 | 158.20 | 0.9R | -1.09 (stop) | -1.03 (stop) |
| 2025-09-09 | LLY | acao | caixinha | meia | 750.61 | 731.85 | 0.2R | -0.04 (zero) | +0.60 (alvo) |
| 2025-09-10 | WEC | acao | triangulo | meia | 109.39 | 107.60 | 1.1R | -0.06 (zero) | +2.01 (alvo) |
| 2025-09-11 | CINF | acao | triangulo | meia | 156.76 | 151.94 | 0.7R | +0.99 (ema5) | -1.03 (stop_gap) |
| 2025-09-11 | GL | acao | caixinha | meia | 142.49 | 139.30 | 0.2R | -0.15 (zero_gap) | +0.52 (alvo) |
| 2025-09-11 | SCHW | acao | caixinha | meia | 93.94 | 92.73 | 3.9R | -1.08 (stop) | -1.05 (stop) |
| 2025-09-17 | ADBE | acao | triangulo | meia | 362.07 | 352.13 | 0.1R | -0.04 (zero) | -1.01 (stop) |
| 2025-09-17 | XOM | acao | triangulo | meia | 115.29 | 113.85 | 0.1R | -1.08 (stop) | +3.69 (alvo) |
| 2025-09-18 | ALLE | acao | caixona+caixinha | meia | 178.78 | 175.39 | 6.3R | -1.05 (stop) | -1.02 (stop) |
| 2025-09-18 | CFG | acao | caixona+caixinha | meia | 53.64 | 52.20 | 4.4R | -0.04 (zero) | -1.02 (stop) |
| 2025-09-18 | IBM | acao | bandeira | meia | 265.00 | 256.31 | 3.4R | -0.03 (zero) | +0.73 (alvo) |
| 2025-09-18 | IDXX | acao | triangulo | meia | 655.51 | 634.47 | 1.3R | -0.03 (zero) | -1.01 (stop) |
| 2025-09-19 | AAPL | acao | triangulo | meia | 245.50 | 239.76 | 0.3R | +1.44 (ema5) | +2.79 (alvo) |
| 2025-09-22 | EME | acao | triangulo | meia | 655.83 | 620.93 | 1.3R | -0.02 (zero) | -1.01 (stop) |
| 2025-09-22 | VST | acao | caixona+caixinha | meia | 217.92 | 206.97 | 7.5R | -1.02 (stop) | -1.10 (stop_gap) |
| 2025-09-22 | XAUUSD | commodity | caixinha | meia | 3727.31 | 3713.11 | 19.2R | +10.00 (ema5) | +0.91 (alvo) |
| 2025-09-23 | CNP | acao | triangulo | meia | 38.80 | 37.97 | 0.4R | -0.05 (zero) | +1.58 (alvo) |
| 2025-09-23 | D | acao | triangulo | meia | 61.12 | 59.55 | 0.6R | -0.20 (ema5) | -1.02 (stop) |
| 2025-09-23 | EVRG | acao | triangulo | meia | 73.29 | 71.73 | 4.3R | +2.13 (ema5) | +1.92 (alvo) |
| 2025-09-24 | COR | acao | triangulo | meia | 308.36 | 300.53 | 11.7R | -0.04 (zero) | +1.14 (alvo) |
| 2025-09-25 | CHTR | acao | ltb+caixinha | meia | 270.57 | 260.95 | 0.7R | -0.03 (zero) | -1.02 (stop) |
| 2025-09-25 | CVX | acao | ltb+caixinha | meia | 160.72 | 159.07 | 0.7R | -1.10 (stop) | -1.03 (stop) |
| 2025-09-26 | LVS | acao | triangulo | meia | 54.01 | 52.87 | 3.3R | -0.05 (zero) | -1.02 (stop) |
| 2025-09-26 | MO | acao | triangulo | meia | 65.71 | 65.04 | 2.9R | -0.04 (ema5) | -1.03 (stop) |
| 2025-09-29 | FOXA | acao | caixinha | meia | 62.88 | 60.94 | 3.7R | -0.29 (zero_gap) | +0.65 (alvo) |
| 2025-09-29 | XAUUSD | commodity | caixinha | meia | 3815.71 | 3780.31 | 5.2R | +4.32 (ema5) | +0.91 (alvo) |
| 2025-09-30 | ANET | acao | triangulo | meia | 145.71 | 142.66 | 2.4R | -0.05 (zero) | -1.02 (stop) |
| 2025-09-30 | NVDA | acao | caixona+caixinha | meia | 186.58 | 180.94 | 2.4R | -0.03 (zero) | -1.01 (stop) |
| 2025-09-30 | XLI | etf | triangulo | meia | 154.23 | 152.67 | 0.5R | -0.10 (zero) | -1.04 (stop) |
| 2025-09-30 | XLV | etf | ltb+caixinha | meia | 139.17 | 135.52 | 0.2R | +0.77 (ema5) | +4.36 (alvo) |
| 2025-10-01 | EIX | acao | triangulo | meia | 56.28 | 55.18 | 0.1R | -1.16 (stop_gap) | -1.02 (stop) |
| 2025-10-01 | FLEX | acao | caixinha | meia | 58.01 | 56.76 | 1.6R | -0.05 (zero) | +0.88 (alvo) |
| 2025-10-01 | INCY | acao | triangulo | meia | 86.70 | 84.71 | 0.1R | -0.04 (zero) | +2.33 (alvo) |
| 2025-10-01 | SPX | indice | caixona+caixinha | meia | 6693.76 | 6651.23 | 7.2R | -0.16 (zero) | -1.07 (stop) |
| 2025-10-01 | SYY | acao | caixona+caixinha | meia | 82.82 | 81.78 | 6.9R | -1.08 (stop) | -1.03 (stop) |
| 2025-10-01 | V | acao | triangulo | meia | 347.83 | 339.75 | 0.5R | -0.04 (zero) | -1.02 (stop) |
| 2025-10-01 | WAT | acao | ltb+caixinha | meia | 319.81 | 298.79 | 0.4R | -0.02 (zero) | +2.25 (alvo) |
| 2025-10-01 | XLV | etf | triangulo | meia | 143.47 | 139.43 | 1.5R | +1.93 (ema5) | +1.89 (alvo_gap) |
| 2025-10-03 | SRE | acao | caixinha | meia | 91.44 | 88.94 | 1.3R | -0.04 (zero) | +0.44 (alvo_gap) |
| 2025-10-06 | MAR | acao | triangulo | meia | 271.94 | 267.39 | 0.4R | -1.06 (stop) | -1.02 (stop) |
| 2025-10-06 | SO | acao | ltb+caixinha | meia | 95.49 | 94.28 | 0.4R | +2.36 (ema5) | -1.04 (stop) |
| 2025-10-07 | MO | acao | triangulo | meia | 66.65 | 65.35 | 0.8R | -1.05 (stop) | -1.02 (stop) |
| 2025-10-08 | GRMN | acao | caixona+caixinha | meia | 259.77 | 255.48 | 9.4R | -0.06 (zero) | -1.04 (stop) |
| 2025-10-14 | GNRC | acao | triangulo | meia | 183.82 | 169.98 | 0.3R | -0.01 (zero) | -1.01 (stop) |
| 2025-10-14 | VMC | acao | caixona+caixinha | meia | 309.07 | 301.74 | 12.4R | -1.04 (stop) | -1.02 (stop) |
| 2025-10-14 | WRB | acao | caixona+caixinha | meia | 78.46 | 77.20 | 1.2R | -1.06 (stop) | -1.03 (stop) |
| 2025-10-16 | MNST | acao | caixona+caixinha | meia | 35.08 | 34.32 | 6.5R | -0.05 (zero) | -1.02 (stop) |
| 2025-10-17 | AMGN | acao | triangulo | meia | 298.81 | 292.49 | 0.2R | -0.05 (zero) | +2.61 (alvo) |
| 2025-10-17 | RL | acao | caixinha | meia | 327.76 | 319.44 | 0.2R | -0.04 (zero) | +0.54 (alvo) |
| 2025-10-20 | GD | acao | caixinha | meia | 337.19 | 331.90 | 1.8R | +0.75 (earnings) | +2.21 (alvo_gap) |
| 2025-10-20 | LH | acao | caixinha | meia | 290.93 | 285.51 | 1.7R | -0.05 (zero) | +0.14 (alvo) |
| 2025-10-21 | EMR | acao | triangulo | meia | 132.17 | 128.95 | 0.8R | -0.04 (zero) | -1.02 (stop) |
| 2025-10-21 | GD | acao | caixinha | meia | 340.69 | 337.37 | 1.8R | +0.14 (earnings) | +1.30 (alvo_gap) |
| 2025-10-23 | XLK | etf | triangulo | meia | 144.54 | 141.94 | 0.3R | +0.88 (ema5) | -1.03 (stop) |
| 2025-10-28 | STT | acao | caixona+caixinha | meia | 118.68 | 116.32 | 34.4R | -1.05 (stop) | -1.02 (stop) |
| 2025-11-05 | AXP | acao | caixona+caixinha | meia | 365.80 | 355.67 | 3.4R | -0.04 (zero) | -1.02 (stop) |
| 2025-11-07 | TRV | acao | caixinha | meia | 279.81 | 275.50 | 1.2R | +1.02 (ema5) | +0.60 (alvo) |
| 2025-11-10 | ATO | acao | caixinha | meia | 177.76 | 175.51 | 0.6R | -0.08 (zero) | -1.03 (stop) |
| 2025-11-10 | L | acao | caixinha | meia | 103.02 | 101.72 | 0.0R | -0.08 (zero) | +0.52 (alvo) |
| 2025-11-10 | NEM | acao | caixinha | meia | 88.26 | 85.45 | 0.6R | -0.03 (zero) | +0.14 (alvo) |
| 2025-11-11 | GD | acao | caixinha | meia | 352.42 | 347.47 | 0.3R | -1.07 (stop) | -1.03 (stop) |
| 2025-11-11 | PFE | acao | triangulo | meia | 25.51 | 24.38 | 0.6R | -0.02 (zero) | -1.01 (stop) |
| 2025-11-11 | VZ | acao | ltb+caixinha | meia | 40.70 | 39.96 | 1.6R | -0.06 (zero) | -1.02 (stop) |
| 2025-11-12 | PODD | acao | triangulo | meia | 336.84 | 323.65 | 1.2R | -1.03 (stop) | -1.01 (stop) |
| 2025-11-12 | XLF | etf | triangulo | meia | 53.67 | 53.15 | 1.1R | -1.10 (stop) | -1.03 (stop) |
| 2025-11-17 | FE | acao | triangulo | meia | 46.56 | 46.01 | 2.1R | -0.09 (zero) | +1.61 (alvo) |
| 2025-11-19 | MKC | acao | ltb+caixinha | meia | 66.74 | 65.22 | 1.1R | -0.04 (zero) | -1.02 (stop) |
| 2025-11-21 | CTSH | acao | triangulo | meia | 75.98 | 72.49 | 0.3R | +2.56 (ema5) | -1.01 (stop) |
| 2025-11-24 | NTRS | acao | caixinha | meia | 128.75 | 125.91 | 1.3R | +3.13 (ema5) | +0.73 (alvo) |
| 2025-11-24 | RKT | acao | triangulo | meia | 18.12 | 17.21 | 0.0R | +1.37 (ema5) | -1.03 (stop_gap) |
| 2025-11-25 | FICO | acao | caixona+caixinha | meia | 1810.00 | 1755.97 | 1.3R | -0.91 (tela) | -1.02 (stop) |
| 2025-11-26 | BNY | acao | caixinha | meia | 111.39 | 109.05 | 0.5R | +1.22 (ema5) | +0.64 (alvo) |
| 2025-11-26 | GS | acao | caixinha | meia | 816.01 | 802.66 | 1.7R | -0.06 (zero) | +0.34 (alvo) |
| 2025-11-28 | ECHO | acao | triangulo | meia | 73.29 | 70.49 | 2.2R | +9.81 (ema5) | +1.29 (alvo) |
| 2025-11-28 | MS | acao | caixinha | meia | 169.66 | 167.31 | 0.1R | -0.54 (zero_gap) | +0.54 (alvo) |
| 2025-12-03 | GS | acao | caixinha | meia | 836.57 | 810.83 | 0.1R | -0.03 (zero) | +0.42 (alvo) |
| 2025-12-03 | MS | acao | caixinha | meia | 173.72 | 167.70 | 4.4R | -0.03 (zero) | +0.18 (alvo) |
| 2025-12-03 | PFG | acao | triangulo | meia | 85.94 | 83.33 | 0.1R | -0.03 (zero) | +3.54 (alvo) |
| 2025-12-05 | FOX | acao | caixona+caixinha | meia | 60.89 | 59.94 | 9.6R | +1.70 (ema5) | -1.02 (stop) |
| 2025-12-05 | GS | acao | caixinha | meia | 854.56 | 834.46 | 2.3R | +1.18 (ema5) | +0.39 (alvo) |
| 2025-12-10 | DOW | acao | triangulo | meia | 24.59 | 23.09 | 0.8R | -1.02 (stop) | +0.95 (tempo) |
| 2025-12-10 | HBAN | acao | triangulo | meia | 17.56 | 16.87 | 0.5R | -0.03 (zero) | -1.02 (stop_gap) |
| 2025-12-10 | HII | acao | triangulo | meia | 323.14 | 310.12 | 0.1R | -0.02 (zero) | +2.37 (alvo_gap) |
| 2025-12-11 | WMT | acao | caixona+caixinha | meia | 115.52 | 113.18 | 36.0R | -1.05 (stop) | -1.03 (stop) |
| 2025-12-12 | GE | acao | caixinha | meia | 299.81 | 289.96 | 0.0R | -0.25 (zero_gap) | +0.52 (alvo_gap) |
| 2025-12-12 | MCD | acao | triangulo | meia | 316.72 | 309.87 | 0.0R | -0.05 (zero) | -1.02 (stop) |
| 2025-12-12 | UNP | acao | triangulo | meia | 239.95 | 234.87 | 2.2R | -0.05 (zero) | +1.94 (alvo_gap) |
| 2025-12-15 | PFE | acao | triangulo | meia | 26.43 | 25.75 | 0.6R | -1.04 (stop) | -1.01 (stop) |
| 2025-12-18 | MNST | acao | caixinha | meia | 37.73 | 37.00 | 0.3R | +0.78 (ema5) | +0.83 (alvo) |
| 2025-12-19 | CSCO | acao | caixinha | meia | 78.42 | 76.96 | 1.1R | -1.05 (stop) | -1.03 (stop) |
| 2025-12-22 | AME | acao | caixona+caixinha | meia | 206.23 | 202.70 | 26.5R | +0.17 (ema5) | +7.57 (alvo) |
| 2025-12-22 | RTX | acao | caixinha | meia | 185.68 | 181.39 | 3.3R | -0.04 (zero) | +0.32 (alvo) |
| 2025-12-22 | STT | acao | caixinha | meia | 130.87 | 128.73 | 32.4R | -1.13 (stop_gap) | +0.66 (alvo) |
| 2025-12-22 | WAB | acao | caixona+caixinha | meia | 221.71 | 215.38 | 12.4R | -1.03 (stop) | +2.77 (alvo_gap) |
| 2025-12-23 | LIN | acao | caixinha | meia | 425.10 | 422.26 | 1.4R | -0.15 (zero) | +0.51 (alvo) |
| 2026-01-02 | ON | acao | bandeira | meia | 56.70 | 55.01 | 0.5R | +1.18 (ema5) | +2.47 (alvo) |
| 2026-01-02 | PH | acao | caixinha | meia | 893.98 | 877.75 | 0.3R | -0.06 (zero) | +0.77 (alvo) |
| 2026-01-02 | TRGP | acao | triangulo | meia | 186.77 | 182.04 | 2.8R | -0.04 (zero) | -1.02 (stop) |
| 2026-01-05 | DD | acao | caixinha | meia | 126.03 | 122.48 | 6.7R | +0.71 (ema5) | +0.50 (alvo) |
| 2026-01-05 | EXPD | acao | caixinha | meia | 154.40 | 151.07 | 13.7R | -0.05 (zero) | +0.66 (alvo) |
| 2026-01-06 | ACN | acao | triangulo | meia | 275.93 | 261.49 | 0.1R | -0.02 (zero) | -1.01 (stop) |
| 2026-01-06 | BEN | acao | triangulo | meia | 25.12 | 24.45 | 0.9R | +0.20 (ema5) | -1.02 (stop) |
| 2026-01-06 | DUK | acao | ltb+caixinha | meia | 117.74 | 116.35 | 1.3R | -0.08 (zero) | +4.58 (alvo) |
| 2026-01-06 | GEHC | acao | triangulo | meia | 86.73 | 84.31 | 1.3R | -0.04 (zero) | -1.01 (stop) |
| 2026-01-06 | MLM | acao | triangulo | meia | 646.24 | 635.58 | 1.0R | -0.06 (zero) | -1.02 (stop) |
| 2026-01-06 | VRTX | acao | triangulo | meia | 468.38 | 452.85 | 0.7R | -0.03 (zero) | +0.77 (tempo) |
| 2026-01-08 | ALL | acao | triangulo | meia | 211.10 | 207.16 | 0.2R | -0.62 (zero_gap) | -1.02 (stop) |
| 2026-01-08 | CPT | acao | triangulo | meia | 111.37 | 107.22 | 0.1R | -1.03 (stop) | -1.02 (stop) |
| 2026-01-08 | IR | acao | triangulo | meia | 84.37 | 80.71 | 0.7R | -0.02 (zero) | -1.01 (stop) |
| 2026-01-09 | DIS | acao | triangulo | meia | 115.88 | 113.68 | 0.4R | -1.05 (stop) | -1.02 (stop) |
| 2026-01-09 | NOC | acao | triangulo | meia | 618.82 | 588.95 | 0.6R | +1.39 (ema5) | +1.71 (alvo) |
| 2026-01-09 | SPX | indice | caixona+caixinha | meia | 6945.08 | 6911.97 | 1.7R | -0.21 (zero) | -1.07 (stop) |
| 2026-01-12 | IBM | acao | triangulo | meia | 312.18 | 299.29 | 0.0R | -0.72 (ema5) | -1.01 (stop) |
| 2026-01-12 | TSN | acao | ltb+caixinha | meia | 59.42 | 57.71 | 0.3R | -0.03 (zero) | +1.08 (alvo) |
| 2026-01-12 | XLI | etf | caixona+caixinha | meia | 163.17 | 161.17 | 18.4R | -0.08 (zero) | +3.01 (alvo) |
| 2026-01-13 | TSN | acao | triangulo | meia | 60.08 | 59.10 | 2.0R | -0.06 (zero) | -1.01 (stop) |
| 2026-01-14 | LH | acao | triangulo | meia | 262.00 | 253.04 | 0.9R | -0.03 (zero) | +2.60 (alvo) |
| 2026-01-15 | BKR | acao | caixona+caixinha | meia | 52.00 | 49.76 | 3.6R | +0.83 (earnings) | +3.47 (alvo) |
| 2026-01-15 | CVS | acao | triangulo | meia | 81.36 | 77.95 | 0.5R | -1.02 (stop) | -1.01 (stop) |
| 2026-01-15 | PNR | acao | ltb+caixinha | meia | 106.97 | 104.38 | 2.2R | -1.04 (stop) | -1.01 (stop) |
| 2026-01-15 | SPX | indice | caixona+caixinha | meia | 6977.42 | 6932.17 | 0.5R | -1.15 (stop) | -1.31 (stop_gap) |
| 2026-01-21 | AMGN | acao | triangulo | meia | 343.60 | 328.59 | 0.1R | -0.02 (zero) | +2.20 (alvo) |
| 2026-01-21 | CVS | acao | triangulo | meia | 81.49 | 80.05 | 1.1R | -3.00 (zero_gap) | -1.01 (stop) |
| 2026-01-21 | GILD | acao | triangulo | meia | 129.11 | 122.35 | 10.5R | +3.32 (earnings) | +1.00 (alvo) |
| 2026-01-21 | STLD | acao | triangulo | meia | 179.83 | 173.22 | 3.1R | -0.03 (zero) | +1.65 (alvo) |
| 2026-01-26 | CSX | acao | triangulo | meia | 37.47 | 36.48 | 0.9R | +3.69 (ema5) | +1.15 (alvo) |
| 2026-01-26 | WTI | commodity | triangulo | meia | 61.58 | 60.14 | 0.5R | -0.04 (zero) | +4.37 (alvo) |
| 2026-01-27 | NI | acao | triangulo | meia | 44.39 | 43.68 | 7.9R | -1.06 (stop) | -1.01 (stop) |
| 2026-01-29 | HUBB | acao | caixona+caixinha | meia | 497.97 | 485.29 | 0.2R | -1.04 (stop) | -1.31 (stop_gap) |
| 2026-01-30 | MDT | acao | caixinha | meia | 102.96 | 101.10 | 1.3R | -0.06 (zero) | +0.08 (alvo) |
| 2026-02-02 | FITB | acao | caixinha | meia | 51.95 | 50.13 | 0.5R | +0.63 (ema5) | +0.01 (alvo) |
| 2026-02-02 | HLT | acao | caixinha | meia | 302.93 | 297.95 | 19.5R | +4.11 (earnings) | +0.65 (alvo) |
| 2026-02-02 | PCAR | acao | caixinha | meia | 124.61 | 122.32 | 33.0R | +0.05 (ema5) | +0.04 (alvo_gap) |
| 2026-02-02 | SCHW | acao | caixona+caixinha | meia | 105.17 | 102.88 | 41.3R | -0.05 (zero) | -1.02 (stop) |
| 2026-02-02 | UPS | acao | triangulo | meia | 110.27 | 105.99 | 0.1R | +1.20 (ema5) | -0.03 (tempo) |
| 2026-02-02 | USB | acao | caixinha | meia | 57.36 | 55.89 | 1.8R | -0.04 (zero) | +0.26 (alvo) |
| 2026-02-03 | BF.B | acao | ltb+caixinha | meia | 28.15 | 26.94 | 0.8R | +1.46 (ema5) | -1.01 (stop) |
| 2026-02-03 | PLD | acao | caixinha | meia | 131.88 | 129.25 | 0.5R | +1.66 (ema5) | +0.53 (alvo) |
| 2026-02-04 | EIX | acao | caixona+caixinha | meia | 63.46 | 61.68 | 0.7R | -0.04 (zero) | +4.29 (alvo) |
| 2026-02-04 | FRT | acao | triangulo | meia | 103.60 | 100.88 | 0.0R | +1.19 (earnings) | +0.62 (tempo) |
| 2026-02-04 | LII | acao | triangulo | meia | 534.53 | 512.91 | 0.4R | -1.02 (stop) | -1.01 (stop) |
| 2026-02-04 | RMD | acao | triangulo | meia | 263.03 | 250.69 | 1.6R | -0.02 (zero) | -1.01 (stop) |
| 2026-02-06 | GD | acao | caixinha | meia | 360.07 | 353.17 | 1.2R | -1.05 (stop) | -1.02 (stop) |
| 2026-02-09 | HUBB | acao | caixona+caixinha | meia | 506.14 | 495.12 | 8.5R | +0.94 (ema5) | -1.02 (stop) |
| 2026-02-09 | NTRS | acao | caixinha | meia | 154.80 | 151.28 | 12.8R | -1.04 (stop) | -1.02 (stop) |
| 2026-02-10 | CPT | acao | triangulo | meia | 110.41 | 107.22 | 0.1R | -0.03 (zero) | -1.02 (stop) |
| 2026-02-10 | SPX | indice | triangulo | meia | 6981.59 | 6929.60 | 0.4R | -1.13 (stop) | -1.03 (stop) |
| 2026-02-11 | EOG | acao | triangulo | meia | 118.22 | 113.57 | 0.3R | -0.03 (zero) | +2.37 (alvo) |
| 2026-02-11 | WTI | commodity | triangulo | meia | 65.79 | 63.94 | 0.4R | -1.03 (stop) | +2.62 (alvo) |
| 2026-02-18 | WTI | commodity | triangulo | meia | 65.53 | 61.91 | 0.1R | -0.02 (zero) | +2.77 (alvo) |
| 2026-02-23 | KMB | acao | ltb+caixinha | meia | 110.51 | 107.91 | 2.1R | -1.04 (stop) | -1.02 (stop) |
| 2026-02-23 | LNT | acao | caixona+caixinha | meia | 71.91 | 71.11 | 10.1R | -1.09 (stop) | -1.03 (stop) |
| 2026-02-24 | AME | acao | caixinha | meia | 236.84 | 231.45 | 11.7R | -1.05 (stop_gap) | +0.40 (alvo) |
| 2026-02-26 | AON | acao | caixinha | meia | 330.27 | 324.28 | 2.2R | -0.06 (zero) | +0.54 (alvo) |
| 2026-02-27 | BMY | acao | triangulo | meia | 62.37 | 61.05 | 0.6R | -1.05 (stop) | -1.01 (stop) |
| 2026-02-27 | LNT | acao | caixona+caixinha | meia | 72.34 | 71.30 | 7.4R | -1.07 (stop) | -1.02 (stop) |
| 2026-02-27 | WTI | commodity | triangulo | meia | 67.03 | 64.64 | 1.2R | +6.85 (ema5) | +2.45 (alvo) |
| 2026-03-02 | FDS | acao | caixinha | meia | 219.94 | 211.82 | 5.4R | -0.03 (zero) | -1.01 (stop) |
| 2026-03-02 | FRT | acao | caixona+caixinha | meia | 110.34 | 107.56 | 0.5R | -1.04 (stop) | -1.07 (stop_gap) |
| 2026-03-03 | HCA | acao | triangulo | meia | 541.80 | 522.71 | 3.0R | -1.03 (stop) | -1.03 (stop) |
| 2026-03-03 | WDAY | acao | caixinha | meia | 143.61 | 134.62 | 4.7R | -0.02 (zero) | +0.21 (alvo) |
| 2026-03-04 | EBAY | acao | ltb+caixinha | meia | 91.03 | 88.65 | 1.7R | -0.04 (zero) | +2.68 (alvo) |
| 2026-03-06 | WDAY | acao | caixinha | meia | 151.04 | 143.58 | 4.8R | -1.02 (stop) | -1.01 (stop) |
| 2026-03-17 | PFE | acao | triangulo | meia | 27.45 | 26.76 | 3.7R | -1.04 (stop) | -1.02 (stop) |
| 2026-03-30 | PFE | acao | triangulo | meia | 27.77 | 27.09 | 3.3R | +0.05 (ema5) | -1.01 (stop) |
| 2026-03-31 | BNY | acao | triangulo | meia | 118.63 | 115.12 | 2.6R | -0.03 (zero) | +2.80 (alvo) |
| 2026-04-01 | TER | acao | caixinha | meia | 312.20 | 298.40 | 0.8R | -1.63 (stop_gap) | +0.83 (alvo_gap) |
| 2026-04-06 | SYF | acao | triangulo | meia | 69.26 | 67.95 | 0.6R | +7.07 (earnings) | -1.01 (stop) |
| 2026-04-07 | TER | acao | triangulo | meia | 320.48 | 307.72 | 0.2R | +6.36 (earnings) | +2.74 (alvo_gap) |
| 2026-04-08 | XEL | acao | triangulo | meia | 81.46 | 79.47 | 1.2R | -1.04 (stop) | -1.02 (stop) |
| 2026-04-14 | EG | acao | triangulo | meia | 341.24 | 329.61 | 0.2R | +0.29 (ema5) | +1.93 (alvo) |
| 2026-04-16 | CSCO | acao | triangulo | meia | 84.50 | 81.79 | 0.8R | +1.36 (ema5) | +1.49 (alvo) |
| 2026-04-16 | WELL | acao | triangulo | meia | 214.51 | 210.84 | 0.3R | -1.06 (stop) | -1.01 (stop) |
| 2026-04-21 | PGR | acao | triangulo | meia | 207.50 | 202.52 | 0.3R | -1.04 (stop) | -1.01 (stop) |
| 2026-04-21 | WMT | acao | triangulo | meia | 129.60 | 127.20 | 1.8R | -0.05 (zero) | -1.01 (stop) |
| 2026-04-22 | ISRG | acao | triangulo | meia | 483.62 | 458.74 | 0.3R | -1.02 (stop) | -1.01 (stop) |
| 2026-04-24 | EW | acao | ltb+caixinha | meia | 84.15 | 81.90 | 1.3R | -1.04 (stop) | -1.01 (stop) |
| 2026-05-01 | ROST | acao | caixinha | meia | 228.84 | 225.20 | 19.5R | -1.06 (stop) | -1.03 (stop) |
| 2026-05-04 | ALL | acao | caixona+caixinha | meia | 219.87 | 214.25 | 14.3R | -0.04 (zero) | -1.02 (stop) |
| 2026-05-04 | TTWO | acao | ltb+caixinha | meia | 225.18 | 217.61 | 0.8R | +1.48 (ema5) | -1.01 (stop) |
| 2026-05-06 | TSLA | acao | triangulo | meia | 398.73 | 382.60 | 0.1R | +1.43 (ema5) | -1.01 (stop) |
| 2026-05-13 | TRGP | acao | caixinha | meia | 263.29 | 251.45 | 3.1R | -0.02 (zero) | +0.11 (alvo) |
| 2026-05-18 | BNY | acao | caixinha | meia | 136.58 | 134.11 | 0.5R | -0.10 (zero_gap) | +0.75 (alvo) |
| 2026-05-27 | TDG | acao | ltb+caixinha | meia | 1240.91 | 1220.19 | 0.1R | -0.06 (zero) | -1.02 (stop) |
| 2026-05-28 | HD | acao | caixinha | meia | 321.21 | 314.31 | 2.4R | -1.05 (stop) | +0.62 (alvo) |
| 2026-05-29 | ADBE | acao | ltb+caixinha | meia | 259.21 | 244.67 | 0.4R | -0.02 (zero) | -1.01 (stop) |
| 2026-06-01 | C | acao | triangulo | meia | 129.09 | 123.29 | 0.7R | +2.48 (ema5) | -1.01 (stop) |
| 2026-06-01 | MCO | acao | triangulo | meia | 464.20 | 447.78 | 0.2R | -1.03 (stop) | +0.26 (tempo) |
| 2026-06-02 | MTB | acao | triangulo | meia | 217.29 | 209.33 | 0.7R | +1.06 (ema5) | -1.01 (stop) |
| 2026-06-03 | AMGN | acao | triangulo | meia | 338.22 | 325.25 | 0.2R | -0.03 (zero) | +3.91 (alvo) |
| 2026-06-03 | MAA | acao | triangulo | meia | 132.54 | 127.95 | 0.1R | +1.02 (ema5) | -1.02 (stop) |
| 2026-06-05 | PFG | acao | caixona+caixinha | meia | 105.22 | 103.19 | 46.7R | +2.09 (ema5) | -1.02 (stop) |
| 2026-06-11 | DG | acao | triangulo | meia | 114.34 | 108.19 | 0.4R | -0.02 (zero) | +1.84 (tempo) |
| 2026-06-12 | ETR | acao | triangulo | meia | 111.11 | 109.78 | 5.1R | -1.08 (stop) | -1.02 (stop) |
| 2026-06-16 | DLR | acao | triangulo | meia | 190.45 | 185.08 | 1.8R | -0.04 (zero) | -1.01 (stop) |
| 2026-06-16 | PYPL | acao | ltb+caixinha | meia | 43.65 | 42.46 | 2.8R | -1.04 (stop) | +3.41 (alvo_gap) |
| 2026-06-22 | DE | acao | triangulo | meia | 598.59 | 585.77 | 0.1R | -1.05 (stop) | +0.38 (tempo) |
| 2026-06-22 | IRM | acao | triangulo | meia | 131.86 | 127.59 | 0.0R | -0.03 (zero) | -1.01 (stop) |
| 2026-06-23 | LNT | acao | triangulo | meia | 74.57 | 73.02 | 3.5R | -0.05 (zero) | -1.02 (stop) |
| 2026-06-23 | USB | acao | triangulo | meia | 60.05 | 58.45 | 0.4R | +0.18 (ema5) | -0.83 (tempo) |
| 2026-06-24 | EIX | acao | triangulo | meia | 74.22 | 72.94 | 1.2R | -0.06 (zero) | -1.31 (stop_gap) |
| 2026-06-24 | HD | acao | ltb+caixinha | meia | 342.86 | 328.84 | 0.5R | +0.53 (ema5) | -1.02 (stop) |
| 2026-06-25 | ITW | acao | triangulo | meia | 270.60 | 264.78 | 0.7R | -1.05 (stop) | +0.17 (tempo) |
| 2026-06-25 | UNH | acao | caixona+caixinha | meia | 415.53 | 405.69 | 8.6R | -0.04 (zero) | -1.02 (stop) |
| 2026-07-01 | MCO | acao | triangulo | meia | 468.38 | 452.78 | 0.0R | +1.04 (ema5) | +0.19 (tempo) |
| 2026-07-16 | BDX | acao | triangulo | meia | 159.93 | 155.71 | 6.0R | -1.04 (stop) | +3.67 (alvo) |
| 2026-07-16 | IDXX | acao | triangulo | meia | 576.07 | 556.26 | 0.0R | -0.34 (zero_gap) | -1.11 (stop_gap) |
| 2026-07-16 | ITW | acao | triangulo | meia | 282.97 | 270.16 | 1.3R | -1.02 (stop) | -1.04 (stop_gap) |
| 2026-07-16 | MAS | acao | caixinha | meia | 80.14 | 77.35 | 0.9R | -1.03 (stop) | +0.04 (alvo) |
| 2026-07-16 | ULTA | acao | ltb+caixinha | meia | 478.86 | 464.37 | 0.7R | -0.03 (zero) | +5.21 (tempo) |
| 2026-07-23 | ETN | acao | triangulo | meia | 415.13 | 401.04 | 1.5R | -1.03 (stop) | -1.01 (stop) |
| 2026-07-24 | MAR | acao | triangulo | meia | 374.43 | 363.42 | 2.3R | -0.03 (zero) | -1.02 (stop) |
| 2026-07-24 | MET | acao | caixinha | meia | 94.83 | 92.65 | 2.4R | -0.04 (zero) | +0.42 (alvo) |
| 2026-07-24 | WRB | acao | triangulo | meia | 75.46 | 73.35 | 1.3R | -1.04 (stop) | -1.01 (stop_gap) |
| 2026-07-27 | HST | acao | caixinha | meia | 24.97 | 24.49 | 0.3R | -1.05 (stop) | +0.27 (alvo) |
| 2026-07-27 | MAR | acao | caixinha | meia | 383.06 | 376.67 | 2.7R | -1.06 (stop) | -1.04 (stop_gap) |
| 2026-07-28 | ARE | acao | triangulo | meia | 54.00 | 51.78 | 0.7R | -0.02 (zero) | -1.01 (stop) |
| 2026-07-30 | AVGO | acao | triangulo | meia | 387.84 | 375.93 | 1.0R | -0.03 (zero) | -1.01 (stop) |
| 2026-08-03 | AKAM | acao | ltb+caixinha | meia | 117.88 | 113.41 | 0.2R | +0.96 (earnings) | -1.01 (stop) |
| 2026-08-03 | BEN | acao | caixinha | meia | 35.24 | 33.95 | 3.7R | -0.99 (tela) | +0.14 (alvo) |
| 2026-08-03 | GE | acao | triangulo | meia | 368.93 | 359.93 | 1.1R | -0.04 (zero) | -1.01 (stop) |
| 2026-08-04 | AVGO | acao | triangulo | meia | 418.16 | 399.01 | 3.3R | -1.02 (stop) | -1.01 (stop) |
| 2026-08-04 | CSCO | acao | triangulo | meia | 121.74 | 118.37 | 2.5R | -0.04 (zero) | -1.01 (stop) |
| 2026-08-07 | AOS | acao | triangulo | meia | 63.98 | 62.40 | 0.0R | -1.04 (stop) | -1.01 (stop) |
| 2026-08-10 | LLY | acao | triangulo | meia | 1231.94 | 1180.18 | 0.1R | -0.61 (zero_gap) | +1.54 (alvo_gap) |
| 2026-08-10 | STLD | acao | caixona+caixinha | meia | 268.60 | 260.83 | 1.8R | -1.03 (stop) | -1.01 (stop) |
| 2026-08-12 | SBUX | acao | triangulo | meia | 108.49 | 105.59 | 2.5R | -0.04 (zero) | -1.14 (stop_gap) |
| 2026-08-14 | APD | acao | triangulo | meia | 308.97 | 303.47 | 0.9R | -1.06 (stop) | -1.01 (stop) |
| 2026-08-17 | CASY | acao | triangulo | meia | 870.01 | 839.46 | 1.0R | -1.03 (stop) | -1.01 (stop) |
| 2026-08-19 | XAUUSD | commodity | triangulo | meia | 4579.45 | 4368.32 | 1.4R | -1.02 (stop) | -1.01 (stop) |
| 2026-08-21 | HCA | acao | triangulo | meia | 429.19 | 407.75 | 1.2R | -0.02 (zero) | -1.01 (stop) |
| 2026-08-24 | MNST | acao | ltb+caixinha | meia | 48.92 | 47.97 | 1.1R | -1.05 (stop) | -1.01 (stop) |
| 2026-09-01 | BG | acao | triangulo | meia | 121.04 | 116.59 | 0.6R | -0.03 (zero) | -1.01 (stop) |
| 2026-09-15 | AIZ | acao | triangulo | meia | 286.11 | 280.76 | 2.6R | -1.05 (stop) | -1.03 (stop) |
| 2026-09-21 | AKAM | acao | ltb+caixinha | meia | 117.41 | 106.32 | 0.7R | -0.01 (zero) | -1.01 (stop) |
| 2026-09-21 | SPX | indice | triangulo | meia | 7712.81 | 7684.58 | 3.1R | -0.27 (zero) | -1.04 (stop) |
| 2026-09-22 | LRCX | acao | triangulo | meia | 310.96 | 294.49 | 2.0R | +1.37 (ema5) | -1.01 (stop) |
| 2026-09-23 | MAR | acao | caixinha | meia | 351.66 | 344.63 | 0.4R | -0.05 (zero) | +0.56 (alvo_gap) |
| 2026-09-24 | WAT | acao | caixona+caixinha | meia | 430.30 | 418.77 | 6.0R | -0.04 (zero) | +1.40 (tempo) |
| 2026-09-25 | NTAP | acao | caixinha | meia | 201.15 | 195.43 | 1.0R | +3.64 (ema5) | +0.82 (alvo) |
| 2026-10-06 | XLU | etf | caixinha | meia | 41.16 | 40.35 | 1.5R | +0.20 (ema5) | -0.10 (alvo_gap) |
| 2026-10-06 | ZBRA | acao | caixona+caixinha | meia | 385.78 | 373.59 | 1.2R | -1.22 (stop_gap) | -1.02 (stop) |
| 2026-10-08 | FDS | acao | triangulo | meia | 286.52 | 271.98 | 0.9R | -0.02 (zero) | +0.60 (tempo) |
| 2026-10-08 | TSCO | acao | ltb+caixinha | meia | 33.48 | 32.21 | 0.5R | -0.28 (ema5) | -1.01 (stop) |
| 2026-10-09 | CMS | acao | caixinha | meia | 65.49 | 64.97 | 7.6R | -0.13 (zero) | +0.75 (alvo) |
| 2026-10-09 | SPX | indice | caixinha | meia | 7818.94 | 7772.60 | 3.9R | -1.17 (stop) | -1.08 (stop) |
| 2026-10-09 | XEL | acao | caixinha | meia | 73.78 | 72.83 | 1.2R | +1.36 (ema5) | +0.96 (alvo_gap) |
| 2026-10-09 | XLU | etf | caixinha | meia | 41.41 | 40.91 | 1.9R | -0.08 (zero) | +0.43 (alvo) |
| 2026-10-13 | SWK | acao | triangulo | meia | 90.71 | 87.99 | 3.4R | +0.14 (ema5) | +3.94 (alvo_gap) |
| 2026-10-15 | SWK | acao | caixinha | meia | 92.75 | 90.14 | 2.8R | +4.51 (earnings) | +0.46 (alvo) |
| 2026-10-16 | HIG | acao | ltb+caixinha | meia | 135.12 | 132.26 | 0.1R | +0.53 (earnings) | -1.02 (stop) |
| 2026-10-20 | VTR | acao | caixinha | meia | 86.49 | 84.93 | 0.8R | +0.54 (earnings) | -1.03 (stop) |
| 2026-10-22 | CNP | acao | triangulo | meia | 41.20 | 40.44 | 0.4R | -0.05 (earnings) | -0.53 (tempo) |
| 2026-10-22 | D | acao | ltb+caixinha | meia | 65.40 | 62.62 | 1.7R | -0.12 (earnings) | -0.44 (tempo) |
| 2026-10-22 | DTE | acao | caixinha | meia | 133.06 | 129.78 | 0.7R | +0.33 (ema5) | +0.06 (alvo_gap) |
| 2026-10-22 | EVRG | acao | triangulo | meia | 84.95 | 83.41 | 2.1R | +0.27 (ema5) | -0.59 (tempo) |
| 2026-10-22 | LH | acao | triangulo | meia | 329.93 | 314.08 | 0.6R | +0.06 (earnings) | +2.21 (tempo) |
| 2026-10-22 | PEG | acao | ltb+caixinha | meia | 72.72 | 71.08 | 0.9R | +0.91 (earnings) | -0.32 (tempo) |
| 2026-10-22 | PPL | acao | triangulo | meia | 35.35 | 34.68 | 0.7R | -0.05 (zero) | -1.02 (stop) |
| 2026-10-22 | VTR | acao | caixinha | meia | 86.99 | 85.12 | 0.4R | -0.05 (zero) | -1.03 (stop) |
| 2026-10-28 | SPX | indice | triangulo | meia | 7736.72 | 7711.19 | 3.2R | -1.76 (stop_gap) | -1.06 (stop) |
| 2026-10-29 | AIZ | acao | caixinha | meia | 292.69 | 287.73 | 1.5R | -0.06 (zero) | +0.38 (alvo) |
| 2026-10-29 | DE | acao | triangulo | meia | 660.00 | 623.51 | 1.1R | +0.50 (ema5) | -1.02 (stop) |
| 2026-11-02 | AVY | acao | triangulo | meia | 187.01 | 184.18 | 3.7R | -1.07 (stop) | -0.20 (tempo) |
| 2026-11-04 | ALGN | acao | ltb+caixinha | meia | 164.90 | 155.81 | 0.4R | +0.21 (ema5) | -1.01 (stop) |
| 2026-11-04 | UDR | acao | triangulo | meia | 37.22 | 36.26 | 0.4R | -0.04 (zero) | -0.19 (tempo) |
| 2026-11-09 | PEG | acao | caixinha | meia | 75.03 | 73.06 | 0.7R | -0.04 (zero) | +0.52 (alvo) |
| 2026-11-09 | TMO | acao | caixona+caixinha | meia | 721.63 | 690.16 | 2.5R | -1.02 (stop) | -1.01 (stop) |
| 2026-11-09 | WAT | acao | triangulo | meia | 476.70 | 456.01 | 0.2R | -0.59 (zero_gap) | -1.01 (stop) |
| 2026-11-16 | ES | acao | triangulo | meia | 72.79 | 71.87 | 2.8R | -1.12 (stop_gap) | -0.54 (tempo) |
| 2026-11-18 | WAT | acao | caixinha | meia | 466.10 | 455.97 | 1.4R | -0.05 (zero) | -1.03 (stop) |
| 2026-11-23 | BIIB | acao | caixinha | meia | 256.71 | 249.47 | 6.0R | -0.04 (zero) | +0.76 (alvo) |
| 2026-11-24 | AMGN | acao | triangulo | meia | 473.94 | 448.80 | 0.2R | -0.30 (zero_gap) | -0.05 (tempo) |
| 2026-11-24 | CMS | acao | ltb+caixinha | meia | 71.01 | 69.86 | 1.0R | -0.06 (zero) | -0.80 (tempo) |
| 2026-11-24 | ES | acao | triangulo | meia | 72.66 | 70.96 | 1.6R | -1.04 (stop) | -0.58 (tempo) |
| 2026-11-25 | EG | acao | triangulo | meia | 433.64 | 426.63 | 9.5R | -1.06 (stop) | -1.02 (stop) |
| 2026-11-25 | HSY | acao | triangulo | meia | 182.57 | 177.54 | 0.2R | -0.30 (zero_gap) | -0.16 (tempo) |
| 2026-11-25 | MET | acao | triangulo | meia | 99.78 | 97.48 | 0.1R | -0.40 (zero_gap) | -1.02 (stop) |
| 2026-11-27 | MA | acao | caixinha | meia | 666.96 | 658.51 | 0.7R | -1.08 (stop) | -0.17 (tempo) |
| 2026-11-27 | WELL | acao | triangulo | meia | 249.69 | 244.62 | 0.5R | -1.05 (stop) | +0.05 (tempo) |
| 2026-11-30 | AKAM | acao | ltb+caixinha | meia | 94.10 | 88.56 | 0.4R | -0.02 (zero) | +1.45 (tempo) |
| 2026-12-02 | AEP | acao | triangulo | meia | 130.29 | 127.98 | 0.2R | -0.06 (zero) | -1.02 (stop) |
| 2026-12-02 | PG | acao | caixona+caixinha | meia | 174.32 | 172.09 | 0.9R | -0.08 (zero) | -0.39 (tempo) |
| 2026-12-09 | GE | acao | triangulo | meia | 346.12 | 334.48 | 3.0R | -0.98 (tela) | -0.01 (tempo) |
