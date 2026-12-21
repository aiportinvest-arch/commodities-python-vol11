"""16장: 수중 곡선(underwater.json)으로 가장 오래 물에 잠긴 구간을 찾고,
위험 표(risk.json)의 최대낙폭으로 은퇴자 예(가정한 입력)를 계산한다.

물에 잠긴 기간 = 고점 달에서 옛 고점을 되찾은 달까지(못 찾았으면 자료 끝까지)의 개월 수.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load(grp, name):
    return json.load(open(ROOT / "data" / grp / f"{name}.json", encoding="utf-8"))

def longest_spell(dates, dd):
    """dd < 0 인 연속 구간 중 가장 긴 것: (고점 달, 바닥 달, 깊이, 개월, 회복 여부)."""
    best, i, n = None, 0, len(dd)
    while i < n:
        if dd[i] is not None and dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] is not None and dd[j] < 0: j += 1
            t = min(range(i, j), key=lambda k: dd[k])
            months = (j if j < n else n - 1) - s
            if best is None or months > best[3]:
                best = (dates[s], dates[t], dd[t], months, j < n)
            i = j
        else:
            i += 1
    return best

print("가장 긴 수중 구간(고점 → 바닥), 개월(년), 회복, 1만 달러당 손실")
for grp in ("cm_metal_us", "cm_grain_us"):
    uw, risk = load(grp, "underwater"), load(grp, "risk")
    for k, dd in uw["series"].items():
        pk, tr, depth, m, rec = longest_spell(uw["dates"], dd)
        mdd = risk["assets"][k]["mdd"]
        print(f"{k:9}{mdd:7.1%} | {pk[:7]}→{tr[:7]}{depth:7.1%} |"
              f"{m:4d}({m / 12:4.1f}) {'예' if rec else '아직':2} |{10_000 * -depth:6,.0f}")

print("\n가정한 예: 50만 달러 중 3% 슬롯(1만 5,000달러), 연 인출 2만 달러")
picks = [("cm_metal_us", "Gold"), ("cm_metal_us", "Copper"), ("cm_grain_us", "CORN"),
         ("cm_energy_us", "WTI"), ("cm_fx_us", "BROAD")]
for grp, k in picks:
    mdd = load(grp, "risk")["assets"][k]["mdd"]
    loss = 15_000 * -mdd
    print(f"{k:6} 최대낙폭 {mdd:6.1%}  손실 {loss:6,.0f}달러"
          f"  인출액의 {loss / 20_000:4.0%}")

print("\n가정한 예: 40만 달러, 손실 한도 3%(1만 2,000달러), 금 슬롯")
gm = load("cm_metal_us", "risk")["assets"]["Gold"]["mdd"]
cap = 0.03 / abs(gm)
print(f"금 상한 {cap:.1%} = {400_000 * cap:,.0f}달러,"
      f" 최악 재현 손실 {400_000 * cap * -gm:,.0f}달러")
