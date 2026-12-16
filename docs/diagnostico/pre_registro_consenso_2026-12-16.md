# Pré-registro — screener "consenso com as entradas do Rudá" (16/12/2026)

Escrito ANTES de qualquer resultado de lucro desta versão.

## Por que esta versão

1. O screener de 56 itens (fiel às falas do Rudá, 12/12) foi aplicado aos 62 casos diários em que o próprio Rudá
   ENTROU nas aulas (`universo/replays_ruda.csv`): disse "entrar" em **0 de 62**. Viu a figura em 40.
2. Nos 40 em que viu a figura, os itens que mais vetam as entradas do próprio Rudá (melhor candidato da janela):
   5 OBV não rompeu antes (62%), 9 fura e volta (40%), 33 esticado >10% da 50 (40%), 37 sem espaço gráfico (32%),
   6 fundo mais baixo (32%), 32 candle sem média (25%), 40 purgatório (25%), 22 assimétrico/cedo (20%),
   38 OBV contra (18%). Script: `/home/claude/diag2/calibra_itens.py` (cópia em `motor/scripts/calibra_itens_ruda.py`).
3. Regra fixada: itens que falham em **mais de 15%** das entradas do Rudá deixam de vetar (viram informação):
   **5, 6, 9, 22, 32, 33, 37, 38, 40** (`RUDA_REBAIXADOS=5,6,9,22,32,33,37,38,40`). Item 1 (universo) fica.
   Com isso, 50% (20/40) das entradas dele passam; 25% (1/4) das que ele recusou passam.
   Escolha feita só pela concordância com as decisões do Rudá — nenhum número de lucro foi olhado.

## O que roda

`motor/rudasys/screener_ruda.py` com o código atual + a variável acima; `scripts/validar_screener.py` (dev 2007–2024
e cofre 2025–fim) no GitHub Actions, por partes (10) e junção. Trades só pelo motor oficial (`validacao.py`):
- **gestão Rudá (principal):** `simular_trade_ruda` — pânico do item 43, tela do 44, zero no 1:1/1ª trava, EMA5
  depois do movimento, sai antes do earnings;
- gestão estrutura (secundária): `simular_trade` — stop na estrutura, alvo 100% da figura.

## Critério (gestão Rudá, 2007–2026 inteiro, S&P 500 + ETFs de setor + ouro/petróleo/SPX como no item 1)

APROVADA só se passar nos 4:
1. R médio ≥ +0,20;
2. IC95 por mês (`ic_por_mes`) com limite inferior > 0;
3. R médio sem os 5 maiores > 0;
4. excesso sobre entradas ao acaso ≥ +0,15R (mesmo ativo, 20 dias sorteados por trade, semente 20261216,
   mesmo stop e alvo em % do preço, `simular_trade`).

Reportado sem decidir: dev × cofre, gestão estrutura, sinais por mês, conta de US$ 1.000.
Ressalva declarada: os casos do Rudá são de 2016–2025 em ações do S&P; a calibração usou só as decisões dele,
não resultados, mas o período se sobrepõe ao teste.

## Emenda 1 (16/12, depois da 1ª execução — declarada)

A revisão independente (Revisão 5) achou dois erros meus na 1ª execução (run 49841080854):
1. **Bug:** o pré-filtro do `varrer` (`_prefiltro`) continuava exigindo os itens 5 (OBV adiantado) e 33 (esticado),
   embora eles estivessem em `RUDA_REBAIXADOS`. A versão rodada não era a registrada (só 6/40 entradas do Rudá
   passariam, não 20–25/40). Correção: o pré-filtro pula a condição de item rebaixado.
2. **Base do acaso injusta na gestão Rudá:** comparava os sinais (gestão Rudá) com entradas ao acaso em OUTRA gestão
   (stop/alvo fixos). Correção: o acaso da gestão Rudá usa `simular_trade_ruda` com pânico, tela e 1ª trava nas mesmas
   distâncias em % do preço. Isso favorece a regra (o acaso nessa gestão dá ~0R).

Resultado da 1ª execução (versão com bug), já visto: gestão Rudá +0,003R; estrutura +0,232R com acaso +0,238R.
Itens rebaixados, critérios, períodos e semente continuam iguais. A 2ª execução roda com as duas correções e é a
que decide. Ressalva: dev e cofre já foram vistos na 1ª execução (com outra versão).
