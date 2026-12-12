# Revisão independente do screener do Rudá — 12/12/2026

Revisor independente: não escrevi o código. **Nenhum arquivo do repositório foi alterado** (só este relatório foi criado). Meus scripts estão em `/tmp/revisao/` (r1…r6).

Objeto da revisão:
- `motor/rudasys/screener_ruda.py`
- `motor/rudasys/validacao.py`
- `motor/scripts/validar_screener.py`
- `motor/dados/_validacao_screener.md`
- `docs/aulas/REGULAMENTO_RUDA.md` (seções 12 e 13)

## 0. Resumo em 8 linhas

1. **Testes:** `python -m pytest -q tests` passa 37 de 37.
2. **Números do relatório: confirmados.** Simulei de novo os 42 sinais com código próprio. Os R por trade e as datas de saída das duas gestões batem com diferença 0,0. O R médio fica em −0,204 (Rudá) e −0,472 (estrutura), e o IC95 em blocos mensais em [−0,64; +0,41] e [−0,92; +0,16]. O acerto é de 14%.
3. **Olhar o futuro:** não achei nenhum na lógica do screener. Avaliei 202 linhas com a série cortada em t e todas saíram idênticas. **Mas os preços vêm ajustados por split.** O filtro de US$ 10 (item 2) e os números redondos (item 37) usam, portanto, uma informação que só existe no futuro. Isso está no bug B1.
4. **Os números estão certos, mas não dizem nada.** São 42 trades em 18 anos (2,3 por ano), quando o Rudá fala em até 10 por mês. O IC inclui o zero. Um único trade de +10R (ouro, 2012) carrega a média; sem ele, o R médio é −0,45. Para ver uma diferença de +0,2R com o desvio observado (~1,9R), seriam precisos ~350 trades.
5. **Os dois filtros que mais cortam têm medidas [I] muito mais duras que a fala do Rudá:**
   - **Item 7 (pavio ≤ 0,5):** o limite fica **abaixo da mediana** do universo. Ele reprova 78% de todos os dias de todas as ações do S&P de 2007 a 2024. "Pavio grande" virou "candle normal".
   - **Item 9 (fura e volta):** 46% de todos os rompimentos de máxima de 20 voltam em até 3 candles. O rompimento típico tem 2 desses "falsos rompimentos" em 60 dias, então o veto pega o ativo típico. Na fala (A26 1:28), o Rudá fala de figura traçada que rompe e volta até o stop.
6. **Bugs de código:**
   - Médios: B1 (preço ajustado) e B2 (se a LTB é inválida, o screener descarta a caixinha junto, em vez de cair para "caixinha").
   - Leves: B3 a B8, entre eles o funil do relatório, que conta o item 22 não decisivo como veto.
7. **Item 42:** a medida do regulamento não exige que a falha tenha sido "em cima". Só 2.294 dos 7.992 vetos são de fato de uma falha acima da linha atual.
8. **Recomendação:** calibrar os limites [I] por critérios que **não usam o R**: percentis do universo, frequência de trades compatível com "≤10 por mês" e, de preferência, concordância com as 276 decisões de `replays_ruda.csv`. A calibração fica só em 2007–2024, com variantes registradas antes de rodar, e o cofre 2025–26 é rodado uma vez só.

---

## 1. Testes

`cd motor && python -m pytest -q tests` → **37 passed** em 5,4 s.

## 2. Bugs (com evidência e correção sugerida)

### Médios

**B1 — Os preços são ajustados por split. Os itens 2 e 37 usam informação do futuro.**
- **Evidência:** os parquet do Yahoo trazem `close` ajustado por split (e por spin-off), mas não por dividendo.
  - AAPL fecha em US$ 2,99 em 03/01/2007; o preço real era ~US$ 83. KO fecha em 24,29; o real era ~48. XOM fecha em 74,11, igual ao real.
  - A fração de ações-dia com preço **ajustado** abaixo de US$ 10 foi de 9,6% em 2007, 14% em 2008, 19% em 2009 e 11% em 2010.
  - O item 2 (`screener_ruda.py:600`) e o pré-filtro (`screener_ruda.py:1132`) excluem, por isso, a AAPL de 2007 a 2010, a NVDA de 2007 a 2020, a NFLX de 2007 a 2016, a AMZN de 2007 a 2011 e a MNST de 2007 a 2014. São justamente as ações que depois subiram muito, e o que as exclui é o split futuro delas.
  - O número redondo do item 37 (`screener_ruda.py:516-519`) também fica num nível que não existia na tela da época.
- **Correção:** guardar o fator de split acumulado (ou o preço não ajustado) e aplicar o item 2 e os números redondos sobre o preço da época. As figuras continuam no preço ajustado.

**B2 — LTB inválida (item 21) ou LTB junto com caixona (item 15) mata a caixinha.**
- **Onde:** `screener_ruda.py:439-447`. A figura "caixinha" pura só entra se não houver caixona, LTB nem triângulo (linha 445).
- **Consequência:** quando existe uma LTB detectada, a caixinha só é avaliada como "ltb+caixinha". Se a LTB reprova no item 21, o rompimento todo é descartado, embora a regra do item 21 seja sobre a LTB, não sobre a caixinha.
- **Evidência:**
  - 4.446 rompimentos reprovam no 21. Todos são "ltb+caixinha", e 25 deles seriam "entrar" sem esse veto.
  - Mais 87 casos de "caixona+caixinha × ltb+caixinha" caem no item 15 (ambígua). Nesses casos a mesma caixinha aparece em duas leituras confluentes, o que não é a ambiguidade "pullback × caixinha" de A27 3:14:01.
- **Correção:** se a LTB não passa no 21, remover a figura LTB e avaliar a caixinha (ou a caixona+caixinha) sozinha. Para o 15, não contar como ambíguas duas figuras que compartilham a mesma caixinha-gatilho.

**B3 — A âncora da LTB (item 21) é mais dura que o regulamento, e o critério de toques é tautológico.**
- **Âncora:** `screener_ruda.py:343` define o 1º topo da perna como o topo mais alto dos últimos 250 candles. Se houve uma nova perna (um repique que furou a linha antiga), o 1º topo da perna nova fica "mal ancorado".
  - O regulamento (3.0.4) fala do 1º ou 2º topo **da perna**, não da janela de 250.
  - 74% das figuras ltb+caixinha reprovam no 21.
- **Toques:** `screener_ruda.py:357` conta como toque o próprio topo de partida (j) e o último topo (ii[-1]). A reta passa por esses dois pontos por construção, então `toques ≥ 2` é sempre verdadeiro e o item 21 se reduz a `anc_ok`.
- **Correção:** a perna começa no último topo depois do último fechamento acima de qualquer LTB anterior (ou depois do último fundo que iniciou a queda). Para os toques, exigir um toque além dos dois pontos que definem a reta, ou documentar que são só dois.

### Leves

**B4 — O funil do relatório conta o item 22 não decisivo como veto.**
- **Onde:** `validar_screener.py:182` usa `V[i22]==0`, mas `screener_ruda.py:681` marca "triângulo cedo" com `decide=False`, ou seja, meia mão (C10).
- **Efeito:**
  - O 22 aparece com 18,9% de falhas; o veto real (assimétrico) é de 16,3%.
  - 2 dos 42 "entrar" estão contados como falha no 22.
  - Os "vetos únicos" de todos os itens ficam subcontados:

| Item | Relatório | Correto |
|---|---:|---:|
| 7 | 110 | 116 |
| 9 | 30 | 32 |
| 37 | 28 | 31 |
| 42 | 15 | 16 |
| 41 | 2 | 3 |

- **Correção:** no funil, usar `decide` (ou o texto de `vetos`), não `passou`.

**B5 — Commodities e índices pulam os filtros de OBV e volume.**
- **Onde:** `screener_ruda.py:233` e `605`. Sem volume, os itens 5, 24, 25 e 38 dão None e não vetam, o que segue o 1.18 [I].
- **Efeito:** a taxa de aprovação é de 0,44% em commodity/índice contra 0,18% em ações. Seis dos 42 sinais vêm de 3 instrumentos (XAUUSD, SPX).
- **Correção:** não é um erro do regulamento, mas os resultados devem ser reportados à parte (o relatório já reporta por classe). Não misturar as duas classes na média geral sem essa ressalva.

**B6 — O simulador intradiário ignora o stop de pânico no dia da entrada.**
- **Onde:** `validacao.py:100-101`. Para `intradia`, no dia t só se testa `c[t] < tela`. Se a mínima do dia furar o pânico depois da entrada, o stop não é executado.
- **Efeito:** é otimista para commodity/índice (8 trades).
- **Correção:** se `l[t] < panico` e a abertura estava abaixo da linha, assumir o stop (versão conservadora), ou marcar o caso como ambíguo.

**B7 — O item 49 e a carteira usam stops diferentes para dimensionar a posição.**
- O item 49 (`screener_ruda.py:837-846`) calcula a quantidade pelo stop de **tela**.
- A carteira (`validar_screener.py:157`, `validacao.py:208-210`) dimensiona pelo **pânico**.
- A carteira é mais conservadora e internamente coerente com o R. Não muda o R médio, mas a curva não é a do item 49.

**B8 — Outras imprecisões menores:**
- **Item 8** (`screener_ruda.py:615`) mede a variação fechamento-a-fechamento, não o "gap".
- **Item 14:** o payroll é aproximado pela 1ª sexta do mês.
- **Item 36:** usa a data **realizada** dos earnings como se fosse calendário. É aceitável (as datas são anunciadas semanas antes), mas é um leve otimismo.
- **Viés de sobrevivência** (composição atual do S&P): já declarado no relatório.

### O que conferi e está certo

- **ZigZag com `confirmado_em`:** é causal (`primitives/pivots.py`), e todos os detectores usam pivôs confirmados até tf−1.
- **Médias semanal/mensal:** usam o período em curso com o fechamento de t (`_media_tempo_maior`).
- **Indicadores:** são causais.
- **Teste empírico com a série cortada (r6):** usei `avaliar(df.loc[:t])` em 42 "entrar" + 160 descartados aleatórios. Status, entrada e os 56 itens deram **202 de 202 idênticos** à varredura.
- **`simular_trade_ruda` contra os itens 43, 44, 46, 50, 51 e 52:**
  - pânico intradiário;
  - gap abaixo do stop sai na abertura;
  - tela no fechamento;
  - zero valendo do candle seguinte ao toque no 1:1;
  - gap a favor em t+1 leva ao zero;
  - EMA5 só depois do 1:1;
  - saída no pregão anterior aos earnings;
  - custo de 0,05% por ponta e corte em [−3; +10].
  - Tudo bate com o regulamento.
  - Ressalva: "movimento começou" = tocou o 1:1 é uma leitura [I] razoável de 9.9.
  - Ressalva: o custo pesa muito quando o R é pequeno. No SPX e no XAUUSD, o custo vale entre 0,13R e 0,39R; os "zero" do SPX/XAU saem a −0,14R e −0,32R.
- **Carteira:**
  - no máximo 4 posições (= "< 4 abertas" do item 11);
  - no máximo 10 entradas por mês;
  - 1 por setor, com os ETFs mapeados para o setor das ações;
  - mesmo ativo bloqueado;
  - a vaga é liberada na data de saída.
  - Correto. 41 dos 42 sinais entram.

## 3. Fidelidade item a item (seção 13)

Legenda:
- **=** igual ao regulamento.
- **D+** mais duro que o regulamento.
- **D+(reg)** o código segue a medida do regulamento, mas a **medida [I] do regulamento** é mais dura que a fala [R].
- **F−** mais frouxo.

| # | Situação | Nota (arquivo:linha em `screener_ruda.py` salvo indicação) |
|---|---|---|
| 1 | = | 589-599. Não há Dow nos dados (declarado). |
| 2 | **D+ (B1)** | 600, 1132. O limite é aplicado ao preço ajustado por split. |
| 3 | = | 601 |
| 4 | = | 602 |
| 5 | = | 495-501, 1134-1138. Janela de 10 e preço sem romper até t−1. Confere com 1.10 e C1. |
| 6 | = | 606-607 |
| 7 | **D+(reg)** | 259-262, 608. A medida é a do regulamento, mas o limite de 0,5 fica abaixo da mediana do universo (seção 5). |
| 8 | ≈ | 609-619. Mede fechamento-a-fechamento, não gap (B8). |
| 9 | **D+(reg)** | 263-272, 620-622. A medida é a do regulamento, mas a taxa-base é de 46% (seção 5). |
| 10, 11 | = | Na carteira (validacao.py:198-207). |
| 12, 13 | = | Só alerta (NAO_DECIDEM). |
| 14 | = | 630-635 |
| 15 | **D+** | 639-641. Conta como ambíguas figuras confluentes que compartilham a mesma caixinha (B2). |
| 16 | = | Trivial, garantido pela construção. |
| 17 | = | ≤ 2 ATR. A caixinha vai até 15 candles (parâmetro herdado). |
| 18 | = | 644-657 |
| 19 | **D+ para caixinha pura** | 523-529. Exige fundo mais alto confirmado **dentro** de uma caixinha de 3 a 15 candles: 74% das "caixinha" reprovam. 3.0.7 fala de estrutura no gráfico, não dentro do gatilho. |
| 20 | = | 532-547 |
| 21 | **D+ (B2, B3)** | 343, 357, 665-669 |
| 22 | = | Assimétrico veta, cedo é meia mão (C10). |
| 23 | = | "Topo histórico" = máximo de toda a série. |
| 24 | = | Por definição é igual ao 5, que já é obrigatório. Na prática nunca falha em ação, então nunca rebaixa a mão. |
| 25-27 | = | Qualidade, não vetam. |
| 28 | = | Exige caixona (o "segurou" só existe nela). Os 42 são todos de meia mão. |
| 29 | = | 458-462 |
| 30 | = | 732, no pré-filtro. Exige candle de alta (c > o), o que é razoável. |
| 31 | **D+(reg)** | 734. "Abertura ≤ linha" veta o candle que abriu fora **e fechou fora**. A fala (A16 2:11) só proíbe "abriu fora e fechou **dentro**", que o gatilho já exclui. Hoje tem 0 vetos únicos, mas passa a pesar se os outros filtros forem relaxados. |
| 32-36 | = | 748-767 |
| 37 | = / **ambíguo** | 504-520, 769-779. O limite de 1R está correto. Ver o "topo anterior já superado" na seção 4. |
| 38-41 | = | |
| 42 | **D+(reg)** | 806-807. Não exige que a falha tenha sido acima da linha atual (seção 4). |
| 43, 44 | = | 966-994 |
| 45 | = | Alerta. |
| 46, 50-52 | = | No simulador. |
| 47-49 | = | O 48 não mecaniza a divergência IFR/MACD (declarado). B7. |
| 53-56 | = | Informativos (declarado). |

Nenhum item ficou mais frouxo que o regulamento, a não ser os de OBV em commodity e índice (B5), que é o que o próprio regulamento manda.

## 4. Os filtros que mais cortam, um a um

Os números de "entrar" abaixo são os da varredura gravada, que tem os 56 itens avaliados em cada rompimento.

| Item | Rompimentos que falham | Diagnóstico |
|---|---:|---|
| 7 pavio | 73,7% | O pavio médio de 20 candles no universo S&P (2007–24) tem P10 = 0,47, P50 = 0,55 e P90 = 0,625. **78% das ações-dia ficam acima de 0,5.** O limite reprova o candle diário típico. |
| 9 fura e volta | 57,8% | Taxa-base: 51.027 rompimentos de máxima de 20 (150 ações), dos quais 46% voltam em até 3 candles. A mediana é de 2 "falsos" em 60 dias, então o veto pega o ativo mediano. Se a volta tivesse de fechar pelo menos 0,5 ATR abaixo, só 3.213 dos 11.389 vetos continuariam. |
| 42 falhou em cima | 40,6% | Só 2.294 dos 7.992 vetos têm uma falha **acima** da linha atual ("em cima", A23 2:19:15). O item ainda se sobrepõe quase inteiro ao 9: é a mesma régua numa janela de 20 dias. |
| 37 espaço | 56,0% | O limite de 1R é a leitura mínima do V7, que é [R]. Nas falhas, a mediana do espaço é 0,33R. A trava que decide é o "topo anterior" em 7.691 casos e o número redondo em 1.156. Sem número redondo passariam só 763. **Em 3.443 falhas a trava é um topo que o preço já superou depois** (o código não filtra isso). Ignorando esses topos, 2.656 passariam. O regulamento não diz se um topo já superado ainda é trava: decisão do usuário, não bug. |
| 21 LTB | 22,6% | B2 e B3. |
| 19 estrutura | 28,1% | 74% nas caixinhas puras. Ver a tabela da seção 3. |

Quantos sinais "entrar" sobrariam tirando itens (2007–26; entre parênteses, os do cofre):

| Itens tirados | Entrar |
|---|---:|
| nenhum | 42 |
| 7 | 158 (11) |
| 9 | 74 (5) |
| 7 e 9 | 292 (22) |
| 7, 9 e 42 | 756 (56) |
| 7, 9, 42 e 37 | 1.155 |

## 5. Teste de sanidade do funil (amostras de 30, sem olhar resultado)

**Item 7.** Peguei 30 rompimentos descartados pelo item 7 (r4). O percentil mediano do pavio deles no universo é **62**.
- Só 6 dos 30 estão no P86 ou acima: GPC 0,646, PGR 0,631, EG 0,620, JCI 0,617, UHS 0,613 e XAUUSD 0,706. Outros 2 ficam entre o P81 e o P84 (CB, T).
- Os outros 22 estão no P70 ou abaixo, com pavio médio entre 0,51 e 0,58. É o candle comum de MSCI, HD, ADSK, MA, CME, AEE e outros.
- **A fala** (A23 0:37:04): numa triagem rápida da lista, o Rudá tira **um** gráfico com "esses pavis aqui, mano, eu odeio". É uma exceção visual, não metade do mercado.
- **Veredito:** a medida (pavio / range) é razoável, mas o limite de 0,5 é claramente excessivo. Na fala, ele descarta casos fora da curva, o que corresponde no máximo ao decil superior.

**Item 9.** Peguei 30 descartados pelo item 9.
- **21 dos 30** têm só 2 ou 3 "falsos rompimentos" de máxima de 20.
- **23 dos 30** têm menos de 2 voltas que fecharam pelo menos 0,5 ATR abaixo do nível. Em 9 deles, nenhuma volta chega a isso, ou seja, é ruído de fechamento. Exemplos: STE em 2015, ED em 2013, XEL em 2017, SPX em 2019, DPZ em 2010, EBAY em 2017 e AVY em 2013.
- Só **7 dos 30** mostram o padrão "sacana", com 2 ou mais voltas fundas: GIS em 2013 (5 falsos, 4 fundos), RSG em 2019 (7 e 3), KR em 2012, CTAS em 2014, BR em 2013, STT em 2025 e XAUUSD em 2021.
- **A fala** (A26 1:28:09–1:30:46): "esse candle branco não é para voltar. Meu stop tá aqui" e "vocês têm que olhar lá para trás para ver se esse papel é um sacana".
  - O "voltar" dele é **voltar até o stop do candle de rompimento de uma linha traçada**. Não é fechar 1 centavo abaixo de uma máxima de 20 qualquer.
  - E é sobre o papel que fura **sistematicamente**.
- **Veredito:** a medida [I] é bem mais dura que a fala, pela régua (máxima de 20 em vez de linha traçada), pela profundidade (qualquer centavo) e pelo número (≥ 2 com taxa-base de 46%).

## 6. Recomendação estatística para os limites [I] (sem sobreajuste)

**Claramente excessivos frente à fala:**
- 7 (0,5);
- 9 (régua de máxima de 20, profundidade zero, ≥ 2);
- 42 (sem "em cima");
- 21 (âncora na janela de 250 e queda da caixinha);
- 19 nas caixinhas puras;
- 31 (abertura ≤ linha).

**Defensáveis:**
- 37 com 1R (é a leitura mínima do V7);
- 33, 34 e 36 (números [R]).

**Como calibrar:**
1. **Calibrar pelo que o Rudá faz, não pelo R.**
   - **Alvo 1, frequência:** a fala 0.12 dá no máximo 10 trades por mês e 3–4 posições. Um screener que produz 2,3 sinais por ano no S&P inteiro está fora do método, seja qual for o R. A frequência não usa o resultado, então não sobreajusta.
   - **Alvo 2, concordância com as decisões dele:** `universo/replays_ruda.csv` tem 276 decisões ("entra", "não entra", "observa"). Escolher os limites de 7, 9 e 42 que maximizam a concordância com essas decisões. Isso é calibrar a fidelidade, que é exatamente o papel do [I]. Se os 276 casos forem poucos para um item, usar o percentil do universo.
2. **Limites por percentil do universo, fixados antes de olhar o R:**
   - **Item 7:** pavio médio de 20 > P90 do universo no mesmo ano (≈ 0,62). Como alternativa, a fração de candles com pavio > 2/3 do range acima do P90.
   - **Item 9:** contar só rompimentos das **figuras do próprio screener** que voltaram até o stop de pânico ou de tela em até 3 candles. Vetar se forem ≥ 2 em 60 pregões. Conferir antes, sem o R, que isso marca ~10–20% dos ativos.
   - **Item 42:** só falhas com nível acima da linha atual.
   - **Item 21:** perna recalculada e caixinha como reserva (B2/B3). **Item 19:** estrutura na perna ou nos últimos 60 candles.
3. **Registrar antes e testar uma vez:**
   - Escrever as variantes (no máximo 2–3 valores por limite) num arquivo antes de rodar.
   - Rodar todas só em 2007–2024 e reportar **todas**. Não escolher a melhor pelo R médio.
   - Usar bootstrap em blocos mensais e ajustar para comparações múltiplas (Bonferroni/Holm, ou exigir IC acima de 0 em todas as variantes vizinhas).
   - O cofre 2025–26 roda **uma vez**, com a variante escolhida pelos critérios 1 e 2.
4. **Tamanho de amostra:** com desvio de ~1,9R, detectar +0,2R pede ~350 trades. Menos de ~200 sinais no período de desenvolvimento não decide nada.
5. **Corrigir B1 e B2 antes de qualquer calibração.** Eles mudam o universo e as figuras.

**Só para diagnóstico, sem escolher nada por isso.** Refiz o R com o meu simulador, só em 2007–24 e sem carteira:

| Variante | Sinais | Por ano | Acerto | R médio | IC95 em blocos mensais |
|---|---:|---:|---:|---:|---|
| Base | 42 | 2,3 | 14% | −0,20 | [−0,63; +0,40] |
| Pavio ≤ P90 | 133 | 7,4 | 23% | +0,10 | [−0,19; +0,41] |
| + item 9 com volta ≥ 0,5 ATR | 218 | 12,1 | 26% | +0,16 | [−0,08; +0,41] |
| + item 42 "em cima" | 461 | 25,6 | 27% | +0,06 | [−0,08; +0,20] |
| Sem 7, 9 e 42 | 700 | 38,9 | 26% | −0,01 | [−0,11; +0,10] |

Nenhuma variante tem IC acima de zero, e todas ficam na faixa de "sem vantagem demonstrada". Escolher a variante "+ item 9 com volta ≥ 0,5 ATR" porque ela deu o maior R seria exatamente o sobreajuste a evitar. O que dá para dizer com segurança é que **relaxar os [I] excessivos não piorou o R e multiplicou o número de sinais**: a conclusão "o método não funciona" ainda não pode ser tirada destes 42.

## 7. Reprodução

Todos os scripts estão em `/tmp/revisao/`, fora do repositório:

| Script | O que faz |
|---|---|
| `r1_trades.py` | Simulação independente dos 42 sinais e IC (`trades_recalc.csv`) |
| `r2_funil.py` | Funil e contrafactuais |
| `r3_itens.py` | Recálculo próprio dos itens 7, 9, 42 e 37: bate em 100% das 19.703 linhas |
| `r4_analise.py` | Distribuições, amostras e efeito do preço ajustado |
| `r5_contrafactual.py` | Taxa-base do item 9 e R das variantes (só 2007–24) |
| `r6_futuro.py` | Teste com a série cortada |

---

# Revisão 2 (versão calibrada)

Revisor independente. **Nenhum arquivo de código foi alterado.** A única mudança é este anexo. Os scripts novos estão em `/tmp/revisao/`, de r7 a r10.

Objeto da revisão:
- pré-registro `docs/diagnostico/pre_registro_calibracao_2026-12-12.md` (commit c10220a, 17:27);
- código congelado em fa871ec (17:47);
- cofre rodado em e492010 (17:49).

## R2.0 Resumo

1. **Testes:** `pytest` passa 50 de 50.
2. **Integridade do cofre: confirmada.**
   - `git diff fa871ec..e492010 -- motor/rudasys motor/scripts` está vazio, e a árvore de trabalho também não tem diferença em relação a fa871ec. O commit e492010 só adiciona `_validacao_screener_cofre.md`.
   - Os parquet de varredura e de sinais não estão no git. Por isso **rodei de novo a varredura do cofre inteira** com o código atual (= fa871ec): 517 ativos, 1.476 avaliações. Deram **1.476 de 1.476 idênticas** (status e entrada) e os mesmos 10 "entrar".
   - No dev, rodei de novo 38 ativos (25 deles com sinal): 1.784 de 1.784 avaliações idênticas e 40 de 40 "entrar".
3. **Números: confirmados exatamente.** Simulei de novo, com código próprio, os **151 sinais do dev e os 10 do cofre** (incluindo o B6 e o corte do dev em 2025-01-01). O R de cada trade, nas duas gestões, bate com diferença 0,0, e todas as datas de saída também.

   | Período | Gestão | Sinais | R médio | IC95 em blocos mensais | Acerto |
   |---|---|---:|---:|---|---:|
   | Dev | Rudá | 151 | −0,089 | [−0,33; +0,17] | 21% |
   | Dev | estrutura | 151 | −0,039 | [−0,36; +0,31] | 29% |
   | Cofre | Rudá | 10 | +0,295 | [−0,67; +1,66] | 30% |
   | Cofre | estrutura | 10 | +0,972 | [−0,35; +3,21] | 50% |

   O relatório não dá IC para o cofre (menos de 8 meses com trade); os do cofre acima são meus.
4. **Olhar o futuro: não há.** Avaliei 100 linhas do dev, com a série cortada em t, contra a varredura: 0 divergências.
   - A tabela de splits está correta. Ela traz os desdobramentos da AAPL (7:1 em 2014, 4:1 em 2020), da NVDA (2021 e 2024) e da NFLX (inclusive o 10:1 de 2025). O grupamento 1:8 da GE (2021) dá um preço da época de ~US$ 28,5 em julho de 2008, que bate com o real.
   - A tabela também inclui os fatores de spin-off do Yahoo (MMM 1,196, GE 1,281), o que é coerente com o ajuste dos próprios preços.
5. **Desvios do pré-registro:** nenhum desvio material. Há três desvios de redação, de impacto mínimo (R2.1).
6. **O item 9 explica sozinho o corte de frequência.**
   - Sem ele, os sinais "entrar" do dev passariam de 151 para **1.162, ou 5,4 por mês**, o que **passaria** no critério de 2 a 10 por mês. 1.011 rompimentos têm o item 9 como único veto.
   - A leitura "voltar = mínima ≤ pânico" é fiel à fala. O que deixa o item duro é a contagem (R2.3).

## R2.1 Conferência item a item contra o pré-registro

Os números de linha são de `screener_ruda.py`, salvo indicação.

| Pré-registro | Implementação | Situação |
|---|---|---|
| **B1:** itens 2 e 37 (número redondo) no preço da época | `Contexto.fator_epoca`; item 2 na l. 739-741; pré-filtro na l. ~1286; número redondo na l. 604-611 | = |
| **B2:** LTB reprovada no 21 sai e a caixinha é avaliada sozinha ou na caixona; item 15 não conta como ambíguas leituras com a mesma caixinha | l. 523 (sai) e l. 782 (`leituras` pela caixinha) | = |
| **B3:** perna desde o último fechamento acima de uma LTB anterior, **ou** desde o fundo que iniciou a queda; toques documentados | `_inicio_perna`, l. 380 (só a 1ª alternativa); toques na docstring de `_ltb` | = (a 2ª alternativa não foi implementada, mas o texto aceita uma ou outra) |
| **B4:** funil por `decide` | `validar_screener.py`, colunas `v{n}` | = |
| **B6:** mínima no pânico no dia da entrada intradiária = stop | `validacao.py:101` | = |
| **7:** P90 do universo de ações-dia 2007–2024 | l. 54, `PAVIO_P90_UNIVERSO = 0,6248`. `scripts/calibrar_pavio_p90.py` corta os dados em 2025; o meu cálculo independente deu ≈ 0,625 | = |
| **9:** figuras do screener que romperam por fechamento e voltaram ao pânico em ≤ 3 candles; veta com ≥ 2 em 60 | `_evento_rompimento` (l. 615) e `_fura_e_volta` (l. 646) | = (literal; ver R2.3) |
| **42:** só falhas acima da linha | l. 960 | = |
| **31:** veta só "abriu fora e fechou dentro" | l. 885-886 | ≈, ver nota 1 |
| **19:** exigido em caixona, LTB e triângulo; não exigido na caixinha pura | l. 804 | ≈, ver nota 2 |
| **37:** topo já superado por um fechamento depois não é trava | l. 595 | = |

Notas sobre os três desvios de redação:
1. **Item 31.** O código mantém também o veto de fechar "no centavo" (`c − linha < TICK`), que é [R] 5.10 do regulamento. O pré-registro diz "veta **só**". Além disso, `abriu_fora_fechou_dentro` nunca é verdadeiro, porque o gatilho já exige `c > linha`. Na prática o item 31 virou só o "centavo": 1,3% dos rompimentos falham e 3 têm esse como único veto.
2. **Item 19.** O código ainda exige estrutura na **bandeira**, que o pré-registro não menciona. O regulamento manda exigir, então está correto.
3. **Item 9 em commodity e índice.** Nesses ativos a entrada é na superação da máxima, mas o evento do item 9 continua sendo o rompimento "por fechamento", como no texto do pré-registro. É literal e coerente.

Sobre a ordem do pré-registro e do congelamento:
- O git mostra o pré-registro às 17:27 e o código com o relatório de desenvolvimento às 17:47, num commit só. Não há como provar pelo git que não houve iteração sobre o desenvolvimento entre os dois horários.
- Mas não sobra nenhum parâmetro livre: todos os números e regras implementados são os que o pré-registro escreveu, e o P90 é reproduzível.

## R2.2 R recalculado (amostra de 15 do dev e os 10 do cofre)

Valores de R, gestão Rudá e gestão estrutura. Todos iguais ao relatório.

**Amostra do dev (15):**

| Data | Ativo | R Rudá (saída) | R estrutura |
|---|---|---:|---:|
| 10/05/2016 | ACN | −0,072 (zero) | +0,724 |
| 05/12/2022 | AIZ | −0,045 (zero) | +0,812 |
| 29/03/2019 | SYY | −0,085 (zero) | +10,0 |
| 25/05/2011 | NFLX | +0,219 (ema5) | −1,011 |
| 27/08/2018 | BRK.B | −0,096 (zero) | −1,039 |
| 15/10/2012 | MA | −0,098 (zero) | −1,032 |
| 14/02/2007 | UNP | −1,040 (stop) | −1,020 |
| 07/01/2015 | KIM | −0,035 (zero) | +0,074 |
| 17/09/2009 | SPX | −1,118 (stop) | −1,035 |
| 22/08/2016 | DPZ | −0,050 (zero) | +0,135 |
| 08/04/2014 | XEL | −0,042 (zero) | +1,388 |
| 30/11/2022 | PLD | −0,028 (zero) | −1,017 |
| 07/05/2018 | WTI | −1,105 (stop) | −1,081 |
| 19/07/2018 | CMI | −1,067 (stop) | −1,034 |
| 22/09/2009 | SPX | −1,281 (stop) | −1,050 |

**Cofre (10):**

| Data | Ativo | R Rudá (saída) | R estrutura |
|---|---|---:|---:|
| 10/03/2025 | MCK | +0,879 (ema5) | +3,593 |
| 01/04/2025 | KR | −0,050 (zero) | +0,480 |
| 22/08/2025 | BF.B | −1,040 (stop) | −1,017 |
| 02/09/2025 | FOXA | −1,030 (stop) | −1,016 |
| 05/09/2025 | FOXA | −1,685 (gap) | −1,021 |
| 18/09/2025 | IBM | −0,030 (zero) | +0,733 |
| 22/12/2025 | AME | +0,168 (ema5) | +7,566 |
| 27/02/2026 | LNT | −1,069 (stop) | −1,024 |
| 27/02/2026 | WTI | +6,850 (ema5) | +2,449 |
| 25/06/2026 | UNH | −0,042 (zero) | −1,021 |

A lista completa está em `/tmp/revisao/rev2_dev.csv` e `/tmp/revisao/rev2_cofre.csv`.

## R2.3 Item 9: fidelidade e peso no corte

**A medida do "voltar" é fiel.** Na A26 1:28–1:30 o Rudá diz que o candle de rompimento "não é para voltar. Meu stop tá aqui". Diz também que o preço "pode até ameaçar… esse pavil não fura". Então "furar" é o pavio passar do stop do candle de rompimento, e mínima ≤ pânico (que fica 0,1 ATR abaixo da mínima do candle de ignição) é a leitura literal, até um pouco tolerante.

**O que deixa o item duro é a contagem.** Medi o próprio `_evento_rompimento` em 30 ações sorteadas, de 2007 a 2024 (script r8):
- **Rompimentos frequentes:** são 10.344 rompimentos de figura por fechamento, uma mediana de **4 em 60 pregões** (P75 = 8, P90 = 13).
- **Volta é o normal:** **43% voltam ao pânico em até 3 candles.** Então o número esperado de voltas em 60 pregões é ≈ 5,3 × 0,43 ≈ 2,3, e "≥ 2" pega o ativo típico. Pela própria fala 0.5 do Rudá (acerto de 20–40%), um rompimento que vai ao stop é o normal do método, não sinal de papel "sacana".
- **O mesmo recuo é contado várias vezes:** 51% dos rompimentos acontecem até 3 pregões depois do anterior, porque a mesma subida rompe caixinhas atualizadas. Em 493 de 4.477 voltas (11%), o candle da volta é o mesmo de outra volta já contada.
- **Rompimentos que o screener recusaria também contam:** entram na conta inclusive os rompimentos que ele mesmo vetaria.

O pré-registro não fala em eliminar a dupla contagem nem em comparar com a taxa-base. Por isso a implementação é fiel ao texto, e o que fica mais duro que a fala ("vocês têm que olhar lá para trás para ver se esse papel é um sacana", ou seja, um papel que fura **mais que os outros**) é a medida [I] do pré-registro.

**Sozinho ele explica o corte:**
- no dev, falha em 69,7% dos rompimentos, e em 1.011 deles é o único veto;
- sem ele, o dev teria 1.162 sinais (5,4 por mês, o que passa no critério);
- no cofre, 68 rompimentos têm o 9 como único veto.

## R2.4 Conclusão estatística

1. **Os números reportados estão certos**, tanto no dev quanto no cofre, e foram reproduzidos de forma independente.
2. **Dev 2007–2024: sem vantagem demonstrada, e uma vantagem grande está descartada.**
   - Com 151 trades, R médio de −0,09 e desvio de 1,50R, o erro-padrão é ≈ 0,12R. O IC95 vai de −0,33 a +0,17.
   - Só em ações, o R médio é −0,08 com IC de [−0,27; +0,12].
   - Uma vantagem acima de ~+0,2R por trade na gestão do Rudá é **improvável**. Uma vantagem pequena (0 a +0,15R) não pode ser descartada, mas pagaria pouco: a carteira dá −1,0% ao ano (Rudá) ou +0,7% ao ano (estrutura), contra o S&P comprado a +8,3%.
   - O melhor trade (+10R) puxa pouco a média: sem ele, ela cai de −0,09 para −0,16.
3. **Cofre 2025–26: não informa nada sozinho, e não contradiz o dev.**
   - São 10 trades. O R médio de +0,30 vem de um único trade em WTI (+6,85R). Sem ele, a média é −0,43, e só em ações é −0,43 com IC [−0,81; +0,19].
   - O IC do cofre ([−0,67; +1,66]) contém o resultado do dev. Não há sinal de que o dev tenha sido pessimista.
   - O +0,97 da gestão estrutura vem de AME (+7,6R) e MCK (+3,6R) e tem IC de [−0,35; +3,21].
4. **A frequência não passa: 0,70 por mês no dev e 0,42 por mês no cofre.** Isso se deve quase só ao item 9, cuja medida [I] conta como "papel que fura" o comportamento normal de um rompimento com stop curto.
   - Mesmo assim, o resultado continua negativo para a versão pré-registrada.
   - Mudar o item 9 agora (deduplicar os recuos e comparar com a taxa-base do universo) seria **uma nova hipótese**. Ela precisa de um **novo pré-registro**.
   - E precisa também de um **novo cofre**, porque o de 2025–26 já foi visto. As opções são: ações que saíram do S&P (o que também ataca o viés de sobrevivência), ações da Nasdaq fora do S&P, ou operação simulada daqui para a frente.
   - Não recalculei o R sem o item 9, justamente para não contaminar essa nova rodada.
