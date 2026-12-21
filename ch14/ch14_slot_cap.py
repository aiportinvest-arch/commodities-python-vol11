"""14장: 위험 표(risk.json)의 최대낙폭과 최근 변동성으로 슬롯 상한과 오늘 비중을 센다.

상한 = 손실 한도 ÷ |최대낙폭| (상한이지 배분이 아니다)
오늘 비중 = min(1, 10% ÷ 최근 변동성)
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch14/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = [("금속(월)", "cm_metal_us"), ("에너지(일)", "cm_energy_us"),
          ("곡물(월)", "cm_grain_us"), ("통화(일)", "cm_fx_us")]
LIMITS = (0.02, 0.03, 0.05)

def cap(limit, mdd):
    return limit / abs(mdd)

rows = {}
for label, grp in GROUPS:
    risk = json.load(open(ROOT / "data" / grp / "risk.json", encoding="utf-8"))
    print(f"\n[{label}] 기준일 {risk['asof']}")
    print("계열          시작   최대낙폭 | 상한 2%  3%    5% | 비중 10%")
    for k, a in risk["assets"].items():
        m, v = a["mdd"], a["vol365"]
        caps = " ".join(f"{cap(L, m):5.1%}" for L in LIMITS)
        print(f"{k:12} {a['first'][:4]} {m:8.1%} | {caps} | {min(1, 0.10 / v):5.0%}")
        rows[k] = a

# 3% 한도에서 상한이 가장 낮은 계열과 가장 높은 계열
c3 = {k: cap(0.03, a["mdd"]) for k, a in rows.items()}
lo, hi = min(c3, key=c3.get), max(c3, key=c3.get)
print(f"\n3% 한도 상한 범위: {lo} {c3[lo]:.1%} ~ {hi} {c3[hi]:.1%}")

print("\n다음 하락이 기록보다 깊다면(3% 한도)")
print("계열       기록    같을 때  1.25배  1.5배")
for k in ("Gold", "Copper", "WTI", "CORN", "BROAD"):
    m = rows[k]["mdd"]
    caps = "  ".join(f"{cap(0.03, m * x):6.1%}" for x in (1, 1.25, 1.5))
    print(f"{k:8} {m:7.1%}  {caps}")

print("\n가정한 예: 포트폴리오 25만 달러, 손실 한도 3% = 7,500달러")
for k in ("Gold", "WTI", "BROAD"):
    m = rows[k]["mdd"]
    amt = 250_000 * cap(0.03, m)
    print(f"{k:6} 상한 {cap(0.03, m):5.1%} = {amt:7,.0f}달러, 최악 재현 손실 "
          f"{amt * abs(m):5,.0f}달러")
