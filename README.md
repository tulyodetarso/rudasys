# rudasys — Sistema do Método Rudá

Reproduz o método de trading do Rudá: encontra os setups, explica cada sinal pelo
checklist dele e registra os trades. Referência completa: Claude Doc
"Sistema de Trading — Método Rudá".

| Pasta | O que é | Onde roda |
|---|---|---|
| `motor/` | Python: dados, indicadores, primitivas, detector de caixote, backtest | GitHub Actions (automático) e no seu PC |
| raiz (`src/`, `index.html`…) | Painel web (React + Vite) | Vercel |
| banco | Sinais, trades e histórico | Supabase (próxima etapa) |

Detalhes do motor e como rodar no Windows: [`motor/README.md`](motor/README.md).
