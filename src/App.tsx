import { useEffect, useState } from 'react'
import type { Session } from '@supabase/supabase-js'
import { supabase } from './lib/supabase'
import Login from './pages/Login'
import Painel from './pages/Painel'
import Ativo from './pages/Ativo'
import Diario from './pages/Diario'
import Rotular from './pages/Rotular'
import Radar from './pages/Radar'
import Agora from './pages/Agora'

// Rotas simples por hash: #/ · #/ativo/NVDA?sinal=12 · #/diario
function useRota() {
  const [hash, setHash] = useState(window.location.hash || '#/')
  useEffect(() => {
    const f = () => setHash(window.location.hash || '#/')
    window.addEventListener('hashchange', f)
    return () => window.removeEventListener('hashchange', f)
  }, [])
  const [caminho, busca] = hash.slice(1).split('?')
  return { partes: caminho.split('/').filter(Boolean), params: new URLSearchParams(busca ?? '') }
}

export default function App() {
  const [sessao, setSessao] = useState<Session | null | undefined>(undefined)
  const { partes, params } = useRota()

  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => setSessao(data.session))
    const { data } = supabase.auth.onAuthStateChange((_e, s) => setSessao(s))
    return () => data.subscription.unsubscribe()
  }, [])

  if (sessao === undefined) return <div className="carregando">Carregando…</div>
  if (!sessao) return <Login />

  const pagina = partes[0] ?? ''
  const menu = [
    { href: '#/', rotulo: 'Painel da semana', ativo: pagina === '' },
    { href: '#/agora', rotulo: 'Rompendo agora (17h20)', ativo: pagina === 'agora' },
    { href: '#/radar', rotulo: 'Radar (armando)', ativo: pagina === 'radar' },
    { href: '#/diario', rotulo: 'Diário e desempenho', ativo: pagina === 'diario' },
    { href: '#/rotular', rotulo: 'Treinar o olho', ativo: pagina === 'rotular' },
  ]

  return (
    <div className="app">
      <nav className="menu" aria-label="Menu">
        <div className="marca">Sistema Rudá</div>
        {menu.map((m) => (
          <a key={m.href} href={m.href} className={m.ativo ? 'item atual' : 'item'}>{m.rotulo}</a>
        ))}
        <div className="rodape-menu">
          <span>{sessao.user.email}</span>
          <button className="link" onClick={() => supabase.auth.signOut()}>Sair</button>
        </div>
      </nav>
      <main className="conteudo">
        {pagina === '' && <Painel />}
        {pagina === 'ativo' && partes[1] && <Ativo simbolo={partes[1]} sinalId={Number(params.get('sinal')) || null} />}
        {pagina === 'diario' && <Diario novo={params} />}
        {pagina === 'rotular' && <Rotular />}
        {pagina === 'agora' && <Agora />}
        {pagina === 'radar' && <Radar />}
      </main>
    </div>
  )
}
