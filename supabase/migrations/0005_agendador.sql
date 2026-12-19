-- Agendador próprio do rudasys: o Supabase dispara as rodadas no horário certo (o cron do GitHub atrasava 3 h).
-- Antes de funcionar, guarde no Vault um token do GitHub com o nome github_dispatch_token
-- (fine-grained, só o repositório rudasys, permissão Actions: read and write).
create extension if not exists pg_cron;
create extension if not exists pg_net;

create schema if not exists privado;
revoke all on schema privado from public, anon, authenticated;

create table if not exists privado.disparos (
  id bigint generated always as identity primary key,
  workflow text not null,
  em timestamptz not null default now(),
  pedido bigint  -- id em net._http_response, para conferir a resposta do GitHub
);
alter table privado.disparos enable row level security;

create or replace function privado.disparar(p_workflow text) returns void
language plpgsql security definer set search_path = '' as $$
declare v_token text; v_id bigint;
begin
  if p_workflow not in ('motor-agora.yml', 'motor-semana.yml') then
    raise exception 'workflow não permitido';
  end if;
  select decrypted_secret into v_token from vault.decrypted_secrets where name = 'github_dispatch_token';
  if v_token is null then raise exception 'sem token'; end if;
  select net.http_post(
    url := 'https://api.github.com/repos/tulyodetarso/rudasys/actions/workflows/' || p_workflow || '/dispatches',
    body := '{"ref":"main"}'::jsonb,
    headers := jsonb_build_object('Authorization', 'Bearer ' || v_token, 'Accept', 'application/vnd.github+json',
                                  'Content-Type', 'application/json', 'User-Agent', 'rudasys')
  ) into v_id;
  insert into privado.disparos (workflow, pedido) values (p_workflow, v_id);
end $$;

-- 15h20 de NY: o pg_cron só conhece UTC, então roda nos dois horários possíveis e confere a hora de NY
create or replace function privado.agenda_agora() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if extract(hour from now() at time zone 'America/New_York') = 15 then
    perform privado.disparar('motor-agora.yml');
  end if;
end $$;

-- botão "Rodar agora" do painel: só usuário logado, no máximo uma vez a cada 3 minutos
create or replace function public.rodar_agora() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'faça login'; end if;
  if exists (select 1 from privado.disparos where workflow = 'motor-agora.yml' and em > now() - interval '3 minutes') then
    raise exception 'já tem uma rodada em andamento, espere 3 minutos';
  end if;
  perform privado.disparar('motor-agora.yml');
end $$;

revoke all on all functions in schema privado from public, anon, authenticated;
revoke all on function public.rodar_agora() from public, anon;
grant execute on function public.rodar_agora() to authenticated;

select cron.schedule('rudasys-agora', '20 19,20 * * 1-5', 'select privado.agenda_agora()');
select cron.schedule('rudasys-semana', '45 23 * * 0', $$select privado.disparar('motor-semana.yml')$$);
