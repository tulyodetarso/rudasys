import { useEffect, useMemo, useState } from 'react'
import { fmt, fmtData, supabase, type Sinal } from '../lib/supabase'

// Radar: lista de observação. Só a figura armando e a distância até o rompimento — sem entrada, stop ou alvo.
type Det = {
  dist_atr?: number; dist_pct?: number; toques?: number; fechamento?: number
  obv_lidera?: boolean; acima_mm200?: boolean; mm200_subindo?: boolean; volume_secando?: boolean
  caixona_topo?: number; caixona_candles?: number; altura_pct?: number
}

const SETUPS = ['radar_caixinha', 'radar_caixona', 'radar_caixona_caixinha', 'radar_ltb', 'radar_triangulo']
const FIGURAS = ['todas', 'caixinha', 'caixona', 'caixona + caixinha', 'LTB', 'triângulo'] as const

export default function Radar() {
  const [linhas, setLinhas] = useState<Sinal[]>([])
  const [dia, setDia] = useState<string | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const [figura, setFigura] = useState<(typeof FIGURAS)[number]>('todas')
  const [soObv, setSoObv] = useState(false)
  const [so200, setSo200] = useState(false)
  const [maxDist, setMaxDist] = useState(2)
  const [copiado, setCopiado] = useState(false)

  useEffect(() => {
    // uma consulta só, pelo índice de data (a busca por "like" na tabela inteira era lenta)
    const desde = new Date(Date.now() - 10 * 864e5).toISOString().slice(0, 10)
    supabase.from('sinais').select('*').gte('data', desde).in('setup', SETUPS).order('data', { ascending: false }).limit(5000)
      .then(({ data, error }) => {
        if (error) { setErro(error.message); return }
        const rs = (data ?? []) as Sinal[]
        const d = rs[0]?.data ?? null
        setDia(d)
        setLinhas(rs.filter((x) => x.data === d))
      })
  }, [])

  const visiveis = useMemo(() => linhas
    .map((s) => ({ s, d: (s.itens ?? {}) as unknown as Det }))
    .filter(({ s, d }) => (figura === 'todas' || s.tipo_caixa === figura)
      && (!soObv || d.obv_lidera) && (!so200 || d.acima_mm200) && (d.dist_pct ?? 99) <= maxDist)
    .sort((a, b) => (Number(b.d.obv_lidera) - Number(a.d.obv_lidera)) || ((a.d.dist_atr ?? 9) - (b.d.dist_atr ?? 9))),
  [linhas, figura, soObv, so200, maxDist])

  const tickers = Array.from(new Set(visiveis.map(({ s }) => s.simbolo)))
  const copiar = () => {
    navigator.clipboard?.writeText(tickers.join(',')).then(() => { setCopiado(true); setTimeout(() => setCopiado(false), 2000) })
  }
  const selo = (ok: boolean | undefined, txt: string) => ok ? <span className="tag A" style={{ marginRight: 4 }}>{txt}</span> : null

  return (
    <>
      <header className="topo">
        <div>
          <div className="sub">Lista de observação · atualiza toda noite depois do fechamento {dia && `· pregão de ${fmtData(dia)}`}</div>
          <h1>Radar: figuras armando</h1>
        </div>
      </header>
      {erro && <p className="aviso" role="alert">{erro}</p>}

      <section className="cartao" aria-label="Como ler">
        <p className="sub" style={{ margin: 0 }}>
          Ações do S&amp;P 500 com caixinha, caixona, LTB ou triângulo <b>ainda sem romper</b> e encostadas no nível de
          rompimento (até 0,5 ATR ou 2%). Caixa traçada pelos fechamentos, LTB pelos pavios, como o Rudá.
          Não há entrada, stop nem alvo: coloque no radar e decida quando romper.
          <b> OBV liderando</b> = OBV já na máxima de 20 dias com o preço ainda abaixo da sua (o scanner do curso).
        </p>
      </section>

      <section className="cartao" aria-label="Radar">
        <div className="cab">
          <h2>{visiveis.length} figuras · {tickers.length} ações</h2>
          <div className="botoes">
            {FIGURAS.map((f) => (
              <button key={f} className={figura === f ? 'chip on' : 'chip'} onClick={() => setFigura(f)}>
                {f === 'todas' ? 'Todas' : f}
              </button>
            ))}
          </div>
        </div>
        <div className="botoes" style={{ margin: '8px 0', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
          <button className={soObv ? 'chip on' : 'chip'} onClick={() => setSoObv(!soObv)}>Só OBV liderando</button>
          <button className={so200 ? 'chip on' : 'chip'} onClick={() => setSo200(!so200)}>Só acima da MM200</button>
          <label className="sub">Até&nbsp;
            <select value={maxDist} onChange={(e) => setMaxDist(Number(e.target.value))}>
              {[0.5, 1, 2].map((v) => <option key={v} value={v}>{v}%</option>)}
            </select>&nbsp;do rompimento</label>
          <button className="chip" onClick={copiar} disabled={!tickers.length}>
            {copiado ? 'Copiado!' : 'Copiar lista (TradingView)'}
          </button>
        </div>
        <div className="rolagem">
          <table>
            <thead><tr><th>Ação</th><th>Figura</th><th>Rompe acima de</th><th>Fechamento</th><th>Falta</th><th>Tamanho</th><th>Qualidade</th><th><span className="sr">Abrir</span></th></tr></thead>
            <tbody>
              {visiveis.map(({ s, d }) => (
                <tr key={s.id}>
                  <td><b>{s.simbolo}</b></td>
                  <td>{s.tipo_caixa}</td>
                  <td className="mono">{fmt(s.topo)}</td>
                  <td className="mono">{fmt(d.fechamento)}</td>
                  <td className="mono">{fmt(d.dist_pct, 2)}% · {fmt(d.dist_atr, 2)} ATR</td>
                  <td className="sub">{s.candles_caixa} candles · {d.toques} toques
                    {d.caixona_topo ? ` · caixona até ${fmt(d.caixona_topo)}` : ''}</td>
                  <td>{selo(d.obv_lidera, 'OBV liderando')}{selo(d.acima_mm200, 'acima MM200')}
                    {selo(d.mm200_subindo, 'MM200 subindo')}{selo(d.volume_secando, 'volume secando')}
                    {s.tipo_caixa === 'LTB' && !d.acima_mm200 ? <span className="sub">reversão (abaixo da 200)</span> : null}</td>
                  <td>
                    <a href={`#/ativo/${s.simbolo}`}>Gráfico</a>{' · '}
                    <a href={`https://www.tradingview.com/chart/?symbol=${s.simbolo}`} target="_blank" rel="noreferrer">TradingView</a>
                  </td>
                </tr>
              ))}
              {!visiveis.length && <tr><td colSpan={8} className="vazio">{dia ? 'Nada com esses filtros.' : 'O radar ainda não rodou. Ele roda de segunda a sexta depois do fechamento.'}</td></tr>}
            </tbody>
          </table>
        </div>
      </section>
    </>
  )
}
