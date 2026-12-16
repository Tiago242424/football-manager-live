-- Football manager: server economy (15 Dec 2026). Supabase is the authority for money and transfers.
-- The Edge Function fml-econ replays each world's log with the game's own code (engine/econ_shim.js + the live index.html)
-- and writes the state tables below. Applied with the Supabase MCP as migrations fml_econ_server_1 and fml_econ_server_2.
create extension if not exists pg_net;
create extension if not exists pgcrypto;

-- ---------- authoritative state (written only by fml-econ through fml_econ_store; read-only to the game) ----------
create table if not exists public.fml_clubs_state (world text not null, club int not null, name text, cash bigint not null, rep real, facilities jsonb,
  stadium_level int, wage_bill bigint, squad int[], updated_at timestamptz not null default now(), primary key (world, club));
create table if not exists public.fml_players_state (world text not null, pid int not null, owner_club int, wage bigint, contract_end bigint, value bigint, primary key (world, pid));
create table if not exists public.fml_transfers (world text not null, n int not null, at bigint not null, pid int not null, from_club int, to_club int, fee bigint, kind text, primary key (world, n));
create table if not exists public.fml_ledger (world text not null, n int not null, club int not null, at bigint not null, amount bigint not null, label text, kind text, primary key (world, n));
create table if not exists public.fml_econ_runs (world text primary key, last_event_id bigint, state_hash text, engine text, at_ms bigint, ms int, error text, updated_at timestamptz default now());
-- ---------- integrity ----------
create table if not exists public.fml_events_rejected (id bigint generated always as identity primary key, world text not null, uid text, event_id text, type text,
  reason text not null, data jsonb, source text not null default 'guard', created_at timestamptz not null default now());
create unique index if not exists fml_events_rejected_once on public.fml_events_rejected (world, event_id, reason) where event_id is not null;
create table if not exists public.fml_flags (id bigint generated always as identity primary key, world text not null, kind text not null, uids text[] not null, detail text, created_at timestamptz default now(),
  unique (world, kind, uids));
create table if not exists public.fml_client_reports (id bigint generated always as identity primary key, world text not null check (char_length(world) between 4 and 8), uid text check (char_length(uid) <= 40),
  kind text not null check (char_length(kind) <= 40), detail jsonb check (pg_column_size(detail) < 4000), created_at timestamptz not null default now());
create table if not exists private.fml_seen (world text not null, uid text not null, iph text not null, first_at timestamptz default now(), primary key (world, uid, iph));
create table if not exists private.fml_cfg (k text primary key, v text not null);
insert into private.fml_cfg values ('fn_key', encode(gen_random_bytes(24), 'hex')) on conflict do nothing;
insert into private.fml_cfg values ('fn_url', 'https://ytkfiuqubskhenrdmmeu.supabase.co/functions/v1/fml-econ') on conflict do nothing;
create table if not exists private.fml_dirty (world text primary key, since timestamptz not null default now(), sent_at timestamptz);

-- idempotency: one row per (world, client event id); the guard turns a re-send into a no-op before this is ever hit
create unique index if not exists fml_events_world_eid on public.fml_events (world, (data->>'id'));

-- RLS: state and audit tables are readable, never writable, by the public keys
do $$ declare t text; begin
  foreach t in array array['fml_clubs_state','fml_players_state','fml_transfers','fml_ledger','fml_econ_runs','fml_events_rejected','fml_flags'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('drop policy if exists "read" on public.%I', t);
    execute format('create policy "read" on public.%I for select to anon, authenticated using (true)', t);
    execute format('revoke insert, update, delete, truncate on public.%I from anon, authenticated', t);
  end loop; end $$;
alter table public.fml_client_reports enable row level security;
drop policy if exists "add report" on public.fml_client_reports;
create policy "add report" on public.fml_client_reports for insert to anon, authenticated with check (true);
revoke select, update, delete, truncate on public.fml_client_reports from anon, authenticated;
grant insert on public.fml_client_reports to anon, authenticated;
revoke all on all tables in schema private from anon, authenticated;

-- the only writer of the state tables: called by fml-econ with the service role, replaces one world's state in one transaction
create or replace function public.fml_econ_store(p_world text, p jsonb) returns void language plpgsql security definer set search_path = public as $$
begin
  delete from fml_clubs_state where world = p_world; delete from fml_players_state where world = p_world; delete from fml_transfers where world = p_world; delete from fml_ledger where world = p_world;
  insert into fml_clubs_state (world, club, name, cash, rep, facilities, stadium_level, wage_bill, squad)
    select p_world, (c->>'club')::int, c->>'name', (c->>'cash')::bigint, (c->>'rep')::real, c->'fac', (c->>'stadium')::int, (c->>'wageBill')::bigint, array(select jsonb_array_elements_text(c->'squad')::int) from jsonb_array_elements(p->'clubs') c;
  insert into fml_players_state select p_world, (x->>'pid')::int, (x->>'owner')::int, (x->>'wage')::bigint, (x->>'cend')::bigint, (x->>'value')::bigint from jsonb_array_elements(p->'players') x;
  insert into fml_transfers select p_world, (o.n - 1)::int, (x->>'at')::bigint, (x->>'pid')::int, (x->>'from')::int, (x->>'to')::int, (x->>'fee')::bigint, x->>'kind' from jsonb_array_elements(p->'transfers') with ordinality o(x, n);
  insert into fml_ledger select p_world, (o.n - 1)::int, (x->>'club')::int, (x->>'at')::bigint, (x->>'amount')::bigint, x->>'label', x->>'kind' from jsonb_array_elements(p->'ledger') with ordinality o(x, n);
  insert into fml_events_rejected (world, uid, event_id, type, reason, data, source)
    select p_world, x->>'uid', x->>'id', x->>'type', x->>'reason', x->'data', 'econ' from jsonb_array_elements(coalesce(p->'rejected', '[]')) x on conflict do nothing;
  insert into fml_flags (world, kind, uids, detail) select p_world, x->>'kind', array[x->>'detail'], x->>'detail' from jsonb_array_elements(coalesce(p->'flags', '[]')) x on conflict do nothing;   -- inflation / concentration alerts (one row per alert)
  insert into fml_econ_runs (world, last_event_id, state_hash, engine, at_ms, ms, error, updated_at) values (p_world, (p->>'last')::bigint, p->>'hash', p->>'engine', (p->>'at')::bigint, (p->>'ms')::int, null, now())
    on conflict (world) do update set last_event_id = excluded.last_event_id, state_hash = excluded.state_hash, engine = excluded.engine, at_ms = excluded.at_ms, ms = excluded.ms, error = null, updated_at = now();
  delete from private.fml_dirty where world = p_world and since <= coalesce((p->>'started')::timestamptz, now());
end $$;
revoke all on function public.fml_econ_store(text, jsonb) from public, anon, authenticated;
grant execute on function public.fml_econ_store(text, jsonb) to service_role;
-- the function checks its caller against this key (read with the service role only)
create or replace function public.fml_econ_key() returns text language sql security definer set search_path = private as $$ select v from private.fml_cfg where k = 'fn_key' $$;
revoke all on function public.fml_econ_key() from public, anon, authenticated;
grant execute on function public.fml_econ_key() to service_role;

-- ---------- triggers: economy events wake fml-econ (debounced to one call per world per 20 s); pg_cron is the safety net ----------
create or replace function private.fml_econ_call(p_world text) returns void language plpgsql security definer set search_path = public, private as $$
begin
  perform net.http_post(url := (select v from private.fml_cfg where k = 'fn_url'), body := jsonb_build_object('world', p_world),
    headers := jsonb_build_object('Content-Type', 'application/json', 'x-fml-key', (select v from private.fml_cfg where k = 'fn_key')), timeout_milliseconds := 20000);
end $$;
create or replace function private.fml_econ_wake() returns trigger language plpgsql security definer set search_path = public, private as $$
declare due boolean;
begin
  if not (new.data->>'type' = any (array['list','bid','buynow','lock','renew','learn','train','deal','academy','campus','econ','medical','biz','stadium','pitch','press','staff','promise','protest','sd','pro','soc','live','season','start','pick','result','void'])) then return null; end if;
  insert into private.fml_dirty (world) values (new.world) on conflict (world) do nothing;
  update private.fml_dirty set sent_at = now() where world = new.world and (sent_at is null or sent_at < now() - interval '20 seconds') returning true into due;
  if due then perform private.fml_econ_call(new.world); end if;
  return null;
exception when others then return null;   -- waking the server must never block a manager's action
end $$;
drop trigger if exists fml_econ_wake on public.fml_events;
create trigger fml_econ_wake after insert on public.fml_events for each row execute function private.fml_econ_wake();
create or replace function private.fml_econ_sweep() returns int language plpgsql security definer set search_path = public, private as $$
declare w text; n int := 0;
begin
  for w in select d.world from private.fml_dirty d union
           select e.world from (select world, max(id) mx from public.fml_events where created_at > now() - interval '2 days' group by world) e
             left join public.fml_econ_runs r on r.world = e.world where r.world is null or r.last_event_id < e.mx or r.updated_at < now() - interval '1 hour'
  loop perform private.fml_econ_call(w); update private.fml_dirty set sent_at = now() where world = w; n := n + 1; end loop;
  return n;
end $$;
select cron.unschedule(jobid) from cron.job where jobname = 'fml-econ-sweep';
select cron.schedule('fml-econ-sweep', '*/5 * * * *', $$select private.fml_econ_sweep()$$);
