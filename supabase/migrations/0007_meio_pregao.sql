-- Em dia de meio pregão a bolsa fecha às 13h de NY: a rodada de pré-fechamento sai às 12h20.
-- Datas de https://www.nyse.com/trade/hours-calendars (conferidas em 19/12/2026). Atualizar todo fim de ano.
create or replace function privado.agenda_meio_pregao() returns void
language plpgsql security definer set search_path = '' as $$
declare v_ny timestamp := now() at time zone 'America/New_York';
begin
  if v_ny::date in ('2026-12-24', '2027-11-26') and extract(hour from v_ny) = 12 then
    perform privado.disparar('motor-agora.yml');
  end if;
end $$;
revoke all on function privado.agenda_meio_pregao() from public, anon, authenticated;
select cron.schedule('rudasys-agora-meio-pregao', '20 16,17 * * 1-5', 'select privado.agenda_meio_pregao()');
