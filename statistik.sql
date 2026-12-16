-- Anonym statistik från modulen. Kör en gång i Supabase (SQL Editor).
-- Den publika nyckeln får bara anropa spara_val. Tabellen går inte att läsa med den.
create table if not exists public.val (
  klient   uuid not null,
  session  text not null,
  andrad   text,
  punkter  jsonb not null,
  version  int,
  mottagen timestamptz not null default now(),
  primary key (klient, session)
);
alter table public.val enable row level security;  -- inga policyer: anon/authenticated når inget
revoke all on public.val from anon, authenticated;

create or replace function public.spara_val(p_klient uuid, p_session text, p_andrad text,
                                            p_punkter jsonb, p_version int)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if p_session is null or length(p_session) > 40 or length(coalesce(p_andrad, '')) > 40
     or jsonb_typeof(p_punkter) <> 'object' or octet_length(p_punkter::text) > 300000 then
    raise exception 'for stort';
  end if;
  insert into public.val (klient, session, andrad, punkter, version)
  values (p_klient, p_session, p_andrad, p_punkter, p_version)
  on conflict (klient, session) do update
    set andrad = excluded.andrad, punkter = excluded.punkter,
        version = excluded.version, mottagen = now();
end $$;
revoke all on function public.spara_val(uuid, text, text, jsonb, int) from public, authenticated;
grant execute on function public.spara_val(uuid, text, text, jsonb, int) to anon;

-- En rad per markering, för jämförelse med facit på er sida (läses med service-nyckeln).
create or replace view public.val_punkter with (security_invoker = true) as
select v.klient, v.session, v.mottagen, m.key as modul,
       p->>'namn' as struktur, p->>'omrade' as omrade, p->>'bild' as bild,
       (p->'ras'->>0)::float as r, (p->'ras'->>1)::float as a, (p->'ras'->>2)::float as s
from public.val v, jsonb_each(v.punkter) m, jsonb_array_elements(m.value) p;
revoke all on public.val_punkter from anon, authenticated;
