# Pré-registro da calibração do screener (12/12/2026, antes de rodar)

Escrito ANTES de qualquer resultado, para não escolher regra pelo lucro.
Base: docs/diagnostico/revisao_screener_2026-12-12.md. Só mudam medidas marcadas [I] no regulamento
(o Rudá não deu número) e bugs de código. Nenhuma regra [R] muda.

## 1. Bugs a corrigir (obrigatório)
- B1: itens 2 (preço >= US$ 10) e 37 (número redondo) sobre o preço da época (sem ajuste de split).
  As figuras continuam no preço ajustado.
- B2: LTB reprovada no item 21 sai da leitura e a caixinha é avaliada sozinha (ou caixona+caixinha).
  Item 15: duas leituras que dividem a mesma caixinha-gatilho não contam como ambíguas.
- B3: item 21 — 1º/2º topo DA PERNA (perna = desde o último fechamento acima de uma LTB anterior ou desde o
  fundo que iniciou a queda), não o topo mais alto de 250 candles. Toques: documentar que são os 2 pontos.
- B4: funil do relatório usa `decide`, não `passou`.
- B6: no dia da entrada intradiária, mínima abaixo do pânico = stop (versão conservadora).

## 2. Medidas [I] recalibradas — critério SEM usar R (fixado agora)
- Item 7 (pavio): veta só se o pavio médio dos 20 candles estiver acima do percentil 90 do universo
  (todas as ações-dia 2007–2024) — "fora da curva", coerente com A23 0:37:04 (ele descarta um gráfico).
- Item 9 (fura e volta): conta só figuras do próprio screener que romperam por fechamento e voltaram até o
  stop de pânico em <= 3 candles; veta com >= 2 em 60 pregões (A26 1:28–1:30).
- Item 42 (falhou em cima): só falhas acima da linha atual da figura.
- Item 31: veta só "abriu fora e fechou dentro" (abrir fora e fechar fora não é veto), como na fala A16 2:11:08.
- Item 19 (estrutura): exigido para caixona/LTB/triângulo; na caixinha pura de 3–15 candles não se exige
  pivô interno (a caixinha É a estrutura de pré-rompimento).
- Item 37 (espaço): topo antigo que o preço já superou depois NÃO conta como trava (é rompimento já feito).
  [decisão de interpretação, registrada aqui]

## 3. Critérios de aceitação (fixados agora)
- Frequência: entre ~2 e 10 sinais "entrar" por mês no universo, em média (A06 1:45:24).
- Resultado: reportar R médio, acerto, IC95 por mês em 2007–2024, por figura e por classe de ativo;
  carteira US$ 1.000 (só dinheiro e alavancada) contra S&P comprado.
- Uma única variante principal (esta). Variações de sensibilidade só como diagnóstico, todas reportadas.
- Cofre 2025–2026: rodado UMA vez, depois de congelar o código, e reportado como está.
- Antes de ir ao usuário: revisão independente refaz os números.
