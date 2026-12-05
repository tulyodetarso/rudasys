-- Base do sistema do método Rudá
-- Motor (GitHub Actions, chave de serviço) escreve: ativos, candles, sinais, execucoes.
-- Painel (usuário logado) lê tudo e escreve só os próprios trades.

create table if not exists public.ativos (
  simbolo        text primary key,
  classe         text not null check (classe in ('acao','forex','commodity','indice','cripto')),
  nome           text,
  na_tickmill    boolean not null default false,
  simbolo_tickmill text,
  lote_minimo    numeric,
  swap_compra    numeric,
  swap_venda     numeric,
  atualizado_em  timestamptz not null default now()
);

create table if not exists public.candles (
  simbolo  text not null references public.ativos(simbolo) on delete cascade,
  data     date not null,
  open     double precision not null,
  high     double precision not null,
  low      double precision not null,
  close    double precision not null,
  volume   double precision,
  primary key (simbolo, data)
);

create table if not exists public.sinais (
  id             bigint generated always as identity primary key,
  simbolo        text not null references public.ativos(simbolo) on delete cascade,
  setup          text not null default 'caixote',
  data           date not null,
  fase           text not null default 'rompendo' check (fase in ('armando','rompendo','esticado','descartado')),
  topo           double precision,
  fundo          double precision,
  inicio_caixa   date,
  candles_caixa  int,
  tipo_caixa     text,
  nota           int,
  classe_trade   text check (classe_trade in ('A','B','descartar')),
  entrada        double precision,
  stop           double precision,
  risco_por_acao double precision,
  obstaculo      double precision,
  espaco_r       double precision,
  itens          jsonb not null default '{}'::jsonb,
  observacoes    text,
  criado_em      timestamptz not null default now(),
  unique (simbolo, setup, data)
);
create index if not exists sinais_data_idx on public.sinais (data desc);

create table if not exists public.trades (
  id              bigint generated always as identity primary key,
  usuario         uuid not null default auth.uid() references auth.users(id) on delete cascade,
  sinal_id        bigint references public.sinais(id) on delete set null,
  simbolo         text not null,
  setup           text not null,
  classe_trade    text check (classe_trade in ('A','B')),
  data_entrada    date not null,
  preco_entrada   double precision not null,
  stop_inicial    double precision not null,
  quantidade      double precision not null,
  risco_pct       double precision,
  data_saida      date,
  preco_saida     double precision,
  tipo_saida      text check (tipo_saida in ('loss','zero_a_zero','ganho_pequeno','grande_ganho','grande_perda')),
  seguiu_sistema  boolean,
  notas           text,
  criado_em       timestamptz not null default now()
);

create table if not exists public.execucoes (
  id          bigint generated always as identity primary key,
  tarefa      text not null,
  inicio      timestamptz not null default now(),
  fim         timestamptz,
  ok          boolean,
  resumo      jsonb
);

-- Segurança: só usuário logado lê; motor escreve com a chave de serviço (que ignora RLS)
alter table public.ativos    enable row level security;
alter table public.candles   enable row level security;
alter table public.sinais    enable row level security;
alter table public.trades    enable row level security;
alter table public.execucoes enable row level security;

drop policy if exists "logado le ativos" on public.ativos;
create policy "logado le ativos" on public.ativos for select to authenticated using (true);
drop policy if exists "logado le candles" on public.candles;
create policy "logado le candles" on public.candles for select to authenticated using (true);
drop policy if exists "logado le sinais" on public.sinais;
create policy "logado le sinais" on public.sinais for select to authenticated using (true);
drop policy if exists "logado le execucoes" on public.execucoes;
create policy "logado le execucoes" on public.execucoes for select to authenticated using (true);
drop policy if exists "dono gerencia trades" on public.trades;
create policy "dono gerencia trades" on public.trades for all to authenticated
  using (usuario = auth.uid()) with check (usuario = auth.uid());
