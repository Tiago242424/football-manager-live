-- Reports about managers, sent from the game's chat (js/feat-safety.js). NOT RUN YET: waiting for the owner's approval.
-- Until this exists the game keeps reports on the player's own device and says so.
-- Same style as public.fml_client_reports in supabase/econ_server.sql: anybody may add a row, nobody may read one with the public key.
-- After running it, js/feat-safety.js ("ff-sfkeep") can insert { world, uid, about, about_name, reason, note, messages } and set status to "sent".

create table if not exists public.fml_reports (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  world text not null check (char_length(world) between 4 and 8),
  uid text not null check (uid ~ '^[A-Za-z0-9_-]{1,20}$'),            -- who reports (the id in the league, not an account)
  about text not null check (about ~ '^[A-Za-z0-9_-]{1,20}$'),        -- who is reported
  about_name text not null default '' check (char_length(about_name) <= 24),
  reason text not null check (reason in ('abuse', 'threat', 'spam', 'cheat', 'other')),
  note text not null default '' check (char_length(note) <= 600),
  messages jsonb not null default '[]'::jsonb check (jsonb_typeof(messages) = 'array' and jsonb_array_length(messages) <= 10 and pg_column_size(messages) <= 16384),
  status text not null default 'open' check (status in ('open', 'looked at', 'acted', 'dismissed')),
  check (uid <> about)
);
create index if not exists fml_reports_open on public.fml_reports (status, created_at desc);

alter table public.fml_reports enable row level security;
drop policy if exists "add a report" on public.fml_reports;
create policy "add a report" on public.fml_reports for insert to anon, authenticated with check (status = 'open');
revoke select, update, delete, truncate on public.fml_reports from anon, authenticated;

-- At most five reports an hour from one manager in one world, so the table cannot be flooded.
create or replace function public.fml_reports_limit() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from public.fml_reports r where r.world = new.world and r.uid = new.uid and r.created_at > now() - interval '1 hour') >= 5 then
    raise exception 'slow down';
  end if;
  return new;
end $$;
revoke all on function public.fml_reports_limit() from public, anon, authenticated;
drop trigger if exists fml_reports_limit on public.fml_reports;
create trigger fml_reports_limit before insert on public.fml_reports for each row execute function public.fml_reports_limit();

-- Personal data: rows hold chat messages. Suggested: delete after 90 days (needs pg_cron, a separate decision).
-- select cron.schedule('fml-reports-tidy', '17 4 * * *', $$delete from public.fml_reports where created_at < now() - interval '90 days'$$);
