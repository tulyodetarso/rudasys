import { useState, type FormEvent } from 'react'
import { supabase } from '../lib/supabase'

export default function Login() {
  const [email, setEmail] = useState('')
  const [senha, setSenha] = useState('')
  const [modo, setModo] = useState<'entrar' | 'criar'>('entrar')
  const [msg, setMsg] = useState<string | null>(null)
  const [ocupado, setOcupado] = useState(false)

  async function enviar(e: FormEvent) {
    e.preventDefault()
    setMsg(null)
    if (!email || senha.length < 8) {
      setMsg('Informe o e-mail e uma senha de pelo menos 8 caracteres.')
      return
    }
    setOcupado(true)
    const r = modo === 'entrar'
      ? await supabase.auth.signInWithPassword({ email, password: senha })
      : await supabase.auth.signUp({ email, password: senha, options: { emailRedirectTo: window.location.origin } })
    setOcupado(false)
    if (r.error) setMsg(r.error.message)
    else if (modo === 'criar' && !r.data.session) setMsg('Conta criada. Confirme pelo link enviado ao seu e-mail e depois entre.')
  }

  return (
    <div className="login">
      <form onSubmit={enviar} className="cartao login-cartao">
        <h1>Sistema Rudá</h1>
        <p className="sub">{modo === 'entrar' ? 'Entre para ver o painel.' : 'Crie seu acesso (uma vez só).'}</p>
        <label htmlFor="email">E-mail</label>
        <input id="email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <label htmlFor="senha">Senha</label>
        <input id="senha" type="password" autoComplete={modo === 'entrar' ? 'current-password' : 'new-password'}
          value={senha} onChange={(e) => setSenha(e.target.value)} />
        {msg && <p className="aviso" role="alert">{msg}</p>}
        <button className="primario" disabled={ocupado}>{modo === 'entrar' ? 'Entrar' : 'Criar acesso'}</button>
        <button type="button" className="link" onClick={() => { setModo(modo === 'entrar' ? 'criar' : 'entrar'); setMsg(null) }}>
          {modo === 'entrar' ? 'Primeiro acesso? Criar conta' : 'Já tenho acesso'}
        </button>
      </form>
    </div>
  )
}
