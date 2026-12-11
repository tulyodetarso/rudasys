# Replays e regras — Aula 27 e Aula 28 (Parte I) (Turma 04, Rudá Alves)

Fontes: transcrições automáticas completas do YouTube, extraídas em 11/12/2026 pelo painel novo (`transcript-segment-view-model`):
- `/home/claude/aulas/transcricao_aula27.txt` (1.820 segmentos, 162.419 caracteres, 0:02–3:42:54), https://youtu.be/SVFmnPP_yZQ
- `/home/claude/aulas/transcricao_aula28a.txt` (243 segmentos, 21.526 caracteres, 0:02–30:06), https://youtu.be/K-4c9HOxJCg

**Aviso sobre o conteúdo.** As duas aulas quase não têm replay de gráfico.
- A **Aula 27** é uma "miscelânea" (nome dado pelo próprio Rudá, 3:22:51). Trata de corretoras e CFD x ação x futuros, ETFs alavancados, dimensionamento pelo valor do stop, revisão do trade system do Vinícius, diário de trade com curva de performance e watchlists por setor.
- A **Aula 28 Parte I** tem 30 minutos: psicologia/humildade e, a partir de 20:00, os trades do Vinícius.
- Não há prints nem preços lidos na tela. Preços só aparecem quando ditos na fala, e quase sempre em exemplos didáticos de cálculo de margem, não em decisões. **Nenhuma data de candle é dita.** Os tickers vêm da legenda, que erra ("MD" = AMD, "Ibu/Wibu" = Webull, "TIC 1000/TICM" = Tickmill).

Convenções: citações com menos de 15 palavras, tempo no formato h:mm:ss da transcrição.

---

## AULA 27 — Corretoras, ETF alavancado, risco, trade system e diário (https://youtu.be/SVFmnPP_yZQ)

### A27-1 · 0:08:45–0:09:25 · ativo não nomeado (conta Webull) · 1D · Rudá · erro de execução (compra)
- Rudá conta um trade da conta nova: "adicionei o stop loss no meio do caminho" (9:08). A ordem fechou na abertura do dia seguinte, sem gap.
- Decisão: "Aí peguei de novo… Peguei no mesmo lugar" (9:19–9:25). É o mesmo padrão de reentrada das aulas 23/24 ("te tirou, pega de novo").
- Lição implícita: o stop posto no meio do caminho (sem referência técnica) é o que tira. Isso bate com A24-4 (INTC): "No meio do caminho não tem."

### A27-2 · 0:13:02–0:23:13 e 0:39:29–0:41:19 · VOO x SPXL; AMD ação x CFD · 1D · Rudá · exemplo didático de sizing (não é trade)
- O stop é sempre traçado pelo candle: "comprar a máxima… a mínima dele tá em 591" (17:14–17:31; máxima 595,55, stop 591,25). No AMD: "comprar o topo e stop no fundo" (39:29).
- O ponto da aula: o ETF 3x tem o mesmo risco em dólar com menos margem e "te possibilita abrir mais operações, mantendo o mesmo risco" (15:55). O stop é o mesmo; o que muda é o capital preso.
- **Não usar como exemplo de figura.** O candle foi escolhido "por qualquer motivo" (32:02).

### A27-3 · 1:13:52–1:19:50 · NDX/MNQ · 60min/15min/3min · Rudá · montagem da tela (método intraday)
- 60min é a "tela de divergência" (IFR, MACD, OBV, volume). Ele usa o gráfico do **NDX sem overnight** (9:30–16h NY) para operar o futuro (1:14:14–1:14:55).
- O 15min fica em tela cheia para ver S/R de ~5 dias. O 3min serve "só para colocar ordem" (1:15:30). A decisão sai do 3 ou do 15 (1:19:37). O 60 serve só para a área: "Eu só quero ver a área de suporte resistência no 60" (1:16:16).
- "Eu não preciso ver candle… Eu preciso ver trava" (1:15:48).

### A27-4 · 1:30:02–1:30:50 e 1:33:17–1:37:51 · índice (CFD) e MNQ · 1D/15min · Rudá · tamanho de stop "normal"
- **Referência de stop longe/curto no Nasdaq intraday:** "abaixo de 150 é barato, acima de 150 tá caro" (1:02:06). Um candle de 15min no NASDAQ dá cerca de US$ 150 de stop por contrato, ou 75 pontos no micro (1:34:29–1:34:35). "A mão mínima de um 15 minutos varia entre 80 a 150" (1:33:17).
- O tamanho vem do stop: "eu meço quanto que me custa o stop" (1:37:23). O número de contratos sai depois.
- Gerenciamento: 1% por dia, dividido em pelo menos duas operações, ou seja, 0,5% por trade (1:38:22–1:39:22).

### A27-5 · 1:41:44–1:42:53 · (orientação) · Rudá · fase de "girar"
- No começo é para operar muito, inclusive "para colocar aquele stop onde é para não colocar" e tomar violinada, porque "As regras elas só vão vir na prática" (1:42:03–1:42:53).
- Isso é coerente com a ideia de que a regra de stop de cada um se calibra no diário (ver A27-9).

### A27-6 · 1:45:34–1:46:12 · ações EUA (Webull) · Rudá/Vinícius · tipo de ordem de stop
- Dependendo do tipo de ordem, o stop "vai te stopar no overnight" (1:45:42–1:45:49). Daí a pergunta de quem foi stopado: "O preço nunca passou por aqui, no overnight passou" (1:46:07).
- Regra operacional: conferir se o stop vale só no pregão regular. Ele usa o gráfico sem overnight (A27-3), então o stop também deveria valer só no horário regular.

### A27-7 · 2:07:49–2:08:16 · ABNB (legenda "Airbnb"; outro ativo "how", provavelmente HOOD, não confirmado) · 1D · Rudá · posição aberta (compra)
- "meu stop tá aqui embaixo. Eu não sei calcular quanto que eu vou perder" (2:07:58). Ele diz que a plataforma é ruim para isso e que é melhor medir no TradingView.
- A fala não dá figura nem preço. Serve só como registro de posição aberta.

### A27-8 · 2:19:06–2:23:58 · AMD · 1D · Vinícius/Rudá · teoria de Dow: distribuição; onde mover o stop (compra em andamento)
- Contexto: Vinícius está comprado em AMD há cerca de 38 dias (35:39). Rudá pede para "volta no gráfico da MD" e desenhar as fases.
- O que ele via ANTES: queda = distribuição, subida = acumulação. A consolidação atual "pode ter sido oferta pública" e o que vem "pode ser uma fase de distribuição" (2:20:05–2:22:27). Topo forte: "ele parou uma, duas vezes" (2:22:00), com OCO e "Pullback profundo" (2:22:15).
- Correção de leitura: "Ele não é, ele era. Ninguém sabe se o próximo topo é aqui" (2:21:50). Compra-se topo, "mas não topo de topo" (2:21:13).
- **Onde vai o stop e por quê** (2:22:57–2:23:58):
  - "até aqui tá tendência de alta. Agora ele já fez zigue-zague" (2:22:57). "se perder aqui, aqui ativa a venda" (2:23:09).
  - "Fechou fora, você já pode trazer seu stop para cá, para ativação da venda." (2:23:20). "Você não precisa tomar stop cheio se… ativar uma venda antes." (2:23:25)
  - Se perder o canal: "é mandatório você sair aqui é o seu último ponto" (2:23:48).
- Decisão: segurar, com o stop subindo até o ponto onde uma venda seria ativada. Resultado: não informado (posição aberta).

### A27-9 · 2:31:46–2:36:01 · revisão do trade system do Vinícius · Rudá · definição de caixinha x caixona (TEORIA CENTRAL)
- Vinícius descreve o setup "rompimento de caixinha": mercado lateral no diário, "base 50%, topo 50% ou rompimento", OBV e média acompanhando (2:30:52–2:32:02).
- Rudá pede especificidade: "Alinhamento das médias guias 50 por baixo" (2:32:15). Tomada de posição com a "média de 50… suportando 50%" (2:32:25).
- **Rompimento esticado não se opera**: "rompimento esticado, por exemplo, a gente não opera" (2:33:20). A gente "torce para que rompa e depois dá o back" (2:33:29).
- **Caixinha x caixona** (2:33:36–2:34:45):
  - "cuidado com o termo, porque caixinha… eu vejo que andou assim" (2:33:36–2:33:50).
  - "se de um a dois candles você já chega na… resistência suporte, é caixinha" (2:34:25–2:34:31). "É quantidade de candle." (2:34:31)
  - "Agora você precisa de cinco, seis candles para chegar no topo… é caixona." (2:34:31–2:34:45). Também chamada de "box… uma grande consolidação" (2:34:00).
- Notação aceita no trade system: "o segundo pullback no 50 do 50", ou seja, 75% (2:35:52–2:36:01).

### A27-10 · 2:38:13–2:46:41 · curva de performance do próprio Rudá (diário com média de 5) · Rudá · gestão de mão
- No diário, o gráfico do somatório recebe uma média de 5: "Afastou da cinco, baixa a mão." (2:44:35). Abaixo da 5, "consolidar pro lado pode ser… não operar" (2:58:10).
- Há só quatro saídas: "prejuízo pequeno", "0 a 0", "gain pequeno" e "o grande game". "O que não pode acontecer é a grande perda" (2:45:15–2:45:53).
- Exemplo de descrição técnica no diário: "caixinha três dias mais pivô depois de rompimento de LTB" (2:51:03). Esse é o vocabulário que ele espera nos registros.

### A27-11 · 2:52:42–2:57:45 · simulação cara-ou-coroa · Rudá · "curva de saída"
- Com payoff de 3:1 e 30% de acerto, a curva "enroscada antes de pegar tendência. Dificilmente sai de primeira" (2:53:01–2:53:10). Com 1:1 e 50%, "Perdeu tempo" (2:56:11). Com risco alto (5–30% por trade) a conta quebra.

### A27-12 · 3:02:29–3:06:42 · diário por figura · Rudá · calibrar stop por estatística
- Classificar no diário por figura: "caixinha, caixona, eh, cunha" (3:02:43). Se uma figura dá resultado ruim, pergunte-se: "Será que se eu tivesse deixado no fundo do pivô teria sido melhor?" e "se eu tivesse esperado o pullback?" (3:03:27–3:03:35).
- Descobertas dele pelo diário: a reversão do Nasdaq por volta de 13:30 NY, sextas-feiras direcionais e "antes das 11 da manhã… 90% stop" (3:06:04). O 10:1 vem do 112: "O meu 10 para um vem só no 112" (3:06:34). Por isso pode "errar 10 vezes para tá no zero a zero" (3:06:42).

### A27-13 · 3:13:36–3:14:12 · setor saúde (ETF não nomeado; XLV provável) e ABBV · 1D · Rudá · caixinha de setor (observa)
- "Setor de saúde, pô, parece que tá rompendo uma caixinha." (3:13:36). ABBV: "já foi, já foi" (3:13:46), ou seja, esticada e descartada.
- Procurou uma ação do setor "que não foi ainda": "isso daqui é um pullback ou já entrou na caixinha?" … "não gosto muito" (3:14:01). **Não entra**: a figura é ambígua (pullback ou caixinha?).

### A27-14 · 3:15:43–3:17:13 · XLE (energia) e ação de energia (legenda "Eon"/"R"; ticker não confirmado) · 1D · Rudá · rompimento esticado → pullback → pivô (compra)
- XLE: "só que isso rompeu esticado aqui. Vamos esperar o pullback." (3:15:49). **Não entra no rompimento.**
- Ação do setor: "essa daqui rompeu esticado, fez pullback" (3:16:47), então "Vou operar pivô" (3:17:04). O alvo está perto: "tradezinho rápido. Tem tem um alvo aqui na 400", "Talvez dê um dois para um" (3:17:10–3:17:13).
- Decisão: entrada possível no pivô depois do pullback, com alvo curto na MA400. A fala não diz onde fica o stop.

### A27-15 · 3:18:26–3:19:11 · Gás natural (NG) · 1D (Maurício pegou no intraday) · Rudá/Maurício · LTB + MA400 (compra em andamento)
- "Tem um objetivo aqui nessa LTB aqui" e a 400 como ponto "de começar a apertar stop" (3:18:45–3:18:58). "Mas passou, rompeu." (3:19:02)
- Condução: "já passou do break even, já estamos no trailing stop" (3:19:02–3:19:11). Resultado: posição aberta e positiva.

### A27-16 · 3:20:12–3:21:38 · watchlist por setor (Maurício) · Rudá · risco correlacionado
- Não abrir duas posições do mesmo setor: "no final acaba sendo um trade só" (3:20:20). Com 2% em cada, "você tá tomando 4% de risco" (3:20:26). "Se uma der stop, a outra vai dar stop também" (3:20:50).

---

## AULA 28 (Parte I) — Humildade, Elder, trades do Vinícius (https://youtu.be/K-4c9HOxJCg)

### A28a-1 · 0:07:13–0:08:48 · (teoria, Alexander Elder) · Rudá · stop no rompimento de caixinha (REGRA CENTRAL)
- "stop no 50%. ou no candle de ignição, o que for mais curto." (8:02–8:12)
- Por quê: "o candle que rompe uma caixinha, uma consolidação não é para voltar." (8:12)
- Contra o stop na outra ponta da caixa: "entra no topo, stop lá… na outra extremidade da caixinha" (8:19). Com isso o payoff fica ruim: "Vai ter que pegar topo histórico para pagar três para um" (8:32). O sistema "vai acertar muito mais", mas com "taxa de retorno pífia" (8:37).

### A28a-2 · 0:18:19–0:19:25 · NASDAQ · intraday/noite · Rudá · suporte testado várias vezes
- Quando, durante o dia, o Nasdaq tenta "perder um suporte, uma, duas, três" vezes e não perde, "ele vai romper aquela [ __ ] à noite", na 2ª ou 3ª hora do overnight (18:26–19:11). É contexto, não setup.
- "Tem que ter estudo… do histórico do gráfico", não basta "vamos achar um triângulo" (19:36–19:49).

### A28a-3 · 0:20:33–0:20:41 · ativo não nomeado · 1D · Vinícius · rompimento no gap (compra)
- "ele tinha rompido essa. Foi no gap" (20:33). A fala não dá figura, stop nem resultado.

### A28a-4 · 0:20:42–0:21:31 · ETF semicondutor bear 3x (provável SOXS; não confirmado) · 1D · Vinícius/Rudá · caixinha + LT (compra)
- O que via ANTES: "ele tava nessa caixinha aqui, tinha feito essa linha de tendência, aí ele rompeu" (20:48–20:56).
- Entrada: "A gente comprou aqui" (20:56). Rudá comenta "Máxima… a máxima do negócio" (21:01). A legenda é ambígua: pode ser a entrada na superação da máxima ou uma ironia sobre ter comprado no topo.
- Stop: "tracei esse suportezinho… dessa caixinha… o stop tava atrás disso" (21:05–21:15), ou seja, **abaixo do suporte da caixinha** (a outra extremidade). Repare que é justamente o stop que A28a-1 critica.
- Condução e resultado: saiu antes por medo ("a NASA… tava forte"), em torno do zero; "não fim das contas" (21:15–21:31).

### A28a-5 · 0:21:39–0:21:48 · "MicroSaty" (provável MSTR ou ETF ligado; não confirmado) · Vinícius · stop
- "essa aqui foi stop também." Ele não lembra do setup.

### A28a-6 · 0:21:48–0:22:30 · ETF small cap 3x (provável TNA; não confirmado) · 1D · Vinícius · suporte (compra)
- "entrado nesse suporte aqui, eu tinha traçado ele", com entrada "no fechamento desse candle" (22:08–22:14).
- Condução: "Fiquei com medo", e "bateu 0 a zero… acabei saindo" (22:14–22:23). Resultado: 0x0. Rudá: "É experiência."

### A28a-7 · 0:22:35–0:26:05 · TSLL (Tesla 2x), lido no gráfico de TSLA · 1D · Vinícius/Rudá · triângulo grande → pullback → "estruturazinha" (compra, adições)
- O que via ANTES: "tinha rompido… aquele triângulo grandão. Aí ele fez esse pullback" (22:58–23:04). Entrou "no dia seguinte" (23:56–24:02) porque "não perdeu esse fundo… Tá criando uma estruturazinha" e "esse triângulo, que também… é uma caixinha" (24:19–24:27).
- Mão: entrou com meia mão e está com uma mão e meia. "nesse gap aqui eu aumentei mais uns 40% de mão" (25:21–25:30).
- Leitura do Rudá: "Tradezinho de risco… Só que… tá pagando" (25:11). "tava 200 aí" (MA200). A estrutura "não tá claro" (25:54–26:00). Vinícius classifica como "de linha de tendência mesmo" (26:05).
- Sobre TSLA (26:51–27:48): "chegou em região de topo, parou no 40" (IFR), o que indica tendência de alta. "o teto tá subindo, tem um canal estreito" e "todas as compras, o mais próximo do canal possível, melhor".
- Resultado: posição aberta e positiva. **Não é exemplo de caixa válida**: o próprio Rudá diz que a estrutura não está clara.

### A28a-8 · 0:26:31–0:30:06 · AAPL · 1D · Vinícius/Rudá · consolidação/acumulação e IFR 60 (compra)
- Vinícius: entrou "nesse candle", "chegou a bater dois para um" e saiu em "meio para um" na volta (26:31–26:43).
- Leitura do Rudá: enquanto o IFR "vindo do 20… não rompe o 60, a tendência de baixo" (28:17–28:26). Depois que rompe o 60 e segura, "pelo IFR estabeleceu a tendência" (28:41).
- A consolidação "tá parecendo uma acumulação" (29:05). "a primeira área de suporte, região de 60" é onde "começa a procurar por operação" (29:24–29:43).
- Por que Vinícius saiu: "rejeitou exatamente na linha" azul que ele tinha traçado e "já abriu com esse gap" (29:50–30:06). A transcrição termina aqui (o restante está nas partes II/III).

---

## Regras de figura e stop

O que estas duas aulas trazem de novo é pouco e concentrado em três falas: **28a 8:02–8:37** (stop de Elder), **27 2:33:20–2:34:45** (caixinha x caixona; esticado não se opera) e **27 2:22:57–2:23:48** (stop na ativação da venda). O resto vem de outras aulas e está marcado com a aula de origem.

### (a) O que é caixa/caixinha válida e o que não é

1. **Critério de caixinha x caixona = velocidade de travessia** (27 2:34:25–2:34:45). Se o preço vai de suporte a resistência em **1–2 candles**, é **caixinha**. Se precisa de **5–6 candles** para ir ao topo e 5–6 para voltar ao fundo, é **caixona/box**, "consolidação mesmo". "É quantidade de candle."
   - **Acrescenta** às aulas anteriores. Em A23/A24 a "caixinha de 3 candles" era definida pela *duração* (3 candles no mesmo lugar). Aqui o critério é a *amplitude relativa*: a caixinha é estreita, atravessada em 1–2 candles. Não contradiz, mas o sistema deve checar **as duas coisas**: poucos candles parados **e** faixa estreita, com altura comparável ao range de 1–2 candles.
   - **Consequência para o detector**: uma faixa "alta", que o preço leva vários candles para atravessar, **não é caixinha de gatilho**. É caixona, com outra técnica: operar dentro (50%, base/topo) ou esperar uma caixinha dentro dela (A07/A22/A25).
2. **Caixinha de rompimento precisa de contexto** (27 2:31:08–2:32:31): lateralidade prolongada no diário, médias guias alinhadas ("50 por baixo") e a média de 50 suportando o 50% da caixa. Uma caixa sem esse contexto é descrição vaga, e Rudá cobra "clareza".
3. **Figura ambígua não é caixa**: "isso daqui é um pullback ou já entrou na caixinha?" … "não gosto muito" (27 3:14:01), e ele não entra. Na TSLA do Vinícius (28a 24:27–26:00), o "triângulo que também… é uma caixinha" recebeu de Rudá a resposta "não tá claro", "tradezinho de risco". **Se não dá para dizer que é caixa, não é caixa.**
4. **Traçado (corpo x pavio, toques)**: as aulas 27/28a **não falam** de corpo x pavio, número de toques, escada, figura torta ou pavios. Não há nada novo nem contraditório; continuam valendo as regras das aulas anteriores:
   - caixa por **abertura/fechamento (corpos)**, preferindo o fechamento, e LT por máxima/mínima (A08/09/12 regra 1; A13/A25 regra 4);
   - "canal é uma caixinha torta" (A10/11 1:30:16), e consolidação "plana ou torta" (A22 5:20:05), ou seja, uma figura inclinada é **canal/LT**, não retângulo;
   - toque precisa de espaçamento, e um zigue-zague pequeno conta 1 toque (A10 1:44:26; A24 2:56:06);
   - "esses pavios… eu odeio" como motivo de descarte (A23 37:04).
5. **Onde fica a caixinha**: a de gatilho fica **depois** de um movimento ou de um rompimento de LT. Aqui reaparece como "caixinha três dias mais pivô depois de rompimento de LTB" (27 2:51:03), o que é coerente com "Segue a caixinha" (A23 57:05). A caixinha também pode estar **dentro** da caixona, no 50% ou no "50 do 50" = 75% (27 2:35:52).

### (b) Onde vai o stop

1. **Rompimento de caixinha (regra de Elder adotada por Rudá)**: "stop no 50%. ou no candle de ignição, o que for mais curto" (28a 8:02–8:12). O stop fica no 50% da caixinha **ou** sob o candle de ignição (o que rompeu), **o que der o stop menor**. O motivo: o candle que rompe a consolidação "não é para voltar".
   - **Proibido**: stop na outra extremidade da caixa ("stop lá… na outra extremidade", 28a 8:19). O payoff vira "três para um" só em topo histórico.
   - **Confirma e une** regras dispersas: A11 1:00:14 (stop de pânico abaixo de 50% da caixinha), A15 2:15:43 ("A caixinha não é para voltar 50%"), A25 1:40:56 (Rudá põe o stop na mínima do candle; Darvas, abaixo da caixa) e A24 2:54:55 (o candle que não pode voltar = stop de pânico). **O que é novo é o desempate "o mais curto".**
   - **Exemplo negativo real**: o Vinícius no ETF semicondutor 3x pôs o stop "atrás… dessa caixinha" (28a 21:05–21:15), ou seja, na extremidade oposta.
2. **Stop que sobe até a ativação do sinal contrário (Dow)** (27 2:23:09–2:23:48). Depois que a tendência fez zigue-zague, se um fechamento fora ativar uma venda, traga o stop para o ponto de ativação dessa venda: "Você não precisa tomar stop cheio". O último ponto é a perda do canal: "mandatório você sair". **Acrescenta**: antes a condução era 1:1 → zero, candle que não pode voltar e EMA5 (A23/A24/A25). Agora existe um gatilho de trailing estrutural: o stop vai para onde a **venda** ativaria.
3. **Stop "no meio do caminho" falha** (27 9:08–9:25): Rudá foi stopado com um stop posto no meio do caminho e recomprou no mesmo lugar. Isso confirma A24-4 ("Ou é aqui ou é ali. No meio do caminho não tem").
4. **Quando o stop é "longe" no intraday Nasdaq** (27 1:02:06; 1:33:17): o stop normal de um candle de 15min fica entre US$ 80 e 150 por contrato (cerca de 75 pontos no micro). "abaixo de 150 é barato, acima de 150 tá caro". É uma referência de quando o stop está caro. Para ativos sem essa referência, o sistema deve medir o stop **em relação ao range típico do candle de gatilho** do próprio ativo.
5. **Tamanho, não lugar**: o stop é técnico, e a mão se ajusta ao valor financeiro do stop (27 1:37:15–1:37:51). Risco de 1% ao dia em ≥2 operações = 0,5% por trade (27 1:38:22–1:39:22). **Nunca mova o stop para caber na mão**: diminua a mão.
6. **Tipo de ordem**: o stop pode ser executado no overnight, dependendo da ordem (27 1:45:42–1:46:07). Como os níveis vêm do gráfico do pregão regular (27 1:14:48), o stop deve valer só no horário regular. Isso é coerente com a regra de usar o NDX e só o horário regular (A23-6).
7. **Stop de pânico x stop de tela**: estas aulas não trazem regra nova sobre isso. Só confirmam que o candle de rompimento/ignição é o candle que "não é para voltar" (28a 8:12), ou seja, o stop de pânico (A24 2:54:55; A24 3:17:36). Rudá incentiva o aluno iniciante a errar o stop de pânico e "tomar violinada" para aprender (27 1:42:03–1:42:20).
8. **Recusar porque o stop ficou longe**: não aparece de forma explícita nestas aulas. O caso mais próximo é A27-14 ("tradezinho rápido… Talvez dê um dois para um", com alvo na 400 próximo): ele aceita o trade, mas curto. Com a regra (b1), na prática, o stop nunca fica longe numa caixinha válida. Se o 50% e o candle de ignição ainda dão um stop grande, a figura provavelmente é **caixona** (ver a1).

### (c) Quando NÃO entra mesmo com rompimento

1. **Rompimento esticado**: "rompimento esticado… a gente não opera" (27 2:33:20). Espera pullback ("torce para que rompa e depois dá o back"). Casos: XLE "rompeu esticado… Vamos esperar o pullback" (27 3:15:49) e ABBV "já foi" (27 3:13:46). **Confirma** A23-2 ("Esticado… Não me interessa") e o 112 (A23-17).
2. **Figura ambígua** (pullback ou caixinha?) — não entra (27 3:14:01).
3. **Mesmo setor de uma posição aberta**: se já está posicionado num setor, um novo rompimento do mesmo setor dobra o risco ("acaba sendo um trade só", 27 3:20:20). **Regra nova** para o filtro de carteira.
4. **Curva de performance abaixo da EMA5 do próprio diário**: baixa a mão ou não opera (27 2:44:35; 2:58:10). **Regra nova**, de gestão.
5. **Horário/contexto**: antes das 11h NY, 90% stop no histórico dele (27 3:06:04). Não abrir posição em véspera de payroll, quinta à noite (28a 14:44–16:44). Isso confirma A23 ("não vai operar antes do intra 15 fechar").
6. **Distribuição (Dow)**: depois de uma subida com OCO e possível distribuição, "não insiste muito em compra" e não compra "topo de topo" (27 2:20:21–2:21:13).

### Resumo: contradições e acréscimos em relação aos outros replays
- **Nenhuma contradição direta** com os arquivos `replays_aulas_*.md` existentes.
- **Ajuste de definição**: caixinha deixa de ser só "~3 candles no mesmo lugar" (A23/A24) e passa a exigir também **travessia em 1–2 candles**. Se a travessia leva 5–6 candles, é caixona. Um detector que marca como "caixa" qualquer faixa horizontal com vários toques tende a marcar **caixonas** como caixinhas e a pôr o stop na extremidade oposta. Rudá aponta exatamente esses dois erros.
- **Regra de stop unificada**: stop = o **mais curto** entre o 50% da caixinha e o fundo do candle de ignição. Nunca na outra ponta da caixa.
- **Trailing novo**: subir o stop até o ponto de ativação de venda depois de zigue-zague. A perda do canal é a saída obrigatória.
- **Filtros novos**: risco correlacionado por setor e curva do diário abaixo da EMA5.
