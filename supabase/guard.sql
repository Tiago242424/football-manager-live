-- Football manager: server guard for the event log (10 Dec 2026). Run once in the Supabase SQL editor.
-- 1. created_at is always the server's clock, so no event can be backdated or post-dated (the economy replays in server time).
-- 2. Every event needs a uid and a type.
-- 3. Rate limits: at most 25 events per manager and 300 per league in any 10 seconds (stops floods and scripted spam).
-- 4. Nobody can change or delete an event.
create schema if not exists private;
create or replace function private.fml_events_guard() returns trigger language plpgsql security definer set search_path = public as $$
declare n_user int; n_world int; u text := new.data->>'uid';
begin
  new.created_at := now();
  if u is null or char_length(u) > 40 then raise exception 'fml: missing or invalid uid'; end if;
  if jsonb_typeof(new.data->'type') is distinct from 'string' then raise exception 'fml: missing type'; end if;
  select count(*) filter (where e.data->>'uid' = u), count(*) into n_user, n_world
    from (select data from public.fml_events where world = new.world and created_at > now() - interval '10 seconds' order by id desc limit 400) e;
  if n_user >= 25 then raise exception 'fml: slow down (too many actions in 10 seconds)'; end if;
  if n_world >= 300 then raise exception 'fml: league busy, try again'; end if;
  return new;
end $$;
drop trigger if exists fml_events_guard on public.fml_events;
create trigger fml_events_guard before insert on public.fml_events for each row execute function private.fml_events_guard();
revoke update, delete, truncate on public.fml_events from anon, authenticated;
