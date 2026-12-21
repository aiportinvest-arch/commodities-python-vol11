"""13장: 네 슬롯의 최악의 하락은 같은 때 왔는가, 그리고 상한대로 담았다면 실제로는 얼마나 잃었는가.
공개 파일 drawdowns.json(낙폭 구간)과 monthly.json(월 수익률)만 읽는다.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda g, f: json.load(open(ROOT / "data" / g / f"{f}.json", encoding="utf-8"))
ONE = [("cm_metal_us", "Gold"), ("cm_energy_us", "WTI"),
       ("cm_grain_us", "CORN"), ("cm_fx_us", "BROAD")]
LIMIT = 0.03

print("[가장 깊은 낙폭 구간] 고점 -> 바닥 -> 회복")
mdd = {}
for g, k in ONE:
    e = J(g, "drawdowns")["assets"][k][0]          # 깊이 순으로 정렬되어 있다
    mdd[k] = -e["depth"]
    print(f"{k:<6} {e['depth']:6.1%}  {e['peak']} -> {e['trough']} -> {e['recovered']}")

R = pd.concat([pd.DataFrame(J(g, "monthly")["returns"],
                            index=pd.PeriodIndex(J(g, "monthly")["months"], freq="M"),
                            dtype=float)[k] for g, k in ONE], axis=1).dropna()
print(f"\n공통 월 {len(R)}개 ({R.index[0]}~{R.index[-1]})")

def sleeve(w, rebalance):
    """슬롯만 담고 나머지는 움직이지 않는다고 놓은 포트폴리오.
    rebalance=False: 처음 비중으로 사서 그대로 둔다. True: 달마다 비중을 되돌린다."""
    if rebalance:
        v = (1 + R @ pd.Series(w)).cumprod()
    else:
        v = 1 + ((1 + R).cumprod() - 1) @ pd.Series(w)
    dd = v / v.cummax() - 1
    return dd.min(), dd.idxmin()

for label, div in (("한도 전체(각 3%)", 1), ("넷으로 나눔(각 0.75%)", 4)):
    w = {k: LIMIT / div / mdd[k] for _, k in ONE}
    print(f"\n{label}: 비중 " + ", ".join(f"{k} {x:.1%}" for k, x in w.items()))
    print(f"  가정한 최악(모두 동시에 최대낙폭): {-LIMIT * 4 / div:.2%}")
    for rb, name in ((False, "사서 그대로"), (True, "달마다 되돌림")):
        worst, when = sleeve(w, rb)
        print(f"  {name}: 월 자료 최대낙폭 {worst:.2%} ({when})")

print("\n[월 자료로 잰 각 계열의 최대낙폭] 일 자료 값과 비교")
for k in R:
    v = (1 + R[k]).cumprod(); d = (v / v.cummax() - 1).min()
    print(f"{k:<6} 월 {d:6.1%}  일·위험표 {-mdd[k]:6.1%}")

print("\n[같은 달 함께 깊었나] 각 계열이 자기 최대낙폭의 절반보다 깊이 빠져 있던 달 수")
under = pd.DataFrame({k: ((1 + R[k]).cumprod() / (1 + R[k]).cumprod().cummax() - 1)
                      <= -mdd[k] / 2 for k in R})
print(", ".join(f"{k} {int(under[k].sum())}" for k in under))
print(f"넷이 동시에 그랬던 달: {int(under.all(axis=1).sum())}, "
      f"셋 이상: {int((under.sum(axis=1) >= 3).sum())}")
