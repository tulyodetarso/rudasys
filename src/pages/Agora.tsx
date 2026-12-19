import { useEffect, useState } from 'react'
import { fmt, fmtData, supabase } from '../lib/supabase'

// Rompendo agora: rodada de pré-fechamento. Lê o arquivo publicado no branch `agora` (o candle do dia é parcial,
// por isso nada disso vai para o banco). Não é sinal de entrada.
type Linha = {
  simbolo: string; estado: 'rompendo' | 'quase'; figura: string; nivel: number; preco: number; dist_pct: number
  obv: 'antes' | 'junto' | 'não'; selos: Record<'obv' | 'acima_mm200' | 'mm200_subindo' | 'volume_secando', boolean>
  n_selos: number; esticado: boolean; candle_cheio: boolean; vetado_balanco: boolean
}
type Arquivo = { status: string; gerado_em_ny: string; dado_de_ny: string; pregao: string; ativos: number; faltaram: number; linhas: Linha[] }

const URL_AGORA = 'https://raw.githubusercontent.com/tulyodetarso/rudasys/agora/agora.json'
const URL_GITHUB = 'https://github.com/tulyodetarso/rudasys/actions/workflows/motor-agora.yml'
const hojeNY = () => new Date().toLocaleDateString('en-CA', { timeZone: 'America/New_York' })

export default function Agora() {
  const [r, setR] = useState<Arquivo | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const [soObv, setSoObv] = useState(true)

  const [aviso, setAviso] = useState<string | null>(null)
  const [semToken, setSemToken] = useState(false)
  const [rodando, setRodando] = useState(false)

  const ler = () => fetch(`${URL_AGORA}?t=${Date.now()}`, { cache: 'no-store' })
    .then((x) => { if (!x.ok) throw new Error(`arquivo indisponível (${x.status})`); return x.json() as Promise<Arquivo> })

  useEffect(() => { ler().then(setR).catch((e: Error) => setErro(e.message)) }, [])

  // dispara a rodada e espera o arquivo novo aparecer (costuma levar de 2 a 6 minutos)
  const rodar = async () => {
    setRodando(true); setSemToken(false); setAviso('Disparando a rodada…')
    const antes = r?.gerado_em_ny
    try {
      const { error } = await supabase.rpc('rodar_agora')
      // PGRST202 = a função ainda não existe no banco; "sem token" = falta guardar o token do GitHub
      if (error && (error.code === 'PGRST202' || error.message.includes('sem token'))) { setSemToken(true); setAviso(null); return }
      if (error) throw error
      setAviso('Rodando. A lista aparece aqui em alguns minutos; pode deixar a tela aberta.')
      for (let i = 0; i < 40; i++) {
        await new Promise((f) => setTimeout(f, 15000))
        const novo = await ler().catch(() => null)
        if (novo && novo.gerado_em_ny !== antes) { setR(novo); setErro(null); setAviso('Lista atualizada.'); return }
      }
      setAviso('A rodada está demorando mais que o normal. Recarregue a página daqui a pouco.')
    } catch (e) {
      setAviso(`Não consegui disparar: ${(e as Error).message}`)
    } finally {
      setRodando(false)
    }
  }

  const linhas = (r?.linhas ?? []).filter((x) => !x.vetado_balanco && (!soObv || x.obv !== 'não'))
  const antigo = r && (r.status !== 'aberto' || r.pregao !== hojeNY())
  const tabela = (estado: Linha['estado'], titulo: string) => {
    const ls = linhas.filter((x) => x.estado === estado)
    return (
      <section className="cartao" aria-label={titulo}>
        <div className="cab"><h2>{titulo} · {ls.length}</h2></div>
        <div className="rolagem">
          <table>
            <thead><tr><th>Ação</th><th>Figura</th><th>OBV</th><th>Nível</th><th>Preço na rodada</th><th>Selos</th><th>Atenção</th><th><span className="sr">Abrir</span></th></tr></thead>
            <tbody>
              {ls.map((x) => (
                <tr key={x.simbolo}>
                  <td><b>{x.simbolo}</b></td>
                  <td>{x.figura}</td>
                  <td>{x.obv === 'antes' ? <span className="tag A">antes do preço</span> : x.obv === 'junto' ? 'junto (parcial)' : 'sem OBV'}</td>
                  <td className="mono">{fmt(x.nivel)}</td>
                  <td className="mono">{fmt(x.preco)} ({x.dist_pct < 0 ? '+' : '−'}{fmt(Math.abs(x.dist_pct))}%)</td>
                  <td className="sub">{x.n_selos}/4{x.selos.acima_mm200 ? ' · acima MM200' : ''}{x.selos.mm200_subindo ? ' · MM200 subindo' : ''}{x.selos.volume_secando ? ' · volume secou na figura' : ''}</td>
                  <td className="sub">{[x.esticado && 'esticado', estado === 'rompendo' && !x.candle_cheio && 'candle não está cheio'].filter(Boolean).join(' · ') || '—'}</td>
                  <td><a href={`https://www.tradingview.com/chart/?symbol=${x.simbolo}`} target="_blank" rel="noreferrer">TradingView</a></td>
                </tr>
              ))}
              {!ls.length && <tr><td colSpan={8} className="vazio">{r ? 'Nenhuma com esses filtros.' : erro ? '—' : 'Carregando…'}</td></tr>}
            </tbody>
          </table>
        </div>
      </section>
    )
  }

  return (
    <>
      <header className="topo">
        <div>
          <div className="sub">Antes do fechamento · roda às 15h20 de Nova York {r && `· pregão de ${fmtData(r.pregao)}, preços das ${r.dado_de_ny.slice(11)} de NY`}</div>
          <h1>Rompendo agora</h1>
        </div>
      </header>
      {erro && <p className="aviso" role="alert">Não consegui ler a última rodada: {erro}</p>}
      {antigo && <p className="aviso" role="status">
        {r.status === 'simulação' ? 'Simulação com o último pregão já fechado, só para ver a tela.'
          : r.status === 'incompleto' ? 'Rodada incompleta: faltou preço de muitas ações.'
          : r.status === 'fechado' ? 'O pregão estava fechado na hora da rodada.' : 'Esta lista não é de hoje.'}
      </p>}
      <section className="cartao" aria-label="Como ler">
        <p className="sub" style={{ margin: 0 }}>
          São as figuras que estavam armando no fechamento anterior. O candle de hoje ainda não fechou: <b>confira o preço
          no gráfico às 15h55 de Nova York</b>, porque o rompimento pode voltar. Volume e OBV do dia são parciais.
          Aqui os preços são do Yahoo e podem atrasar; no Telegram eles vêm ao vivo.
        </p>
        <div className="botoes" style={{ marginTop: 8 }}>
          <button className={soObv ? 'chip on' : 'chip'} onClick={() => setSoObv(!soObv)}>Só com OBV</button>
          <button className="chip" onClick={rodar} disabled={rodando}>{rodando ? 'Rodando…' : 'Rodar agora'}</button>
        </div>
      </section>
      {aviso && <p className="aviso" role="status">{aviso}</p>}
      {semToken && <p className="aviso" role="status">
        O disparo direto ainda não foi configurado. Por enquanto, <a href={URL_GITHUB} target="_blank" rel="noreferrer">abra
        no GitHub</a> e toque em “Run workflow”.
      </p>}
      {tabela('rompendo', 'Rompendo')}
      {tabela('quase', 'Quase (até 0,5%)')}
    </>
  )
}
