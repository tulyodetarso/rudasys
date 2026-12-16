import { useEffect, useMemo, useState } from 'react'
import { fmt, fmtData, resultadoR, supabase, type Sinal, type Trade } from '../lib/supabase'

const ROTULO_FASE: Record<Sinal['fase'], string> = {
  rompendo: 'Rompeu', armando: 'Armando', esticado: 'Esticado: esperar pullback', descartado: 'Descartado',
}

function nyAgora() {
  // horário de execução: 15:55 de Nova York, mostrado no horário local de quem abre o painel
  const hoje = new Date()
  const ny = new Date(hoje.toLocaleString('en-US', { timeZone: 'America/New_York' }))
  const dif = hoje.getTime() - ny.getTime()
  const alvo = new Date(ny); alvo.setHours(15, 55, 0, 0)
  return new Date(alvo.getTime() + dif).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })
}

export default function Painel() {
  const [sinais, setSinais] = useState<Sinal[]>([])
  const [abertos, setAbertos] = useState<Trade[]>([])
  const [ultimaRodada, setUltimaRodada] = useState<string | null>(null)
  const [filtro, setFiltro] = useState<'todos' | 'A' | 'validos'>('validos')
  const [erro, setErro] = useState<string | null>(null)

  useEffect(() => {
    const desde = new Date(Date.now() - 14 * 864e5).toISOString().slice(0, 10)
    Promise.all([
      supabase.from('sinais').select('*').gte('data', desde).not('setup', 'like', 'radar_%').order('data', { ascending: false }).order('nota', { ascending: false }),
      supabase.from('trades').select('*').is('data_saida', null),
      supabase.from('execucoes').select('fim, ok').order('inicio', { ascending: false }).limit(1),
    ]).then(([s, t, e]) => {
      if (s.error || t.error) setErro((s.error ?? t.error)!.message)
      setSinais((s.data ?? []) as Sinal[])
      setAbertos((t.data ?? []) as Trade[])
      setUltimaRodada(e.data?.[0]?.fim ?? null)
    })
  }, [])

  const ultimoArmando = sinais.filter((s) => s.fase === 'armando')[0]?.data
  const armando = sinais.filter((s) => s.fase === 'armando' && s.data === ultimoArmando && s.classe_trade !== 'descartar')
    .sort((a, b) => (a.classe_trade === b.classe_trade ? b.nota - a.nota : a.classe_trade === 'A' ? -1 : 1))
  const visiveis = useMemo(() => sinais.filter((s) => s.fase !== 'armando').filter((s) =>
    filtro === 'todos' ? true : filtro === 'A' ? s.classe_trade === 'A' : s.classe_trade !== 'descartar'), [sinais, filtro])
  const ultimoDia = sinais[0]?.data
  const doUltimoDia = sinais.filter((s) => s.data === ultimoDia && s.classe_trade !== 'descartar' && s.fase !== 'armando')

  return (
    <>
      <header className="topo">
        <div>
          <div className="sub">Sinais dos últimos 14 dias {ultimaRodada && `· motor rodou ${new Date(ultimaRodada).toLocaleString('pt-BR')}`}</div>
          <h1>Painel da semana</h1>
        </div>
      </header>
      {erro && <p className="aviso" role="alert">{erro}</p>}

      <section className="kpis" aria-label="Resumo">
        <div className="cartao"><div className="rot">Sinais válidos (14 dias)</div><div className="num">{sinais.filter((s) => s.classe_trade !== 'descartar').length}</div><div className="rot">trade A: {sinais.filter((s) => s.classe_trade === 'A').length}</div></div>
        <div className="cartao"><div className="rot">Último pregão analisado</div><div className="num azul">{doUltimoDia.length}</div><div className="rot">{fmtData(ultimoDia)} · rompimentos válidos</div></div>
        <div className="cartao"><div className="rot">Armando (pode romper)</div><div className="num">{armando.length}</div><div className="rot">trade A: {armando.filter((s) => s.classe_trade === 'A').length}</div></div>
        <div className="cartao"><div className="rot">Trades abertos</div><div className="num">{abertos.length}</div><div className="rot">registrados no diário</div></div>
        <div className="cartao"><div className="rot">Janela de execução</div><div className="num">{nyAgora()}</div><div className="rot">15:55 de Nova York, no seu horário</div></div>
      </section>

      <section className="cartao" aria-label="Armando">
        <div className="cab"><h2>Armando: o rompimento que pode vir</h2>
          <span className="sub">Caixinha de pré-rompimento encostada no topo da caixona, ou LT + caixinha. Gatilho: fechar acima do preço.</span></div>
        <div className="rolagem">
          <table>
            <thead><tr><th>Ativo</th><th>Figura</th><th>Tipo</th><th>Gatilho (fechar acima)</th><th>Stop previsto</th><th>Leitura</th><th><span className="sr">Abrir</span></th></tr></thead>
            <tbody>
              {armando.map((s) => (
                <tr key={s.id}>
                  <td><b>{s.simbolo}</b></td>
                  <td>{s.setup === 'ltb' ? 'LT + caixinha' : 'Caixona + caixinha'} · {s.candles_caixa} candles</td>
                  <td><span className={`tag ${s.classe_trade}`}>{s.classe_trade === 'A' ? 'Trade A' : 'Observar'}</span></td>
                  <td className="mono">{fmt(s.entrada)}</td>
                  <td className="mono vermelho">{fmt(s.stop)}</td>
                  <td className="sub">{(s.observacoes ?? '').replace(/^armando:[^;]*;?\s*/, '') || '—'}</td>
                  <td><a href={`#/ativo/${s.simbolo}?sinal=${s.id}`}>Abrir</a></td>
                </tr>
              ))}
              {!armando.length && <tr><td colSpan={7} className="vazio">Nada armando no último pregão.</td></tr>}
            </tbody>
          </table>
        </div>
      </section>

      <div className="linha">
        <section className="cartao largo" aria-label="Candidatos">
          <div className="cab">
            <h2>Rompimentos e pullbacks</h2>
            <div className="botoes">
              {(['validos', 'A', 'todos'] as const).map((f) => (
                <button key={f} className={filtro === f ? 'chip on' : 'chip'} onClick={() => setFiltro(f)}>
                  {f === 'validos' ? 'Válidos' : f === 'A' ? 'Trade A' : 'Todos'}
                </button>
              ))}
            </div>
          </div>
          <div className="rolagem">
            <table>
              <thead><tr><th>Ativo</th><th>Data</th><th>Caixa</th><th>Tipo</th><th>Fase</th><th>Checklist</th><th>Espaço</th><th><span className="sr">Abrir</span></th></tr></thead>
              <tbody>
                {visiveis.map((s) => (
                  <tr key={s.id}>
                    <td><b>{s.simbolo}</b></td>
                    <td>{fmtData(s.data)}</td>
                    <td>{s.setup === 'caixote' ? 'caixote v1 · ' : ''}{s.tipo_caixa} · {s.candles_caixa} candles</td>
                    <td><span className={`tag ${s.classe_trade}`}>{s.classe_trade === 'descartar' ? 'Descartar' : s.classe_trade === 'A' ? 'Trade A' : 'Observar'}</span></td>
                    <td><span className={`tag fase-${s.fase}`}>{ROTULO_FASE[s.fase]}</span></td>
                    <td className="mono">{s.nota}/{s.setup === 'caixote' ? 7 : 4}</td>
                    <td className="mono">{s.espaco_r == null ? 'livre' : fmt(s.espaco_r, 1) + 'R'}</td>
                    <td><a href={`#/ativo/${s.simbolo}?sinal=${s.id}`}>Abrir</a></td>
                  </tr>
                ))}
                {!visiveis.length && <tr><td colSpan={8} className="vazio">Nenhum sinal ainda. O motor roda de segunda a sexta depois do fechamento.</td></tr>}
              </tbody>
            </table>
          </div>
        </section>

        <aside className="lateral">
          <section className="cartao">
            <h2>Posições abertas</h2>
            {abertos.map((t) => (
              <div key={t.id} className="par"><span>{t.simbolo} · {t.setup}</span><span className="mono">{fmt(resultadoR(t), 1)}R</span></div>
            ))}
            {!abertos.length && <p className="rot">Nenhuma. Registre no diário quando entrar.</p>}
          </section>
          <section className="cartao">
            <h2>Antes de operar</h2>
            <ul className="regras">
              <li>Se não está no screener, não existe.</li>
              <li>O meio do caminho não se opera.</li>
              <li>Véspera de balanço ou evento: não abrir.</li>
              <li>Após 3 stops no dia, pare.</li>
            </ul>
          </section>
        </aside>
      </div>
    </>
  )
}
