-- 단지별 '따로 감시하는 매물 묶음'(예: 특정 동·타입 매물 전체 목록과 건수)
-- migration_kb_snapshots.sql 다음에 실행
alter table kb_snapshots add column if not exists watch jsonb;
-- 형식: {"label":"101~103동 59A·59B","count":8,"counts":{"59A":5,"59B":3},
--        "listings":[{"type":"59A","dong":"103동","floor":"고층","price":1480000000,"direction":"남서","registered":"26.12.11"}, ...]}  (가격 낮은 순)
