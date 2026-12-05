# rudasys — Sistema do Método Rudá

Reproduz o método do Rudá em código: dados → primitivas → detector de setups →
backtest fiel → filtro de ML. Documento de referência: Claude Doc
"Sistema de Trading — Método Rudá".

## Estado atual (v0.2 — dados, primitivas e detector de caixote)

| Parte | O que faz | Status |
|---|---|---|
| `rudasys/data/` | Fontes plugáveis (Yahoo, Massive, MT5), armazém Parquet, checagem de qualidade | pronto |
| `rudasys/indicators.py` | EMAs/SMAs do Guia, IFR, ATR, OBV (só com volume real) | pronto |
| `rudasys/primitives/` | Pivôs sem olhar o futuro, padrões de candle do Rudá, zonas de S&R | v1 (a calibrar) |
| `config/setups/caixote.yaml` | Regras do caixote: o que é fixo (aulas) e o que se calibra | pronto |
| `rudasys/setups/caixote.py` | Detector de caixote v1: acha a caixa, o dia do rompimento, o checklist dos 7 itens, trade A/B, stop técnico e R até o obstáculo | v1 (a calibrar) |

**Regra de arquitetura:** o sistema nunca sabe de onde veio o dado. Trocar de
fonte (Yahoo hoje, Massive no backtest) é trocar o adaptador, nada mais.

| Uso | Fonte |
|---|---|
| Ações: volume, OBV, histórico longo | Yahoo (agora) → Massive (backtest e dia a dia) |
| Forex e commodities (só preço) | MT5 da Tickmill, completado pelo Yahoo |
| Lista de ativos operáveis e custos | MT5 da Tickmill |

## Instalação (Windows, uma vez)

1. Instale o **Python 3.12** em python.org — marque "Add Python to PATH".
2. Descompacte esta pasta, por exemplo em `C:\rudasys`.
3. Abra o **Prompt de Comando** nessa pasta e rode:

```
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev,mt5]
python -m pytest
```

Os testes devem terminar com `passed`.

## Uso

Sempre com o ambiente ativo (`.venv\Scripts\activate`).

**1. Baixar o histórico dos ativos dos exemplos do Rudá (grátis):**
```
python scripts\baixar_historico.py --lista universo\exemplos_ouro.csv --desde 2005-01-01
```
Os dados ficam em `dados\`. Os alertas de qualidade ficam em `dados\_qualidade.csv`.

**2. Exportar a lista de ativos e custos da Tickmill** (MT5 aberto e logado):
```
python scripts\exportar_mt5.py
```
Gera `universo\tickmill_fichas.csv` e `universo\tickmill_acoes.csv`.

**3. Massive (depois):** crie a chave em massive.com e grave como variável de ambiente:
```
setx MASSIVE_API_KEY "sua_chave"
```
Feche e abra o Prompt. Nunca coloque a chave dentro do código.

**4. Procurar rompimentos de caixote nos dados baixados:**
```
python scripts\varrer_caixotes.py --lista universo\exemplos_ouro.csv --desde 2023-01-01
```
Gera `dados\_sinais_caixote.csv`.

## O que mandar de volta para o Claude

- `dados\_qualidade.csv` e `dados\_sinais_caixote.csv`
- `universo\tickmill_fichas.csv`
- Se algum comando der erro, um print da tela.
