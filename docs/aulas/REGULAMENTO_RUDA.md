# REGULAMENTO DO RUDÁ — especificação do screener diário de compra (swing)

Especificação única do screener que escolhe, com o critério do professor Rudá Alves, quais ativos comprar no swing trade:
- ações dos EUA no gráfico diário (universo principal);
- commodities e índices que ele também opera (ouro, petróleo, Nasdaq/S&P, Dow).

**Regra de fidelidade:** só entra regra que o Rudá disse. Onde é preciso um número ou uma forma de medir para o robô funcionar e ele não deu, isso aparece marcado **[I]**, com o motivo.

**Fontes**
- Transcrições `transcricao_aula05…28c.txt`. Não existem as aulas 07 e 19.
- Resumos `replays_aulas_*.md`, `regras_setups.md` e `playbook_rompimento.md`.
- Decisões dele em `rudasys-repo/motor/universo/replays_ruda.csv` (276 linhas: 179 "entra", 41 "não entra", 41 "observa").
- Scanner do curso em `scanner/nb.ipynb`.

**Legenda**
- **[R]**: dito por ele. Vem com a aula e o tempo da transcrição: "A22 0:16:28" = Aula 22, 0h16m28s. Nas partes 28a/28b/28c o tempo é mm:ss.
- **[I]**: inferência necessária para mecanizar, com o porquê.
- **"não quantificado"**: ele dá a regra, mas não dá o número. A forma de medir proposta vem marcada [I].
- As citações têm menos de 15 palavras e vêm da legenda automática do YouTube, que tem erros. Ele fala "OB" para OBV e "down" para Dow.
- A auto-revisão está no fim do arquivo.

---

## 0. O método nas palavras dele

| # | Ponto | Citação | Fonte | Marca |
|---|---|---|---|---|
| 0.1 | O sistema tem **dois pilares**: rompimento e saída de pullback. | "São dois sistemas, rompimento e saída de pullback." | A22 4:54:47 | [R] |
| 0.2 | A base é a **teoria de Dow**: só o fechamento importa, e a tendência vale até ser revertida. | "Uma tendência é válida até ser revertida." | A25 2:49:03 | [R] |
| 0.3 | O fechamento como entrada vem de Dow. | "desenvolvi o sistema de que a entrada é no fechamento." | A25 1:30:49 | [R] |
| 0.4 | Viés comprador no swing. | "Na dúvida, eu sempre prefiro operar comprado no swing" | A05 1:37:17 | [R] |
| 0.5 | **Alto payoff, baixa taxa de acerto.** Ele lê e endossa o texto do sistema de rompimento: acerto de 20–40%, payoff de 2:1, 3:1, 5:1 ou mais. | "taxas de acerto típicas entre 20 e 40%" | A06 3:50:23 | [R] |
| 0.6 | Não existe sistema com acerto alto e payoff alto ao mesmo tempo. | "Não existe alta taxa de acerto com alto payoff." | A06 3:40:08 | [R] |
| 0.7 | O rompimento no swing acerta mais que o day trade. Por isso o risco é de 2%. | "Porque a gente tem uma taxa de acerto maior" | A06 1:43:41 | [R] |
| 0.8 | A saída de pullback dá muito stop e "joga a taxa lá para baixo". | "joga minha taxa de acerto lá para baixo" | A17 3:43:25 | [R] |
| 0.9 | **Pareto.** Toda operação termina de 4 formas: loss pequeno, break even, gain pequeno ou grande gain. Só o grande gain sustenta o sistema. | "Apenas o quarto tipo de saída carrega o sistema nas costas." | A06 4:32:51 | [R] |
| 0.10 | 80% das operações não mudam a vida de ninguém. | "80% das suas operações não vão mudar sua vida." | A06 4:33:40 | [R] |
| 0.11 | Simulação: com payoff 3:1 e 30% de acerto, a curva demora a andar. | "enroscada antes de pegar tendência" | A27 2:53:01 | [R] |
| 0.12 | **Quantidade de trades**: 3 ou 4 posições ao mesmo tempo, no máximo 10 operações por mês. | "10 operações no mês, no máximo." | A06 1:45:24 | [R] |
| 0.13 | Ele não faz parcial: adiciona em posição. A piramidação é parte do sistema. | "Trader não faz parcial. trader adiciona em posição" | A09 1:42:47 | [R] |
| 0.14 | | "Piramidação não é plus, faz parte do sistema operacional." | A06 4:46:15 | [R] |
| 0.15 | Ele prefere **ação** a índice para swing. | "o dinheiro tá no no tempo no swing em ação." | A13 3:08:43 | [R] |
| 0.16 | Ordem de leitura: **cenário primeiro, técnica depois**. | "Cenário primeiro… depois técnica" | A28c 47:34 | [R] |

**[I] Consequência para o screener**
- O screener não pode otimizar taxa de acerto.
- Ele precisa:
  - achar poucos candidatos de qualidade (≤10 trades/mês);
  - deixar o trade correr (trailing);
  - permitir piramidação.
- Um painel que mostre "acerto baixo" não é defeito do método. É o que ele descreve.

---

## 1. Universo e lista

### 1.1 Onde procura

| # | Regra operável | Citação | Fonte | Marca |
|---|---|---|---|---|
| 1.1 | **Ações:** componentes do S&P 500. O screener pega os tickers da lista do S&P. | "Essa lista você pode sair colocando, pode colocar 500." | A22 0:03:39 | [R] |
| 1.2 | Na triagem sobram cerca de 400 dos ~510 (S&P + Nasdaq), depois de tirar os "bosta". | "vão eliminar alguns que são bosta. Vai sobrar lá 400." | A13 3:20:27 | [R] |
| 1.3 | **Fora de ações:** ouro, petróleo (que ele "não gosta muito"), **Nasdaq ou S&P, um dos dois**, e Dow. | "Nasdaq e SNP é a mesma coisa, não serve, é um ou outro." | A13 1:19:10 | [R] |
| 1.4 | ETFs de setor também são operáveis. | "esses ETFs são operáveis." | A27 3:15:11 | [R] |
| 1.5 | **Liquidez:** o aluno Túlio filtrou o S&P por volume acima de 1 milhão por semana. Rudá não contestou e usou a lista na aula. Não dá para afirmar que o "Vale a pena" é dele. | "acima de 1 milhão de de trades por por semana." (fala do aluno) | A23 0:26:48 | [I] (rebaixado na auto-revisão) |
| 1.6 | **Preço mínimo de US$ 10.** | "10 para cima… Senão entra naquele pen stock" | A26 1:33:21 | [R] |
| 1.7 | Ele quer gráfico "com muito ser humano lá dentro", ou seja, liquidez. | "saber que tem muito ser humano lá dentro" | A20 1:01:18 | [R] |
| 1.8 | **Lista por setor**: ETF do setor + ~20 ações do setor. | "coloco aqui umas 20 ações do setor de saúde." | A27 3:12:34 | [R] |
| 1.9 | **Ativo proibido:** Google. Sem tendência, sem LT, sem estrutura. | "Nunca opera em Google, tá? Nunca." | A16 1:40:07 | [R] |

**Medidas [I] para 1.5 e 1.9**
- **[I] Liquidez (1.5):** a unidade é ambígua na fala ("trades por semana"). Usar volume médio de 20 dias × 5 ≥ 1.000.000 ações. Quase todo o S&P passa.
- **[I] Ativo sem estrutura (1.9):** a regra geral não é quantificada. Proposta: manter uma lista negra manual (GOOG/GOOGL).

### 1.2 Scanner (o "screening de OBV")

| # | Regra operável | Citação | Fonte | Marca |
|---|---|---|---|---|
| 1.10 | **Sinal da lista:** OBV de hoje > máximo do OBV nos 20 pregões anteriores, **e** fechamento de hoje **não** > máximo dos 20 anteriores. | "a gente quer um que o preço não rompe… e que o OB rompeu" | A22 3:21:35–3:21:44 | [R] |
| 1.11 | Preço e OBV rompendo juntos **não interessa**. | "o preço rompeu e o OB rompeu. Interessa? Não, não interessa." | A22 3:21:28 | [R] |
| 1.12 | É "um primeiro sinal", olhando 20 dias. | "É um primeiro sinal… olhando os últimos 20 dias" | A22 3:23:35 | [R] |
| 1.13 | Por que 20 dias: ver "se está subindo no mês". | "A gente quer ver o mês" | A22 3:24:06 | [R] |
| 1.14 | O screener do aluno, aprovado, lista o que tem OBV já rompido e preço ainda não. | "que o OBV já rompeu um novo topo, mas que o preço ainda não rompeu." | A23 0:25:49 | [R] |
| 1.15 | Gráfico primeiro, OBV para confirmar. | "gráfico e OB para ir confirmando." | A23 0:33:03 | [R] |
| 1.16 | Também roda um screener de **IFR entre 38 e 42**, para a saída de pullback. | "filtro no screen na região de 38 aou 42 do IFR?" | A22 4:14:43 | [R] |
| 1.17 | OBV só no diário para cima. No intraday ele não usa. | — | A23 2:06:02 | [R] |
| 1.18 | Em cripto/forex o OBV muda de corretora para corretora. | "Na Binance está rompendo o OB." | A08 1:16:24 | [R] |

**⚠ Como o notebook deve ser lido (1.10–1.11)**
- `scanner/nb.ipynb` calcula **duas colunas** separadas, `price_breakout` e `obv_breakout`, e grava todas as linhas no CSV/XLSX.
- `REQUIRE_PRICE_ABOVE_ALL_20 = True` e `REQUIRE_OBV_ABOVE_ALL_20 = True` só definem que o rompimento é "maior que **todos** os 20 anteriores". Não são um filtro conjunto.
- Na aula, o Excel é filtrado com "falso em um e verdadeiro no outro" (A22 3:22:06–3:22:15), ou seja, **price_breakout = FALSO e obv_breakout = VERDADEIRO**, que é o critério dito por ele em A22 3:21:35.
- Um screener que exija os dois VERDADEIROS seleciona exatamente o que ele descarta em A22 3:21:28 (ver seção 12, C1).

**[I] Lacuna de 1.10:** "o OBV já rompeu" pode ter sido em qualquer um dos últimos dias. Propor uma janela de **até 10 pregões** desde o rompimento do OBV, com o preço sem romper em todo esse intervalo. O número 10 não é dele.

**[I] Commodities e forex (1.18):** o OBV depende do volume do feed. Nesses ativos, marcar o OBV como "não confiável". Ele não vira veto.

### 1.3 Triagem visual (o que ele exclui de cara)

Ele revisa a lista "um por um" (A23 0:33–0:39).

| # | Exclusão | Citação | Fonte | Marca |
|---|---|---|---|---|
| 1.19 | Fundo mais baixo, ou seja, estrutura de baixa. | "é fundo mais baixo." | A23 0:34:32 | [R] |
| 1.20 | Pavios grandes. | "esses pavis aqui, mano, eu odeio." | A23 0:37:04 | [R] |
| 1.21 | Esticado. | "Esticado para [ __ ] Não me interessa." | A23 0:38:03 | [R] |
| 1.22 | "Porradão" para baixo de earnings recente. | "eu não gosto quando tem um porradão para baixo." | A23 0:38:49 | [R] |
| 1.23 | Figura ainda não pronta: fica na lista sem trade. | "Tá quase lá. Mas não é para hoje." | A23 0:37:46 | [R] |
| 1.24 | Ativo que fura e volta não serve. Fica o que "rompe e não volta". | "A hora que ele superou, não volta" | A26 1:28:09 | [R] |

**Medidas [I] da triagem (não quantificadas)**
- **[I] Pavios (1.20):** média de (pavio superior + inferior) / range nos últimos 20 candles > 0,5.
- **[I] Porradão de earnings (1.22):** candle de earnings nos últimos 20 pregões com queda maior que 2× ATR(14).
- **[I] Fura e volta (1.24):** nos últimos 60 pregões, ≥2 rompimentos (fechamento acima do topo de 20) seguidos de fechamento de volta abaixo em até 3 candles.

---

## 2. Contexto de mercado e de setor

| # | Regra operável | Citação | Fonte | Marca |
|---|---|---|---|---|
| 2.1 | **Índice não filtra ação.** A confirmação entre dois índices (SPX × NDX) serve **só** para mudança de tendência. | "a correlação é entre dois índices, não entre uma ação e um índice" | A05 2:54:15 | [R] |
| 2.2 | | "Única e exclusivamente numa mudança de tendência." | A05 2:53:54 | [R] |
| 2.3 | Ele lê SPX/NDX antes da semana. Topo + "não perdeu o candle" + médias bonitas = realização, não reversão. Mantém o viés comprador. | "não precisa se assustar não" | A28b 14:05 | [R] |
| 2.4 | **Mercado confuso → fica de fora.** Pela leitura, não por número. | "não existe esse número mágico… Tô fora" | A06 1:37:52 | [R] |
| 2.5 | Se você não sabe onde operar no diário, não é para operar. | "não saberem aonde… vão operar, é porque não é para operar" | A05 1:48:51 | [R] |
| 2.6 | Eventos graves caem no fim de semana. Atenção a fim de semana e a feriado prolongado. | "fiquem ligeiros com final de semana, final de semana prolongado" | A05 1:18:07 | [R] |
| 2.7 | Não abrir posição na quinta à noite antes do payroll. | "operar quinta-feira à noite, sendo que tem perr na sexta" | A28a 14:44 | [R] |
| 2.8 | **Setor:** se o ETF do setor rompe, procure a ação do setor que **ainda não foi**. | "vou procurar uma que não foi ainda." | A27 3:13:52 | [R] |
| 2.9 | ETF do setor rompeu esticado → espera pullback. | "isso rompeu esticado aqui. Vamos esperar o pullback." | A27 3:15:49 | [R] |
| 2.10 | **Uma posição por setor.** | "no final acaba sendo um trade só." | A27 3:20:20 | [R] |
| 2.11 | **Dow do próprio papel:** reversão só no **2º fundo**. | "A briga sempre tá no segundo fundo, não tá no primeiro." | A05 1:38:00 | [R] |
| 2.12 | **Travas de tempo maior:** 20 do semanal, 10 e 20 do mensal, 200/400 do 15 e do 60. Não impedem, mas contam para o espaço gráfico. | "Não é um impeditivo… tem que saber se tem espaço gráfico" | A21 0:57:51 | [R] |
| 2.13 | **Reduz a mão** quando os indicadores divergem entre si. | "IFR MCD tá estranho. [ __ ] baixa a mão" | A22 3:29:56 | [R] |

**Medidas [I] (2.4, 2.6, 2.7)**
- **[I] Mercado confuso (2.4):** ele não dá número. Proposta de alerta (não de veto): SPX diário com ≥3 cruzamentos de fechamento sobre a EMA20 nos últimos 10 pregões. O painel mostra "mercado confuso — decisão sua".
- **[I] Calendário (2.6, 2.7):** usar um calendário de feriados dos EUA e de payroll (1ª sexta do mês). Bloqueio de novas entradas na véspera.

**[I] Não há regra do tipo "SPX abaixo da MM200 → não compra".** Ele não disse isso. O screener **não** deve vetar ação por causa do índice.

---

## 3. Figuras do rompimento: traçado e validade

### 3.0 Regras de traçado que valem para todas

| # | Regra | Citação | Fonte | Marca |
|---|---|---|---|---|
| 3.0.1 | **Linhas horizontais** (caixa, S/R, pescoço) vão por **abertura/fechamento** (corpo), nunca por pavio. | "A gente sempre vai desenhar por aberturas e fechamentos" | A20 2:49:43 | [R] |
| 3.0.2 | **LT/LTB** vai por máxima/mínima (pavio). | "linhas horizontais por aberturas e fechamentos" (LT por máx/mín) | A20 2:51:17 | [R] |
| 3.0.3 | | "quero na mínima do candle" | A14 1:06:51 | [R] |
| 3.0.4 | A LT começa no 1º fundo/topo, **no máximo no 2º**. | "é no máximo o segundo fundo, lei regra." | A09 4:01:10 | [R] |
| 3.0.5 | Rompimento é **por fechamento**. Abrir fora e fechar dentro não vale. | "Abriu fora e fechou dentro." | A16 2:11:08 | [R] |
| 3.0.6 | Linha fina, porque o rompimento é "no centavo". | "recomendo vocês usarem linha fina" | A22 0:18:04 | [R] |
| 3.0.7 | Só existe rompimento com **estrutura**. Sem estrutura, deixa romper e pega o pullback. | "O rompimento a gente opera quando tem estrutura." | A08 2:34:57 | [R] |

**[I] Estrutura (3.0.7):** pivô = fundo mais alto entre dois topos, ou topo-fundo-topo, num zigue-zague de fechamentos. Propor ZigZag por fechamento com reversão mínima de 1× ATR(14). O limiar não é dele.

### 3.1 Caixa / caixinha / caixona

| # | Regra | Citação | Fonte | Marca |
|---|---|---|---|---|
| 3.1.1 | **Caixinha = no mínimo 3 candles** no mesmo lugar, de preferência um dentro do outro. | "caixinha no mínimo três candles… um dentro do outro." | A09 26:20 | [R] |
| 3.1.2 | **Caixinha × caixona = velocidade de travessia.** Suporte a resistência em 1–2 candles = caixinha. Precisa de 5–6 candles = caixona. | "É quantidade de candle." | A27 2:34:31 | [R] |
| 3.1.3 | Caixona tem amplitude típica de ~20%. | "20% padrão. 20%." | A10 0:17:58 | [R] |
| 3.1.4 | A caixinha de 2–3 candles sozinha é **gatilho**, não contexto. O dinheiro está na acumulação grande. | "você tá vendo gatilho, você não tá vendo contexto" | A10 0:20:40 | [R] |
| 3.1.5 | Na hora de entrar, ele prefere a caixa menor. | "Quero a caixinha que é menor." | A28c 50:34 | [R] |
| 3.1.6 | **Caixinha dentro da caixona**, no 50% ou no "50 do 50" (= 75%). | "o segundo pullback no 50 do 50… representa 75" | A27 2:35:52 | [R] |
| 3.1.7 | O **miolo** da caixa é purgatório: lá não se entra. | "É um purgatório, velho." | A12 59:56 | [R] |
| 3.1.8 | Caixa longa: dividir em 3 e usar o S/R dos últimos 2/3 para baixar a caixinha. | "usar o suporte e resistência dos últimos 2/3" | A12 28:25 | [R] |
| 3.1.9 | Rompeu e voltou para dentro → atualiza a caixa ou a LT. | (resumo 08/09/12, regra 5) | A09 4:05:44 | [R] |
| 3.1.10 | **A 1ª caixinha vinda do fundo não se pega.** | "A primeira a gente não pegaria." | A14 0:25:33 | [R] |
| 3.1.11 | **"Pivô de pré-rompimento"**, a foto "tatuada": estrutura dentro da caixa + segurou no 50% / 50 do 50 + média grande embaixo (50) + médias curtas alinhadas + pico de volume + OBV rompendo. | "Isso daqui chama pivô de pré-rompimento." | A12 48:39 | [R] |
| 3.1.12 | Com tudo isso, a entrada é inegociável. | "Rompeu entrada, stop." | A12 48:42 | [R] |

**Medidas [I] da caixa**
- **[I] Caixinha (3.1.1–3.1.2):** ≥3 candles consecutivos com todos os corpos dentro de [base, topo]. Topo = maior max(abertura, fechamento); base = menor min(abertura, fechamento). Altura (topo − base) ≤ 2 × ATR(14). Esse limite traduz o "1–2 candles" da travessia.
- **[I] Caixona (3.1.2–3.1.3):** altura ≥ 5 × ATR(14), ou amplitude entre 10% e 25%. O 10–25% é tolerância em volta do "~20%" dele.
- **[I] "50 do 50" (3.1.6):** = base + 0,75 × altura da caixona. "Segurou" = ≥1 fechamento tocando a faixa 50–75% sem fechar abaixo do 50% depois.

### 3.2 LTB + caixinha (a favorita)

| # | Regra | Citação | Fonte | Marca |
|---|---|---|---|---|
| 3.2.1 | A configuração favorita é a LT com caixinha embaixo. | "Existe um que eu gosto, a linha de tendência com uma caixinha embaixo" | A10 2:38:00 | [R] |
| 3.2.2 | Acerta menos que a caixinha sozinha, mas pega o movimento. | "acerta muito menos do que caixinha" | A10 2:39:58 | [R] |
| 3.2.3 | LTB rompida em **área de suporte** é gatilho. | "Rompeu uma linha de tendência de baixa numa área de suporte. É chão." | A09 3:52:56 | [R] |
| 3.2.4 | Checklist do slide da MDT: LTB rompida + pivô dentro + suporte antigo + OBV subindo + divergência no MACD. Saída pela EMA5. | Slide: "Entrada: Rompimento LTB com pivo dentro + suporte antigo + OBV subindo…" (texto do slide, não da fala) | A25 3:10:42 (print `aula25_031042_MDT_slide.png`) | [R] |
| 3.2.5 | Média contra não impede na virada de tendência. | "Vai ter média contra." | A10 2:06:57 | [R] |
| 3.2.6 | Depois que a LT rompe, em 80% dos casos o preço lateraliza. | "em 80% dos casos… Lateraliza. Correção no tempo." | A22 0:53:10 | [R] |
| 3.2.7 | O OBV não é regra obrigatória para LT. | "OBV para rompimento de linha de tendência é uma regra ou não? Não" | A10 1:58:59 | [R] |

- 3.2.7 é contradito depois: ver C5 na seção 12.
- **[I]** A LTB precisa de ≥2 topos descendentes por máxima, com o 1º topo sendo o 1º ou o 2º topo da perna de baixa.

### 3.3 Triângulo (simétrico, ascendente, descendente)

| # | Regra | Citação | Fonte | Marca |
|---|---|---|---|---|
| 3.3.1 | **Simétrico** = mesmo ângulo em cima e embaixo. | "Triângulo simétrico é simetria, é o mesmo ângulo" | A16 0:18:09 | [R] |
| 3.3.2 | Parece simétrico mas não é → deixa romper, porque a chance de falhar é grande. | "você deixa romper," | A16 0:17:49 | [R] |
| 3.3.3 | **Ascendente** = faixa horizontal por fechamento + LTA. **Descendente** = faixa por fechamento + LTB. | (resumo A16 0:25:15 e 0:36:11) | A16 0:25:15 | [R] |
| 3.3.4 | Trace até o vértice e divida em terços. O rompimento que interessa é no **último terço**. | "vocês têm que traçar até a vértice." | A16 0:09:54 | [R] |
| 3.3.5 | Romper antes do último terço → risco de falso rompimento. | "Operar antes pode levar a falsos rompimentos" | A16 0:09:42 | [R] |
| 3.3.6 | Direção: rompe para qualquer lado. O preferido é a favor da tendência anterior. | (resumo) | A16 0:06:39 | [R] |
| 3.3.7 | Rompeu e voltou → já não é triângulo. | "Se ele romper e voltar… já não é mais um triângulo" | A16 0:29:40 | [R] |

- **[I] Simetria (3.3.1):** inclinação da LT superior (em ATR/candle) ≈ −inclinação da inferior, com tolerância de ±30%. A tolerância não é dele.
- **[I] Terços (3.3.4):** posição do candle = (t − t_início) / (t_vértice − t_início) ≥ 0,67.

### 3.4 Bandeira / flâmula

| # | Regra | Citação | Fonte | Marca |
|---|---|---|---|---|
| 3.4.1 | **Mastro** = movimento reto, sem pivô. | "Movimento reto. Não é pivô, é reto." | A23 3:03:13 | [R] |
| 3.4.2 | **Retração ≤ 38%** do mastro. | "tem que parar no 38, senão não é bandeira." | A23 3:03:59 | [R] |
| 3.4.3 | Retração de 50% → não é bandeira. | "50% já não é mais bandeira, realmente." | A28c 1:51:57 | [R] |
| 3.4.4 | Correção "no tempo", em canalzinho. Sem canal pode ser caixote. | (resumo) | A23 3:07:21 | [R] |
| 3.4.5 | Chegou ao 38 em 2 candles → espera o 50 (aí é pullback, não bandeira). | "Chegou em dois candle, você já vai esperar no 50%" | A24 3:19:03 | [R] |
| 3.4.6 | O 3º toque é para romper. Se segura, vira caixona. | "o terceiro toque é para romper." | A24 2:56:44 | [R] |
| 3.4.7 | Bandeira em topo não se opera. | "bandeira em em topo a gente não opera." | A15 0:38:33 | [R] |
| 3.4.8 | Gatilho: em ativo com gap, **fechamento** acima do canal. Sem gap, **superação da máxima**. | "Fechamento porque tem gap." | A24 2:09:14 | [R] |
| 3.4.9 | | "a figura ativa aqui na superação da máxima" | A23 3:06:56 | [R] |

- **[I] Mastro "reto" (3.4.1):** ≥70% dos candles do mastro com fechamento > fechamento anterior, sem fundo intermediário no ZigZag.
- **[I] Duração (3.4.4):** "mesmo tempo que o mastro" (A23 3:09:10). Usar uma correção com entre 1× e 3× o número de candles do mastro.

### 3.5 O que NÃO é figura válida

| # | Não é figura | Citação | Fonte | Marca |
|---|---|---|---|---|
| 3.5.1 | Figura ambígua: pullback ou caixinha? | "isso daqui é um pullback ou já entrou na caixinha? … não gosto" | A27 3:14:01 | [R] |
| 3.5.2 | Caixa sem linha horizontal por fechamento. Se os extremos convergem, é triângulo. | (resumo 28bc a1) | A28c 21:15 | [R] |
| 3.5.3 | Subida em cunha com volume caindo (só serve para venda). | "Tá saudável comprar aqui, turma?" | A05 3:06:17 | [R] |
| 3.5.4 | Cunha/deriva fora de contexto. | "Tem que ter contexto, não é jogado em qualquer lugar" | A17 3:00:30 | [R] |
| 3.5.5 | Caixinha no semanal: "é um candle", não dá para operar. | "num gráfico semanal não dá para operar isso porque é um candle" | A05 1:41:20 | [R] |
| 3.5.6 | 1ª caixinha vinda do fundo (ver 3.1.10). | — | A14 0:25:33 | [R] |

---

## 4. "Armando": o que ele olha antes do rompimento

| # | Sinal | Regra operável | Citação | Fonte | Marca |
|---|---|---|---|---|---|
| 4.1 | **OBV adiantado** ("advanced breakout") | OBV rompe o último topo **antes** do preço. Dá mais força e é condição de mão cheia. | "isso daqui chama advanced breakout… O ob rompendo na frente." | A09 1:10:54 | [R] |
| 4.2 | | | "Advanced breakout." | A22 0:16:58 | [R] |
| 4.3 | **Volume secando** dentro da figura e explodindo no rompimento | Não quantificado. | "Ó, ó, ó o volume. Tá vendo o volume caindo?" | A12 46:30 | [R] |
| 4.4 | | | "E antes do rompimento, volume." | A16 0:20:55 | [R] |
| 4.5 | Pico de volume no período | Faz parte da "foto". | "Do desse último período tem pico de volume? Sim." | A12 48:23 | [R] |
| 4.6 | **50% e 50 do 50** | O preço segura no 50% da caixa e depois no 50 do 50. | "Segurou no 50 do 50 por enquanto." | A12 47:26 | [R] |
| 4.7 | **Média grande embaixo** (a 50) e **médias curtas alinhadas** | — | "Tem média móvel grande… As médias curtas estão alinhadas?" | A12 48:14 | [R] |
| 4.8 | "Médias guia, 50 por baixo", com a 50 suportando o 50% | Para a caixinha de continuação. | "Alinhamento das médias guias 50 por baixo." | A27 2:32:15 | [R] |
| 4.9 | Preço **costura** uma média relevante e depois **segura** | — | "Costurou, costurou… segurou." | A12 43:17 | [R] |
| 4.10 | **Volatilidade caindo** perto do vértice / último terço (triângulo) | Não quantificado. | "olha a volatilidade baixando." | A16 2:12:15 | [R] |
| 4.11 | Quanto menor, mais explosivo | — | "Quanto menorzinho ele ficar, mais explosivo" | A16 0:37:43 | [R] |
| 4.12 | **Breakout pela 20** | A 20 chega e o preço alterna "fechou fora, fechou dentro, segurou". Isso é alerta, não gatilho. | "A gente espera a 20 chegar" | A28c 40:26 | [R] |
| 4.13 | 3ª tentativa de romper = a de mão cheia | — | "a terceira tentativa de romper é aquela onde você vai com mão cheia." | A11 1:40:18 | [R] |
| 4.14 | Na reversão (LTB), IFR saindo da região do 20 para o 40 | Ver também 3.2.4. | (resumo) | A25 3:15:23 | [R] |

**Medidas [I] (todas para mecanizar)**
- **Volume secando (4.3):** volume médio dos candles da figura < média de 50 pregões antes da figura. No candle de rompimento: volume > média de 20.
- **Pico de volume (4.5):** algum candle da figura com volume > 2× média de 20.
- **Médias (4.7–4.8):** SMA50 < base da caixa, ou cruzando a faixa 0–50% da caixona, e com inclinação ≥ 0. "Curtas alinhadas" = EMA5 > EMA10 > EMA20 (ele usa EMA5/10/20; A21 0:19–0:33).
- **Volatilidade caindo (4.10):** ATR(5) < ATR(20) no dia do rompimento, ou range médio do último terço < range médio do 1º terço.
- **Costura (4.9):** ≥3 cruzamentos de fechamento sobre a média em 10 candles, seguidos de ≥2 fechamentos do mesmo lado.

---

## 5. Gatilho e entrada

| # | Regra operável | Citação | Fonte | Marca |
|---|---|---|---|---|
| 5.1 | **Ação (ativo com gap): entrada no fechamento**, minutos antes de o mercado fechar. | "Rompimento é no fechamento. 5 minutos antes do mercado fechar" | A05 3:39:23 | [R] |
| 5.2 | | "Se ele tem gap, entrada no fechamento, 5 minutos antes" | A08 2:39:03 | [R] |
| 5.3 | **Commodity/índice/forex (sem gap): superação da máxima** do candle, sem esperar o fechamento. | "esse gráfico não tem gap. Então a entrada foi na superação da máxima" | A23 2:06:18 | [R] |
| 5.4 | | "Não é fechamento. Não é fechamento." | A15 1:13:41 | [R] |
| 5.5 | Candle **cheio**, sem dúvida. | "fechou um candle cheio, tomada de posição. Stop." | A16 0:26:03 | [R] |
| 5.6 | | "O rompimento não pode ter dúvida" | A16 1:17:10 | [R] |
| 5.7 | Candle **híbrido** (metade pavio, metade corpo) não é candle de decisão. | "Metade pavio, metade corpo… não é um candle de decisão." | A12 1:09:26 | [R] |
| 5.8 | **Média no candle:** a EMA5 tem de estar dentro do candle de ruptura. | "Ele vai tá com a cinco dentro." | A06 33:48 | [R] |
| 5.9 | Candle de 2 h antes do fechamento não vale. | "2 horas antes do mercado fechar… e se o candle fechar aqui?" | A20 2:37:14 | [R] |
| 5.10 | Fechou "no centavo" abaixo da linha → ainda não fechou fora. | "no centavo ele" (fechou abaixo) | A28c 1:46:07 | [R] |
| 5.11 | **Não antecipa.** | "Não adianta, não adiante operações." | A20 2:42:43 | [R] |
| 5.12 | Exceção: antecipar no 38 da bandeira só com mão pequena. | "Quer operar embaixo? Opera, só que não vai com mão cheia" | A23 3:08:37 | [R] |
| 5.13 | **Caixona:** depois do 1º pullback, entra na superação da máxima do candle de pullback. | "Na superação da máxima." | A10 0:20:04 | [R] |
| 5.14 | Caixona rompida direto → espera o pullback. | "O pullback é regra." | A11 0:59:14 | [R] |
| 5.15 | **Perdeu a entrada e abriu com gap acima → desiste.** | "Se a abertura for aqui, aí esquece. Perdi." | A23 0:42:14 | [R] |
| 5.16 | | "é melhor perder oportunidade do que dinheiro." | A23 0:03:54 | [R] |
| 5.17 | Entrou e abriu **abaixo do stop** → zera na abertura. | "Você tem que zerar imediatamente na abertura." | A08 3:00:13 | [R] |
| 5.18 | Padrão de candle (harami/martelo) em ação ativa na **superação**, 1–2 centavos acima da máxima do pavio. Figura ativa no fechamento. | "tem que ser na superação" | A28c 59:26 | [R] |
| 5.19 | Tomou stop no zero e o setup se refaz → pega de novo, com novo gatilho e novo stop. | "botou no zero, saiu, pega de novo" | A23 2:12:18 | [R] |

**Medidas [I]**
- **Candle cheio / híbrido (5.5–5.7):** corpo ≥ 50% do range **e** fechamento no terço superior do range. Ele só define o híbrido como "metade pavio"; o corte em 50% decorre disso.
- **Média no candle (5.8):** mínima ≤ EMA5 ≤ máxima no candle de rompimento.
- **Horário (5.1):** o screener roda com dado intradiário ~15:50 NY e trata o preço das 15:55 como fechamento provisório. A confirmação final vem com o fechamento oficial. Se o fechamento oficial falhar, o stop de tela (7.1) cobre.

---

## 6. Vetos: tudo o que o faz NÃO entrar mesmo com rompimento

| # | Veto | Medida | Citação | Fonte | Marca |
|---|---|---|---|---|---|
| V1 | **Rompimento esticado** | Ver V2–V4. | "rompimento esticado, por exemplo, a gente não opera." | A27 2:33:20 | [R] |
| V2 | Esticado: ≥10% acima da média de 50 | Fechamento / SMA50 − 1 ≥ 10% | "Isso daqui tá 10% mais caro do que a média de 2 meses." | A14 0:29:17 | [R] |
| V3 | Esticado: foi direto do 50 do 50 ao rompimento, sem pivô | Sem fundo no ZigZag entre o toque no 75% e o rompimento [I] | "Eu não pego. Se não pegar, não tomou stop." | A12 1:06:32 | [R] |
| V4 | Rompimento "cansado": 5–6 candles seguidos antes | ≥5 fechamentos consecutivos de alta antes do rompimento [I: contagem] | "O pullback é regra." | A11 0:59:14 | [R] |
| V5 | **Earnings**: não monta posição perto | Earnings em ≤2 pregões → veto | "monta posição eh dois dias antes, não, cara." | A05 2:37:19 | [R] |
| V6 | | | "não se fica posicionado em earnings" | A05 2:35:45 | [R] |
| V7 | **Sem espaço gráfico** até a próxima trava | (alvo da trava − entrada) ≥ 1 × (entrada − stop de pânico) | "Se tiver espaço gráfico para colocar no zero a zer" | A08 4:23:42 | [R] |
| V8 | | Ideal: gráfico limpo | "A gente quer gráfico limpo." | A06 36:42 | [R] |
| V9 | **OBV contra** ("não opere contra o dinheiro") | OBV sem romper nada / caindo [I] | "Não parem contra o dinheiro." | A28c 46:35 | [R] |
| V10 | | | "OBV, cadê?" (e não pega) | A28b 42:44 | [R] |
| V11 | **Volatilidade insana** com médias alinhadas | ATR(5)/ATR(20) ≥ 2 ou candle > 3× ATR [I] | "volatilidade e o momento se tornaram insanos." | A20 2:33:54 | [R] |
| V12 | Rompimento dentro do **purgatório** (faixa de topos antigos sem linha clara) | O preço de entrada cai dentro da faixa de S/R antiga [I] | "É um purgatório, velho." | A12 59:56 | [R] |
| V13 | 1ª caixinha vinda do fundo | 3.1.10 | "A primeira a gente não pegaria." | A14 0:25:33 | [R] |
| V14 | Figura ambígua | 3.5.1 | "não gosto muito" | A27 3:14:01 | [R] |
| V15 | Triângulo assimétrico | 3.3.2 | "você deixa romper," | A16 0:17:49 | [R] |
| V16 | Bandeira com retração > 38% ou em topo | 3.4.2 / 3.4.7 | "bandeira em em topo a gente não opera." | A15 0:38:33 | [R] |
| V17 | Candle híbrido / abriu fora e fechou dentro / 2 h antes | 5.7, 3.0.5, 5.9 | "Abriu fora e fechou dentro." | A16 2:11:08 | [R] |
| V18 | Abriu com gap acima da entrada planejada | 5.15 | "aí esquece. Perdi." | A23 0:42:14 | [R] |
| V19 | Gap que abre em região de alvo | Abertura ≥ 1º alvo/trava [I] | "se ele vier com um gap aqui… esquece" | A28c 59:26 | [R] |
| V20 | Já existe posição no mesmo setor | 2.10 | "acaba sendo um trade só." | A27 3:20:20 | [R] |
| V21 | Já há 3–4 posições, ou 10 trades no mês | 0.12 | "três ou quatro operações ao mesmo tempo." | A06 1:45:07 | [R] |
| V22 | Ativo < US$ 10 / GOOG | 1.6 / 1.9 | "10 para cima." | A26 1:33:21 | [R] |
| V23 | Quinta à noite antes do payroll; fim de semana prolongado | 2.6 / 2.7 | "quinta-feira à noite… tem perr na sexta" | A28a 14:44 | [R] |
| V24 | Rompeu em cima e falhou → não pega o rompimento de baixo | — | "Você não vai pegar ele embaixo." | A23 2:19:15 | [R] |
| V25 | Rompeu caixinha com OBV sem romper → no máximo meia mão (não é veto total) | ver 8 | "Porque o OBV não rompeu na frente" | A08 2:39:27 | [R] |
| V26 | Curva da conta abaixo da sua EMA5, consolidando | pode ser "não operar" | (resumo A27 2:58:10) | A27 2:58:10 | [R] |

**[I] Duas leituras de "sem espaço gráfico" (V7)**
- **Leitura mínima:** ele exige espaço para o 1:1, que é onde põe o stop no zero (A23 0:41:23).
- **Leitura de lucro:** "para ter grande gain tem que ter espaço gráfico" (A06 4:47:52).
- **Proposta:** ≥1R é veto duro. Entre 1R e 2R, o painel mostra "espaço curto — trade de alvo, não de tendência".
- **Travas a considerar:**
  - topo anterior relevante (por fechamento);
  - SMA200 e SMA400 do diário;
  - 20 do semanal;
  - 10 e 20 do mensal;
  - preço redondo (A16 1:00:41).

---

## 7. Stop

| # | Regra operável | Citação | Fonte | Marca |
|---|---|---|---|---|
| 7.1 | **Stop de tela = fechamento abaixo do candle de entrada.** Ele não fica na tela. | "Se fechar abaixo, falhou." | A05 3:39:37 | [R] |
| 7.2 | Na tela fica só o **stop de pânico**, que existe para gap. | "O stop de pânico, ele tá lá para um gap" | A08 54:43 | [R] |
| 7.3 | **Lugar do pânico na caixinha:** o **mais curto** entre o 50% da caixinha e o candle de ignição. | "stop no 50%. ou no candle de ignição," | A28a 8:02 | [R] |
| 7.4 | | "o que for mais curto." | A28a 8:12 | [R] |
| 7.5 | **Proibido** pôr o stop na outra extremidade da caixinha. | "stop lá no… na outra extremidade da caixinha." | A28a 8:19 | [R] |
| 7.6 | Por que funciona: o candle de rompimento não é para voltar. | "o candle que rompe uma caixinha… não é para voltar." | A28a 8:12 | [R] |
| 7.7 | Fechar dentro da caixinha, abaixo de 50% → falhou, sai. | "qualquer fechamento acima de 50% eu caio fora porque já falhou." | A11 0:45:17 | [R] |
| 7.8 | | "A caixinha não é para voltar 50%" | A15 2:15:43 | [R] |
| 7.9 | Não deixar o stop colado: "só um espacinho". | "não pode deixar o stop colado" | A16 2:00:42 | [R] |
| 7.10 | | "Stop embaixo. Só dá um espacinho." | A16 2:12:23 | [R] |
| 7.11 | **Tamanho:** stop normal entre 1 e 2% da conta; pânico pode ir a 3%. | "mantenha esse stop entre 1 e 2%." | A18 1:30:59 | [R] |
| 7.12 | **Stop longe: não alarga, reduz a quantidade** (mão fixa financeira). | "às vezes você tem um risco de 100, às vezes…" | A18 1:37:01 | [R] |
| 7.13 | Em gap contra, o stop de pânico não segura. Entrou e abriu abaixo do stop → zera na abertura. | "Você tem que zerar imediatamente na abertura." | A08 3:00:13 | [R] |
| 7.14 | Gap: stop fora do gap ou no fundo, nunca no meio. | "Ou é aqui ou é ali. No meio do caminho não tem." | A24 1:52:30 | [R] |
| 7.15 | Só existem dois stops: o que defende a operação e o que defende o ganho. | "Não existe nada no meio do caminho." | A08 42:04 | [R] |
| 7.16 | Não pôr stop em confluência (LT, média 5/10, Fibo 50): ali se adiciona. | "não me coloca a do stop aqui embaixo." | A05 3:50:29 | [R] |
| 7.17 | Na saída de pullback não existe stop de pânico: perdeu a mínima, sai. | "não tem stop de pânico… Perdeu a mínima, cai fora." | A23 2:20:47 | [R] |

**Medidas [I] do stop**
- **Fórmula (7.3–7.10):**
  - pânico = max(base + 0,5 × altura da caixinha; mínima do candle de ignição) − espacinho, que é o "mais curto";
  - espacinho = 0,1 × ATR(14). O número não é dele;
  - tela = fechamento < mínima do candle de entrada, **ou** fechamento < 50% da caixinha. Vale o que ocorrer primeiro.
- **Mapeamento 2% / 3% (7.11):** quantidade = (2% da conta) / (entrada − nível de tela). Ele não diz se os 2% se medem no stop de tela ou no de pânico; esta leitura segue "normal 1–2%, pânico até 3%". Se o risco até o pânico passar de 3%, reduz a quantidade. Não move o stop.
- **Stop longe (7.12):** ele não deu um tamanho máximo de stop em ação. Pela regra do "mais curto", stop longe indica caixona, não caixinha. Proposta: se (entrada − pânico) > 3 × ATR(14), o painel avisa "stop longe — figura provável de caixona: espere caixinha/pullback". Isso é alerta, não veto.

---

## 8. Mão: cheia × meia

| # | Regra | Citação | Fonte | Marca |
|---|---|---|---|---|
| 8.1 | Risco base: rompimento até 2%, saída de pullback 1%. | "a saída de pullback… é 1%… O rompimento dá para 2%." | A09 3:47:17 | [R] |
| 8.2 | **Mão cheia:** 50 do 50. | "é mão pesada, é mão cheia" | A08 3:43:31 | [R] |
| 8.3 | Mão cheia também na 3ª tentativa de romper, e na caixona com rompimento claro (2–3% de risco). | "Aqui a gente vai com 2 3% de risco. É mão cheia." | A10 0:27:35 | [R] |
| 8.4 | **Meia mão:** OBV que não rompeu na frente. | "Porque o OBV não rompeu na frente, não entrou dinheiro" | A08 2:39:27 | [R] |
| 8.5 | Meia mão também com indicadores divergentes. | "baixa a mão, tá? Mão variável." | A22 3:29:56 | [R] |
| 8.6 | Meia mão quando há duas travas no caminho. | "você não vai pegar com a mão com a mão cheia." | A21 1:42:49 | [R] |
| 8.7 | Mão pequena dentro da caixa ou no meio da lateral. | "Qualquer tipo de operação dentro disso é mão pequena." | A06 36:14 | [R] |
| 8.8 | **Padrão dele: raramente mão cheia.** Entra com ~50% para ter manejo e completar na piramidação. | "Dificilmente eu entro com mão cheia, cara." | A15 1:49:54 | [R] |
| 8.9 | Após 5 stops seguidos: de 2% para 0,5%. | "não vai com dois, você vai com meio." | A06 2:28:46 | [R] |
| 8.10 | Curva afastou da sua EMA5 → baixa a mão. | "Afastou da cinco, baixa a mão." | A27 2:44:35 | [R] |

**Regra de mão consolidada [I]** (consolida 8.1–8.8; ver C7)
- **Base = meia mão** (1% de risco no rompimento).
- **Mão cheia** (2%) só quando passam juntos:
  - 50 do 50 ou 3ª tentativa;
  - OBV adiantado (4.1);
  - médias guia alinhadas com a 50 embaixo (4.7–4.8).
- **Meia mão obrigatória** se o OBV não rompeu antes, se IFR/MACD divergem do OBV ou se há 2 travas até o alvo.

---

## 9. Alvo e condução

| # | Regra | Citação | Fonte | Marca |
|---|---|---|---|---|
| 9.1 | **Sem alvo fixo em tendência.** Trailing em 90% dos casos. | "90% desses casos é o seguinte: trailing stop." | A06 1:09:55 | [R] |
| 9.2 | Não pôr alvo no topo anterior: em tendência, topos são rompidos. | "numa tendência topos e fundos são rompidos." | A20 2:40:56 | [R] |
| 9.3 | Figuras com alvo (OCO, triângulo): 1º alvo = topo anterior, onde **protege**. | "Todo triângulo… qual que é o primeiro alvo? topo" | A16 0:26:43 | [R] |
| 9.4 | Alvo de figura: Fibo de 3 pontas, 61% e 100%. Na bandeira, o ponto 3 fica na mínima da correção. | (resumo A16 0:19–0:20; A23 3:05:06) | A23 3:05:20 | [R] |
| 9.5 | Na bandeira, o 1º alvo real é o topo do mastro, com proteção obrigatória. | "O topo da do mastro… aqui mandatório proteger." | A23 3:18:01 | [R] |
| 9.6 | Subiu reto até o alvo → sai. | "se ele subir reto, cai fora" | A16 0:34:55 | [R] |
| 9.7 | **0×0:** no 1:1 ou na 1ª trava, stop no zero. | "um para um aqui, eu já meio que tenho que colocar o stop no zero." | A23 0:41:23 | [R] |
| 9.8 | Gap a favor no dia seguinte → stop no zero. | "Stop no zero. Risco agora é ganhar dinheiro." | A22 0:50:47 | [R] |
| 9.9 | **Sem trailing até o movimento começar.** | "Tem trailing stop? Não tem porque o movimento não começou." | A25 3:16:36 | [R] |
| 9.10 | **Trailing objetivo: fechou abaixo da EMA5 → sai** (ou traz o stop para baixo do candle). | "o preço fechou abaixo da cinco." | A21 0:51:02 | [R] |
| 9.11 | | "Trailing stop pela cinco." | A25 3:12:00 | [R] |
| 9.12 | Não subir o stop para o pivozinho que o preço vai testar. | "Se eu proteger aqui, eu tô pedindo para sair." | A05 3:45:44 | [R] |
| 9.13 | Trailing estrutural: depois do zigue-zague, stop no ponto que ativaria uma venda. Perder o canal = sai. | "trazer seu stop para cá, para ativação da venda." | A27 2:23:20 | [R] |
| 9.14 | Ganho vitorioso não vira perda. 3:1 não volta para o 0×0. | "uma operação vitoriosa jamais," (pode virar perdedora) | A20 2:30:37 | [R] |
| 9.15 | **Exaustão:** ~17% de afastamento da 20 com pico de volume. | "Quantos por cento ele tá longe… da média de 20? 17%." | A05 3:56:09 | [R] |
| 9.16 | ~7% da 20 logo depois do rompimento → zera ou aperta. | "Quase 7%, né? 6,5." | A15 0:59:05 | [R] |
| 9.17 | IFR 80 → grande chance de voltar. | "De voltar na cara. 80." | A25 3:20:29 | [R] |
| 9.18 | Estrela cadente + OBV perdendo fundo → traz o stop. | "Estrela cadente em to… perdendo fundo." | A25 3:26:14 | [R] |
| 9.19 | OBV virou → traz o stop, mesmo sem perder a 5. | "não perdeu a cinco. Não interessa. Virou." | A25 3:26:22 | [R] |
| 9.20 | OBV secou → dinheiro saiu. | "Secou. Dinheiro saiu." | A22 1:04:14 | [R] |
| 9.21 | **Lateral de 5 candles sem romper → aperta/sai.** | "cinco candles. Ele não conseguiu romper. Aperta" | A08 44:29 | [R] |
| 9.22 | **Earnings durante o trade → sai antes** (1–2 dias). | "Pode zerar já, porque no dia seguinte tem earnings" | A11 0:48:34 | [R] |
| 9.23 | | "Não segura o earn. Não segura o earn." | A20 3:01:31 | [R] |
| 9.24 | | "Acabou técnica. Earnings." | A22 1:03:09 | [R] |
| 9.25 | Gap de exaustão a favor = realizar. | "sinal de fechamento ou realização de lucro" | A17 0:59:54 | [R] |
| 9.26 | Gap a favor no meio do trade: ou sai se perder o gap, ou stop fora do gap. | "assim que ele perder gap, você cai fora." | A05 3:55:05 | [R] |
| 9.27 | **Piramidação mandatória**, com novo stop técnico. | "a piramidação é mandatório" | A06 4:48:38 | [R] |
| 9.28 | +50% da mão por adição. | "Você colocou mais 50% de mão." | A08 35:30 | [R] |
| 9.29 | Não adiciona na cara do alvo. | "não dá mais para adicionar porque tá na cara de alvo." | A09 4:01:40 | [R] |
| 9.30 | Marubozu de rompimento: fechou abaixo da metade dele → sai. | "Fechou abaixo da metade, cai fora." | A25 1:46:46 | [R] |

**Medidas [I] (piramidação e exaustão)**
- **Gatilhos de adição:** nova caixinha (≥3 candles) rompida por fechamento, ou superação de máxima com divergência oculta.
- **Tamanho e limites:** +50% da mão inicial por adição, até 3 lotes decrescentes (resumo A25 3:36–3:51).
- **Stop:** o stop de todas as frações sobe para baixo do candle de ignição da adição.
- **Risco total:** se o risco total passar do inicial, não adiciona.
- **Exaustão:** usar distância à SMA20 ≥ 15% **com** volume > 2× média de 20.
  - O 17% foi a leitura de um caso. O 15% é margem [I].

---

## 10. Gestão da conta

| # | Regra | Citação | Fonte | Marca |
|---|---|---|---|---|
| 10.1 | Risco por trade no swing: 2% (rompimento). | "é 2%." | A06 1:43:28 | [R] |
| 10.2 | Stop normal 1–2%, pânico até 3%. | "mantenha esse stop entre 1 e 2%." | A18 1:30:59 | [R] |
| 10.3 | Mão fixa **financeira**, não em quantidade. | "às vezes você tem um risco de 100, às vezes…" | A18 1:37:01 | [R] |
| 10.4 | 3–4 posições simultâneas, ≤10 trades/mês. | "no máximo três ou quatro operações ao mesmo tempo." | A06 1:45:07 | [R] |
| 10.5 | Nunca viu 10 stops seguidos no swing; "quatro, talvez". | "no swing eu nunca vi… Quatro, talvez." | A06 1:45:45 | [R] |
| 10.6 | 5 stops seguidos → risco 0,5%. | "você vai com meio." | A06 2:28:46 | [R] |
| 10.7 | **Curva de capital com EMA5**: afastou da 5 → baixa a mão. | "Afastou da cinco, baixa a mão." | A27 2:44:35 | [R] |
| 10.8 | Drawdown de 10% = alerta vermelho. | "ao atingir uma perda de 10%, o alerta vermelho" | A18 28:15 | [R] |
| 10.9 | Drawdown de 20% = pedir ajuda. | "20% alerta vermelho, você tem que pedir ajuda" | A18 34:03 | [R] |
| 10.10 | Depois do drawdown, a curva precisa fazer "uma caixinha" antes de voltar a operar pesado. | "Uma caixinha. Nem que seja no tempo." | A28b 39:45 | [R] |
| 10.11 | Subir a mão 20% por vez. | (resumo A18 1:56:41) | A18 1:56:41 | [R] |

**Medidas [I] da conta**
- **5 stops seguidos:** depois de 5 stops consecutivos, risco = 0,5% até o próximo trade vencedor ≥ 1R. A condição de volta não é dele.
- **Curva e EMA5:** curva diária > 1,1 × EMA5 da curva → meia mão. Curva < EMA5 e lateral → só observação.
- **Drawdown ≥ 10%:** mão = 0,5% e painel vermelho.
- **Drawdown ≥ 20%:** screener só em modo leitura.

---

## 11. Saída de pullback (o segundo pilar)

Há regras suficientes no diário (A22 3:43–5:41; A23; A24; A28b). Esta seção vale para ações e commodities no diário. Ele também usa no intra 15, mas isso fica fora do escopo.

| # | Regra operável | Citação | Fonte | Marca |
|---|---|---|---|---|
| 11.1 | **Tendência de alta é obrigatória.** Sem tendência, não serve. | "não tá em tendência, não me serve" | A22 5:37 | [R] |
| 11.2 | Preço acima da 50 com IFR(14) na região do 40. | "Eu quero o preço para cima da 50 com IFR na região do 40." | A22 4:17:45 | [R] |
| 11.3 | Em alta, o IFR trabalha do 40 ao 80. No 40 se procura compra. | "Aqui no 40 a gente vai começar a procurar operação de saída de pullback." | A22 3:46:05 | [R] |
| 11.4 | IFR perdeu o 40 → tendência de baixa. Só volta a comprar depois de romper o 60 e voltar ao 40. | "Quando ele perde o 40, ele entra em tendência de baixo." | A22 3:54:55 | [R] |
| 11.5 | | "ele tem que romper o 60 e voltar no 40" | A22 4:42:26 | [R] |
| 11.6 | **Divergência oculta:** o IFR faz fundo mais baixo e o preço **não** perde o fundo. | "Eu quero que o indicador… faça um fundo mais baixo." | A22 4:47:18 | [R] |
| 11.7 | | "o preço não pode ter perdido o fundo." | A22 4:49:30 | [R] |
| 11.8 | **Entrada na ruptura da máxima** (não no fechamento), 1–2 centavos acima. Com gap, na abertura. | "Entrada na ruptura da máxima. Não é por fechamento" | A22 4:49:15 | [R] |
| 11.9 | Não acionou → desloca o gatilho para a máxima do candle seguinte. | "Deslocou o gatilho, tá no trade." | A22 5:08:13 | [R] |
| 11.10 | Stop na mínima, sem stop de pânico. | "não tem stop de pânico… Perdeu a mínima, cai fora." | A23 2:20:47 | [R] |
| 11.11 | Precisa de espaço até a próxima resistência para pôr no zero. | "Tem espaço gráfico até a a próxima resistência." | A24 2:18:46 | [R] |
| 11.12 | Risco de 1%. | "a saída de pullback… é 1%" | A09 3:47:17 | [R] |
| 11.13 | Não precisa operar no toque da 50. Espera "entrada stop". | "Precisa operar no toque da 50? Não" | A21 0:37:57 | [R] |
| 11.14 | Fibo do pullback: no 50, meia mão; no 61/76, mão cheia. | "Veio pro 50, a gente vai meia mão" | A24 3:30:57 | [R] |
| 11.15 | O 112 já é falha. | (resumo A28b 17:34–17:43) | A28b 17:43 | [R] |
| 11.16 | Saída: pagou o risco → stop no zero; depois, trailing pela EMA5 (ver 9.10). | (resumo A23 2:24:17) | A23 2:24:17 | [R] |

**Medidas [I] da saída de pullback**
- **Tendência (11.1):** "achar a tendência" não é quantificado. Usar fechamento > SMA50, SMA50 com inclinação positiva em 20 pregões e último fundo do ZigZag > fundo anterior.
- **Região do 40 (11.2):** IFR(14) entre 38 e 45, usando o screener de 38–42 dele (1.16) com folga de +3 [I].
- **Divergência oculta (11.6–11.7):** dois fundos de preço no ZigZag, com o 2º mais alto que o 1º, e o IFR no 2º fundo abaixo do IFR no 1º. Janela entre fundos de 5 a 40 candles. Os números não são dele.

---

## 12. Contradições entre aulas e qual versão adotar

| # | Tema | Versão A | Versão B | Adotar | Por quê |
|---|---|---|---|---|---|
| C1 | **Scanner** | Leitura "preço **e** OBV > máx. de 20" (como o scanner foi resumido no pedido) | A22 3:21:28–3:21:44: preço rompido + OBV rompido "não interessa"; quer OBV rompido **com preço ainda não**. Repetido em A23 0:25:49. O próprio notebook entrega as duas colunas separadas, e na aula o Excel é filtrado com preço FALSO + OBV VERDADEIRO (A22 3:22:06). | **B** | Fala explícita, repetida em duas aulas. A exigência dupla seleciona o que ele chama de "não interessa". |
| C2 | **Perdeu a entrada e abriu com gap acima** | A08 2:58:52: entra na abertura, "já tá acionado" | A23 0:42:14: "aí esquece. Perdi."; A23 0:03:54: "melhor perder oportunidade"; A28c 59:26: gap em alvo, "esquece" | **B** | Mais recente, repetida três vezes, e ele diz que vai pôr no trade system. |
| C3 | **Lugar do stop de pânico** | A08 4:21: no pivô/zona da caixa, "o dobro do stop" | A28a 8:02–8:19: o mais curto entre 50% da caixinha e o candle de ignição; proibida a outra ponta | **B** | Mais recente e dita como regra ("foi dele que eu tirei"). Coincide com A11 0:45, A15 2:15 e A28c 44:14. |
| C4 | **Segurar earnings** | A17 0:58:11: "eventualmente eu seguro… se eu tiver no game" (DIS) | A20 3:01:31: "Não segura o earn"; A22 1:03:09: "Acabou técnica. Earnings."; A11 0:48:34 | **B** | Mais recente e mais repetida. A exceção do DIS fica como opção manual, fora do robô. |
| C5 | **OBV obrigatório?** | A10 1:58:59: para LT não é regra | A28c 46:35 "Não parem contra o dinheiro"; A28b 42:44 "OBV, cadê?… não vou pegar"; A08 2:39 OBV sem romper = meia mão | **B com gradação** | OBV **contra** = veto. OBV **neutro** (não rompeu antes) = meia mão. OBV **adiantado** = permite mão cheia. Mais recente e mais repetido. |
| C6 | **Volume obrigatório?** | A16 0:20:55 / A12 46:30: volume cai dentro e explode | A22 0:44:31: "volume baixo… Não necessariamente" falha; A05 3:09:40: "Dá, só que… vai demorar mais" | **Volume = qualidade, não veto** | Duas falas dizem que dá para operar sem volume. O volume entra na nota e na mão, não no veto. |
| C7 | **Mão padrão** | A08 3:43: 50 do 50 = mão cheia | A15 1:49:54: "Dificilmente eu entro com mão cheia" | **Base meia mão; cheia só no setup A+** | Ele mesmo concilia: entra com ~50% "para ter manejo" e completa piramidando (A15 1:50:06). |
| C8 | **5 stops seguidos** | A06 1:37:52: "não existe esse número mágico" | A06 2:28:46: cinco stops → "vai com meio" | **B como regra mecânica**, A como alerta | B foi dita como exemplo de "regra" do trade system. A fala de A é sobre zerar a conta, não sobre reduzir. |
| C9 | **Topo anterior: alvo ou não?** | A16 0:26:43: 1º alvo do triângulo = topo | A20 2:40:56: em tendência não se põe alvo no topo | **Topo = ponto de proteger (0×0), não de sair** | A própria A16 diz "Pegou o triângulo, protegeu" (0:27:08). A A20 explica: observa e sai só se "voltar na cara". |
| C10 | **Triângulo antes do último terço** | A16 0:09:42: "pode levar a falsos rompimentos" | DTE, A16 0:56:55: entra "um pouquinho mais cedo" | **Filtro de qualidade, não veto** | A regra lida é genérica e o exemplo aceito mostra tolerância. Antes do último terço: meia mão. |
| C11 | **Índice como filtro** | A28b 10:47–14:05: lê SPX/NDX antes da semana | A05 2:54:15: correlação só entre índices, para mudança de tendência | **Índice = alerta/viés, nunca veto mecânico** | Na A28b ele lê o índice e conclui "não precisa se assustar". Ele não usa o índice para barrar ação. |
| C12 | **Médias a favor** | A27 2:32:15: "médias guias 50 por baixo" | A10 2:06:57: "Vai ter média contra" | **Depende da figura** | Caixinha de continuação: 50 por baixo. LTB de reversão: aceita média contra. |
| C13 | **Gap a favor no meio do trade** | A05 3:55:05: sai se perder o gap | A05 3:55:24 e A28b 34:23: stop fora do gap / perdeu a 1ª fronteira, sai | **Uma por setup**: sem adição, stop na 1ª fronteira; com adição, stop fora do gap | Ele apresenta as duas como opções e usa a 2ª quando piramida. |
| C14 | **Bandeira: zigue-zague no mastro** | A24 3:01:15: "não pode ter zigue-zague" | A23 3:09:48: "Aqui até tem zigzague" | **Mastro sem fundo intermediário no ZigZag de 1 ATR** | Tolera ruído pequeno, não pivô. |

---

## 13. CHECKLIST FINAL DO SCREENER (ordem de aplicação)

Tipos:
- **L** = filtro de lista
- **C** = contexto
- **F** = figura
- **A** = armando (qualidade)
- **G** = gatilho
- **V** = veto
- **S** = stop
- **M** = mão
- **T** = alvo/condução
- **K** = conta

| # | Tipo | Verificação (regra mensurável) | Fonte | Painel: passa | Painel: falha |
|---|---|---|---|---|---|
| 1 | L | Ticker no S&P 500, ou na lista fixa de commodities/índices: ouro, petróleo, **um** entre Nasdaq e S&P, Dow. ETFs de setor permitidos. | [R] A22 0:03:39; A13 1:19:10 | "No universo" | "Fora do universo do Rudá" |
| 2 | L | Preço ≥ US$ 10 (só ações). | [R] A26 1:33:21 | "Preço ≥ $10" | "Penny stock (< $10) — Rudá não opera" |
| 3 | L | Liquidez: volume médio de 20 d × 5 ≥ 1.000.000. É o filtro do aluno (A23 0:26:48), que Rudá não contestou; a ideia de liquidez é dele (A20 1:01:18). | [I] (rebaixado; base [R] A20 1:01:18) | "Líquido" | "Pouco volume — sem 'ser humano lá dentro'" |
| 4 | L | Não é GOOG/GOOGL (lista negra manual de ativos sem estrutura). | [R] A16 1:40:07 | — | "Ativo que o Rudá não opera (sem estrutura)" |
| 5 | L | **Scanner:** OBV(hoje) > máx. OBV dos 20 anteriores **e** fechamento(hoje) ≤ máx. dos fechamentos dos 20 anteriores, em algum dos últimos 10 pregões (janela [I]). | [R] A22 3:21:35; A23 0:25:49 + [I] janela | "OBV adiantado: dinheiro entrando antes do preço" | "OBV não rompeu antes do preço — fora da lista" |
| 6 | L | Triagem: último fundo do ZigZag (fechamentos, reversão 1 ATR) ≥ fundo anterior. | [R] A23 0:34:32 + [I] ZigZag | "Sem fundo mais baixo" | "Fundo mais baixo — estrutura de baixa" |
| 7 | L | Triagem: pavio médio (sup + inf) / range dos últimos 20 candles ≤ 0,5. | [R] A23 0:37:04 + [I] limite | "Candles limpos" | "Muito pavio — 'eu odeio'" |
| 8 | L | Triagem: sem gap de earnings < −2 × ATR nos últimos 20 pregões. | [R] A23 0:38:49 + [I] limite | "Sem porradão de earnings" | "Porradão de earnings recente" |
| 9 | L | Não "fura e volta": < 2 falsos rompimentos (fechou fora e voltou em ≤3 candles) em 60 pregões. | [R] A26 1:28:09 + [I] contagem | "Rompe e não volta" | "Ativo que fura e volta" |
| 10 | C | Uma posição por setor: nenhuma posição aberta no mesmo setor GICS. | [R] A27 3:20:20 | "Setor livre" | "Já tem posição no setor — seria 'um trade só'" |
| 11 | C | Carteira: < 4 posições abertas e < 10 entradas no mês. | [R] A06 1:45:07; A06 1:45:24 | "Cabe na carteira" | "Limite de posições/mês atingido" |
| 12 | C | ETF do setor: se rompeu esticado (V-esticado aplicado ao ETF) → **alerta** "esperar pullback do setor". Se rompeu limpo → bônus para a ação que "não foi ainda". | [R] A27 3:13:52; A27 3:15:49 | "Setor rompendo; ação ainda não foi" | "Setor esticado — esperar pullback" (alerta) |
| 13 | C | Índice (SPX diário): alerta se ≥3 cruzamentos de fechamento sobre a EMA20 em 10 pregões. **Nunca veta.** | [R] A06 1:37:52 (fica fora quando confuso) + [I] medida | "Mercado legível" | "Mercado confuso — decisão sua (Rudá: 'Tô fora')" |
| 14 | C | Calendário: não é quinta à noite antes do payroll nem véspera de fim de semana prolongado. | [R] A28a 14:44; A05 1:18:07–1:18:13 | "Calendário livre" | "Véspera de payroll/feriado — não abrir" |
| 15 | F | Figura identificada e **uma só**: caixinha, caixona + caixinha interna, LTB + caixinha, triângulo ou bandeira. Se cabe em duas (pullback × caixinha), falha. | [R] A27 3:14:01 | "Figura: <tipo>" | "Figura ambígua — 'não gosto'" |
| 16 | F | Caixa traçada por corpos (máx./mín. de abertura/fechamento); LT por pavios. | [R] A20 2:49:43; A20 2:51:17 | "Traçado por fechamento" | "Sem linha horizontal por fechamento — não é caixa" |
| 17 | F | Caixinha: ≥3 candles com corpos dentro da faixa **e** altura ≤ 2 × ATR(14) (travessia em 1–2 candles). | [R] A09 26:20; A27 2:34:31 + [I] 2×ATR | "Caixinha de N candles" | "Faixa larga demais — é caixona, não gatilho" |
| 18 | F | Caixona: altura ≥ 5 × ATR(14) (amplitude típica ~20%); caixinha-gatilho dentro, no 50% ou no 75% ("50 do 50"). | [R] A10 0:17:58; A27 2:35:52 + [I] 5×ATR | "Caixinha no 50 do 50 da caixona" | "Caixinha no miolo — purgatório" |
| 19 | F | Estrutura: existe pivô (fundo mais alto) dentro da figura. | [R] A08 2:34:57 | "Tem estrutura" | "Sem estrutura — deixa romper e pega o pullback" |
| 20 | F | Não é a 1ª caixinha depois do fundo da perna (não há outra caixinha entre o fundo e esta). | [R] A14 0:25:33 | "Não é a 1ª caixinha do fundo" | "1ª caixinha vinda do fundo — não pega" |
| 21 | F | LTB (se houver): começa no 1º ou 2º topo da perna, ≥2 toques por máxima. | [R] A09 4:01:10 | "LTB válida" | "LTB mal ancorada" |
| 22 | F | Triângulo: inclinações simétricas (±30%, [I]) no simétrico; rompimento com posição ≥ 0,67 do caminho até o vértice. | [R] A16 0:18:09; A16 0:09:54 + [I] tolerâncias | "Triângulo no último terço" | "Assimétrico/rompimento cedo — meia mão ou fora" |
| 23 | F | Bandeira: mastro sem pivô; retração ≤ 38,2% do mastro; não está em topo histórico. | [R] A23 3:03:13; A23 3:03:59; A15 0:38:33 | "Bandeira ≤ 38%" | "Retração > 38% — não é bandeira" |
| 24 | A | OBV adiantado: o OBV rompeu o último topo **antes** do preço (= item 5 no dia ou nos dias anteriores). | [R] A09 1:10:54; A22 0:16:58 | "Advanced breakout" | "OBV junto/atrás do preço — meia mão" |
| 25 | A | Volume da figura < média dos 50 pregões anteriores (secando); volume do rompimento > média de 20. | [R] A12 46:30; A16 0:20:55 + [I] médias | "Volume secou e voltou" | "Volume sem padrão — demora mais a andar" |
| 26 | A | Médias: EMA5 > EMA10 > EMA20 e SMA50 abaixo da base (ou do 50%) da caixa, com inclinação ≥ 0. Na reversão por LTB, aceita média contra. | [R] A12 48:14; A27 2:32:15; A10 2:06:57 + [I] ordem | "Médias guia alinhadas, 50 por baixo" | "Médias desalinhadas — meia mão" |
| 27 | A | Volatilidade caindo: ATR(5) < ATR(20) na véspera do rompimento. | [R] A16 2:12:15 + [I] medida | "Volatilidade apertando" | "Volatilidade não comprimiu" |
| 28 | A | Pivô de pré-rompimento: itens 19 + 18 (segurou no 50/75%) + 24 + 25 (pico de volume) + 26 **todos** verdadeiros. | [R] A12 48:39 | "Pivô de pré-rompimento — 'foto tatuada'" | (sem mensagem; só não é A+) |
| 29 | G | **Ação:** fechamento (preço às 15:55 NY, confirmado no fechamento oficial) > topo da caixa / LTB / faixa. **Sem gap (commodity/índice):** máxima > topo, entrada por stop na superação. | [R] A05 3:39:23; A08 2:39:03; A23 2:06:18 | "Rompeu por fechamento" / "Superou a máxima" | "Não fechou fora — sem gatilho" |
| 30 | G | Candle de rompimento: corpo ≥ 50% do range e fechamento no terço superior (não é híbrido). | [R] A16 0:26:03; A12 1:09:26 + [I] 50% | "Candle cheio" | "Candle híbrido — não é de decisão" |
| 31 | G | Abertura do candle de rompimento ≤ linha (não "abriu fora e fechou dentro"); fechamento > linha por mais que "no centavo" (≥ 1 tick). | [R] A16 2:11:08; A28c 1:46:07 | "Rompimento sem dúvida" | "Abriu fora/fechou dentro ou no centavo" |
| 32 | G | Média no candle: mínima ≤ EMA5 ≤ máxima no candle de rompimento. | [R] A06 33:48 | "EMA5 dentro do candle" | "Candle sem média — esperar pullback" |
| 33 | V | Esticado: fechamento ≤ 1,10 × SMA50. | [R] A14 0:29:17; A27 2:33:20 | "Não esticado (< 10% da 50)" | "Esticado > 10% da 50 — 'não opera'" |
| 34 | V | Não cansado: < 5 fechamentos de alta consecutivos antes do candle de rompimento. | [R] A11 0:59:14 + [I] contagem | "Rompimento descansado" | "Rompimento cansado — o pullback é regra" |
| 35 | V | Não foi direto do 50 do 50 ao rompimento: há ≥1 fundo no ZigZag entre o toque no 75% e o rompimento. | [R] A12 1:06:32 + [I] medida | "Montou pivô antes" | "Foi direto do 50 do 50 — 'eu não pego'" |
| 36 | V | Earnings: próximo earnings > 2 pregões à frente. | [R] A05 2:37:19; A05 2:35:45 | "Sem earnings próximos" | "Earnings em ≤ 2 dias — não monta posição" |
| 37 | V | Espaço gráfico: (próxima trava − entrada) ≥ 1 × (entrada − stop de pânico). Travas: topo anterior por fechamento, SMA200/400 diária, 20 semanal, 10/20 mensal, número redondo. | [R] A08 4:23:42; A06 36:42; A21 0:57:51 | "Espaço ≥ 1R até <trava>" | "Sem espaço gráfico até <trava>" |
| 38 | V | OBV não está contra: OBV de hoje ≥ OBV de 5 pregões atrás e sem fundo mais baixo no OBV durante a figura. | [R] A28c 46:35; A28b 42:44 + [I] medida | "Dinheiro a favor" | "OBV contra — 'não opere contra o dinheiro'" |
| 39 | V | Volatilidade não insana: range do candle de rompimento ≤ 3 × ATR(14). | [R] A20 2:33:54 + [I] 3×ATR | "Volatilidade normal" | "Volatilidade insana — 'eu não pego'" |
| 40 | V | Entrada fora do purgatório: preço de entrada não está dentro de uma faixa de topos antigos sem linha única (≥2 topos por fechamento com diferença > 1 ATR na mesma região). | [R] A12 59:56 + [I] medida | "Fora do purgatório" | "Rompimento dentro do purgatório" |
| 41 | V | Execução: se a abertura seguinte ficou acima do preço planejado (ordem perdida), cancela. Se abriu ≥ 1º alvo/trava, cancela. | [R] A23 0:42:14; A28c 59:26 | — | "Abriu com gap acima — 'esquece, perdi'" |
| 42 | V | Não falhou em cima recentemente (rompimento para cima com fechamento de volta em ≤3 candles nos últimos 20 pregões). | [R] A23 2:19:15 + [I] janela | — | "Falhou em cima — não pega o de baixo" |
| 43 | S | Stop de pânico = max(base + 50% da altura da caixinha; mínima do candle de ignição) − 0,1 × ATR. **Nunca** na outra ponta da caixa. | [R] A28a 8:02; A28a 8:12; A28a 8:19; A16 2:12:23 + [I] 0,1 ATR | "Pânico em <preço> (o mais curto)" | — |
| 44 | S | Stop de tela (alerta de saída no fechamento): fechamento < mínima do candle de entrada **ou** < 50% da caixinha. | [R] A05 3:39:37; A11 0:45:17 | "Sai se fechar abaixo de <preço>" | — |
| 45 | S | Stop longe: se (entrada − pânico) > 3 × ATR → **alerta**. Não alarga; reduz a quantidade. | [R] A18 1:37:01 + [I] 3×ATR | "Stop proporcional" | "Stop longe — provável caixona: reduzir mão ou esperar caixinha" |
| 46 | S | Gap contra: abriu abaixo do stop de pânico → zera na abertura. | [R] A08 3:00:13 | — | "Gap contra o stop — zerar na abertura" |
| 47 | M | Mão base = meia (1% de risco). **Mão cheia (2%)** só se 28 (pivô de pré-rompimento) for verdadeiro, ou 50 do 50 + 24 + 26. | [R] A08 3:43:31; A15 1:49:54; A09 3:47:17 | "Mão cheia (2%) — setup A+" | "Meia mão (1%)" |
| 48 | M | Rebaixa para meia mão se: 24 falhou (OBV não adiantado), 22 rompeu antes do último terço, IFR/MACD divergem do OBV, ou ≥2 travas até o alvo. | [R] A08 2:39:27; A22 3:29:56; A21 1:42:49 | — | "Meia mão: <motivo>" |
| 49 | M | Quantidade = (risco % × conta) / (entrada − stop de tela estimado). Se o risco até o pânico passar de 3%, reduz a quantidade. | [R] A18 1:30:59; A18 1:37:01 + [I] mapeamento | "Qtd = N (risco R$ X)" | "Risco de pânico > 3% — reduzido" |
| 50 | T | Sem trailing até o movimento começar. No 1:1 ou na 1ª trava → stop no zero. Gap a favor no dia seguinte → zero. | [R] A25 3:16:36; A23 0:41:23; A22 0:50:47 | "Stop no zero em <preço 1R>" | — |
| 51 | T | Trailing: fechamento < EMA5 → sai (depois de o movimento começar). | [R] A21 0:51:02; A25 3:12:00 | "Trailing pela EMA5" | "Fechou abaixo da 5 — sair" |
| 52 | T | Sair antes dos earnings (1–2 pregões antes). | [R] A11 0:48:34; A20 3:01:31; A22 1:03:09 | — | "Earnings amanhã — zerar" |
| 53 | T | Saídas por sinal (alerta para apertar/sair): distância à SMA20 ≥ 15% com volume > 2× (exaustão); IFR ≥ 80; estrela cadente + OBV perdendo fundo; OBV virou; 5 candles laterais sem romper; subiu reto até o alvo; gap de exaustão a favor. | [R] A05 3:56:09; A25 3:20:29; A25 3:26:14; A25 3:26:22; A08 44:29; A16 0:34:55; A17 0:59:54 + [I] 15% | — | "Sinal de saída: <qual>" |
| 54 | T | Piramidação: nova caixinha (≥3 candles) rompida por fechamento → +50% da mão, novo stop sob o candle de ignição, até 3 lotes, risco total ≤ inicial. Não adiciona na cara do alvo. | [R] A06 4:48:38; A08 35:30; A09 4:01:40 + [I] limites dos resumos | "Adição possível em <preço>" | "Na cara do alvo — não adiciona" |
| 55 | K | Após 5 stops seguidos → risco 0,5%. Curva > 1,1 × EMA5 da curva → meia mão. Drawdown ≥ 10% → alerta vermelho (0,5%). Drawdown ≥ 20% → só leitura. | [R] A06 2:28:46; A27 2:44:35; A18 28:15; A18 34:03 + [I] 1,1× e condições de volta | "Conta normal" | "Conta em <estado> — mão reduzida" |
| 56 | G/PB | **Saída de pullback** (lista paralela): fechamento > SMA50 em alta, IFR(14) 38–45, divergência oculta (preço com fundo mais alto, IFR com fundo mais baixo), gatilho = máxima + 0,01, stop = mínima, sem pânico, risco 1%, espaço ≥ 1R. | [R] A22 4:17:45; A22 4:47:18; A22 4:49:15; A22 4:49:30; A23 2:20:47; A09 3:47:17; A24 2:18:46 + [I] faixas | "Saída de pullback armada — ordem em <máx+0,01>" | "Sem tendência/IFR fora do 40/sem divergência" |

**Contagem do checklist** (depois da auto-revisão)
- **56 itens:** 9 L, 5 C, 9 F, 5 A, 4 G, 10 V, 4 S, 3 M, 5 T, 1 K, 1 PB.
- **29 itens só [R]:** a regra e o limite saem da fala dele.
- **26 itens [R] + [I]:** a regra é dele, mas o número ou a forma de medir é inferência. A parte [I] está indicada na coluna Fonte.
- **1 item só [I]:** o item 3 (liquidez), rebaixado na auto-revisão.

---

## Auto-revisão (confirmação por grep nas transcrições)

O verificador está em `/tmp/rg/v.py` e a lista conferida em `/tmp/rg/check13.txt`.

**Método**
- Para cada citação [R] da seção 13, o script procura a palavra-chave da fala nas linhas da transcrição a até ±60 s do tempo citado.
- Os casos que falharam ou casaram por palavra genérica foram lidos à mão no trecho.

**O que foi conferido**
- **Seção 13:** 55 itens trazem pelo menos uma citação [R], num total de **112 citações** (aula + tempo).
- **Seções 0–12:** **102 citações** adicionais.

**Resultado da seção 13**
- **111 de 112 citações confirmadas** pelo grep na primeira passada, dentro de ±60 s do tempo citado.
- **54 de 55 itens [R] confirmados.**

**Correções feitas na seção 13**
1. **Item 14 (A05 1:18:07):**
   - A busca falhou porque a frase está quebrada em duas linhas da legenda ("final de semana, final de semana" / "prolongado").
   - Confirmado à mão. O tempo foi corrigido para **A05 1:18:07–1:18:13**.
2. **Item 3 (liquidez, A23 0:26:48):** **rebaixado de [R] para [I]**.
   - A linha é do aluno Túlio, e não dá para atribuir ao Rudá o "Vale a pena" que vem colado nela.
   - A base [R] passou a ser a fala dele sobre liquidez (A20 1:01:18).
   - A seção 1.5 também foi rebaixada.
3. **Item 5 / seção 1.2 / C1 (scanner):** o texto foi corrigido depois de ler o código do `nb.ipynb`.
   - O notebook **não** exige preço e OBV juntos.
   - Ele grava as colunas `price_breakout` e `obv_breakout`, e as flags `REQUIRE_*_ABOVE_ALL_20` só definem a regra "maior que todos os 20".
   - O critério do Rudá (preço FALSO + OBV VERDADEIRO, A22 3:21:35) continua [R].
   - O erro está em quem exigir os dois VERDADEIROS.

**Conferidos à mão por terem casado com palavra genérica**
- **33b (A27 2:33:20):** a fala "rompimento esticado… a gente não opera" é do Rudá, respondendo ao aluno. Confirmado.
- **1a (A22 0:03:39):** confirmado.
- **50b (A23 0:41:23):** confirmado.
- **37c (A21 0:57:51–0:57:54):** confirmado.

**Seções 0–12: 101 de 102 confirmadas.**
- **3.2.4 (A25 3:10:42):** o texto é do **slide**, não da fala. Foi confirmado pelo print `prints/aula25_031042_MDT_slide.png` ("Entrada: Rompimento LTB com pivo dentro + suporte antigo + OBV subindo + divergência no MACD"; "Saída por fechamento abaixo da ema5"). A célula agora diz que é texto de slide.
- **10.11 (A18 1:56:41):** casou por "20". A leitura do trecho confirma "esses 10 que é 20%… volta para 50" (subir a mão ~20% e voltar se mexer com a cabeça).

**Limites desta revisão**
- O grep confirma que a fala existe perto do tempo. Ele não confirma que a interpretação esteja certa.
- A legenda automática tem erros, e em diálogos a atribuição de quem fala é inferida pelo contexto.
- Por isso as falas de aluno aprovadas pelo Rudá vêm marcadas como tal.
- Os limites [I] (múltiplos de ATR, janelas, 15%, 1,1×, etc.) **não** vêm das aulas. Devem ser calibrados no backtest sem alterar as regras [R].

**Scripts**
- `/tmp/rg/v.py`: verificador.
- `/tmp/rg/check13.txt`: citações da seção 13.
- `/tmp/rg/extra.txt`: citações das demais seções.
- Saída em `/tmp/rg/check13.out`.
