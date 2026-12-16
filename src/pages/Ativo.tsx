import { useEffect, useRef, useState } from 'react'
import { CandlestickSeries, ColorType, createChart, HistogramSeries, LineSeries, LineStyle, type UTCTimestamp } from 'lightweight-charts'
import { fmt, fmtData, supabase, type Candle, type Sinal } from '../lib/supabase'
import { CamadaDesenho, Ferramentas, type Ferramenta, type Forma } from '../components/Desenho'
import type { IChartApi, ISeriesApi, SeriesType } from 'lightweight-charts'

// Padrão do gráfico do Rudá (TradingView, Aula 21): fundo claro, candles brancos e pretos,
// EMA 5 rosa · EMA 10 verde · EMA 20 azul · SMA 50 amarela (cores a confirmar com o layout dele)
const MEDIAS = [
  { n: 5, tipo: 'ema', cor: '#E8559A' }, { n: 10, tipo: 'ema', cor: '#43A047' },
  { n: 20, tipo: 'ema', cor: '#2962FF' }, { n: 50, tipo: 'sma', cor: '#D9C24A' },
] as const

const ITENS: { chave: Exclude<keyof Sinal['itens'], 'alvo'>; titulo: string }[] = [
  { chave: 'faixa', titulo: 'Faixa clara (topo e fundo por corpo)' },
  { chave: 'estrutura', titulo: 'Pivô respeitou 50% da caixa' },
  { chave: 'volume', titulo: 'Volume ≥ 1,3x a média no rompimento' },
  { chave: 'obv', titulo: 'OBV confirmando' },
  { chave: 'medias', titulo: 'Médias 5 > 10 > 20, perto do preço' },
  { chave: 'ignicao', titulo: 'Candle de ignição forte' },
  { chave: 'espaco', titulo: 'Espaço ≥ 1,5R até o topo anterior' },
]

const t = (d: string) => (Date.parse(d + 'T00:00:00Z') / 1000) as UTCTimestamp

function media(vals: number[], n: number, tipo: 'ema' | 'sma') {
  const out: (number | null)[] = []
  let e = vals[0]
  vals.forEach((v, i) => {
    if (tipo === 'ema') { e = i === 0 ? v : e + (2 / (n + 1)) * (v - e); out.push(i >= n - 1 ? e : null) }
    else out.push(i >= n - 1 ? vals.slice(i - n + 1, i + 1).reduce((a, b) => a + b, 0) / n : null)
  })
  return out
}

export default function Ativo({ simbolo, sinalId }: { simbolo: string; sinalId: number | null }) {
  const caixaGrafico = useRef<HTMLDivElement>(null)
  const [candles, setCandles] = useState<Candle[]>([])
  const [sinal, setSinal] = useState<Sinal | null>(null)
  const [radares, setRadares] = useState<Sinal[]>([])
  const [capital, setCapital] = useState(() => Number(localStorageGet('capital')) || 5000)
  const [api, setApi] = useState<{ chart: IChartApi; serie: ISeriesApi<SeriesType> } | null>(null)
  const [ferramenta, setFerramenta] = useState<Ferramenta>('nenhuma')
  const chaveDesenho = 'desenhos:' + simbolo
  // desenhos ficam salvos neste navegador por DATA (o banco guarda só os últimos 300 candles, que andam a cada dia)
  const [formas, setFormasEstado] = useState<Forma[]>([])
  const datas = candles.map((c) => c.data)
  const paraData = (l: number) => datas[Math.max(0, Math.min(datas.length - 1, l))] ?? ''
  const paraIndice = (d: string) => { const i = datas.indexOf(d); return i >= 0 ? i : datas.findIndex((x) => x > d) }
  const setFormas = (f: Forma[]) => {
    setFormasEstado(f)
    const pt = (x: { l: number; p: number }) => ({ d: paraData(x.l), p: x.p })
    localStorageSet(chaveDesenho, JSON.stringify(f.map((x) => x.tipo === 'posicao'
      ? { ...x, entrada: pt(x.entrada) } : { ...x, a: pt(x.a), b: pt(x.b) })))
  }
  useEffect(() => {
    if (!candles.length) return
    try {
      const salvos = JSON.parse(localStorageGet(chaveDesenho) ?? '[]') as any[]
      const pt = (x: { d: string; p: number }) => ({ l: paraIndice(x.d), p: x.p })
      setFormasEstado(salvos.map((x) => x.tipo === 'posicao' ? { ...x, entrada: pt(x.entrada) } : { ...x, a: pt(x.a), b: pt(x.b) }))
    } catch { setFormasEstado([]) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [candles, chaveDesenho])

  useEffect(() => {
    supabase.from('candles').select('data,open,high,low,close,volume').eq('simbolo', simbolo).order('data')
      .then(({ data }) => setCandles((data ?? []) as Candle[]))
    const q = supabase.from('sinais').select('*').eq('simbolo', simbolo).not('setup', 'like', 'radar_%')
    ;(sinalId ? q.eq('id', sinalId) : q.order('data', { ascending: false }).limit(1))
      .then(({ data }) => setSinal(((data ?? [])[0] as Sinal) ?? null))
    // figuras do radar (último pregão) para desenhar no gráfico
    const desde = new Date(Date.now() - 10 * 864e5).toISOString().slice(0, 10)
    supabase.from('sinais').select('*').eq('simbolo', simbolo).gte('data', desde)
      .in('setup', ['radar_caixinha', 'radar_caixona', 'radar_caixona_caixinha', 'radar_ltb', 'radar_triangulo'])
      .order('data', { ascending: false })
      .then(({ data }) => { const rs = (data ?? []) as Sinal[]; setRadares(rs.filter((x) => x.data === rs[0]?.data)) })
  }, [simbolo, sinalId])

  useEffect(() => {
    if (!caixaGrafico.current || !candles.length) return
    const chart = createChart(caixaGrafico.current, {
      autoSize: true,
      layout: { background: { type: ColorType.Solid, color: '#F4F4F4' }, textColor: '#333', panes: { separatorColor: '#DDD' } },
      grid: { vertLines: { color: '#E6E6E6' }, horzLines: { color: '#E6E6E6' } },
      rightPriceScale: { borderColor: '#CCC' }, timeScale: { borderColor: '#CCC' },
    })
    const velas = chart.addSeries(CandlestickSeries, {
      upColor: '#FFFFFF', downColor: '#111111', borderUpColor: '#111111', borderDownColor: '#111111',
      wickUpColor: '#111111', wickDownColor: '#111111',
    })
    velas.setData(candles.map((c) => ({ time: t(c.data), open: c.open, high: c.high, low: c.low, close: c.close })))
    const fech = candles.map((c) => c.close)
    MEDIAS.forEach((m) => {
      const s = chart.addSeries(LineSeries, { color: m.cor, lineWidth: 1, priceLineVisible: false, lastValueVisible: false })
      const v = media(fech, m.n, m.tipo)
      s.setData(candles.flatMap((c, i) => (v[i] == null ? [] : [{ time: t(c.data), value: v[i]! }])))
    })
    if (candles.some((c) => c.volume)) {
      const vol = chart.addSeries(HistogramSeries, { color: '#B5B5B5', priceFormat: { type: 'volume' } }, 1)
      vol.setData(candles.map((c) => ({ time: t(c.data), value: c.volume ?? 0 })))
      let obvAcum = 0
      const obv = chart.addSeries(LineSeries, { color: '#2962FF', lineWidth: 1, priceLineVisible: false }, 2)
      obv.setData(candles.map((c, i) => {
        if (i) obvAcum += Math.sign(c.close - candles[i - 1].close) * (c.volume ?? 0)
        return { time: t(c.data), value: obvAcum }
      }))
      chart.panes()[1]?.setHeight(80)
      chart.panes()[2]?.setHeight(80)
    }
    if (sinal) {
      const linha = (preco: number, cor: string, titulo: string, estilo = LineStyle.Solid) =>
        velas.createPriceLine({ price: preco, color: cor, lineWidth: 1, lineStyle: estilo, axisLabelVisible: true, title: titulo })
      linha(sinal.topo, '#333333', 'topo da caixa')
      linha(sinal.fundo, '#333333', 'fundo')
      linha(sinal.fundo + (sinal.topo - sinal.fundo) * 0.5, '#555555', '50%', LineStyle.Dashed)
      linha(sinal.fundo + (sinal.topo - sinal.fundo) * 0.75, '#888888', '50% do 50%', LineStyle.Dashed)
      linha(sinal.entrada, '#1E4FD8', 'entrada')
      linha(sinal.stop, '#C62828', 'stop técnico')
      if (sinal.obstaculo) linha(sinal.obstaculo, '#2E7D32', '1º obstáculo', LineStyle.Dashed)
    }
    // figuras do radar, traçadas como o Rudá: caixa pelos fechamentos, LTB pelos pavios, LTA pelos fundos
    const ultimaData = candles[candles.length - 1].data
    const primeira = candles[0].data
    const seg = (pts: { data: string; preco: number }[], cor: string, largura: 1 | 2 | 3 = 2, estilo = LineStyle.Solid) => {
      const p = pts.filter((x) => x.data >= primeira)
      if (p.length < 2) return
      const sr = chart.addSeries(LineSeries, { color: cor, lineWidth: largura, lineStyle: estilo, priceLineVisible: false,
        lastValueVisible: false, crosshairMarkerVisible: false })
      const unicos = new Map(p.map((x) => [x.data, x.preco]))
      sr.setData([...unicos].sort(([a], [b]) => a.localeCompare(b)).map(([d, v]) => ({ time: t(d), value: v })))
    }
    radares.forEach((r) => {
      const geo = ((r.itens ?? {}) as any).geo ?? {}
      ;(geo.caixas ?? []).forEach((cx: { de: string; ate: string; topo: number; fundo: number }, i: number, todas: unknown[]) => {
        const grande = todas.length > 1 && i === 0
        const cor = grande ? '#7A8BA8' : '#1E4FD8'
        seg([{ data: cx.de, preco: cx.topo }, { data: cx.ate, preco: cx.topo }], cor, grande ? 1 : 2)
        seg([{ data: cx.de, preco: cx.fundo }, { data: cx.ate, preco: cx.fundo }], cor, grande ? 1 : 2)
        if (!grande) seg([{ data: cx.ate, preco: cx.topo }, { data: ultimaData, preco: cx.topo }], cor, 1, LineStyle.Dashed)
      })
      if (geo.linha) seg(geo.linha, r.tipo_caixa === 'LTB' ? '#C62828' : '#1E4FD8', 2)
      if (geo.lta) seg(geo.lta, '#2E7D32', 2)
      velas.createPriceLine({ price: r.topo, color: '#1E4FD8', lineWidth: 1, lineStyle: LineStyle.Dotted,
        axisLabelVisible: true, title: `${r.tipo_caixa}: rompe acima` })
    })
    chart.timeScale().setVisibleLogicalRange({ from: Math.max(0, candles.length - 160), to: candles.length + 5 })
    setApi({ chart, serie: velas as ISeriesApi<SeriesType> })
    return () => { setApi(null); chart.remove() }
  }, [candles, sinal, radares])

  // 12/12: só a classe A é operável (caixa: retângulo + espaço + MM200 subindo + volume). B = só observar.
  const riscoPct = sinal?.classe_trade === 'A' ? 0.02 : 0
  const riscoUS = capital * riscoPct
  const qtd = sinal && sinal.risco_por_acao > 0 && riscoPct > 0 ? riscoUS / sinal.risco_por_acao : null
  const alvo = sinal?.itens?.alvo ?? null
  const alvoR = sinal && alvo && sinal.risco_por_acao > 0 ? (alvo - sinal.entrada) / sinal.risco_por_acao : null
  const posPct = qtd && capital > 0 ? (qtd * (sinal?.entrada ?? 0)) / capital : null
  const ultimo = candles[candles.length - 1]

  return (
    <>
      <header className="topo">
        <div className="titulo-ativo">
          <a href="#/">← Painel</a>
          <h1>{simbolo}</h1>
          {radares.map((r) => <span key={r.id} className="tag fase-armando" style={{ marginRight: 4 }}>Radar: {r.tipo_caixa} · rompe acima de {fmt(r.topo)}</span>)}
          {sinal && <span className={`tag ${sinal.classe_trade}`}>{sinal.classe_trade === 'descartar' ? 'Descartar' : 'Trade ' + sinal.classe_trade}</span>}
          {sinal && <span className="tag fase-rompendo">Caixote · {sinal.tipo_caixa} · {fmtData(sinal.data)}</span>}
        </div>
        {ultimo && <div className="mono sub">Último fechamento {fmt(ultimo.close)} em {fmtData(ultimo.data)}</div>}
      </header>

      <div className="linha">
        <section className="cartao largo" aria-label="Gráfico">
          <div className="legenda">
            {MEDIAS.map((m) => <span key={m.n}><i style={{ background: m.cor }} />{m.tipo.toUpperCase()} {m.n}</span>)}
            <span>Painéis de baixo: volume e OBV</span>
          </div>
          <Ferramentas atual={ferramenta} escolher={setFerramenta} qtd={formas.length}
            desfazer={() => setFormas(formas.slice(0, -1))} limpar={() => setFormas([])} />
          <div className="grafico-wrap">
            <div ref={caixaGrafico} className="grafico" />
            <CamadaDesenho chart={api?.chart ?? null} serie={api?.serie ?? null} formas={formas} setFormas={setFormas}
              ferramenta={ferramenta} setFerramenta={setFerramenta} />
          </div>
          {!candles.length && <p className="vazio">Sem candles deste ativo no banco ainda.</p>}
        </section>

        <aside className="lateral">
          {sinal && (
            <section className="cartao" aria-label="Checklist">
              <h2>Checklist do caixote · {sinal.nota}/7</h2>
              {ITENS.map((i) => (
                <div key={i.chave} className={sinal.itens[i.chave] ? 'check ok' : 'check nao'}>
                  <span aria-hidden="true">{sinal.itens[i.chave] ? '✓' : '✕'}</span>{i.titulo}
                </div>
              ))}
              {sinal.observacoes && <p className="aviso">{sinal.observacoes}</p>}
            </section>
          )}
          {sinal && (
            <section className="cartao" aria-label="Plano do trade">
              <h2>Plano do trade</h2>
              <div className="grade2">
                <div className="mini"><div className="rot">Entrada (fech. ou abertura seguinte)</div><div className="mono">{fmt(sinal.entrada)}</div></div>
                <div className="mini"><div className="rot">Stop (estrutura, não mexer)</div><div className="mono vermelho">{fmt(sinal.stop)}</div></div>
                <div className="mini"><div className="rot">Alvo (100% da caixa)</div><div className="mono verde">{alvo ? fmt(alvo) + (alvoR ? ' · ' + fmt(alvoR, 1) + 'R' : '') : '—'}</div></div>
                <div className="mini"><div className="rot">Espaço até o topo anterior</div><div className="mono">{sinal.espaco_r == null ? 'livre' : fmt(sinal.espaco_r, 1) + 'R'}</div></div>
              </div>
              <p className="sub">Gestão testada (2007–2026): sai no alvo ou no stop. Não proteger no 0x0 em 1R, não subir o stop
                pela EMA5 e não piramidar: no teste, tudo isso piorou o resultado.</p>
              {sinal.classe_trade !== 'A' && <p className="aviso">Este sinal não é trade A: só observar. No teste, a classe B não somou na carteira.</p>}
              <label htmlFor="capital">Capital da conta (US$)</label>
              <input id="capital" type="number" min={0} value={capital}
                onChange={(e) => { setCapital(Number(e.target.value)); localStorageSet('capital', e.target.value) }} />
              <div className="par"><span>Risco ({sinal.classe_trade === 'A' ? 'trade A, 2%' : 'não operar'})</span><b>US$ {fmt(riscoUS)}</b></div>
              <div className="par"><span>Tamanho da posição</span><b>{qtd ? fmt(qtd, 2) + ' ações' : '—'}</b></div>
              {posPct != null && <div className="par"><span>Quanto da conta ocupa</span><b>{fmt(posPct * 100, 0)}%</b></div>}
              {posPct != null && posPct > 1 && <p className="aviso">A posição passa do seu capital. Sem margem, compre só o que o saldo permite (o risco fica menor que 2%).</p>}
              <a className="primario" href={`#/diario?novo=${simbolo}&sinal=${sinal.id}&entrada=${sinal.entrada}&stop=${sinal.stop}&qtd=${qtd?.toFixed(2) ?? ''}&classe=${sinal.classe_trade}`}>
                Registrar entrada no diário
              </a>
            </section>
          )}
        </aside>
      </div>
    </>
  )
}

function localStorageGet(k: string) { try { return localStorage.getItem(k) } catch { return null } }
function localStorageSet(k: string, v: string) { try { localStorage.setItem(k, v) } catch { /* sem armazenamento */ } }
