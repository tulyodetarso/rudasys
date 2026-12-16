# Pré-registro — teste fora da amostra da caixa A (15/12/2026)

Escrito e publicado ANTES de qualquer dado destes universos ser baixado ou olhado. Depois de rodar, nada aqui muda.

## Pergunta

A caixa A de produção (caixa_ruda v5) tem vantagem em ações que NUNCA foram usadas para escolher seus filtros?

## Regra testada (congelada)

Código exatamente como está em produção. Hashes dos arquivos (git hash-object):

| Arquivo | Hash |
|---|---|
| motor/rudasys/setups/caixa_ruda.py | 6f653d6ade8b3cbf1c3d3a578d76cff99f9d3c1a (último commit daa1d2f, 12/12) |
| motor/rudasys/validacao.py | 245cdfd2d9c79ddb7e4a8b49251bf0c3d0319dbf |
| motor/rudasys/backtest.py | bd28df1c2d707de65c9526357ecb04718f2a86c9 |
| motor/scripts/backtest_caixote.py | faeb56492bfff1530dcd097148ba08b2e3a596b0 |

Sinal A = retângulo (drift ≤ 0,5, visitas ≥ 2) + espaço ≥ 1,5R + MM200 subindo + volume ≥ 1,3x no rompimento.
Entrada no fechamento do rompimento; stop de pânico na estrutura; alvo 100% da caixa; até 250 pregões; custo 0,05%.
Um sinal por ativo e dia (rompimento > caixinha+LTB > pullback), como no painel.

## Universos

1. **Principal (decide o veredito):** S&P MidCap 400 + S&P SmallCap 600 atuais, excluindo qualquer ação do S&P 500
   (`universo/oos_acoes.csv`, montado por `scripts/montar_universo_oos.py`). Período 2007–2026.
   Elegibilidade (fixada agora, não é filtro de regra): mediana de (fechamento × volume) dos 50 pregões antes do
   sinal ≥ US$ 5 milhões, para só contar papéis negociáveis.
2. **Secundário (só descritivo, não decide nada):** 17 futuros e 8 índices nunca usados (`universo/oos_futuros.csv`).

Viés que continua: listas atuais → empresas que saíram dos índices não entram (sobrevivência). Declarado aqui.

## Medidas e critério de aprovação (universo principal)

A caixa A é **APROVADA** só se passar nos 4:

1. R médio por trade ≥ +0,20;
2. limite inferior do IC95 (bootstrap por blocos mensais, `ic_por_mes`) > 0;
3. R médio sem os 5 maiores trades > 0;
4. excesso sobre entradas ao acaso ≥ +0,15R. Base do acaso: para cada trade, 20 dias sorteados da mesma ação
   (semente 20261215), com o mesmo stop e alvo em % do preço, mesmo simulador.

Também reportados (sem decidir): R por subperíodo (2007–12, 2013–18, 2019–26), conta de US$ 1.000 ano a ano
(risco 2%, até 5 posições, 1 por setor; só dinheiro e alavancada) e contínuo 2008→2026.

## Procedimento

- Roda uma vez só, no GitHub Actions (`motor-oos.yml`), com o código congelado acima.
- Os resultados vão para o branch `resultados` sem edição.
- Um revisor independente recalcula antes de os números chegarem ao Tulyo.
- Se reprovar: a caixa A continua só em paper trading; nenhum filtro é ajustado olhando estes dados.
- Se aprovar: reforça a hipótese; o veredito final continua sendo o paper trading daqui para a frente.

## Emenda 1 (15/12, depois da 1ª execução, antes de qualquer número ser visto)

A 1ª execução parou na trava do motor oficial ("há R vazio") ao montar a conta: alguns trades tinham preço faltando
(NaN) no caminho. Nenhum resultado foi impresso nem lido. Correção: trades com R não finito são descartados e a
quantidade aparece no relatório. Regra, universos, critérios e semente continuam iguais. A varredura de sinais
(run 49693773810) é reaproveitada sem mudança.
