-- Rotulagem: qual setup você enxerga na caixa (caixote, LTB, canal...) e a opção de pular.
alter table public.rotulos add column if not exists setup text;
alter table public.rotulos drop constraint if exists rotulos_veredito_check;
alter table public.rotulos add constraint rotulos_veredito_check check (veredito in ('A', 'B', 'nao', 'pular'));
