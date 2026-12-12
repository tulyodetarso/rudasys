import { createClient } from '@supabase/supabase-js'

// Chave publicável: feita para ficar no navegador. Os dados são protegidos pelas
// regras de segurança (RLS) do banco: só usuário logado lê, e cada um só vê os próprios trades.
const URL = 'https://sctixbtukmndevmgzwia.supabase.co'
const CHAVE_PUBLICA = 'sb_publishable_ATTOUjF1WRaBgWLSBzEUBQ_6pNhxFqZ'

export const supabase = createClient(URL, CHAVE_PUBLICA)

export type Itens = Partial<Record<'faixa' | 'estrutura' | 'volume' | 'obv' | 'medias' | 'ignicao' | 'espaco', boolean>> & { alvo?: number | null }

export type Sinal = {
  id: number
  simbolo: string
  setup: string
  data: string
  fase: 'armando' | 'rompendo' | 'esticado' | 'descartado'
  topo: number
  fundo: number
  inicio_caixa: string
  candles_caixa: number
  tipo_caixa: string
  nota: number
  classe_trade: 'A' | 'B' | 'descartar'
  entrada: number
  stop: number
  risco_por_acao: number
  obstaculo: number | null
  espaco_r: number | null
  itens: Itens
  observacoes: string | null
}

export type Candle = { data: string; open: number; high: number; low: number; close: number; volume: number | null }

export type Trade = {
  id: number
  sinal_id: number | null
  simbolo: string
  setup: string
  classe_trade: 'A' | 'B' | null
  data_entrada: string
  preco_entrada: number
  stop_inicial: number
  quantidade: number
  risco_pct: number | null
  data_saida: string | null
  preco_saida: number | null
  tipo_saida: 'loss' | 'zero_a_zero' | 'ganho_pequeno' | 'grande_ganho' | 'grande_perda' | null
  seguiu_sistema: boolean | null
  notas: string | null
}

/** Resultado de um trade em R (1R = distância entre entrada e stop inicial). */
export function resultadoR(t: Trade, precoAtual?: number): number | null {
  const saida = t.preco_saida ?? precoAtual
  const risco = t.preco_entrada - t.stop_inicial
  if (saida == null || risco === 0) return null
  return (saida - t.preco_entrada) / risco
}

export const fmt = (v: number | null | undefined, casas = 2) =>
  v == null || Number.isNaN(v) ? '—' : v.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas })

export const fmtData = (d: string | null | undefined) => (d ? d.slice(8, 10) + '/' + d.slice(5, 7) + '/' + d.slice(2, 4) : '—')
