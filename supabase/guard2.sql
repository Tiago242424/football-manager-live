-- Football manager: guard v2 (15 Dec 2026), replaces private.fml_events_guard from guard.sql. Everything in v1 stays.
-- New: forged or malformed events are dropped and logged to fml_events_rejected (so no replay, server or browser, ever sees them);
-- a re-sent event id is a silent no-op (idempotency); 5 bids a minute per manager; multi-account signal from hashed IPs (flag only).
create or replace function private.fml_events_guard() returns trigger language plpgsql security definer set search_path = public, private as $$
declare n_user int; n_world int; u text := new.data->>'uid'; ty text := new.data->>'type'; why text; k text; v jsonb; ip text; iph text; others text[];
begin
  new.created_at := now();
  if u is null or char_length(u) > 40 then raise exception 'fml: missing or invalid uid'; end if;
  if jsonb_typeof(new.data->'type') is distinct from 'string' then raise exception 'fml: missing type'; end if;
  select count(*) filter (where e.data->>'uid' = u), count(*) into n_user, n_world
    from (select data from public.fml_events where world = new.world and created_at > now() - interval '10 seconds' order by id desc limit 400) e;
  if n_user >= 25 then raise exception 'fml: slow down (too many actions in 10 seconds)'; end if;
  if n_world >= 300 then raise exception 'fml: league busy, try again'; end if;
  -- idempotency: the same client event id twice in a world is a no-op
  if exists (select 1 from public.fml_events where world = new.world and data->>'id' = new.data->>'id') then
    insert into public.fml_events_rejected (world, uid, event_id, type, reason, data) values (new.world, u, new.data->>'id', ty, 'duplicate event id', new.data) on conflict do nothing; return null; end if;
  -- forged or malformed (the browser replay would ignore these too; here they never enter the log)
  if coalesce(new.data->>'id', '') !~ '^[A-Za-z0-9_-]{1,60}$' then why := 'bad event id';
  elsif u !~ '^[A-Za-z0-9_-]{1,20}$' then why := 'bad uid';
  elsif ty !~ '^[a-z0-9_]{1,16}$' then why := 'bad type';
  elsif jsonb_typeof(new.data->'at') is distinct from 'number' then why := 'bad time';
  end if;
  if why is null then for k, v in select * from jsonb_each(new.data) where k in ('__proto__', 'constructor', 'prototype') or ty = any (array['list','bid','buynow','lock','renew','deal','academy','econ','medical','biz','stadium','pitch','sd']) loop
      if k in ('__proto__', 'constructor', 'prototype') then why := 'prototype key ' || k; exit; end if;
      if k in ('amount', 'fee', 'max', 'start', 'buy', 'wage', 'cost') and v <> 'null'::jsonb and (jsonb_typeof(v) <> 'number' or (v #>> '{}')::numeric < 0 or (v #>> '{}')::numeric >= 1e9) then why := 'bad ' || k; exit; end if;
      if k in ('pid', 'club', 'swap') and v <> 'null'::jsonb and (jsonb_typeof(v) <> 'number' or (v #>> '{}')::numeric <> trunc((v #>> '{}')::numeric) or (v #>> '{}')::numeric < -2 or (v #>> '{}')::numeric > 1e6) then why := 'bad ' || k; exit; end if;
    end loop; end if;
  if why is not null then insert into public.fml_events_rejected (world, uid, event_id, type, reason, data) values (new.world, u, new.data->>'id', ty, why, new.data) on conflict do nothing; return null; end if;
  -- bids: at most 5 a minute per manager (stops scripted sniping floods)
  if ty in ('bid', 'buynow') and (select count(*) from (select data from public.fml_events where world = new.world and created_at > now() - interval '1 minute' order by id desc limit 2000) e
      where e.data->>'uid' = u and e.data->>'type' in ('bid', 'buynow')) >= 5 then raise exception 'fml: slow down (at most 5 bids a minute)'; end if;
  -- multi-account signal: managers of one world sharing a network (hashed with the world code; raw IPs are never stored). Flag only.
  begin ip := split_part(coalesce(current_setting('request.headers', true)::json->>'x-forwarded-for', ''), ',', 1); exception when others then ip := ''; end;
  if ip <> '' then iph := encode(digest(new.world || '|' || ip, 'sha256'), 'hex');
    insert into private.fml_seen (world, uid, iph) values (new.world, u, iph) on conflict do nothing;
    select array_agg(distinct s.uid order by s.uid) into others from private.fml_seen s where s.world = new.world and s.iph = iph;
    if array_length(others, 1) > 1 then insert into public.fml_flags (world, kind, uids, detail) values (new.world, 'same-network', others, 'managers seen on one network') on conflict do nothing; end if; end if;
  return new;
end $$;
