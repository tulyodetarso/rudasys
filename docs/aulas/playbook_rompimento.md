# Playbook do ROMPIMENTO — o que o Rudá faz do começo ao fim (ações, diário)

Objetivo: listar tudo o que o Rudá faz num trade de rompimento (caixa/caixinha, LTB, triângulo), para achar o que o robô não faz.

**Fontes**
- Transcrições `transcricao_aula*.txt` (A05–A28c; não há A07 nem A19).
- Resumos `replays_aulas_*.md` e `regras_setups.md`.
- `rudasys-repo/motor/universo/replays_ruda.csv` (276 linhas).

**Legenda**
- **[R]** = dito por ele, com aula (A12 = Aula 12) e tempo da transcrição. A citação curta vem da legenda automática, que tem erros.
- **[I]** = inferência minha.
- "(resumo)" = o tempo vem dos resumos, conferidos por amostra nas transcrições.

---

## 0. A forma do trade que ele mais repete

- **[R]** A configuração favorita é LT + caixinha embaixo. "Existe um que eu gosto, a linha de tendência com uma caixinha embaixo" (A10 2:38:00).
  - O preço se afasta da LTB, corrige lateralmente até ela e monta caixinha. As médias rápidas ficam flat. Ele compra o rompimento da caixinha pequena (A10 2:38:17–2:39:10).
  - Variante: "ou rompe a caixinha e tem a LT, ou rompe a LT e tem a caixinha" (A15 0:51:41, resumo).
- **[R]** Checklist do slide da MDT (A25 3:10:42): "Rompimento LTB com pivô dentro + suporte antigo + OBV subindo + divergência no MACD". Saída: "por fechamento abaixo da ema5".
- **[R]** "Pivô de pré-rompimento", a "foto que você tem que ter tatuada" (A12 48:30). Itens:
  - estrutura dentro da caixa;
  - segurou no 50% / "50 do 50";
  - média grande embaixo (a 50);
  - médias curtas alinhadas;
  - volume crescente com pico;
  - OBV rompendo topo.
  - Com isso: "Rompeu entrada, stop… inegociável" (A12 48:42–48:49).
- **[I]** Nos trades de rompimento em ação que ele conta como reais ou faz em replay, a maioria **não** é "caixa no alto de tendência de alta com MM200 subindo". É **reversão ou retomada**:
  - LTB rompida em **área de suporte**: "Rompeu uma linha de tendência de baixa numa área de suporte. É chão." (A09 3:52:56);
  - 400/200 embaixo;
  - IFR saindo do 20 para o 40 (A25 3:15:23; 3:40:56).
  - Exemplos: NU (A09, A25), MDT (A10, A25), BBAS3 (A22), AAPL 2009 (A08), BA 2023 (A08), CRM (A10), NVDA (A14), AMZN (A15).
  - A exceção é a "caixa grande + 50 do 50 + pivô de pré-rompimento" (NVDA jan/2024 A12; PFE 2018 A08; BA 2023 A08), que se parece mais com o robô.

---

## 1. Seleção: como monta a lista, quanto opera, o que não opera

### 1.1 Lista e scanner
- **[R]** O scanner principal é o **OBV rompendo a máxima de 20 dias com o preço ainda não rompido**. "Qual ativo dessa lista tá com a OB rompendo a máxima dos últimos 20 dias?" (A22 0:03:47). "O OBV é um [ __ ] filtro para procurar ativo" (A22 0:04:57).
- **[R]** O universo é o S&P 500 filtrado por volume. O aluno Túlio usou ">1 milhão… por semana" e ficou com 430 símbolos (A23 0:26:48–0:26:57). O screener dá só candidatos. Depois vem "uma lista só com o que tá dando sinal" (A23 0:33:49), revisada **um por um, no olho**.
- **[R]** Motivos de descarte na triagem visual (A23 0:33–0:38, resumo):
  - "Esticado para [ __ ] Não me interessa" (A23 0:38:03);
  - pavios: "esses pavis aqui, mano, eu odeio" (A23 0:37:04);
  - porrada de earnings (0:38:49);
  - fundo mais baixo (0:34:32);
  - figura não pronta: "Tá quase lá. Mas não é para hoje" (0:37:46).
- **[R]** O gráfico vem primeiro e o OBV "para ir confirmando" (A23 0:33:03).
- **[R]** Também usa screener de **IFR na região de 38–42**, para pullback (A22 4:14:43–4:21:34).
- **[R]** Lista **por setor**: um ETF do setor mais "umas 20 ações do setor" (A27 3:12:22–3:12:34). Se o setor rompe, procura a ação "que não foi ainda" (A27 3:13:52). "Acha as 20 melhores de cada setor" (A27 3:17:21).
- **[R]** O papel que "fura e volta" sai da watchlist. Fica o ativo que "rompe e não volta" (A26 1:27–1:31, CSV/resumo).
- **[R]** Lista para a semana: na A28c (08/09/2025) os alunos trazem candidatos e ele aprova ou rejeita cada um (A28c, resumo).
- **[I]** Não há "força relativa contra o índice" como filtro. "Força relativa" nas aulas é sempre IFR. Não achei regra de ranking por momentum.

### 1.2 Quantos trades
- **[R]** Swing: "no máximo três ou quatro operações ao mesmo tempo" e "10 operações no mês, no máximo" (A06 1:45:07–1:45:24).
- **[R]** Limite de 4–5 posições simultâneas, porque o capital acaba (A08 47:55–50:54, resumo).
- **[R]** Nunca duas posições do mesmo setor: "no final acaba sendo um trade só" (A27 3:20:20).
- **[R]** No swing nunca tomou 10 stops seguidos: "no swing eu nunca vi… Quatro, talvez" (A06 1:45:35–1:45:45).

### 1.3 O que ele NÃO opera
- **[R]** Rompimento **esticado**:
  - "rompimento esticado, por exemplo, a gente não opera" (A27 2:33:20);
  - foi direto do 50 do 50 para o rompimento: "Eu não pego" (A12 1:06:24–1:06:32);
  - 5–6 candles seguidos antes, o "rompimento cansado": "O pullback é regra" (A11 0:59:14);
  - 10% acima da MM50 é "precipitado" (A14 0:29:17).
- **[R]** Sem estrutura: "O rompimento a gente opera quando tem estrutura… só pega o pullback" (A08 2:34:57, resumo).
- **[R]** A **primeira caixinha vinda do fundo**: "A primeira a gente não pegaria… veio do fundo" (A14 0:25:33–0:25:41).
- **[R]** Sem espaço gráfico até a próxima trava:
  - "Rompimento, a gente quer gráfico limpo" (A06 36:42);
  - "Primeiro alvo. Segundo alvo. Terceiro alvo. Você vai operar contra tudo isso" (A06 35:30);
  - mínimo de 1:1 para pôr no 0×0 (A08 4:23:42, resumo).
- **[R]** Earnings perto: "não se fica posicionado em earnings" (A05 2:35:45). Não monta posição 2 dias antes (A05 2:37:19).
- **[R]** OBV não confirma: "OBV, cadê?… Não vou pegar" (A28b 42:44). "Não opere contra o dinheiro" (A28c 46:01–46:41).
- **[R]** Figura ambígua: "isso daqui é um pullback ou já entrou na caixinha?… não gosto" (A27 3:14:01).
- **[R]** Volatilidade insana com médias alinhadas: "mas eu não pego" (A20 2:33:45–2:33:54).
- **[R]** Ativo abaixo de US$ 10 (A26 1:33:21, regras_setups). Ativo sem estrutura, como GOOG (A16 1:40:07).
- **[R]** Candle "híbrido", metade pavio: não é candle de decisão (A12 1:09:16, resumo). "Abriu fora e fechou dentro" não é rompimento (A16 2:11:08).

---

## 2. Contexto de mercado

- **[R]** A confirmação por índice é **só entre índices e só para mudança de tendência**: "Única e exclusivamente numa mudança de tendência" (A05 2:53:54). "A correlação é entre dois índices, não entre uma ação e um índice" (A05 2:54:15–2:54:21; a fala é sobre intraday).
- **[R]** Viés padrão: "Na dúvida… operar comprado no swing" (A05 1:37:17).
- **[R]** Leitura de índice antes da semana: SPX/NDX em topo, "Não perdeu o candle" de ignição, médias "bonitinhas". Conclusão: "realização de lucro", "não precisa se assustar" (A28b 10:47–14:05).
- **[R]** Mercado confuso = fica de fora, por leitura e não por número mágico: "Não… existe esse número mágico… Tô fora" (A06 1:37:43–1:38:07).
- **[R]** Se o diário está ilegível: "é porque não é para operar" (A05 1:48:51).
- **[R]** Eventos graves costumam cair no fim de semana, então atenção a feriados prolongados (A05 1:17:33–1:18:48). Não abrir posição na véspera do payroll (A28a 14:44).
- **[R]** Setor: ele lê o ETF do setor (XLV, XLE) como contexto e até como alternativa à ação (A27 3:12:46–3:13:08).
- **[R]** Reduz a mão quando os indicadores divergem: "OBV tá legal, mas IFR MCD tá estranho… baixa a mão… Mão variável" (A22 3:29:56).
- **[I]** Não achei regra do tipo "SPX abaixo da MM200 → não compra ações". O contexto é a estrutura (Dow) do próprio papel e do setor, não um filtro de índice mecânico.

---

## 3. Entrada

### 3.1 Momento
- **[R]** Ação (ativo com gap) entra **no fechamento**, 5 minutos antes. "Rompimento é no fechamento" (A05 3:39:23). "5 minutos antes de fechar o mercado" (A08 2:38:49; A12 52:31). HD: minutos antes do fechamento (A16 1:45:29).
- **[R]** Candle 2 h antes do fechamento não vale: "não pode ter opinião" (A20 2:37:14–2:37:31). Fechou só "no centavo" abaixo da linha = falta fechar fora (A28c 1:46:07).
- **[R]** Não antecipa: "Não adianta, não adiante operações. Espera o mercado mostrar" (A20 2:42:43–2:42:46). Exceções:
  - triângulo/caixa com estrutura, onde "dá para fazer meia posição e meia no rompimento" (A09 BNTX, resumo);
  - antecipação na caixona (50 do 50 = 75%) com mão menor (A27 2:35:52).
- **[R]** Perdeu a entrada no fechamento:
  - versão 1: se a abertura já está acionada, entra na abertura; se abre abaixo do stop, zera (A08 2:58:52–3:00:13, resumo);
  - versão 2 (contradição): se abre com gap acima da entrada, "Se a abertura for aqui, aí esquece. Perdi." (A23 0:42:06–0:42:14);
  - "Se perdeu a entrada, é melhor perder oportunidade do que dinheiro" (A23 0:03:54).

### 3.2 Confirmações exigidas no candle e no contexto
- **[R]** O candle rompe **fechando fora, cheio**: "Fechou um candle cheio, tomada de posição. Stop" (A16 0:26:03). "O rompimento não pode ter dúvida" (A16 1:17:10).
- **[R]** **Média no candle**: "tá com a cinco dentro… É assim que opera rompimento" (A06 33:48–34:08). "Tem média no candle?" (A15 0:52:10, resumo). Candle "sem média" = espera pullback (A08 2:37:51).
- **[R]** OBV: "o OBV tem que tá apontando para cima… autoriza" (A10 2:30:16, resumo). O ideal é o OBV romper **antes** ("advanced breakout", A22 0:16:28–0:16:58).
- **[R]** Volume: cai dentro da figura e explode no rompimento (A16 0:20:55–0:23:32). Rompimento sem volume "vai demorar mais para atingir alvos" (A05 3:09:40).
- **[R]** Médias: "Alinhamento das médias guias 50 por baixo" e a 50 "suportando 50%" (A27 2:32:15–2:32:25). O preço "costurou… segurou" uma média relevante = breakout próximo (A12 43:08–43:17).
- **[R]** Média contra não impede a virada de tendência: "Vai ter média contra" (A10 2:06:57, resumo). **[I]** Ou seja, ele **não** exige MM200 subindo.
- **[R]** Divergência só "ativa" depois de figura de reversão. O ponto de mudança é romper caixinha **e** LTB: "no momento que ele rompe com uma estrutura… você tá autorizado" (A22 0:46:33–0:48:41, resumo).
- **[R]** Triângulo: rompimento no último terço, volatilidade baixando (A16 0:09:47–0:10:57; 2:12:15).

### 3.3 Mão cheia x meia mão
- **[R]** "50% do 50%… é mão pesada, é mão cheia" (A08 3:43:24, resumo). "Caixinha com média alinhada" = mão cheia (A26 35:08, resumo).
- **[R]** OBV não rompe topo → "não é mão cheia… não entrou dinheiro" (A08 2:37:51). Meia mão ou 1% de risco (A08 21:39, resumo).
- **[R]** Rompimento sem volume e com OBV junto do preço: "Dá, mas não tá bom". Risco 1%, não 2% (A08 20:36–21:39, resumo).
- **[R]** Operação dentro da caixa = "mão pequena" (A06 36:14). No meio da lateral, "não opera pesado" (A05 2:05:06).
- **[R]** Risco-base: rompimento até 2%, saída de pullback 1% (A09 3:47:17; 3:38:07, resumo).

---

## 4. Stop inicial

- **[R]** **Stop de tela = fechamento abaixo do candle de entrada.** Ele não fica na tela: "Se fechar abaixo, falhou" (A05 3:39:34–3:39:37). Na tela fica só o **stop de pânico** (A05 3:39:42).
- **[R]** Pânico = um candle ou uma estrutura abaixo, "só para a violinada" (A20 2:44:19–2:46:21, resumo; A16 2:00:42–2:01:21). O stop de pânico existe "para um gap" (A08 54:43, resumo).
- **[R]** **Regra de Elder, adotada por ele**: "rompeu caixinha, stop no 50%. ou no candle de ignição, o que for mais curto" (A28a 8:02–8:12).
  - Motivo: "o candle que rompe uma caixinha… não é para voltar" (A28a 8:12).
  - **Proibido** pôr o stop na outra extremidade da caixinha: "stop lá no… na outra extremidade da caixinha" (A28a 8:19). Com isso, "Vai ter que pegar topo histórico para pagar três para um" (A28a 8:32), e o sistema "vai acertar muito mais… taxa de retorno pífia" (A28a 8:37).
- **[R]** Darvas punha o stop abaixo da caixa; Rudá põe "na mínima do candle" (A25 1:40:39–1:40:56, resumo).
- **[R]** "Não pode deixar o stop colado", "só dá um espacinho" (A16 2:00:42; 2:12:23). O stop "da cutucada", no lugar óbvio, é onde ele compra mais (A25 2:55:20; 3:46:56).
- **[R]** Stop de pânico em % da conta: normal 1–2%, pânico até 3% (A18 1:30:50–1:31:27).
- **[R]** Stop longe: não alarga. **Reduz a quantidade**, com mão fixa financeira: "às vezes… risco de 100, às vezes… de 300. Não funciona" (A18 1:36:52–1:37:15). Ou espera pullback ou estrutura (A28c, resumo).
- **[I]** Não achei recusa explícita por "stop longe demais" em ação diária. Com a regra do "mais curto", o stop nunca fica longe numa caixinha válida. Se fica, a figura é caixona (A27 2:34:31–2:34:45: "se de um a dois candles… é caixinha… cinco, seis candles… é caixona").

---

## 5. Condução

### 5.1 Zero a zero
- **[R]** No 1:1 ou na 1ª trava: "no 1:1… já meio que tenho que colocar o stop no zero" (A23 0:41:23). "1:1 ou 1º alvo → zero a zero" (A11, resumo).
- **[R]** No 1º alvo/trava: "Ou você zera ou você protege" (A08 34:24, resumo). "2:1 em área séria → apertar ou zerar" (A11 0:42:37, resumo).
- **[R]** Gap a favor no dia seguinte → stop no zero (A22 0:50:47; A25 3:17:16–3:17:32, resumo).
- **[R]** "Uma operação vitoriosa jamais… pode se tornar perdedora" (A20 2:30:37–2:32:29). Trade que pagou 3:1 não volta ao 0×0. Aceita devolver ~1/3 do ganho, não 2/3 (A08 1:40:08; A09 3:16–3:19, resumo).

### 5.2 Como sobe o stop
- **[R]** Sem trailing até o movimento começar: "Tem trailing stop? Não tem porque o movimento não começou." (A25 3:16:36).
- **[R]** O stop vai para baixo do candle que "não é para voltar": o de rompimento ou o que confirma o pivô (A24 2:54:55; A25 3:17:52–3:18:12, resumo).
- **[R]** **Não sobe o stop para o pivozinho que o preço vai testar.** Ali "eu tô pedindo para sair" (A05 3:45:26–3:45:51). O novo stop só vem quando a lateralização rompe por fechamento (A05 3:46:00–3:46:13).
- **[R]** Só existem dois stops: "ou aqui de stop ou aonde tá. Não existe nada no meio do caminho" (A08 41:55–42:40, resumo). Um defende a operação, o outro defende o ganho (A11 1:08:00–1:11:39, resumo).
- **[R]** Não põe stop em confluência (LT, média 5/10, Fibo 50): "Ali você vai adicionar" (A05 3:50:29–3:51:55).
- **[R]** Trailing objetivo = **fechamento abaixo da EMA5**: sai, ou traz o stop sob o candle (A21 0:51:02; A25 3:12:00–3:12:42).
  - Na MDT: "Perdeu a cinco… Posição encerrada. Três para um." (A25 3:20:53–3:21:21).
  - Ele admite que dá para sair no 1º fechamento mais baixo, "mas exige coerência" (A25 3:21:43, resumo).
- **[R]** Trailing estrutural (Dow): depois do zigue-zague, traz o stop até onde uma venda ativaria. "Fechou fora, você já pode trazer seu stop… para ativação da venda" (A27 2:23:20). Perder o canal: "mandatório você sair" (A27 2:23:48).
- **[R]** Gap a favor no meio do trade, duas opções (A05 3:55:05–3:55:24):
  - sair se perder o gap;
  - stop "para fora do gap" (a que ele usou, piramidando).

### 5.3 Parciais
- **[R]** **Não faz parcial**: "Trader não faz parcial. trader adiciona em posição" (A09 1:42:47).
  - Replay BNTX com a mesma entrada (A09 1:25–1:37, resumo): parcial 62; sem adição 97; com adição 160; scalp com 5% de risco 138. "A pior de todas… foi fazer parcial."
- **[R]** Exceção tolerada: "parcial por dentro". Divide o stop em dois, "deixa um no técnico e o outro vai apertando" (A06 5:01:46–5:02:19). Parcial cedo é "risco máximo e retorno mínimo" (A06 5:03:28). Também como técnica emocional: "Se precisar, corta na metade" (A20 2:51:35–2:54:55, resumo).

### 5.4 Piramidação
- **[R]** "Piramidação não é plus, faz parte do sistema operacional" (A06 4:46:15). "a piramidação é mandatório" (A06 4:48:38).
- **[R]** Cada adição é **nova entrada com novo stop técnico**: "você precisa de um novo ponto de stop técnico" (A06 4:48:51–4:48:59). Não adiciona se o novo stop fica no meio do caminho (A23 2:51:02–2:52:38, resumo).
- **[R]** Gatilhos de adição:
  - rompimento de nova caixinha ou pivô confirmado por fechamento: "enfiar mais um… dobro de mão e zero de risco" (A05 3:47:24–3:47:36);
  - superação de máxima com divergência oculta (A25 3:43:40);
  - candle rompendo resistência que "não é para voltar" (A25 3:45:40);
  - "Rompeu… compra mais" (A08 38:41; 2:45:13).
- **[R]** Tamanho:
  - +50% da mão (A08 35:07; A22 0:58:30);
  - lotes decrescentes, no máximo 3;
  - o risco da adição não passa do risco inicial;
  - os stops sobem até o risco zero ("quando eu dobrei a mão, o meu risco era zero", A06 15:07; A25 3:36:49–3:51:23, resumo).
- **[R]** Não adiciona:
  - em trade lento, sem volume ("ele tá lento… Volume baixo", A08 2:52, resumo);
  - perto do alvo ("na cara de alvo", A09 4:01:40);
  - com OBV que não rompe topo (A11 2:26:27, resumo).
- **[R]** Reentrada com ganho depois de zerar: "Eu vou abrir uma posição com 50% game… só arriscando gem" (A06 4:46:43–4:46:51).

### 5.5 Quanto tempo segura e o que o faz sair
- **[R]** Segura enquanto a tendência valer (Dow). "Conseguir ou não conseguir segurar um trade não é uma opção" (A06 4:34:13). "Em tendência… topos e fundos são rompidos", então não põe alvo no topo anterior (A20 2:40:17–2:41:04). Usa trailing "em 90% dos meus casos" (A06 1:09:47–1:09:55).
- **[R]** Sai antes, por sinal:
  - **Exaustão**: pico de volume, 17% de afastamento da 20 e "candle de exaustão" (A05 3:56:09–3:56:28). ~7% da 20 num rompimento: "eu zeraria aí" (A15 0:58:45–0:59:57).
  - **Longe da 5**: possível exaustão (A23 2:28:54, resumo). Stop colado longe da 5 seria acionado. Segura com fechamento abaixo do candle + pânico (A25 3:18:51–3:19:26, resumo).
  - **IFR 80**: "grande chance… de voltar na cara" (A25 3:19:29–3:20:45).
  - **Estrela cadente + OBV perdendo fundo**: "mandatório trazer o stop" (A25 3:25:52–3:26:41). Estrela cadente "no meio do nada" ele ignora (A25 3:47:17, resumo).
  - **Subiu reto**: sai no alvo, "se ele subir reto, cai fora" (A16 0:34:55). FFIV deu 5:1 em 8 dias (A16 1:31:13).
  - **Alvo batido rápido**: "O primeiro sinal… é o suficiente para eu cair fora" (A06 3:49:29–3:49:38).
  - **Lateralização**: "cinco candles. Ele não conseguiu romper. Aperta… já é saída" (A08 44:29, resumo). "Não afastou do topo… dois candles de dúvida. Cai fora" (A20 3:04:56).
  - **Gap**: gap de exaustão a favor = realizar (A17 0:59:45, resumo). Perdeu a 1ª fronteira do gap = sai (A28b 34:23).
  - **Earnings**: "Acabou técnica… Trade finalizado" (A22 1:03:09, BBAS3). "Não segura o earn" (A20 3:01:31). Zera 1–2 dias antes (A11 0:48:34, resumo).
    - Exceção: DIS, "porque já tava bem no game" (A17 0:55–0:58, resumo).
  - **Perda de estrutura**: perder LT de alta (A08 2:07:05, resumo) ou o canal (A27 2:23:48). OBV vira mesmo sem perder a 5: "Não perdeu a cinco. Não interessa. Virou." (A25 3:26:05–3:26:33, resumo).
  - **Volume falhando perto do topo**: "hora de dar uma apertada" (A22 1:00:15, resumo).
- **[R]** Depois do rompimento da LT, "em 80% dos casos… lateraliza" (A22 0:53:01). **[I]** Ele espera essa lateral sem sair. É aí que adiciona quando ela rompe.

---

## 6. Resultado esperado

- **[R]** Os dois tipos de sistema (texto lido e endossado, A06 3:50:23–3:50:29):
  - alto payoff: taxa de acerto "entre 20 e 40%" e payoff de "dois… três… cinco para um ou mais";
  - alta taxa de acerto: 70–90% de acerto e payoff abaixo de 1:1 (A06 3:41:00).
  - Ele escolhe o de alto payoff.
- **[R]** O rompimento no swing tem taxa de acerto **maior** que o day trade, por isso o risco de 2% (A06 1:43:41). A saída de pullback no intraday acerta "na casa dos 30%" (A24 2:16:23).
- **[R]** LT + caixinha "acerta muito menos do que caixinha, mas quando você pega… pega o movimento" (A10 2:39:58–2:40:10).
- **[R]** Quatro saídas possíveis: "loss pequeno", "Break even", "pequeno gain" e "grande game". "Apenas o quarto tipo de saída carrega o sistema nas costas" (A06 4:32:29–4:32:51). Sem ele: "eu sou médio… no break even" (A06 4:33:15).
- **[R]** Pareto: "80% das suas operações não vão mudar sua vida" (A06 4:33:40). "Pouquíssimas operações vão representar a maior parte do nosso resultado" (A25 0:06:41, fala de aluno aprovada). O padrão é "stop, game pequeno… porrada" (A05 4:03:30, resumo).
- **[R]** Tamanho dos ganhos grandes citados (ação, diário):

  | Trade | Resultado | Fonte |
  |---|---|---|
  | NU | 7:1 | A09 4:05 |
  | NU com piramidação | 12:1 | A25 3:49 |
  | BBAS3 | ~7,9R | A22 |
  | AAPL 2009 | 11:1 | A08 44:48 |
  | PFE | 11,5:1 | A08 |
  | BA | ~25:1 com adições | A08 4:27–4:31 |
  | HD | 11:1 | A16 |
  | LLY | ~10:1 | A16 |
  | BNTX | 14:1 | A09 |
  | AMD do aluno | 27:1 em 38 dias | A20 2:52 |

  - "Três para um é legal, mas é um trade para fazer 14 para um" (A09 1:43:20).
- **[R]** Simulação: com payoff 3:1 e 30% de acerto, a curva fica "enroscada antes de pegar tendência" (A27 2:53:01–2:53:10).
- **[I]** Duração dos vencedores (pelos exemplos):
  - FFIV: 8 dias;
  - BBAS3: ~13 pregões (14/01 → 31/01/2025);
  - BRK.B: 16 barras;
  - AAPL 2009: 36 barras;
  - BA 2023: ~42 candles;
  - NU: ~5–6 semanas;
  - CCL: ~2 meses;
  - INTC: 2 meses;
  - AMD do aluno: 38 dias.
  - Faixa típica: **2 a 9 semanas**. Bitcoin é diferente: "1, 2 candles, tchau" (A15 3:37–3:43).

---

## 7. Gestão da conta

- **[R]** Risco por trade: swing 2% (A06 1:43:28–1:45:00). "Mantenha esse stop entre 1 e 2%… podem ir até 3%" com o pânico (A18 1:30:50–1:31:27). Com capital grande o percentual cai (A18 1:37:33).
- **[R]** Mão fixa **financeira**, não em quantidade (A18 1:36:52).
- **[R]** Stops seguidos:
  - "cinco stops… Você não tá acertando, não vai com dois, você vai com meio" (A06 2:28:38–2:28:46);
  - também diz que não há "número mágico" e que lê o mercado (A06 1:37:43–1:38:07);
  - três stops seguidos no intraday = "tá dentro de uma consolidação… Espera" (A06 2:32:54, resumo).
- **[R]** Curva de capital com MME5 (A27 2:42:11–2:44:35):
  - "afastou da cinco. Você tem duas opções… vem buscar cinco ou você espera cinco";
  - "Aqui é hora de operar menor";
  - "Afastou da cinco, baixa a mão";
  - curva consolidando abaixo da 5 pode significar não operar (A27 2:58:10, resumo).
  - **[I]** Ou seja, ele reduz a mão também **depois de uma alta forte da curva**, não só no drawdown.
- **[R]** Drawdown (A18):
  - 10% = "alerta vermelho" (28:15);
  - 20% = "pedir ajuda" (34:03);
  - 50% = "na prática quebrado" (33:20).
  - "Uma caixinha. Nem que seja no tempo" para a curva voltar. Volta em V é rara (A28b 39:45–40:12).
- **[R]** Caixa x patrimônio: arriscar o lucro (caixa) e proteger o capital (A22 2:33:25–2:41:17, exemplo do aluno João, ~16 trades/mês).
- **[R]** Subir a mão 20% por vez e voltar se mexer com a cabeça (A18 1:56:41–1:56:58). O stop "não pode te machucar, senão ele tá errado" (A06 1:46:53–1:50:22, resumo).

---

## 8. Exemplos de rompimento (ação, diário) e como foram escolhidos

"Escolha":
- **D** = didático: o gráfico foi escolhido depois, por ele ou por aluno, sabendo o que aconteceu. Inclui o replay "candle a candle" de gráfico escolhido.
- **R** = trade real dele, contado depois.
- **V** = decisão ao vivo, sem saber o resultado.

| Ativo | Data do rompimento | Setup | Resultado | Escolha | Fonte |
|---|---|---|---|---|---|
| NVDA | abr/2024 | caixa, fechamento | 3:1 em 2 dias; ~8,5:1 | R/D | A05 3:36–3:43 |
| NVDA (replay) | abr/2024 | caixa + adições | conta +25% (risco 2%) | D | A05 3:43–3:56 |
| AAPL | mar/2009 | caixa + LTB + pivô, piramidado | 11:1 (~US$109 com risco de 10) | D | A08 30:59–56:10 |
| AAPL | mar/2009 | caixa sem volume, risco 1% | ~3:1 (18% em 36 barras) | D | A08 19:21–30:42 |
| CCL | ~09/out/2024 | caixinha + 1 adição | 7:1 | D | A08 2:33–2:56 |
| PFE | jul/2018 | 50 do 50, MA50, OBV forte | 11,5:1 (stopado 1x antes) | D | A08 3:19–3:33 |
| BA | nov/2023 | 50 do 50 + LTB, 1º pivô | ~25:1 com adições, ~42 candles | R | A08 4:27–4:31 |
| BNTX | abr/2021 | LT + caixa, OBV adiantado | 14:1; replay 62/97/160 | D | A09 1:08–1:43 |
| NU | ~08/jan/2025, 10,63 | LTB em suporte + caixinha | 7:1 (+US$143) | R | A09 3:48–4:06 |
| BRK.B | fim de jan/2024, ~376,6 | caixa / cup and handle | ~8:1, 9,8% em 22 dias | D | A09 4:34–5:11 |
| MDT | jan/2025 | LT + caixinha (favorita) | stop, depois ganho | R (Instagram) | A10 2:38 |
| CRM | mar–abr/2025 | LTB + OBV | 2 stops + 1 ganho que pagou os stops | D | A10 2:28–2:35 |
| AMD | out–dez/2022 | caixinha na área de interesse | stop, ganho, stop | D | A11 1:00–1:05 |
| NVDA | 08/jan/2024, 52,25 | pivô de pré-rompimento | "andou" (sem R) | D | A12 35:43–52:52 |
| KO | 01/fev/2024 | rompimento no "purgatório" | stop | D | A12 1:03 |
| SILVER | mar/2024 | 2ª caixinha, 10% acima da 50 | stop | D | A14 0:27 |
| NVDA | mai/2025, 117,05 | canal + caixinha | ganho (+56) | D | A14 1:11 |
| AMZN | out/2023, ~132,7 | LTB + 50% | risco 65 → +167, saída esticada a ~7% da 20 | D | A15 0:52 |
| HD (triâng.) | 14/out/2021, ~312 | ascendente + OBV | 11:1 (alvo 100%) | D | A16 1:42–1:47 |
| FFIV (triâng.) | 19/set/2024, ~205 | ascendente | 5:1 em 8 dias | D | A16 1:26–1:31 |
| LLY (triâng.) | 05/jan/2024, 586 | simétrico + adição | ~10:1 antes do earnings | D | A16 2:10–2:18 |
| IBM (triâng.) | jul/2024, ~171 | ascendente | stop, depois reentrada | D | A16 1:57 |
| DIS | 07/nov/2024 | LTB + OBV | 4:1 (segurou o earnings) | R | A17 0:55–0:58 |
| BBAS3 | 14/jan/2025, 23,64 | caixinha + LTB + 400 | ~7,9R, saída antes do earnings | D | A22 0:15–1:08 |
| COO | ago/2025 | LT / pivô | sem resultado | V | A23 0:39–0:42 |
| MDT | 21/jan/2025, 81,35 | caixinha + LTB, saída pela EMA5 | 3:1; com recompra ~6:1 | D | A25 3:10–3:26 |
| NU | 09/jan/2025, 10,97 | caixinha + LTB, 3 adições | 12:1 (7:1 no preço) | D | A25 3:39–3:49 |
| MDLZ (aluno) | jul/2025 | caixinha | −1,5R (gap sem liquidez) | R (aluno) | A20 2:57 |
| SOXS? (aluno) | ago/2025 | caixinha + LT, stop na outra ponta | ~0×0 | R (aluno, exemplo negativo) | A28a 20:42 |
| Lista de 08/09/2025 (KO, SY, CLX…) | set/2025 | vários | pendente / sem desfecho | V | A28c |

- **[I]** Quase todos os vencedores grandes são **D**: o gráfico foi trazido porque deu certo. Os poucos trades **R** que ele mostra também são escolhidos (NU, BA, DIS).
- **[I]** As únicas decisões realmente **V** (COO, lista de 08/09/2025) não têm resultado no material.
- **[I]** Os replays D incluem stops (CRM, AMD, KO, SILVER, IBM), mas a amostra continua viciada para o lado vencedor. Por isso o "resultado muito melhor" do Rudá **não é medida estatística**. É um conjunto de exemplos ilustrativos.

---

## 9. O que o Rudá faz × o que o robô faz hoje

| Tema | Rudá | Robô hoje | Diferença |
|---|---|---|---|
| Universo/seleção | Screener de OBV rompendo a máx. de 20 dias antes do preço; triagem visual um a um; listas por setor; tira papéis que "furam e voltam" | S&P 500 inteiro, sem lista | **Grande**: o OBV adiantado é o filtro de entrada da lista, não só um veto |
| Quantidade | 3–4 posições, ≤10 trades/mês, 1 por setor | até 5 posições, 1 por setor | Pequena |
| Tipo de figura | Favorita: LTB + caixinha em área de suporte, IFR 20→40, 400/200 embaixo (reversão/retomada); ou caixa grande com pivô de pré-rompimento no 50 do 50 e MA50 apoiando | Retângulo por corpos com caixinha no alto, MM200 subindo | **Grande**: o robô opera só uma parte do que ele opera e exige MM200 subindo, que ele não exige ("Vai ter média contra") |
| Caixinha válida | 2–3+ candles parados, atravessada em 1–2 candles; com estrutura (pivô dentro); não a 1ª vinda do fundo | caixinha no alto (critério do robô) | Média: conferir a largura relativa e a 1ª caixinha |
| Contexto de índice | Não filtra ação pelo índice; lê estrutura do papel/setor; fica fora se o mercado está confuso | Nenhum | Pequena/média (é discricionário) |
| Esticado | Não pega (direto do 50 do 50, 5–6 candles seguidos, >10% da MM50, ~7% da 20) | Veto de esticado | Ok, conferir os limiares |
| Earnings | Não entra perto; **sai 1–2 dias antes** durante o trade | Veto na entrada | Média: o robô provavelmente atravessa earnings em até 60 pregões |
| Espaço | ≥1:1 até a trava para pôr no 0×0; "gráfico limpo" | ≥1,5R até o topo anterior | Ok |
| Entrada | Fechamento, 5 min antes; candle cheio com a 5 dentro; volume/OBV | Fechamento do rompimento; vetos sem média/OBV | Ok |
| Tamanho da mão | Mão cheia (50 do 50, médias alinhadas, OBV adiantado) x meia mão (OBV sem romper, sem volume) | Fixo | Média |
| Stop inicial | Tela = fechamento abaixo do candle de ignição; pânico 1 candle/estrutura abaixo ou 50% da caixinha, **o mais curto**; **proíbe** a outra ponta da caixinha | Pânico no fundo da caixinha | **Grande**: o R do robô é maior. Com o mesmo alvo em preço, o payoff em R cai (é o "taxa de retorno pífia" da A28a 8:37) |
| Zero a zero | No 1:1 ou na 1ª trava, com estrutura; gap a favor | 0×0 em 1R | Ok (com o R dele, o 1R chega mais cedo) |
| Alvo | Sem alvo fixo em tendência; trailing em 90% dos casos; alvo só se "subiu reto" / OCO | 100% da altura da caixa (modo A) | **Grande** no modo A: corta a cauda direita (Pareto) |
| Trailing | Sem trailing até o movimento começar; stop sob o candle que "não volta" e sob o pivô depois que a lateral rompe; EMA5 por fechamento; não sobe para o pivozinho a ser testado | EMA5 por fechamento (modo B) | Média: falta o trailing estrutural e a fase "sem trailing" |
| Saídas por sinal | Exaustão (17% da 20, pico de volume), IFR 80, estrela cadente + OBV, 5 candles laterais, gap de exaustão, perda da 1ª fronteira de gap, OBV virando | Só EMA5 / alvo / 60 pregões | Média (podem cortar ou proteger ganho) |
| Parciais | Não faz ("Trader adiciona em posição") | Não faz | Igual |
| Piramidação | **Mandatória**: +50% da mão em nova caixinha/pivô, lotes decrescentes, até 3, novo stop técnico, risco total ≤ inicial, stops até o zero | Nenhuma | **Muito grande**: NU 7:1 → 12:1; BNTX 97 → 160; BA ~25:1 "com as adições" |
| Reentrada | "Te tirou, pega de novo" com novo gatilho e novo stop; reabre com o ganho depois de zerar | Não descrita | Média |
| Horizonte | Enquanto a tendência valer (2–9 semanas nos exemplos; BA ~42 candles) | Máx. 60 pregões | Pequena |
| Gestão da conta | 1–2% (pânico ≤3%); 5 stops → 0,5%; curva com MME5 (longe da 5 → baixa a mão); DD 10/20% | Fixo | Média |
| Evidência | Exemplos escolhidos depois (viés de seleção) | Backtest 2007–2026 | O "resultado muito melhor" não é estatística |
