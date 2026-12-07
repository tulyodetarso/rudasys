-- Rotulagem (Modelo Olho): caixas candidatas do detector generoso e o seu veredito em cada uma.

create table if not exists public.candidatos (
  id bigint generated always as identity primary key,
  simbolo text not null,
  classe_ativo text not null,
  data date not null,                 -- dia do rompimento
  inicio_caixa date not null,
  candles_caixa int not null,
  topo double precision not null,
  fundo double precision not null,
  entrada double precision not null,
  stop double precision not null,
  classe_regra text not null,         -- A | B | descartar | fora_da_regra (o que a regra calibrada disse)
  nota int,
  itens jsonb,
  feats jsonb,
  resultado jsonb,                    -- r, tipo_saida, dias, mfe_r (só mostrado DEPOIS do seu veredito)
  velas jsonb not null,               -- {d:[],o:[],h:[],l:[],c:[],v:[], i_rompe:int}
  ordem double precision not null default random(),
  criado_em timestamptz not null default now(),
  unique (simbolo, data, inicio_caixa)
);
create index if not exists candidatos_ordem on public.candidatos (ordem);

create table if not exists public.rotulos (
  id bigint generated always as identity primary key,
  candidato_id bigint not null references public.candidatos(id) on delete cascade,
  usuario uuid not null default auth.uid(),
  veredito text not null check (veredito in ('A', 'B', 'nao')),
  motivos text[] not null default '{}',
  nota_livre text,
  criado_em timestamptz not null default now(),
  unique (candidato_id, usuario)
);

alter table public.candidatos enable row level security;
alter table public.rotulos enable row level security;

drop policy if exists "logado lê candidatos" on public.candidatos;
create policy "logado lê candidatos" on public.candidatos for select to authenticated using (true);

drop policy if exists "dono gerencia rotulos" on public.rotulos;
create policy "dono gerencia rotulos" on public.rotulos for all to authenticated
  using (usuario = auth.uid()) with check (usuario = auth.uid());
