-- O que você desenhou no gráfico ao rotular (linhas, caixas, posição com stop e alvo).
alter table public.rotulos add column if not exists desenhos jsonb not null default '[]';
