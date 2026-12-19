// Botão "Rodar agora" do painel: dispara a rodada de pré-fechamento no GitHub Actions.
// Exige login do Supabase. O token do GitHub fica só na Vercel (GITHUB_DISPATCH_TOKEN, com permissão
// "Actions: write" apenas neste repositório) e nunca vai para o navegador.
export const config = { runtime: 'edge' }

const SUPABASE = 'https://sctixbtukmndevmgzwia.supabase.co'
const CHAVE_PUBLICA = 'sb_publishable_ATTOUjF1WRaBgWLSBzEUBQ_6pNhxFqZ'
const WORKFLOW = 'https://api.github.com/repos/tulyodetarso/rudasys/actions/workflows/motor-agora.yml/dispatches'

declare const process: { env: Record<string, string | undefined> }
const resp = (status: number, erro?: string) =>
  new Response(JSON.stringify(erro ? { erro } : { ok: true }), { status, headers: { 'content-type': 'application/json' } })

export default async function rodar(req: Request): Promise<Response> {
  if (req.method !== 'POST') return resp(405, 'use POST')
  const auth = req.headers.get('authorization') ?? ''
  const u = auth ? await fetch(`${SUPABASE}/auth/v1/user`, { headers: { apikey: CHAVE_PUBLICA, authorization: auth } }) : null
  if (!u?.ok) return resp(401, 'faça login')
  const token = process.env.GITHUB_DISPATCH_TOKEN
  if (!token) return resp(501, 'sem token')
  const g = await fetch(WORKFLOW, {
    method: 'POST',
    headers: { authorization: `Bearer ${token}`, accept: 'application/vnd.github+json', 'user-agent': 'rudasys' },
    body: JSON.stringify({ ref: 'main' }),
  })
  return g.ok ? resp(200) : resp(502, `GitHub respondeu ${g.status}`)
}
