"""13장: 슬롯 재료의 폭(변동성·최대낙폭 범위)과 '손실 한도 / 최대낙폭' 상한.
공개 위험 표(data/<그룹>/risk.json)만 읽는다.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
SLOTS = {"금속": "cm_metal_us", "에너지": "cm_energy_us",
         "곡물": "cm_grain_us", "달러": "cm_fx_us"}
risk = {s: json.load(open(ROOT / "data" / g / "risk.json", encoding="utf-8"))["assets"]
        for s, g in SLOTS.items()}

print("[슬롯 재료의 폭] vol365 = 일 자료 252거래일, 월 자료 36개월")
print("슬롯   계열  시작       변동성 범위        최대낙폭 범위")
for s, A in risk.items():
    v = [a["vol365"] for a in A.values()]; d = [a["mdd"] for a in A.values()]
    first = sorted(a["first"][:4] for a in A.values())
    yrs = first[0] if first[0] == first[-1] else f"{first[0]}~{first[-1]}"
    print(f"{s:<5} {len(A):4}  {yrs:<10} {min(v):6.1%} ~ {max(v):6.1%}"
          f"   {max(d):6.1%} ~ {min(d):6.1%}")

def mdd(slot, key):
    return -risk[slot][key]["mdd"]

LIMIT = 0.03                               # 손실 한도(전체 포트폴리오), 가정값
ONE = [("금속", "Gold", "금"), ("에너지", "WTI", "WTI"),
       ("곡물", "CORN", "옥수수"), ("달러", "BROAD", "광의 달러")]
print(f"\n[상한 = 한도 / 최대낙폭] 한도 {LIMIT:.0%}, 넷으로 나누면 각 {LIMIT / 4:.2%}")
tot_full = tot_split = 0.0
for slot, key, name in ONE:
    full, split = LIMIT / mdd(slot, key), LIMIT / 4 / mdd(slot, key)
    tot_full += full; tot_split += split
    print(f"{name:<8} 최대낙폭 {-mdd(slot, key):6.1%}  상한 {full:5.1%}  나눈 상한 {split:4.1%}")
print(f"{'합':<8} {'':16} 상한 {tot_full:5.1%}  나눈 상한 {tot_split:4.1%}")

PF = 200_000                               # 기록지 예의 포트폴리오(달러), 가정값
print(f"\n[기록지 예] 포트폴리오 {PF:,}달러, 한도 {LIMIT:.0%} = {PF * LIMIT:,.0f}달러")
for label, keys in (("금만", ["Gold"]), ("금+은", ["Gold", "Silver"]),
                    ("금속 일곱", list(risk["금속"]))):
    worst = max(keys, key=lambda k: mdd("금속", k))
    cap = LIMIT / mdd("금속", worst)
    print(f"{label:<6} 가장 깊은 하락 {worst} {-mdd('금속', worst):6.1%}"
          f" -> 상한 {cap:4.1%} = {PF * cap:,.0f}달러")

print("\n[한도 5% 슬롯이 최대낙폭을 겪으면 포트폴리오가 잃는 몫]")
for k in ("Gold", "Silver", "Nickel"):
    print(f"{k:<7} 5% x {mdd('금속', k):.1%} = {0.05 * mdd('금속', k):.2%}")
