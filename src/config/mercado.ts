// Configuração da página Mercado (Stock Control + Panorama).
// Pesos do Nasdaq-100 (top 10) pela carteira do QQQ, que replica o índice.
// Fonte: holdings do Invesco QQQ (wisesheets.io/etf/QQQ/holdings, dez/2026). Atualize uma vez por mês
// ou depois do rebalanceamento trimestral (março, junho, setembro, dezembro).
export const PESOS_ASOF = 'dez/2026'
export const PESOS_NDX: Record<string, number> = {
  NVDA: 0.084, AAPL: 0.079, MSFT: 0.059, MU: 0.048, AMZN: 0.043,
  AMD: 0.039, GOOGL: 0.032, META: 0.032, GOOG: 0.030, TSLA: 0.029,
}

// Panorama: ETFs como termômetro de cada mercado (o plano grátis da Alpaca só tem ações, ETFs e cripto).
export const PANORAMA: { simbolo: string; nome: string; nota: string }[] = [
  { simbolo: 'QQQ', nome: 'Nasdaq-100', nota: 'QQQ' },
  { simbolo: 'SPY', nome: 'S&P 500', nota: 'SPY' },
  { simbolo: 'IWM', nome: 'Small caps', nota: 'IWM' },
  { simbolo: 'VIXY', nome: 'Volatilidade', nota: 'VIXY · sobe com medo' },
  { simbolo: 'UUP', nome: 'Dólar', nota: 'UUP · dólar contra moedas fortes' },
  { simbolo: 'TLT', nome: 'Títulos longos', nota: 'TLT · sobe quando os juros caem' },
  { simbolo: 'GLD', nome: 'Ouro', nota: 'GLD' },
  { simbolo: 'USO', nome: 'Petróleo', nota: 'USO' },
  { simbolo: 'BTC/USD', nome: 'Bitcoin', nota: 'BTC/USD' },
]

// Sessões globais no fuso de cada praça (dias úteis).
export const SESSOES: { nome: string; tz: string; abre: string; fecha: string }[] = [
  { nome: 'Tóquio', tz: 'Asia/Tokyo', abre: '09:00', fecha: '15:00' },
  { nome: 'Londres', tz: 'Europe/London', abre: '08:00', fecha: '16:30' },
  { nome: 'Nova York · pré', tz: 'America/New_York', abre: '04:00', fecha: '09:30' },
  { nome: 'Nova York · regular', tz: 'America/New_York', abre: '09:30', fecha: '16:00' },
  { nome: 'Nova York · after', tz: 'America/New_York', abre: '16:00', fecha: '20:00' },
]
