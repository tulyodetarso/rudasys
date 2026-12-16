# Pré-registro — rompimento do Kullamägi v2: filtro de mercado + top 2% de força (16/12/2026)

Escrito antes de rodar. Base: `pre_registro_kullamagi_2026-12-16.md` (setup BO, saída e custos iguais), acrescentando
só as duas regras que a pesquisa das fontes dele mostrou faltar (qullamaggie.com; notas de streams; CTE):

1. **Filtro de mercado (Nasdaq):** no dia t−1, MM10 do NDX > MM20 do NDX e as duas subindo (maior que na véspera).
2. **Top 2% de força:** no dia t−1, a ação está no percentil ≥ 98 do universo (~1.500 ações, S&P 500 + 999 mid/small)
   no retorno de 21, 63 OU 126 pregões.

Tudo o mais do BO v1 igual (ADR ≥ 5%, perna ≥ 30%, consolidação 10–40 pregões, aperto, fundos ascendentes, gatilho na
máxima dos últimos 10 pregões, stop = mínima do dia t, risco entre 0,1 e 1 ADR, metade no 3º pregão, resto no
fechamento abaixo da MM10, custo 0,10%/ponta).

## Dois cenários (o dado diário não sabe a ordem dentro do dia)

- **Otimista:** como no v1 (o stop só vale a partir de t+1).
- **Pessimista:** se o fechamento de t < entrada, conta stop (−1R menos custo) no próprio dia t.

## Controle

C3: 5 dias sorteados da mesma ação entre os dias que passam nos filtros 1 e 2 (mercado bom + top 2%), entrada no
fechamento, mesmo stop em % do preço, mesma saída. Semente 20261216.

## Critério (dev 2008–2024; confirmação no cofre 2025–2026)

R médio ≥ +0,20; IC95 por mês > 0; R sem os 5 maiores > 0; excesso sobre C3 ≥ +0,15; cofre: R > 0 e excesso > 0.
- Pessimista passa → **APROVADO** (vantagem resiste ao pior caso).
- Otimista não passa → **REPROVADO**.
- Só o otimista passa → **INCONCLUSIVO**: decide o teste com dados de minuto (Alpaca).
