import { useCallback, useEffect, useRef, useState } from 'react'
import {
  CandlestickSeries, ColorType, createChart, createSeriesMarkers, HistogramSeries, LineSeries, LineStyle,
  type UTCTimestamp,
} from 'lightweight-charts'
import { fmt, fmtData, supabase } from '../lib/supabase'
import { CamadaDesenho, Ferramentas, type Ferramenta, type Forma } from '../components/Desenho'
import type { IChartApi, ISeriesApi, SeriesType } from 'lightweight-charts'

// Rotulagem para o Modelo Olho: você vê a caixa só até o dia do rompimento (sem o futuro),
// dá o seu veredito como o Rudá daria, e só depois o sistema mostra o que aconteceu.

type Velas = { d: string[]; o: number[]; h: number[]; l: number[]; c: number[]; v: number[]; i_rompe: number }
type Candidato = {
  id: number; simbolo: string; classe_ativo: string; data: string; inicio_caixa: string; candles_caixa: number
  topo: number; fundo: number; entrada: number; stop: number; classe_regra: string; nota: number
  itens: Record<string, boolean>; resultado: { r: number | null; tipo_saida: string; dias: number; mfe_r: number | null }
  velas: Velas
}
type Veredito = 'A' | 'B' | 'nao' | 'pular'

const SETUPS = [
  'Caixote / caixinha', 'Rompimento de LTB', 'Rompimento de canal', 'Triângulo', 'Bandeira / flâmula',
  'Pullback (saída de)', 'OCO / topo duplo', 'Nenhum setup',
]
const MOTIVOS = [
  'Caixa mal definida', 'Estrutura fraca (perdeu 50%)', 'Esticado', 'Parabólico até o topo',
  'Sem volume / OBV', 'Obstáculo perto', 'Médias contra', 'Contexto ruim (tendência de baixa)', 'Caixa perfeita',
  'Stop curto demais (Rudá poria abaixo do gap / candle anterior)', 'Eu teria entrado antes',
]
const TIPO_SAIDA: Record<string, string> = {
  alvo: 'bateu o alvo de 100%', stop: 'stopou', stop_gap: 'stopou no gap', invalidou: 'voltou para dentro da caixa (saída)',
  tempo: 'saiu por tempo (60 candles)', em_aberto: 'ainda em aberto',
  esticado_alem_do_alvo: 'rompeu já além do alvo de 100% (esticado: o Rudá não entra)',
}
const MEDIAS = [{ n: 5, cor: '#E8559A' }, { n: 10, cor: '#43A047' }, { n: 20, cor: '#2962FF' }, { n: 50, cor: '#D9C24A', sma: true }]
const ts = (d: string) => (Date.parse(d + 'T00:00:00Z') / 1000) as UTCTimestamp

function media(vals: number[], n: number, sma = false) {
  let e = vals[0]
  return vals.map((v, i) => {
    if (!sma) { e = i === 0 ? v : e + (2 / (n + 1)) * (v - e); return i >= n - 1 ? e : null }
    return i >= n - 1 ? vals.slice(i - n + 1, i + 1).reduce((a, b) => a + b, 0) / n : null
  })
}

function Grafico({ cand, revelar, formas, setFormas }: { cand: Candidato; revelar: boolean; formas: Forma[]; setFormas: (f: Forma[]) => void }) {
  const ref = useRef<HTMLDivElement>(null)
  const [api, setApi] = useState<{ chart: IChartApi; serie: ISeriesApi<SeriesType> } | null>(null)
  const [ferramenta, setFerramenta] = useState<Ferramenta>('nenhuma')
  useEffect(() => {
    if (!ref.current) return
    const v = cand.velas
    const fim = revelar ? v.d.length : v.i_rompe + 1
    const idx = [...Array(fim).keys()]
    const chart = createChart(ref.current, {
      autoSize: true,
      layout: { background: { type: ColorType.Solid, color: '#F4F4F4' }, textColor: '#333', panes: { separatorColor: '#DDD' } },
      grid: { vertLines: { color: '#E6E6E6' }, horzLines: { color: '#E6E6E6' } },
      rightPriceScale: { borderColor: '#CCC' }, timeScale: { borderColor: '#CCC' },
    })
    const velas = chart.addSeries(CandlestickSeries, {
      upColor: '#FFFFFF', downColor: '#111111', borderUpColor: '#111111', borderDownColor: '#111111',
      wickUpColor: '#111111', wickDownColor: '#111111',
    })
    velas.setData(idx.map((i) => ({ time: ts(v.d[i]), open: v.o[i], high: v.h[i], low: v.l[i], close: v.c[i] })))
    const todos = v.c
    MEDIAS.forEach((m) => {
      const s = chart.addSeries(LineSeries, { color: m.cor, lineWidth: 1, priceLineVisible: false, lastValueVisible: false })
      const val = media(todos, m.n, m.sma)
      s.setData(idx.flatMap((i) => (val[i] == null ? [] : [{ time: ts(v.d[i]), value: val[i]! }])))
    })
    if (v.v.some((x) => x > 0)) {
      const vol = chart.addSeries(HistogramSeries, { color: '#B5B5B5', priceFormat: { type: 'volume' } }, 1)
      vol.setData(idx.map((i) => ({ time: ts(v.d[i]), value: v.v[i] })))
      let acc = 0
      const obv = chart.addSeries(LineSeries, { color: '#2962FF', lineWidth: 1, priceLineVisible: false }, 2)
      obv.setData(idx.map((i) => {
        if (i) acc += Math.sign(v.c[i] - v.c[i - 1]) * v.v[i]
        return { time: ts(v.d[i]), value: acc }
      }))
      chart.panes()[1]?.setHeight(70)
      chart.panes()[2]?.setHeight(70)
    }
    const linha = (p: number, cor: string, t: string, e = LineStyle.Solid) =>
      velas.createPriceLine({ price: p, color: cor, lineWidth: 1, lineStyle: e, axisLabelVisible: true, title: t })
    const alt = cand.topo - cand.fundo
    linha(cand.topo, '#333', 'topo')
    linha(cand.fundo, '#333', 'fundo')
    linha(cand.fundo + alt * 0.5, '#666', '50%', LineStyle.Dashed)
    linha(cand.fundo + alt * 0.75, '#999', '50% do 50%', LineStyle.Dotted)
    if (revelar) {
      linha(cand.stop, '#C62828', 'stop')
      const alvo = cand.topo + alt
      linha(alvo, '#2E7D32', alvo <= cand.entrada ? 'alvo 100% (já passou: esticado)' : 'alvo 100%', LineStyle.Dashed)
    }
    const iIni = v.d.indexOf(cand.inicio_caixa)
    createSeriesMarkers(velas, [
      ...(iIni >= 0 ? [{ time: ts(v.d[iIni]), position: 'belowBar' as const, color: '#555', shape: 'arrowUp' as const, text: 'início da caixa' }] : []),
      { time: ts(v.d[v.i_rompe]), position: 'aboveBar' as const, color: '#1E4FD8', shape: 'arrowDown' as const, text: 'rompimento' },
    ])
    chart.timeScale().setVisibleLogicalRange({ from: Math.max(0, v.i_rompe - cand.candles_caixa - Math.max(25, cand.candles_caixa)), to: Math.max(fim, v.i_rompe + 8) + 2 })
    setApi({ chart, serie: velas as ISeriesApi<SeriesType> })
    return () => { setApi(null); chart.remove() }
  }, [cand, revelar])
  return (
    <>
      <Ferramentas atual={ferramenta} escolher={setFerramenta} qtd={formas.length}
        desfazer={() => setFormas(formas.slice(0, -1))} limpar={() => setFormas([])} />
      <div className="grafico-wrap">
        <div ref={ref} className="grafico" />
        <CamadaDesenho chart={api?.chart ?? null} serie={api?.serie ?? null} formas={formas} setFormas={setFormas}
          ferramenta={ferramenta} setFerramenta={setFerramenta} />
      </div>
    </>
  )
}

// guarda os desenhos com a data de cada ponto (o índice sozinho só vale para esta janela de velas)
function comDatas(formas: Forma[], d: string[]) {
  const dt = (l: number) => d[Math.max(0, Math.min(d.length - 1, l))]
  return formas.map((f) => f.tipo === 'posicao'
    ? { ...f, entrada: { ...f.entrada, data: dt(f.entrada.l) } }
    : { ...f, a: { ...f.a, data: dt(f.a.l) }, b: { ...f.b, data: dt(f.b.l) } })
}

export default function Rotular() {
  const [cand, setCand] = useState<Candidato | null>(null)
  const [feitos, setFeitos] = useState<{ candidato_id: number; veredito: Veredito; classe_regra?: string }[]>([])
  const [total, setTotal] = useState(0)
  const [motivos, setMotivos] = useState<string[]>([])
  const [setup, setSetup] = useState('')
  const [formas, setFormas] = useState<Forma[]>([])
  const [dado, setDado] = useState<Veredito | null>(null)
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(true)

  const proxima = useCallback(async () => {
    setCarregando(true); setErro(''); setDado(null); setMotivos([]); setSetup(''); setFormas([])
    const { data: rs } = await supabase.from('rotulos').select('candidato_id,veredito,candidatos(classe_regra)')
    const lista = (rs ?? []).map((r: any) => ({ candidato_id: r.candidato_id, veredito: r.veredito, classe_regra: r.candidatos?.classe_regra }))
    setFeitos(lista)
    const { count } = await supabase.from('candidatos').select('id', { count: 'exact', head: true })
    setTotal(count ?? 0)
    let q = supabase.from('candidatos').select('*').order('ordem').limit(1)
    if (lista.length) q = q.not('id', 'in', `(${lista.map((r) => r.candidato_id).join(',')})`)
    const { data, error } = await q
    if (error) setErro(error.message)
    setCand(((data ?? [])[0] as Candidato) ?? null)
    setCarregando(false)
  }, [])

  useEffect(() => { proxima() }, [proxima])

  async function responder(v: Veredito) {
    if (!cand) return
    const { error } = await supabase.from('rotulos').insert({ candidato_id: cand.id, veredito: v, motivos, setup: setup || null, desenhos: comDatas(formas, cand.velas.d) })
    if (error) { setErro(error.message); return }
    setDado(v)
    setFeitos((f) => [...f, { candidato_id: cand.id, veredito: v, classe_regra: cand.classe_regra }])
  }

  const aprovouRegra = (c?: string) => c === 'A' || c === 'B'
  const comparaveis = feitos.filter((f) => f.classe_regra && f.veredito !== 'pular')
  const concorda = comparaveis.filter((f) => (f.veredito !== 'nao') === aprovouRegra(f.classe_regra)).length
  const r = cand?.resultado?.r

  return (
    <>
      <header className="topo">
        <div>
          <h1>Treinar o olho</h1>
          <div className="sub">Julgue a caixa como o Rudá julgaria, só com o que se via no dia do rompimento.</div>
        </div>
        <div className="kpis">
          <div className="mini"><div className="rot">Rotuladas</div><div className="mono">{feitos.length} / {total}</div></div>
          <div className="mini"><div className="rot">Concorda com a regra</div><div className="mono">{comparaveis.length ? Math.round((100 * concorda) / comparaveis.length) + '%' : '—'}</div></div>
        </div>
      </header>

      {erro && <p className="aviso">{erro}</p>}
      {!carregando && !cand && <p className="vazio">{total ? 'Tudo rotulado. Quando o motor publicar mais candidatos, eles aparecem aqui.' : 'Ainda não há candidatos publicados pelo motor.'}</p>}

      {cand && (
        <div className="linha">
          <section className="cartao largo" aria-label="Gráfico da caixa">
            <div className="legenda">
              <span><b>{cand.simbolo}</b> · rompimento em {fmtData(cand.data)} · caixa de {cand.candles_caixa} candles</span>
              {MEDIAS.map((m) => <span key={m.n}><i style={{ background: m.cor }} />{m.sma ? 'SMA' : 'EMA'} {m.n}</span>)}
            </div>
            <Grafico cand={cand} revelar={!!dado} formas={formas} setFormas={setFormas} />
          </section>

          <aside className="lateral">
            {!dado ? (
              <section className="cartao" aria-label="Seu veredito">
                <h2>O que o Rudá faria?</h2>
                <p className="sub">1. Que setup você enxerga aqui?</p>
                <div className="botoes">
                  {SETUPS.map((m) => (
                    <button key={m} className={setup === m ? 'chip on' : 'chip'} onClick={() => setSetup(setup === m ? '' : m)}>{m}</button>
                  ))}
                </div>
                <p className="sub">2. Motivos (opcional, ajuda o modelo a aprender o porquê):</p>
                <div className="botoes">
                  {MOTIVOS.map((m) => (
                    <button key={m} className={motivos.includes(m) ? 'chip on' : 'chip'}
                      onClick={() => setMotivos((x) => (x.includes(m) ? x.filter((y) => y !== m) : [...x, m]))}>{m}</button>
                  ))}
                </div>
                <div className="botoes">
                  <button className="primario" onClick={() => responder('A')}>Trade A (2%)</button>
                  <button className="primario" onClick={() => responder('B')}>Trade B (1%)</button>
                  <button className="link" onClick={() => responder('nao')}>Não vale</button>
                  <button className="link" onClick={() => responder('pular')}>Não sei / pular</button>
                </div>
              </section>
            ) : (
              <section className="cartao" aria-label="O que aconteceu">
                <h2>Você disse: {dado === 'nao' ? 'não vale' : dado === 'pular' ? 'pulou' : 'Trade ' + dado}{setup ? ' · ' + setup : ''}</h2>
                <div className="par"><span>A regra do sistema disse</span>
                  <b>{cand.classe_regra === 'fora_da_regra' ? 'fora dos limites' : cand.classe_regra === 'descartar' ? 'descartar' : 'Trade ' + cand.classe_regra} ({cand.nota}/7)</b></div>
                <div className="par"><span>O que aconteceu (regras do caixote)</span><b>{TIPO_SAIDA[cand.resultado?.tipo_saida] ?? cand.resultado?.tipo_saida}</b></div>
                <div className="par"><span>Resultado</span>
                  <b className={r != null && r > 0 ? 'verde' : 'vermelho'}>{r == null ? '—' : (r > 0 ? '+' : '') + fmt(r, 2) + 'R'}</b></div>
                <div className="par"><span>Melhor ponto antes de sair</span><b>{cand.resultado?.mfe_r == null ? '—' : fmt(cand.resultado.mfe_r, 1) + 'R'}</b></div>
                <p className="sub">O resultado não diz se o seu olho estava certo: trade bom também stopa. O modelo aprende das duas coisas separadas.</p>
                <button className="primario" onClick={proxima}>Próxima caixa</button>
              </section>
            )}
          </aside>
        </div>
      )}
    </>
  )
}
