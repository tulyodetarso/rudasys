# Por que o robô não "ganha como o Rudá" — investigação de causa raiz (12/12/2026)

Playbook do curso: docs/aulas/playbook_rompimento.md (todas as regras com aula/tempo).
Base: rompimentos de caixa v4 (S&P 500, dev 2007–24 / cofre 25–26), mesmas entradas, só muda a regra testada.
Caixa A final = retângulo + espaço + MM200 subindo (dev n=970, cofre n=70).

## Testes de condução (tudo do curso) — nenhum melhora
| Regra do Rudá mecanizada | Caixa A dev | Cofre |
|---|---|---|
| Referência: stop pânico, alvo 100%, segurar até 250 pregões | +0,34R | +0,38R |
| Corte em 60 pregões (como estava) | +0,31R | +0,38R |
| 0x0 em 1R e alvo 100% | +0,19R | +0,10R |
| 0x0 em 1R + EMA5 / pivô / EMA20 / exaustão / devolver 1/3 | +0,17..+0,21R | −0,14..−0,19R |
| Piramidação (+50% em nova caixinha, até 2 adições) | +0,12..+0,20R | piora |
| Stop do Elder (A28a 8:02) por fechamento, posição pelo stop curto | −0,07R | −0,24R |
| Zerar 1–2 dias antes do earnings | +0,12R | −0,13R |
Conclusão: no diário, mecanizada, cada técnica de condução do curso piora ou empata. O que paga é deixar o trade
ir ao alvo da figura com o stop na estrutura.

## Seleção — o que soma (coerente com o curso)
- Volume >= 1,3x a média no rompimento (A16, "não opere contra o dinheiro"): caixa A dev +0,62R (n=194, acerto 43%), cofre +0,37R (n=11)
- Setor acima da MM50: +0,40R x +0,21R. Força relativa e "mola": sem padrão estável.

## O ponto principal: o "resultado do Rudá" das aulas não é estatística
- Quase todos os exemplos com resultado foram escolhidos depois do desfecho (replays didáticos, trades reais selecionados).
- As decisões ao vivo (COO na A23, lista de 08/09/2025 na A28c) não têm resultado no material.
- Os números que ele próprio cita: acerto 20–40%, payoff 2–5:1, até 10 operações/mês (A06 3:50; 1:45:24).
  Isso dá expectativa de ~+0,2 a +0,6R por trade — exatamente a faixa que o backtest encontrou
  (caixa A +0,34R com acerto 34%; com volume +0,62R com acerto 43%).
