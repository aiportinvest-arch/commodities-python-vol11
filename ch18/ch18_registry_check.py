"""18장: 봉인된 등록부 9개의 해시를 다시 내고, 화면이 읽는 사본과 같은지 본다.

sealed/registry_cm_*.json 은 봉인한 원본, data/<묶음>/prereg.json 의 "registry" 는
연구 화면이 읽는 사본이다. 원래 책 표의 해시 앞 16자를 그대로 적어 두고 대조한다.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch18/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

BOOK = {  # 원래 책 18.1 표의 해시 앞 16자
    "cm_etf": "81b8930132a4a0bb", "cm_metal": "802c8717091e424c",
    "cm_metal_us": "31fda77ba2a41153", "cm_energy": "315bba361a55a17e",
    "cm_energy_us": "e78c26a8ac0b3ca5", "cm_grain": "05ad8e65fe9ec66b",
    "cm_grain_us": "b74f05992866cf25", "cm_fx": "d3b01d80f2c14ba0",
    "cm_fx_us": "7fb46e0caa12290f"}
FIRST6 = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx", "cm_fx_us"]
BOOK_COMB = "c2fbc2a1d49d3556"

sums, rows, studies, same_copy = {}, [], 0, 0
for ds in BOOK:
    p = ROOT / "sealed" / f"registry_{ds}.json"
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    sums[p.name] = h
    reg = json.loads(p.read_text(encoding="utf-8"))
    pr = reg["studies"][0]["params"]
    look = pr.get("lookback_days", pr.get("lookback_months"))
    unit = "일" if "lookback_days" in pr else "개월"
    cal = reg.get("calendar", "(없음)")
    start = reg["zones"]["design"][:10]
    rows.append((ds, h[:16], h[:16] == BOOK[ds], reg["reference"],
                 pr["target"], f"{look}{unit}", cal, start,
                 len(reg["top10_assets"]), len(reg["fixed_rules"])))
    studies += len(reg["studies"])
    copy = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    same_copy += copy["registry"] == reg

print(f"{'묶음':<12} {'해시 앞 16자':<17}책  기준      목표  창    달력")
for r in rows:
    print(f"{r[0]:<13} {r[1]} {'O' if r[2] else 'X'}  {r[3]:<13} {r[4]:.2f}"
          f" {r[5]:<5} {r[6]}")
print()
print(f"{'묶음':<12} 설계 시작   H3 계열 수  고정 규칙 수")
for r in rows:
    print(f"{r[0]:<13} {r[7]}  {r[8]:>9}  {r[9]:>11}")

comb_src = "".join(f"{k}:{sums[k]}\n"
                   for k in sorted(f"registry_{d}.json" for d in FIRST6))
comb = hashlib.sha256(comb_src.encode()).hexdigest()
print()
print("처음 6개 합본 sha256 앞 16자:", comb[:16],
      "| 책과 같음" if comb[:16] == BOOK_COMB else "| 책과 다름")
all9 = "".join(f"{k}:{v}\n" for k, v in sorted(sums.items()))
print("9개 전체를 같은 방식으로 묶은 값 앞 16자:",
      hashlib.sha256(all9.encode()).hexdigest()[:16])
print("연구 수:", studies, "| 화면 사본(prereg.json)이 봉인본과 같은 묶음:",
      f"{same_copy}/{len(BOOK)}")
for ds in ("cm_etf", "cm_energy_us", "cm_metal_us"):
    p = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    ref, ex = next(iter(p["exploratory_in_sample"].items()))
    print(f"{ds}: 상태={p['status']}, 표본외 관측={p['out_of_sample_days_so_far']},"
          f" 탐색적 표의 목표={sorted(ex)}")
    t10 = ex["t10"]
    for side in ("strategy", "buy_hold"):     # 화면 표에는 strategy 줄만 나온다
        r = t10[side]
        print(f"    {ref} t10 {side:<8} 낙폭 {r['mdd']:+.1%} 샤프 {r['sharpe0']:.2f}"
              f" ({t10['from']}~{t10['to']})")
