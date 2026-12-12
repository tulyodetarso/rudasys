import { useEffect, useMemo, useState, type FormEvent } from 'react'
import { fmt, fmtData, resultadoR, supabase, type Trade } from '../lib/supabase'

const SAIDAS: Record<NonNullable<Trade['tipo_saida']>, string> = {
  loss: 'Loss pequeno (stop cheio)', zero_a_zero: 'Zero a zero', ganho_pequeno: 'Ganho pequeno (1–2:1)',
  grande_ganho: 'Grande ganho', grande_perda: 'Grande perda',
}

export default function Diario({ novo }: { novo: URLSearchParams }) {
  const [trades, setTrades] = useState<Trade[]>([])
  const [erro, setErro] = useState<string | null>(null)
  const [fechando, setFechando] = useState<Trade | null>(null)
  const preenchido = novo.get('novo')
  const [form, setForm] = useState({
    simbolo: preenchido ?? '', setup: 'caixote', classe_trade: novo.get('classe') === 'A' ? 'A' : 'B',
    data_entrada: new Date().toISOString().slice(0, 10), preco_entrada: novo.get('entrada') ?? '',
    stop_inicial: novo.get('stop') ?? '', quantidade: novo.get('qtd') ?? '', seguiu_sistema: true, notas: '',
  })
  const [abrirForm, setAbrirForm] = useState(!!preenchido)

  const carregar = () => supabase.from('trades').select('*').order('data_entrada', { ascending: false })
    .then(({ data, error }) => { if (error) setErro(error.message); setTrades((data ?? []) as Trade[]) })
  useEffect(() => { carregar() }, [])

  async function salvar(e: FormEvent) {
    e.preventDefault()
    const entrada = Number(form.preco_entrada), stop = Number(form.stop_inicial), qtd = Number(form.quantidade)
    if (!form.simbolo || !(entrada > 0) || !(stop > 0) || !(qtd > 0)) { setErro('Preencha ativo, entrada, stop e quantidade.'); return }
    if (stop >= entrada) { setErro('Para compra, o stop precisa ficar abaixo da entrada.'); return }
    const { error } = await supabase.from('trades').insert({
      simbolo: form.simbolo.toUpperCase(), setup: form.setup, classe_trade: form.classe_trade, data_entrada: form.data_entrada,
      preco_entrada: entrada, stop_inicial: stop, quantidade: qtd, risco_pct: form.classe_trade === 'A' ? 2 : 1,
      seguiu_sistema: form.seguiu_sistema, notas: form.notas || null, sinal_id: Number(novo.get('sinal')) || null,
    })
    if (error) { setErro(error.message); return }
    setErro(null); setAbrirForm(false); window.location.hash = '#/diario'; carregar()
  }

  async function encerrar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!fechando) return
    const f = new FormData(e.currentTarget)
    const preco = Number(f.get('preco_saida'))
    if (!(preco > 0)) { setErro('Informe o preço de saída.'); return }
    const { error } = await supabase.from('trades').update({
      data_saida: f.get('data_saida'), preco_saida: preco, tipo_saida: f.get('tipo_saida'),
    }).eq('id', fechando.id)
    if (error) { setErro(error.message); return }
    setFechando(null); carregar()
  }

  const fechados = trades.filter((t) => t.data_saida)
  const est = useMemo(() => {
    const rs = fechados.map((t) => resultadoR(t)!).filter((r) => r != null)
    if (!rs.length) return null
    const ganhos = rs.filter((r) => r > 0), perdas = rs.filter((r) => r <= 0)
    const media = (a: number[]) => a.reduce((x, y) => x + y, 0) / (a.length || 1)
    let seq = 0, pior = 0
    rs.slice().reverse().forEach((r) => { seq = r < 0 ? seq + 1 : 0; pior = Math.max(pior, seq) })
    return { n: rs.length, exp: media(rs), acerto: ganhos.length / rs.length, payoff: perdas.length ? media(ganhos) / Math.abs(media(perdas)) : null, pior,
      adesao: fechados.filter((t) => t.seguiu_sistema).length / fechados.length }
  }, [fechados])

  return (
    <>
      <header className="topo">
        <div><a href="#/">← Painel</a><h1>Diário e desempenho</h1></div>
        <button className="primario" onClick={() => setAbrirForm(!abrirForm)}>+ Registrar trade</button>
      </header>
      {erro && <p className="aviso" role="alert">{erro}</p>}

      <section className="kpis cinco" aria-label="Indicadores">
        <div className="cartao"><div className="rot">Expectativa</div><div className={`num ${est && est.exp > 0 ? 'verde' : ''}`}>{est ? fmt(est.exp) + 'R' : '—'}</div><div className="rot">{est?.n ?? 0} trades fechados</div></div>
        <div className="cartao"><div className="rot">Taxa de acerto</div><div className="num">{est ? fmt(est.acerto * 100, 0) + '%' : '—'}</div><div className="rot">no método: 20–40%</div></div>
        <div className="cartao"><div className="rot">Payoff</div><div className="num">{est?.payoff ? fmt(est.payoff, 1) + ' : 1' : '—'}</div><div className="rot">ganho médio ÷ perda média</div></div>
        <div className="cartao"><div className="rot">Pior sequência</div><div className="num">{est ? est.pior + ' stops' : '—'}</div><div className="rot">perdas seguidas</div></div>
        <div className="cartao"><div className="rot">Seguiu o sistema</div><div className="num">{est ? fmt(est.adesao * 100, 0) + '%' : '—'}</div><div className="rot">meta do Guia: 80%+</div></div>
      </section>

      {abrirForm && (
        <form className="cartao formulario" onSubmit={salvar}>
          <h2>Registrar entrada</h2>
          <div className="grade-form">
            <label>Ativo<input value={form.simbolo} onChange={(e) => setForm({ ...form, simbolo: e.target.value })} /></label>
            <label>Setup<select value={form.setup} onChange={(e) => setForm({ ...form, setup: e.target.value })}>
              {['caixote', 'caixinha', 'bandeira', 'triângulo', 'pullback EMA20', 'gap', 'canal', 'divergência oculta'].map((s) => <option key={s}>{s}</option>)}
            </select></label>
            <label>Tipo<select value={form.classe_trade} onChange={(e) => setForm({ ...form, classe_trade: e.target.value })}><option value="A">Trade A (2%)</option><option value="B">Fora da regra (1%)</option></select></label>
            <label>Data<input type="date" value={form.data_entrada} onChange={(e) => setForm({ ...form, data_entrada: e.target.value })} /></label>
            <label>Preço de entrada<input type="number" step="any" value={form.preco_entrada} onChange={(e) => setForm({ ...form, preco_entrada: e.target.value })} /></label>
            <label>Stop inicial<input type="number" step="any" value={form.stop_inicial} onChange={(e) => setForm({ ...form, stop_inicial: e.target.value })} /></label>
            <label>Quantidade<input type="number" step="any" value={form.quantidade} onChange={(e) => setForm({ ...form, quantidade: e.target.value })} /></label>
            <label className="caixa-check"><input type="checkbox" checked={form.seguiu_sistema} onChange={(e) => setForm({ ...form, seguiu_sistema: e.target.checked })} /> Segui o sistema</label>
          </div>
          <label>Notas<textarea value={form.notas} onChange={(e) => setForm({ ...form, notas: e.target.value })} /></label>
          <button className="primario">Salvar trade</button>
        </form>
      )}

      {fechando && (
        <form className="cartao formulario" onSubmit={encerrar}>
          <h2>Encerrar {fechando.simbolo}</h2>
          <div className="grade-form">
            <label>Data de saída<input name="data_saida" type="date" defaultValue={new Date().toISOString().slice(0, 10)} /></label>
            <label>Preço de saída<input name="preco_saida" type="number" step="any" /></label>
            <label>Tipo de saída<select name="tipo_saida">{Object.entries(SAIDAS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
          </div>
          <div className="botoes"><button className="primario">Encerrar</button><button type="button" className="chip" onClick={() => setFechando(null)}>Cancelar</button></div>
        </form>
      )}

      <section className="cartao" aria-label="Trades">
        <h2>Trades</h2>
        <div className="rolagem">
          <table>
            <thead><tr><th>Ativo</th><th>Setup</th><th>Entrada</th><th>Preço</th><th>Stop</th><th>Situação</th><th>Resultado</th><th>Em R</th><th>Seguiu?</th><th><span className="sr">Ação</span></th></tr></thead>
            <tbody>
              {trades.map((t) => {
                const r = resultadoR(t)
                const pct = t.preco_saida ? (t.preco_saida / t.preco_entrada - 1) * 100 : null
                return (
                  <tr key={t.id}>
                    <td><b>{t.simbolo}</b></td><td>{t.setup}</td><td>{fmtData(t.data_entrada)}</td>
                    <td className="mono">{fmt(t.preco_entrada)}</td><td className="mono">{fmt(t.stop_inicial)}</td>
                    <td>{t.data_saida ? `Fechado · ${SAIDAS[t.tipo_saida!] ?? ''}` : 'Aberto'}</td>
                    <td className={`mono ${pct != null && pct >= 0 ? 'verde' : 'vermelho'}`}>{pct == null ? '—' : (pct >= 0 ? '+' : '') + fmt(pct, 1) + '%'}</td>
                    <td className={`mono ${r != null && r >= 0 ? 'verde' : 'vermelho'}`}>{r == null ? '—' : (r >= 0 ? '+' : '') + fmt(r, 1) + 'R'}</td>
                    <td>{t.seguiu_sistema ? 'Sim' : 'Não'}</td>
                    <td>{!t.data_saida && <button className="link" onClick={() => setFechando(t)}>Encerrar</button>}</td>
                  </tr>
                )
              })}
              {!trades.length && <tr><td colSpan={10} className="vazio">Nenhum trade registrado ainda.</td></tr>}
            </tbody>
          </table>
        </div>
      </section>
    </>
  )
}
