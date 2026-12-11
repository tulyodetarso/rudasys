import { useEffect, useMemo, useRef, useState } from 'react'
import { ColorType, createChart, LineSeries, type IChartApi, type UTCTimestamp } from 'lightweight-charts'
import { supabase } from '../lib/supabase'
import { PANORAMA, PESOS_ASOF, PESOS_NDX, SESSOES } from '../config/mercado'

// Stock Control + Panorama: quem está carregando o Nasdaq agora, e o resto do mercado em volta.
// Dados: Alpaca grátis (tempo real só da bolsa IEX; preço próximo do mercado nas ações grandes).

type Snap = { preco: number | null; fech_ant: number | null; hora: string | null }
type Resp = { agora: string; snapshots: Record<string, Snap | null>; barras: Record<string, { t: string; c: number }[]>; erro?: string }

const GIGANTES = Object.keys(PESOS_NDX)
const W_TOP = Object.values(PESOS_NDX).reduce((a, b) => a + b, 0)
const ACOES = [...new Set([...PANORAMA.filter((p) => !p.simbolo.includes('/')).map((p) => p.simbolo), ...GIGANTES])]
const CRIPTO = PANORAMA.filter((p) => p.simbolo.includes('/')).map((p) => p.simbolo)
const BARRAS = ['QQQ', ...GIGANTES]

const pct = (x: number | null | undefined, d = 2) => (x == null || !isFinite(x) ? '—' : `${x >= 0 ? '+' : ''}${(100 * x).toFixed(d)}%`)
const pp = (x: number) => `${x >= 0 ? '+' : ''}${(100 * x).toFixed(2)} p.p.`
const cor = (x: number | null | undefined) => (x == null ? '' : x > 0 ? 'verde' : x < 0 ? 'vermelho' : '')
const ret = (s: Snap | null | undefined) => (s?.preco && s?.fech_ant ? s.preco / s.fech_ant - 1 : null)

function horaNa(tz: string, d = new Date()) {
  const p = new Intl.DateTimeFormat('en-US', { timeZone: tz, weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(d)
  const g = (k: string) => p.find((x) => x.type === k)?.value ?? ''
  return { dia: g('weekday'), hm: `${g('hour').replace('24', '00')}:${g('minute')}` }
}
function dataNY(iso: string) { return new Date(iso).toLocaleDateString('en-CA', { timeZone: 'America/New_York' }) }
function hmNY(iso: string) { return new Date(iso).toLocaleTimeString('en-GB', { timeZone: 'America/New_York', hour: '2-digit', minute: '2-digit' }) }

// séries do último pregão regular (9:30–16:00 NY), em % sobre o fechamento do pregão anterior
function seriesDoDia(barras: Resp['barras']) {
  const q = barras.QQQ ?? []
  if (!q.length) return null
  const regular = (b: { t: string }) => { const h = hmNY(b.t); return h >= '09:30' && h < '16:00' }
  const ultimo = dataNY(q[q.length - 1].t)
  const tempos = q.filter((b) => dataNY(b.t) === ultimo && regular(b)).map((b) => b.t)
  if (!tempos.length) return null
  const caminho: Record<string, (number | null)[]> = {}
  for (const s of BARRAS) {
    const arr = barras[s] ?? []
    const ant = arr.filter((b) => dataNY(b.t) < ultimo && regular(b))
    const base = ant.length ? ant[ant.length - 1].c : null
    const mapa = new Map(arr.filter((b) => dataNY(b.t) === ultimo).map((b) => [b.t, b.c]))
    let ult: number | null = null
    caminho[s] = tempos.map((t) => { const c = mapa.get(t); if (c != null) ult = c; return base && ult ? ult / base - 1 : null })
  }
  const pontos = tempos.map((t, i) => {
    const qq = caminho.QQQ[i]
    let soma = 0, w = 0
    for (const s of GIGANTES) { const r = caminho[s][i]; if (r != null) { soma += PESOS_NDX[s] * r; w += PESOS_NDX[s] } }
    const giga = w > 0 ? soma / w : null
    const resto = qq != null && w > 0 ? (qq - soma) / (1 - w) : null
    return { t: Math.floor(new Date(t).getTime() / 1000) as UTCTimestamp, qqq: qq, giga, resto }
  })
  return { dia: ultimo, pontos }
}

export default function Mercado() {
  const [dados, setDados] = useState<Resp | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const [, setTique] = useState(0)

  useEffect(() => {
    let vivo = true
    async function buscar() {
      if (document.hidden) return
      const { data } = await supabase.auth.getSession()
      const q = `/api/mercado?acoes=${ACOES.join(',')}&cripto=${encodeURIComponent(CRIPTO.join(','))}&barras=${BARRAS.join(',')}`
      try {
        const r = await fetch(q, { headers: { Authorization: `Bearer ${data.session?.access_token ?? ''}` } })
        const j = (await r.json()) as Resp
        if (!vivo) return
        if (!r.ok || j.erro) setErro(j.erro ?? `Erro ${r.status}`)
        else { setDados(j); setErro(null) }
      } catch (e) { if (vivo) setErro(`Sem conexão com /api/mercado (${String(e)})`) }
    }
    buscar()
    const a = setInterval(buscar, 30_000), b = setInterval(() => setTique((x) => x + 1), 60_000)
    return () => { vivo = false; clearInterval(a); clearInterval(b) }
  }, [])

  const snaps = dados?.snapshots ?? {}
  const rq = ret(snaps.QQQ)
  const contrib = GIGANTES.map((s) => ({ s, w: PESOS_NDX[s], r: ret(snaps[s]) }))
    .map((x) => ({ ...x, c: x.r == null ? 0 : x.w * x.r })).sort((a, b) => Math.abs(b.c) - Math.abs(a.c))
  const somaTop = contrib.reduce((a, x) => a + x.c, 0)
  const resto = rq == null ? null : (rq - somaTop) / (1 - W_TOP)
  const pesoSubindo = contrib.filter((x) => (x.r ?? 0) > 0).reduce((a, x) => a + x.w, 0) / W_TOP
  const parte = rq != null && Math.abs(rq) > 0.0005 ? somaTop / rq : null
  const maxC = Math.max(0.0001, ...contrib.map((x) => Math.abs(x.c)))
  const divergencia = rq != null && resto != null && Math.sign(somaTop) !== Math.sign(resto) && Math.abs(somaTop / W_TOP) > 0.002 && Math.abs(resto) > 0.002
  const serie = useMemo(() => (dados ? seriesDoDia(dados.barras) : null), [dados])

  return (
    <>
      <header className="topo">
        <div>
          <div className="sub">Nasdaq-100 · preços da bolsa IEX via Alpaca · atualiza a cada 30 s {dados && `· ${new Date(dados.agora).toLocaleTimeString('pt-BR')}`}</div>
          <h1>Mercado agora</h1>
        </div>
      </header>
      {erro && <p className="aviso" role="alert">{erro}</p>}

      <section className="cartao" aria-label="Sessões">
        <div className="cab"><h2>Sessões</h2><span className="sub">horário de cada praça, dias úteis</span></div>
        <div className="sessoes">
          {SESSOES.map((s) => {
            const { dia, hm } = horaNa(s.tz)
            const aberta = !['Sat', 'Sun'].includes(dia) && hm >= s.abre && hm < s.fecha
            return <div key={s.nome} className={aberta ? 'sessao on' : 'sessao'}><b>{s.nome}</b><span>{s.abre}–{s.fecha}</span><span>{aberta ? 'aberta' : 'fechada'} · agora {hm}</span></div>
          })}
        </div>
      </section>

      <section className="kpis" aria-label="Controle do Nasdaq">
        <div className="cartao"><div className="rot">Nasdaq-100 (QQQ)</div><div className={`num ${cor(rq)}`}>{pct(rq)}</div><div className="rot">desde o fechamento anterior</div></div>
        <div className="cartao"><div className="rot">10 gigantes ({(100 * W_TOP).toFixed(0)}% do índice)</div><div className={`num ${cor(somaTop)}`}>{pp(somaTop)}</div><div className="rot">contribuição para o índice{parte != null && ` · ${(100 * parte).toFixed(0)}% do movimento`}</div></div>
        <div className="cartao"><div className="rot">Resto do índice (90 ações)</div><div className={`num ${cor(resto)}`}>{pct(resto)}</div><div className="rot">média ponderada das demais</div></div>
        <div className="cartao"><div className="rot">Peso dos gigantes subindo</div><div className="num">{(100 * pesoSubindo).toFixed(0)}%</div><div className="rot">{contrib.filter((x) => (x.r ?? 0) > 0).length} de {GIGANTES.length} no positivo</div></div>
      </section>
      {divergencia && (
        <p className="aviso" role="status">
          Divergência índice × componentes: os gigantes estão {somaTop > 0 ? 'segurando o índice para cima' : 'puxando o índice para baixo'} enquanto o resto do índice {resto! > 0 ? 'sobe' : 'cai'}.
        </p>
      )}

      <div className="linha">
        <section className="cartao largo" aria-label="Contribuição por ação">
          <div className="cab"><h2>Stock Control: quem move o índice</h2><span className="sub">pesos do QQQ, {PESOS_ASOF}</span></div>
          <table>
            <thead><tr><th>Ação</th><th>Peso</th><th>Variação</th><th>Contribuição</th><th style={{ width: '40%' }} aria-hidden="true"></th></tr></thead>
            <tbody>
              {contrib.map((x) => (
                <tr key={x.s}>
                  <td><a href={`#/ativo/${x.s}`}>{x.s}</a></td>
                  <td className="mono">{(100 * x.w).toFixed(1)}%</td>
                  <td className={`mono ${cor(x.r)}`}>{pct(x.r)}</td>
                  <td className={`mono ${cor(x.c)}`}>{pp(x.c)}</td>
                  <td aria-hidden="true"><div className="barra-c"><span className={x.c >= 0 ? 'pos' : 'neg'} style={{ width: `${(50 * Math.abs(x.c)) / maxC}%` }} /></div></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        <section className="cartao lateral" aria-label="Panorama">
          <div className="cab"><h2>Panorama</h2></div>
          {PANORAMA.map((p) => {
            const r = ret(snaps[p.simbolo])
            return <div key={p.simbolo} className="par"><span>{p.nome}<br /><span className="sub">{p.nota}</span></span><span className={`mono ${cor(r)}`}>{pct(r)}</span></div>
          })}
        </section>
      </div>

      <section className="cartao" aria-label="Gráfico do dia">
        <div className="cab"><h2>Índice × gigantes × resto no dia</h2><span className="sub">{serie ? `pregão de ${serie.dia.split('-').reverse().join('/')}, barras de 5 min` : 'sem barras do pregão'}</span></div>
        <div className="legenda"><span><i style={{ background: '#E6E9EF' }} />Nasdaq-100 (QQQ)</span><span><i style={{ background: '#7FB2FF' }} />10 gigantes (média ponderada)</span><span><i style={{ background: '#F5B759' }} />Resto do índice</span></div>
        {serie ? <GraficoDia pontos={serie.pontos} /> : <p className="vazio">Aguardando dados.</p>}
        <p className="sub">Quando a linha azul e a laranja se separam, o índice está sendo carregado por poucas ações. Leitura de contexto, não sinal de entrada.</p>
      </section>
    </>
  )
}

function GraficoDia({ pontos }: { pontos: { t: UTCTimestamp; qqq: number | null; giga: number | null; resto: number | null }[] }) {
  const ref = useRef<HTMLDivElement>(null)
  const chart = useRef<IChartApi | null>(null)
  useEffect(() => {
    if (!ref.current) return
    const c = createChart(ref.current, {
      autoSize: true,
      layout: { background: { type: ColorType.Solid, color: '#151A22' }, textColor: '#A9B1BE' },
      grid: { vertLines: { color: '#1C2330' }, horzLines: { color: '#1C2330' } },
      rightPriceScale: { borderColor: '#222833' },
      timeScale: { borderColor: '#222833', timeVisible: true, secondsVisible: false },
      localization: { priceFormatter: (v: number) => `${v >= 0 ? '+' : ''}${v.toFixed(2)}%`, timeFormatter: (t: number) => new Date(t * 1000).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }) },
    })
    chart.current = c
    return () => { c.remove(); chart.current = null }
  }, [])
  useEffect(() => {
    const c = chart.current
    if (!c) return
    const linhas: [keyof (typeof pontos)[number], string, number][] = [['qqq', '#E6E9EF', 2], ['giga', '#7FB2FF', 2], ['resto', '#F5B759', 2]]
    const series = linhas.map(([k, cor, w]) => {
      const s = c.addSeries(LineSeries, { color: cor, lineWidth: w as 1 | 2, priceLineVisible: false, lastValueVisible: true })
      s.setData(pontos.filter((p) => p[k] != null).map((p) => ({ time: p.t, value: 100 * (p[k] as number) })))
      return s
    })
    c.timeScale().fitContent()
    return () => { series.forEach((s) => c.removeSeries(s)) }
  }, [pontos])
  return <div ref={ref} className="grafico-dia" role="img" aria-label="Variação do Nasdaq-100, dos 10 gigantes e do resto do índice ao longo do dia" />
}
