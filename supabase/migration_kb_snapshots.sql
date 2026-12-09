-- KB부동산 일일 확인 결과(예약 작업 kb-daily-check)를 대시보드에 보여주기 위한 테이블
-- migration_add_dong_info.sql 다음에 실행

alter table targets add column if not exists kb_complex_id text;   -- kbland.kr/c/<id>

create table if not exists kb_snapshots (
  id uuid primary key default uuid_generate_v4(),
  target_id uuid not null references targets(id) on delete cascade,
  snapshot_date date not null,                 -- 확인한 날짜
  kb_base_date date,                           -- KB시세 기준일
  main_type text,                              -- 대표 타입 (예: 111C)
  main_area_m2 numeric,                        -- 대표 타입 전용면적
  kb_price bigint,                             -- KB시세 일반가 (원)
  avg_listing_price bigint,                    -- 매물평균가 (원)
  recent_deal_price bigint,                    -- 최근 실거래가 (원)
  recent_deal_date date,
  recent_deal_floor text,
  listing_count int,                           -- 전체 매매 매물 수
  merged_listing_count int,                    -- 같은 매물 합친 후 매물 수 (로그인 시)
  type_counts jsonb,                           -- [{"type":"111C","count":482}, ...]
  cheapest_all jsonb,                          -- 전체 최저가 매물 5개 (로그인 시)
  cheapest_main jsonb,                         -- 대표 타입 최저가 매물 5개 (로그인 시)
  logged_in boolean not null default false,
  created_at timestamptz not null default now(),
  unique (target_id, snapshot_date)
);

create index if not exists idx_kb_snapshots_target_date on kb_snapshots(target_id, snapshot_date desc);

alter table kb_snapshots enable row level security;
create policy "public read kb snapshots" on kb_snapshots for select using (true);

grant all on kb_snapshots to service_role;
grant select on kb_snapshots to anon, authenticated;

update targets set kb_complex_id = '15617' where apt_name = '잠실엘스';
update targets set kb_complex_id = '22566' where apt_name = '래미안 옥수 리버젠';
update targets set kb_complex_id = '40986' where apt_name = '마포프레스티지자이';
update targets set kb_complex_id = '46836' where apt_name = '철산역롯데캐슬&SKVIEW클래스티지';
