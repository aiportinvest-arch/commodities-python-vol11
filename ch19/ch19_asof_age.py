"""19장: 자료 묶음마다 기준일(asof)을 읽고, 두 날짜에 비춰 몇 일 묵었는지 센다.

기준일은 data/<묶음>/meta.json 의 asof 다(화면 사이드바 '기준일'과 같은 값).
한도는 공개 방식에 따라 정한 가정이다: 거래일 자료 5일, 주간 발표(H.10) 10일, 월 자료 62일.
"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

ORDER = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx"]
DATASETS = ORDER + [g + "_us" for g in ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]]
LIMIT = {"trading": 5, "weekly": 10, "monthly": 62}
BOOK_DAY = dt.date(2026, 11, 16)       # 원래 책 19.2 표가 센 날
TODAY = dt.date(2026, 12, 21)          # 이 장의 화면을 찍은 날
REG = dt.date(2026, 11, 15)            # 사전 등록일

print(f"{'묶음':<12} 달력     기준일      계열  책날까지 찍은날까지 판정")
rows = []
for ds in DATASETS:
    m = json.load(open(ROOT / "data" / ds / "meta.json", encoding="utf-8"))
    asof = dt.date.fromisoformat(m["asof"])
    kind = m["calendar"] if ds != "cm_fx_us" else "weekly"
    a1, a2 = (BOOK_DAY - asof).days, (TODAY - asof).days
    verdict = "정상" if a2 <= LIMIT[kind] else "갱신 확인"
    rows.append((ds, asof))
    print(f"{ds:<13}{kind:<8} {asof}  {len(m['assets']):>3}  {a1:>6}  {a2:>9}  {verdict}")

print()
first = rows[0]
oldest = min(rows, key=lambda r: r[1])
print("빌드 manifest 의 data_asof 는 DATASETS[0] 하나:", first[0], first[1])
print("가장 묵은 묶음:", oldest[0], oldest[1],
      f"(manifest 값보다 {(first[1] - oldest[1]).days}일 앞)")

print()
print("사전 등록 연구 화면(prereg.json)")
for ds in ("cm_etf", "cm_grain_us"):
    p = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    asof = dt.date.fromisoformat(p["asof"])
    monthly = p["registry"].get("calendar") == "monthly"
    need = p["registry"]["evaluation_months"] * (1 if monthly else 21)
    print(f"  {ds}: 기준일 {asof} < 등록일 {REG} -> {asof < REG},"
          f" 표본외 {p['out_of_sample_days_so_far']}, 평가에 필요한 관측 {need}")
live_end = REG.replace(year=REG.year + 2)
print("  라이브 24개월이 차는 달력 날짜:", live_end.isoformat(),
      f"(그날까지 {(live_end - REG).days}일, 거래일 자료는 504거래일이 차야 평가)")
