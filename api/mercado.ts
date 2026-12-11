// Função da Vercel: busca preços na Alpaca (plano grátis: tempo real da bolsa IEX, ações/ETFs/cripto)
// sem expor as chaves no navegador. Só responde para quem está logado no rudasys (token do Supabase).
// Variáveis de ambiente na Vercel: ALPACA_KEY_ID e ALPACA_SECRET_KEY.
//
// GET /api/mercado?acoes=QQQ,NVDA,...&cripto=BTC/USD&barras=QQQ,NVDA,...
//   -> { agora, snapshots: {SIM: {preco, fech_ant, abertura, maxima, minima, volume, hora}},
//        barras: {SIM: [{t, c}]} }   (barras de 5 min dos últimos 4 dias; a página filtra o último pregão)

const SUPABASE_URL = 'https://sctixbtukmndevmgzwia.supabase.co'
const SUPABASE_CHAVE_PUBLICA = 'sb_publishable_ATTOUjF1WRaBgWLSBzEUBQ_6pNhxFqZ'
const DADOS = 'https://data.alpaca.markets'
const SIMBOLO = /^[A-Z.]{1,6}$/
const CRIPTO = /^[A-Z]{2,6}\/USD$/

type Snap = {
  latestTrade?: { p: number; t: string }
  dailyBar?: { o: number; h: number; l: number; c: number; v: number; t: string }
  prevDailyBar?: { c: number }
}

function lista(v: string | null, re: RegExp): string[] {
  return (v ?? '').split(',').map((s) => s.trim().toUpperCase()).filter((s) => re.test(s)).slice(0, 30)
}

async function logado(req: Request): Promise<boolean> {
  const tok = (req.headers.get('authorization') ?? '').replace(/^Bearer\s+/i, '')
  if (!tok) return false
  const r = await fetch(`${SUPABASE_URL}/auth/v1/user`, { headers: { apikey: SUPABASE_CHAVE_PUBLICA, Authorization: `Bearer ${tok}` } })
  return r.ok
}

function resumo(s: Snap | undefined) {
  if (!s) return null
  return {
    preco: s.latestTrade?.p ?? s.dailyBar?.c ?? null,
    hora: s.latestTrade?.t ?? s.dailyBar?.t ?? null,
    fech_ant: s.prevDailyBar?.c ?? null,
    abertura: s.dailyBar?.o ?? null, maxima: s.dailyBar?.h ?? null, minima: s.dailyBar?.l ?? null,
    volume: s.dailyBar?.v ?? null,
  }
}

export async function GET(req: Request): Promise<Response> {
  const id = process.env.ALPACA_KEY_ID, seg = process.env.ALPACA_SECRET_KEY
  if (!id || !seg) return Response.json({ erro: 'Faltam as chaves da Alpaca (ALPACA_KEY_ID e ALPACA_SECRET_KEY) na Vercel.' }, { status: 503 })
  if (!(await logado(req))) return Response.json({ erro: 'Faça login.' }, { status: 401 })

  const u = new URL(req.url)
  const acoes = lista(u.searchParams.get('acoes'), SIMBOLO)
  const cripto = lista(u.searchParams.get('cripto'), CRIPTO)
  const barras = lista(u.searchParams.get('barras'), SIMBOLO)
  const h = { 'APCA-API-KEY-ID': id, 'APCA-API-SECRET-KEY': seg }

  try {
    const pedidos: Promise<unknown>[] = []
    pedidos.push(acoes.length
      ? fetch(`${DADOS}/v2/stocks/snapshots?symbols=${acoes.join(',')}&feed=iex`, { headers: h }).then((r) => r.ok ? r.json() : Promise.reject(r.status))
      : Promise.resolve({}))
    pedidos.push(cripto.length
      ? fetch(`${DADOS}/v1beta3/crypto/us/snapshots?symbols=${encodeURIComponent(cripto.join(','))}`, { headers: h }).then((r) => r.ok ? r.json() : Promise.reject(r.status))
      : Promise.resolve({ snapshots: {} }))
    const [sa, sc] = (await Promise.all(pedidos)) as [Record<string, Snap>, { snapshots: Record<string, Snap> }]

    const bars: Record<string, { t: string; c: number }[]> = {}
    if (barras.length) {
      const ini = new Date(Date.now() - 4 * 864e5).toISOString()
      let pagina: string | null = null
      for (let k = 0; k < 10; k++) {
        const q = `${DADOS}/v2/stocks/bars?symbols=${barras.join(',')}&timeframe=5Min&start=${ini}&feed=iex&limit=10000&sort=asc` + (pagina ? `&page_token=${pagina}` : '')
        const r = await fetch(q, { headers: h })
        if (!r.ok) break
        const j = (await r.json()) as { bars: Record<string, { t: string; c: number }[]>; next_page_token: string | null }
        for (const [s, arr] of Object.entries(j.bars ?? {})) (bars[s] ??= []).push(...arr.map((b) => ({ t: b.t, c: b.c })))
        pagina = j.next_page_token
        if (!pagina) break
      }
    }

    const snapshots: Record<string, ReturnType<typeof resumo>> = {}
    for (const s of acoes) snapshots[s] = resumo(sa[s])
    for (const s of cripto) snapshots[s] = resumo(sc.snapshots?.[s])
    return Response.json({ agora: new Date().toISOString(), snapshots, barras: bars },
      { headers: { 'Cache-Control': 'no-store' } })
  } catch (e) {
    return Response.json({ erro: `A Alpaca não respondeu (${String(e)}).` }, { status: 502 })
  }
}
