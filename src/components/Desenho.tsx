import { useEffect, useRef, useState } from 'react'
import type { IChartApi, ISeriesApi, Logical, SeriesType } from 'lightweight-charts'

// Ferramentas de desenho por cima do gráfico (como no TradingView):
//  - Linha: dois cliques (linha de tendência, prolongada para a direita)
//  - Caixa: dois cliques (cantos opostos)
//  - Posição: três cliques (entrada, stop, alvo) -> mostra % de stop, % de ganho e quantos R
// Os pontos são guardados em "índice de candle + preço", então acompanham zoom e rolagem.

export type Ponto = { l: number; p: number }
export type Forma =
  | { tipo: 'linha'; a: Ponto; b: Ponto }
  | { tipo: 'caixa'; a: Ponto; b: Ponto }
  | { tipo: 'posicao'; entrada: Ponto; stop: number; alvo: number }
export type Ferramenta = 'nenhuma' | 'linha' | 'caixa' | 'posicao'

const COR = { linha: '#1E4FD8', caixa: '#6B5B95', ganho: 'rgba(46,125,50,', perda: 'rgba(198,40,40,' }
const pct = (x: number) => (x >= 0 ? '+' : '') + (x * 100).toFixed(2).replace('.', ',') + '%'

export function Ferramentas({ atual, escolher, desfazer, limpar, qtd }: {
  atual: Ferramenta; escolher: (f: Ferramenta) => void; desfazer: () => void; limpar: () => void; qtd: number
}) {
  const b = (f: Ferramenta, rot: string, dica: string) => (
    <button className={atual === f ? 'chip on' : 'chip'} title={dica} onClick={() => escolher(atual === f ? 'nenhuma' : f)}>{rot}</button>
  )
  return (
    <div className="ferramentas" role="toolbar" aria-label="Ferramentas de desenho">
      {b('linha', '╱ Linha', 'Linha de tendência: clique em dois pontos')}
      {b('caixa', '▭ Caixa', 'Caixa: clique em dois cantos opostos')}
      {b('posicao', '⇕ Posição', 'Posição: clique na entrada, depois no stop, depois no alvo')}
      <button className="chip" onClick={desfazer} disabled={!qtd}>↶ Desfazer</button>
      <button className="chip" onClick={limpar} disabled={!qtd}>Limpar</button>
    </div>
  )
}

export function CamadaDesenho({ chart, serie, formas, setFormas, ferramenta, setFerramenta }: {
  chart: IChartApi | null; serie: ISeriesApi<SeriesType> | null
  formas: Forma[]; setFormas: (f: Forma[]) => void
  ferramenta: Ferramenta; setFerramenta: (f: Ferramenta) => void
}) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const [cliques, setCliques] = useState<Ponto[]>([])
  const mouse = useRef<Ponto | null>(null)
  const estado = useRef({ formas, cliques, ferramenta })
  estado.current = { formas, cliques, ferramenta }

  useEffect(() => { setCliques([]) }, [ferramenta])

  // desenha a cada quadro (barato) para acompanhar zoom, rolagem e escala de preço
  useEffect(() => {
    if (!chart || !serie || !canvas.current) return
    const cv = canvas.current
    let rodando = true
    const ts = chart.timeScale()
    const X = (l: number) => ts.logicalToCoordinate(l as Logical)
    const Y = (p: number) => serie.priceToCoordinate(p)
    const quadro = () => {
      if (!rodando) return
      const pai = cv.parentElement!
      const dpr = window.devicePixelRatio || 1
      const w = pai.clientWidth, h = chart.panes()[0]?.getHeight() ?? pai.clientHeight
      if (cv.width !== w * dpr || cv.height !== h * dpr) {
        cv.width = w * dpr; cv.height = h * dpr; cv.style.width = w + 'px'; cv.style.height = h + 'px'
      }
      const g = cv.getContext('2d')!
      g.setTransform(dpr, 0, 0, dpr, 0, 0)
      g.clearRect(0, 0, w, h)
      const larguraUtil = w - (chart.priceScale('right').width() || 0)
      g.save(); g.beginPath(); g.rect(0, 0, larguraUtil, h); g.clip()
      const { formas, cliques, ferramenta } = estado.current
      const todas: Forma[] = [...formas]
      const m = mouse.current
      // prévia do que está sendo desenhado
      if (cliques.length && m) {
        if (ferramenta === 'linha') todas.push({ tipo: 'linha', a: cliques[0], b: m })
        if (ferramenta === 'caixa') todas.push({ tipo: 'caixa', a: cliques[0], b: m })
        if (ferramenta === 'posicao') {
          const e = cliques[0]
          const stop = cliques.length >= 2 ? cliques[1].p : m.p
          const alvo = cliques.length >= 2 ? m.p : e.p + (e.p - stop) * 2
          todas.push({ tipo: 'posicao', entrada: e, stop, alvo })
        }
      }
      for (const f of todas) {
        if (f.tipo === 'linha') {
          const x1 = X(f.a.l), y1 = Y(f.a.p), x2 = X(f.b.l), y2 = Y(f.b.p)
          if (x1 == null || y1 == null || x2 == null || y2 == null) continue
          const dx = x2 - x1, dy = y2 - y1
          const k = dx ? (larguraUtil - x1) / dx : 1   // prolonga até a borda direita
          g.strokeStyle = COR.linha; g.lineWidth = 1.5
          g.beginPath(); g.moveTo(x1, y1); g.lineTo(dx > 0 ? x1 + dx * k : x2, dx > 0 ? y1 + dy * k : y2); g.stroke()
          ;[[x1, y1], [x2, y2]].forEach(([x, y]) => { g.fillStyle = COR.linha; g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill() })
        } else if (f.tipo === 'caixa') {
          const x1 = X(f.a.l), y1 = Y(f.a.p), x2 = X(f.b.l), y2 = Y(f.b.p)
          if (x1 == null || y1 == null || x2 == null || y2 == null) continue
          g.fillStyle = 'rgba(107,91,149,0.10)'; g.strokeStyle = COR.caixa; g.lineWidth = 1.2
          g.fillRect(Math.min(x1, x2), Math.min(y1, y2), Math.abs(x2 - x1), Math.abs(y2 - y1))
          g.strokeRect(Math.min(x1, x2), Math.min(y1, y2), Math.abs(x2 - x1), Math.abs(y2 - y1))
          // linhas de 50% e 50% do 50% (75%), como o Rudá desenha
          const topo = Math.max(f.a.p, f.b.p), fundo = Math.min(f.a.p, f.b.p)
          ;[[0.5, '50%'], [0.75, '50% do 50%']].forEach(([fr, rot]) => {
            const y = Y(fundo + (topo - fundo) * (fr as number))
            if (y == null) return
            g.setLineDash([4, 3]); g.beginPath(); g.moveTo(Math.min(x1, x2), y); g.lineTo(Math.max(x1, x2), y); g.stroke(); g.setLineDash([])
            g.fillStyle = COR.caixa; g.font = '11px Inter, sans-serif'; g.fillText(rot as string, Math.max(x1, x2) + 4, y + 4)
          })
        } else {
          const xe = X(f.entrada.l), ye = Y(f.entrada.p), ys = Y(f.stop), ya = Y(f.alvo)
          if (xe == null || ye == null || ys == null || ya == null) continue
          const x2 = Math.min(larguraUtil, xe + 140)
          const compra = f.stop < f.entrada.p
          const risco = Math.abs(f.entrada.p - f.stop)
          const ganho = (f.alvo - f.entrada.p) * (compra ? 1 : -1)
          g.fillStyle = COR.ganho + '0.16)'; g.fillRect(xe, Math.min(ye, ya), x2 - xe, Math.abs(ya - ye))
          g.fillStyle = COR.perda + '0.16)'; g.fillRect(xe, Math.min(ye, ys), x2 - xe, Math.abs(ys - ye))
          g.strokeStyle = '#333'; g.lineWidth = 1; g.beginPath(); g.moveTo(xe, ye); g.lineTo(x2, ye); g.stroke()
          g.font = '600 11px Inter, sans-serif'
          const rotulo = (txt: string, y: number, cor: string) => {
            const lw = g.measureText(txt).width + 8
            g.fillStyle = cor; g.fillRect(xe + 4, y - 9, lw, 16)
            g.fillStyle = '#fff'; g.fillText(txt, xe + 8, y + 3)
          }
          const rr = risco > 0 ? ganho / risco : 0
          rotulo(`Alvo ${f.alvo.toFixed(2)} · ${pct((f.alvo - f.entrada.p) / f.entrada.p)} · ${rr.toFixed(1).replace('.', ',')}R`,
            ya + (compra ? -11 : 11), '#2E7D32')
          rotulo(`Stop ${f.stop.toFixed(2)} · ${pct((f.stop - f.entrada.p) / f.entrada.p)}`, ys + (compra ? 11 : -11), '#C62828')
          rotulo(`Entrada ${f.entrada.p.toFixed(2)} · ${compra ? 'compra' : 'venda'}`, ye, '#1E4FD8')
        }
      }
      g.restore()
      requestAnimationFrame(quadro)
    }
    requestAnimationFrame(quadro)
    return () => { rodando = false }
  }, [chart, serie])

  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') { setCliques([]); setFerramenta('nenhuma') } }
    window.addEventListener('keydown', esc)
    return () => window.removeEventListener('keydown', esc)
  }, [setFerramenta])

  const ponto = (e: React.PointerEvent): Ponto | null => {
    if (!chart || !serie) return null
    const r = canvas.current!.getBoundingClientRect()
    const l = chart.timeScale().coordinateToLogical(e.clientX - r.left)
    const p = serie.coordinateToPrice(e.clientY - r.top)
    return l == null || p == null ? null : { l: Math.round(l), p: Number(p) }
  }

  function clicar(e: React.PointerEvent) {
    const pt = ponto(e)
    if (!pt) return
    const c = [...cliques, pt]
    const fim = (f: Forma) => { setFormas([...formas, f]); setCliques([]); setFerramenta('nenhuma') }
    if (ferramenta === 'linha' && c.length === 2) return fim({ tipo: 'linha', a: c[0], b: c[1] })
    if (ferramenta === 'caixa' && c.length === 2) return fim({ tipo: 'caixa', a: c[0], b: c[1] })
    if (ferramenta === 'posicao' && c.length === 3) return fim({ tipo: 'posicao', entrada: c[0], stop: c[1].p, alvo: c[2].p })
    setCliques(c)
  }

  return (
    <>
    {ferramenta !== 'nenhuma' && <div className="dica-desenho">{dicaFerramenta(ferramenta, cliques.length)} · Esc cancela</div>}
    <canvas ref={canvas} className="camada-desenho"
      style={{ pointerEvents: ferramenta === 'nenhuma' ? 'none' : 'auto', cursor: ferramenta === 'nenhuma' ? 'default' : 'crosshair' }}
      onPointerMove={(e) => { mouse.current = ponto(e) }}
      onPointerLeave={() => { mouse.current = null }}
      onPointerDown={clicar} />
    </>
  )
}

export function dicaFerramenta(f: Ferramenta, n: number) {
  if (f === 'linha') return n ? 'Clique no segundo ponto da linha' : 'Clique no primeiro ponto da linha'
  if (f === 'caixa') return n ? 'Clique no canto oposto' : 'Clique num canto da caixa'
  if (f === 'posicao') return ['Clique no preço de entrada', 'Clique no stop', 'Clique no alvo'][Math.min(n, 2)]
  return ''
}
