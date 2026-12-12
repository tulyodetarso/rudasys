# Validação do screener do Rudá — cofre 2025–fim

Gerado por `scripts/validar_screener.py --periodo cofre` em 2026-12-12 17:49. Sinais de 2025-01-01 a 2026-12-03. Regras: `docs/aulas/REGULAMENTO_RUDA.md`, seção 13, com as correções e medidas [I] do pré-registro `docs/diagnostico/pre_registro_calibracao_2026-12-12.md` (código: `rudasys/screener_ruda.py`). Simulação só por `rudasys/validacao.py`.

**Preço da época (B1):** tabela de splits `dados/_splits.parquet` com 1510 splits de 365 ativos (Yahoo). Itens 2 e 37 (número redondo) sobre o preço da época.

**Universo:** acao: 418, commodity: 2, etf: 11, indice: 1 ativos com ao menos um rompimento avaliado. Ações = composição ATUAL do S&P 500 (viés de sobrevivência: quem saiu do índice não está no teste).

**Gestões:** (a) *Rudá* = pânico do item 43, tela do 44 no fechamento, zero no 1:1/1ª trava (50), EMA5 depois do 1:1 (51), sai antes do earnings (52); R = entrada − pânico. (b) *estrutura* = stop no fundo da caixinha/estrutura − 0,1 ATR, alvo = projeção de 100% da figura (`simular_trade`). R líquido de custo (0,05% por ponta), cortado em [−3; +10]. IC95 = bootstrap em blocos mensais (`ic_por_mes`; precisa de ≥ 8 meses com trade, senão '—').

## Frequência: sinais 'entrar' por mês

Meses no período: 24 (2025-01 a 2026-12). Sinais 'entrar': 10.

| Média por mês | Mediana | Mín. | Máx. | Meses sem sinal | Meses com > 10 |
|---:|---:|---:|---:|---:|---:|
| 0.42 | 0 | 0 | 3 | 17 | 0 |

**Critério de frequência do pré-registro (2 a 10 sinais 'entrar' por mês, em média): NÃO PASSA** (média 0.42). Nenhum limite foi mexido por causa disto.

Por ano (sinais 'entrar' e média por mês):

| Ano | Sinais | Por mês |
|---|---:|---:|
| 2025 | 7 | 0.58 |
| 2026 | 3 | 0.25 |

## Sinais 'entrar' e resultado por trade

| Período | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---:|---:|---:|---|
| cofre 2025–fim | Rudá | 10 | 30% | +0.30 | — |
| cofre 2025–fim | estrutura | 10 | 50% | +0.97 | — |

### Por classe de ativo

| Período | classe_ativo | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| cofre 2025–fim | acao | Rudá | 9 | 22% | -0.43 | — |
| cofre 2025–fim | acao | estrutura | 9 | 44% | +0.81 | — |
| cofre 2025–fim | commodity | Rudá | 1 | 100% | +6.85 | — |
| cofre 2025–fim | commodity | estrutura | 1 | 100% | +2.45 | — |

### Por figura

| Período | figura | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| cofre 2025–fim | bandeira | Rudá | 1 | 0% | -0.03 | — |
| cofre 2025–fim | bandeira | estrutura | 1 | 100% | +0.73 | — |
| cofre 2025–fim | caixinha | Rudá | 1 | 0% | -0.05 | — |
| cofre 2025–fim | caixinha | estrutura | 1 | 100% | +0.48 | — |
| cofre 2025–fim | caixona+caixinha | Rudá | 6 | 33% | -0.46 | — |
| cofre 2025–fim | caixona+caixinha | estrutura | 6 | 33% | +1.18 | — |
| cofre 2025–fim | triangulo | Rudá | 2 | 50% | +2.90 | — |
| cofre 2025–fim | triangulo | estrutura | 2 | 50% | +0.72 | — |

### Mão (item 47)

| Período | mao | Gestão | Sinais | Acerto | R médio | IC95 por mês |
|---|---|---|---:|---:|---:|---|
| cofre 2025–fim | meia | Rudá | 10 | 30% | +0.30 | — |
| cofre 2025–fim | meia | estrutura | 10 | 50% | +0.97 | — |

### Como saíram (gestão Rudá)

| Saída | Trades | R médio |
|---|---:|---:|
| ema5 | 3 | +2.63 |
| stop | 3 | -1.05 |
| zero | 3 | -0.04 |
| zero_gap | 1 | -1.68 |

Trades no teto de +10R: Rudá 0, estrutura 0.

## Carteira com US$ 1.000

Risco pela mão do item 47 (2% cheia / 1% meia) sobre o stop da gestão; máx. 4 posições e 10 entradas no mês (item 11); 1 por setor (item 10); no mesmo dia, mão cheia primeiro e depois ordem alfabética. Item 55 (5 stops seguidos, curva × EMA5, drawdown) NÃO aplicado. S&P comprado = SPX na mesma janela da curva da carteira (sem dividendos).

| Período | Gestão | Exposição | Trades | Trades/ano | Acerto | R médio | CAGR | Pior queda | Maior seq. de stops | Capital final | S&P comprado: CAGR | S&P: pior queda | Janela |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| cofre 2025–fim | Rudá | só dinheiro (1,0) | 9 | 6.9 | 33% | +0.51 | +3.5% | -3.0% | 4 | 1,046 | +24.8% | -13.7% | 2025-03-10 a 2026-06-30 |
| cofre 2025–fim | Rudá | alavancada (sem limite) | 9 | 6.9 | 33% | +0.51 | +3.5% | -3.0% | 4 | 1,046 | +24.8% | -13.7% | 2025-03-10 a 2026-06-30 |
| cofre 2025–fim | estrutura | só dinheiro (1,0) | 9 | 6.3 | 56% | +1.19 | +7.5% | -2.0% | 2 | 1,109 | +25.1% | -13.7% | 2025-03-10 a 2026-08-17 |
| cofre 2025–fim | estrutura | alavancada (sem limite) | 9 | 6.3 | 56% | +1.19 | +7.5% | -2.0% | 2 | 1,109 | +25.1% | -13.7% | 2025-03-10 a 2026-08-17 |

## Funil: o que vetou os rompimentos

Rompimentos avaliados: 1476; entrar: 10. São os candles com figura disparada que passaram no pré-filtro barato de `varrer` — candle cheio (item 30), preço ≥ $10 (2), scanner de OBV (5) e não esticado (33) — por isso esses quatro itens quase não aparecem abaixo: os candles que falham neles nem chegam a ser avaliados.

| Item | Tipo | Falha (painel) | % dos rompimentos que falham | Veto ÚNICO (seria 'entrar' sem ele) |
|---:|---|---|---:|---:|
| 3 | L | Pouco volume — sem 'ser humano lá dentro' | 0.4% | 0 |
| 4 | L | Ativo que o Rudá não opera (sem estrutura) | 0.2% | 0 |
| 6 | L | Fundo mais baixo — estrutura de baixa | 44.2% | 4 |
| 7 | L | Muito pavio — 'eu odeio' | 7.3% | 1 |
| 8 | L | Porradão de earnings recente | 4.7% | 0 |
| 9 | L | Ativo que fura e volta | 64.8% | 68 |
| 14 | C | Véspera de payroll/feriado — não abrir | 5.8% | 0 |
| 15 | F | Figura ambígua — 'não gosto' | 11.0% | 3 |
| 18 | F | Caixinha no miolo — purgatório | 0.5% | 0 |
| 19 | F | Sem estrutura — deixa romper e pega o pullback | 10.3% | 0 |
| 20 | F | 1ª caixinha vinda do fundo — não pega | 5.5% | 0 |
| 22 | F | Assimétrico/rompimento cedo — meia mão ou fora | 22.5% | 7 |
| 23 | F | Retração > 38% — não é bandeira | 16.8% | 3 |
| 31 | G | Abriu fora/fechou dentro ou no centavo | 0.5% | 0 |
| 32 | G | Candle sem média — esperar pullback | 22.7% | 2 |
| 33 | V | Esticado > 10% da 50 — 'não opera' | 0.4% | 0 |
| 34 | V | Rompimento cansado — o pullback é regra | 5.5% | 0 |
| 35 | V | Foi direto do 50 do 50 — 'eu não pego' | 8.7% | 2 |
| 36 | V | Earnings em ≤ 2 dias — não monta posição | 5.5% | 0 |
| 37 | V | Sem espaço gráfico até <…> | 45.4% | 15 |
| 38 | V | OBV contra — 'não opere contra o dinheiro' | 24.7% | 2 |
| 39 | V | Volatilidade insana — 'eu não pego' | 1.6% | 0 |
| 40 | V | Rompimento dentro do purgatório | 27.9% | 4 |
| 41 | V | Abriu com gap acima — 'esquece, perdi' | 1.7% | 0 |
| 42 | V | Falhou em cima — não pega o de baixo | 12.3% | 1 |

## Itens que não decidem aqui

- Carteira/conta: 10 e 11 viram regras da carteira (1 por setor; 4 posições; 10 entradas/mês); 55 não aplicado.
- Alertas que nunca vetam: 12 (setor), 13 (mercado confuso), 45 (stop longe).
- Qualidade/mão: 24–28 e 47–49. Mão cheia só com 28 ou 50 do 50 + 24 + 26 (item 47); a divergência IFR/MACD × OBV do item 48 não tem medida no regulamento e não foi mecanizada.
- Condução simulada (gestão Rudá): 43, 44, 46, 50, 51, 52. Não simulados: 53 (sinais de exaustão para 'apertar', discricionários) e 54 (piramidação: a carteira não soma posição).
- 56 (saída de pullback) é lista paralela: só informação, não entra na validação.

## Lista dos sinais 'entrar'

| Data | Ativo | Classe | Figura | Mão | Entrada | Pânico | Espaço | R Rudá (saída) | R estrutura (saída) |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| 2025-03-10 | MCK | acao | caixona+caixinha | meia | 658.84 | 632.00 | 1.5R | +0.88 (ema5) | +3.59 (alvo) |
| 2025-04-01 | KR | acao | caixinha | meia | 68.14 | 66.77 | 1.4R | -0.05 (zero) | +0.48 (alvo) |
| 2025-08-22 | BF.B | acao | triangulo | meia | 31.26 | 30.49 | 3.6R | -1.04 (stop) | -1.02 (stop) |
| 2025-09-02 | FOXA | acao | caixona+caixinha | meia | 61.05 | 59.08 | 4.5R | -1.03 (stop) | -1.02 (stop) |
| 2025-09-05 | FOXA | acao | caixona+caixinha | meia | 61.50 | 60.37 | 7.5R | -1.68 (zero_gap) | -1.02 (stop) |
| 2025-09-18 | IBM | acao | bandeira | meia | 265.00 | 256.31 | 3.4R | -0.03 (zero) | +0.73 (alvo) |
| 2025-12-22 | AME | acao | caixona+caixinha | meia | 206.23 | 202.70 | 26.5R | +0.17 (ema5) | +7.57 (alvo) |
| 2026-02-27 | LNT | acao | caixona+caixinha | meia | 72.34 | 71.30 | 7.4R | -1.07 (stop) | -1.02 (stop) |
| 2026-02-27 | WTI | commodity | triangulo | meia | 67.03 | 64.64 | 1.2R | +6.85 (ema5) | +2.45 (alvo) |
| 2026-06-25 | UNH | acao | caixona+caixinha | meia | 415.53 | 405.69 | 8.6R | -0.04 (zero) | -1.02 (stop) |
