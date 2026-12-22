-- ProjectF private scouting v1. Additive only; run once through Supabase migrations.
create table public.pf_scout_athletes (
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 name text not null check (char_length(btrim(name)) between 1 and 150),
 club text not null check (char_length(btrim(club)) between 1 and 150),
 position text not null check (position in ('Guarda-redes','Defesa','Avançado','Universal','Jogadora de campo','Por confirmar')),
 nationality text not null default '' check (char_length(nationality)<=80),
 season text not null check (char_length(season) between 4 and 20),
 status text not null default 'Por observar' check (status in ('Por observar','Em acompanhamento','Prioritária','Arquivada')),
 adult_verified boolean not null check (adult_verified),
 source_url text not null check (source_url ~ '^https://[^[:space:]]+$' and char_length(source_url)<=2000),
 source_checked_on date not null,
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 unique(id, owner_id)
);
create unique index pf_scout_athletes_unique on public.pf_scout_athletes(owner_id, lower(btrim(name)), lower(btrim(club)));
create index pf_scout_athletes_owner_idx on public.pf_scout_athletes(owner_id);
create table public.pf_scout_entries (
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 athlete_id uuid not null,
 kind text not null check (kind in ('Observação','Jogo','Vídeo','Percurso','Fonte')),
 title text not null check (char_length(btrim(title)) between 1 and 200),
 entry_date date not null,
 body text not null default '' check (char_length(body)<=10000),
 source_url text check (source_url is null or (source_url ~ '^https://[^[:space:]]+$' and char_length(source_url)<=2000)),
 video_time text not null default '' check (char_length(video_time)<=50),
 created_at timestamptz not null default now(),
 foreign key (athlete_id,owner_id) references public.pf_scout_athletes(id,owner_id) on delete cascade,
 check (kind='Observação' or source_url is not null)
);
create index pf_scout_entries_owner_athlete_idx on public.pf_scout_entries(owner_id,athlete_id);
alter table public.pf_scout_athletes enable row level security;
alter table public.pf_scout_entries enable row level security;
revoke all on public.pf_scout_athletes,public.pf_scout_entries from public,anon,authenticated;
grant select,insert,update,delete on public.pf_scout_athletes,public.pf_scout_entries to authenticated;
create policy pf_scout_athletes_owner on public.pf_scout_athletes for all to authenticated
 using (owner_id=(select auth.uid())) with check (owner_id=(select auth.uid()));
create policy pf_scout_entries_owner on public.pf_scout_entries for all to authenticated
 using (owner_id=(select auth.uid())) with check (owner_id=(select auth.uid()));
