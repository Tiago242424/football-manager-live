-- Football manager: online leagues. One append-only event log per league; every browser rebuilds the league from it.
create table if not exists public.fml_events (
  id bigint generated always as identity primary key,
  world text not null check (char_length(world) between 4 and 8),
  data jsonb not null check (pg_column_size(data) < 60000),
  created_at timestamptz not null default now()
);
create index if not exists fml_events_world_id on public.fml_events (world, id);
alter table public.fml_events enable row level security;
-- Phase 1 trust model: anyone who knows a league code can read and add events; nobody can change or delete them.
create policy "read events" on public.fml_events for select to anon, authenticated using (true);
create policy "add events" on public.fml_events for insert to anon, authenticated with check (true);
alter publication supabase_realtime add table public.fml_events;
