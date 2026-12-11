"""KB부동산 일일 확인 결과(JSON)를 Supabase kb_snapshots 테이블에 올린다.

예약 작업 kb-daily-check가 kb_daily/YYYY-MM-DD.json 을 만든 뒤 실행한다:
    python -m scraper.kb_import kb_daily/2026-12-07.json

JSON 형식 (금액은 모두 원 단위 정수, 모르는 값은 null):
{
  "snapshot_date": "2026-12-07",
  "kb_base_date": "2026-12-04",
  "complexes": [
    {
      "kb_complex_id": "15617",
      "main_type": "111C", "main_area_m2": 84.80,
      "kb_price": 3200000000, "avg_listing_price": 3066950000,
      "recent_deal_price": 3150000000, "recent_deal_date": "2026-11-11", "recent_deal_floor": "9층",
      "listing_count": 1054, "merged_listing_count": null,
      "type_counts": [{"type": "111C", "count": 482}],
      "logged_in": false,
      "cheapest_all":  [{"type": "111C", "area": "111/84", "dong": "113동", "floor": "중간층",
                         "price": 2650000000, "direction": "남향", "agency": "OO공인중개사", "registered": "26.12.06"}],
      "cheapest_main": [ ...같은 형식... ],
      "watch": {"label": "101~103동 59A·59B", "count": 8, "counts": {"59A": 5, "59B": 3},
                "listings": [{"type": "59A", "dong": "103동", "floor": "고층", "price": 1480000000,
                              "direction": "남서", "registered": "26.12.11"}]}   # 선택, 가격 낮은 순
    }
  ]
}
"""
import io
import json
import pathlib
import sys

from .db import get_client

FIELDS = [
    "main_type", "main_area_m2", "kb_price", "avg_listing_price",
    "recent_deal_price", "recent_deal_date", "recent_deal_floor",
    "listing_count", "merged_listing_count", "type_counts",
    "cheapest_all", "cheapest_main", "logged_in", "watch",
]


def run(path: str) -> int:
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    client = get_client()
    targets = client.table("targets").select("id,name,kb_complex_id").not_.is_("kb_complex_id", "null").execute().data
    by_kb = {t["kb_complex_id"]: t for t in targets}

    saved = 0
    for c in data.get("complexes", []):
        t = by_kb.get(str(c.get("kb_complex_id")))
        if not t:
            print(f"건너뜀: KB 단지 {c.get('kb_complex_id')} 에 연결된 target 없음")
            continue
        row = {k: c.get(k) for k in FIELDS if k in c}
        row["logged_in"] = bool(c.get("logged_in"))
        # 중개사 연락처는 저장하지 않는다
        for key in ("cheapest_all", "cheapest_main"):
            if row.get(key):
                row[key] = [{k: v for k, v in item.items() if k not in ("phone", "tel", "contact")} for item in row[key]]
        if isinstance(row.get("watch"), dict) and row["watch"].get("listings"):
            row["watch"]["listings"] = [{k: v for k, v in item.items() if k not in ("phone", "tel", "contact", "unit", "ho")}
                                        for item in row["watch"]["listings"]]
        row.update(
            target_id=t["id"],
            snapshot_date=data["snapshot_date"],
            kb_base_date=c.get("kb_base_date") or data.get("kb_base_date"),
        )
        client.table("kb_snapshots").upsert(row, on_conflict="target_id,snapshot_date").execute()
        saved += 1
        print(f"저장: {t['name']} ({data['snapshot_date']})")
    print(f"총 {saved}개 단지 저장")
    return saved


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    if len(sys.argv) != 2:
        print("사용법: python -m scraper.kb_import <json 파일>")
        sys.exit(1)
    run(sys.argv[1])
