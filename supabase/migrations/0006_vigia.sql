-- Vigia do radar: confere no GitHub se a rodada deu sinal de vida e, se não deu, avisa no Telegram.
-- Fica no Supabase de propósito: funciona mesmo quando o problema é no GitHub.
-- Precisa de dois segredos no Vault: telegram_bot_token e telegram_chat_id.
create table if not exists privado.vigia (
  id bigint generated always as identity primary key,
  ramo text not null,
  em timestamptz not null default now(),
  pedido bigint not null,
  resultado text
);
alter table privado.vigia enable row level security;

create or replace function privado.avisar(p_texto text) returns void
language plpgsql security definer set search_path = '' as $$
declare v_token text; v_chat text;
begin
  select decrypted_secret into v_token from vault.decrypted_secrets where name = 'telegram_bot_token';
  select decrypted_secret into v_chat from vault.decrypted_secrets where name = 'telegram_chat_id';
  if v_token is null or v_chat is null then raise exception 'faltam os segredos do Telegram no Vault'; end if;
  perform net.http_post(
    url := 'https://api.telegram.org/bot' || trim(v_token) || '/sendMessage',
    body := jsonb_build_object('chat_id', trim(v_chat), 'text', p_texto));
end $$;

-- passo 1: pergunta ao GitHub quando o sinal foi atualizado (a resposta chega depois)
create or replace function privado.vigia_perguntar(p_ramo text, p_hora_ny int) returns void
language plpgsql security definer set search_path = '' as $$
declare v_id bigint; v_token text;
begin
  if extract(hour from now() at time zone 'America/New_York') <> p_hora_ny then return; end if;
  select decrypted_secret into v_token from vault.decrypted_secrets where name = 'github_dispatch_token';
  select net.http_get(
    url := 'https://api.github.com/repos/tulyodetarso/rudasys/commits/' || p_ramo,
    headers := jsonb_build_object('User-Agent', 'rudasys', 'Accept', 'application/vnd.github+json')
               || case when v_token is null then '{}'::jsonb else jsonb_build_object('Authorization', 'Bearer ' || v_token) end
  ) into v_id;
  insert into privado.vigia (ramo, pedido) values (p_ramo, v_id);
end $$;

-- passo 2: lê a resposta; sem sinal nos últimos p_min minutos, avisa
create or replace function privado.vigia_conferir(p_ramo text, p_min int, p_texto text) returns void
language plpgsql security definer set search_path = '' as $$
declare v record; v_quando timestamptz;
begin
  select g.id, r.status_code, r.content into v
    from privado.vigia g left join net._http_response r on r.id = g.pedido
   where g.ramo = p_ramo and g.resultado is null and g.em > now() - interval '15 minutes'
   order by g.id desc limit 1;
  if v.id is null then return; end if;
  if v.status_code = 200 then
    v_quando := ((v.content::jsonb) -> 'commit' -> 'committer' ->> 'date')::timestamptz;
  end if;
  if v_quando > now() - make_interval(mins => p_min) then
    update privado.vigia set resultado = 'ok' where id = v.id;
  else
    update privado.vigia set resultado = 'avisou' where id = v.id;
    perform privado.avisar(p_texto);
  end if;
end $$;

revoke all on all functions in schema privado from public, anon, authenticated;

-- 15h28 e 15h30 de NY (17h28 e 17h30 em Brasília no inverno de lá)
select cron.schedule('vigia-agora-1', '28 19,20 * * 1-5', $$select privado.vigia_perguntar('sinal-agora', 15)$$);
select cron.schedule('vigia-agora-2', '30 19,20 * * 1-5', $$select privado.vigia_conferir('sinal-agora', 20,
  E'⚠️ O radar das 17h20 não rodou.\nTente o botão "Rodar agora" no painel: https://rudasys.vercel.app/#/agora')$$);
-- 17h30 e 17h32 de NY: a lista da noite sai por volta das 16h40
select cron.schedule('vigia-noite-1', '30 21,22 * * 1-5', $$select privado.vigia_perguntar('sinal-noite', 17)$$);
select cron.schedule('vigia-noite-2', '32 21,22 * * 1-5', $$select privado.vigia_conferir('sinal-noite', 90,
  E'⚠️ A lista da noite do radar não saiu hoje.')$$);
