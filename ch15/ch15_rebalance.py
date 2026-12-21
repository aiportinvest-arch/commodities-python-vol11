"""15장: 리밸런싱 다섯 규칙을 월 수익률로 비교하고, 화면 엔진(engine.js)과 값을 맞춘다.

simulateRebalance 를 파이썬으로 옮겼다. 거래액 = 이탈 합 ÷ 2, 비용 = 거래액 × 2 × 편도.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
MODES = ("none", "monthly", "quarterly", "annual", "band")

def simulate(rets, target, mode, band=0.10, cost_bps=10):
    T = len(rets[0]); hold = list(target); values = [1.0]; turnover = 0.0; trades = 0
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold); w = [h / V for h in hold]; m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0)
               or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - target[i]) > band
                                          for i, wi in enumerate(w))))
        if due and mode != "none":
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2
            cost = traded * 2 * cost_bps / 1e4
            V -= cost; hold = [wi * V for wi in target]
            turnover += traded / (V + cost); trades += 1
        values.append(V)
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    return dict(end=values[-1], cagr=values[-1] ** (12 / T) - 1, mdd=mdd,
                turn=turnover / (T / 12), trades=trades)

M = json.load(open(ROOT / "data/cm_etf/monthly.json", encoding="utf-8"))
basket = {"KODEXGoldF": 0.40, "KODEXWTI": 0.30, "KODEXGrains3F": 0.30}
series = [M["returns"][k] for k in basket]
s0 = len(series[0])                       # commonWindow: 모든 값이 있는 마지막 연속 구간
for t in range(len(series[0]) - 1, -1, -1):
    if any(x[t] is None for x in series): break
    s0 = t
rets = [x[s0:] for x in series]; target = list(basket.values())
print("바구니 " + ", ".join(f"{k} {w:.0%}" for k, w in basket.items()))
print(f"공통 구간 {M['months'][s0]} ~ {M['months'][-1]} ({len(rets[0])}개월), 편도 10bp")
print("규칙        끝 가치  연 성장률  최대낙폭  연 회전율  거래 횟수")
res = {}
for mode in MODES:
    r = res[mode] = simulate(rets, target, mode)
    print(f"{mode:10} {r['end']:7.3f}  {r['cagr']:8.2%}  {r['mdd']:7.1%}"
          f"  {r['turn']:8.1%}  {r['trades']:5d}")

print("\n밴드 폭을 바꾸면(편도 10bp)")
for b in (0.02, 0.05, 0.10, 0.20):
    r = simulate(rets, target, "band", band=b)
    print(f"±{b * 100:2.0f}%p  끝 가치 {r['end']:.3f}  거래 {r['trades']:3d}번"
          f"  연 회전율 {r['turn']:.1%}")

# 같은 입력을 node 로 화면 엔진에 넣어 끝 가치를 비교한다(node 가 없으면 건너뜀)
node = shutil.which("node")
if node:
    js = ("import * as E from " + json.dumps((ROOT / "engine/engine.js").as_uri()) + ";"
          "const d=JSON.parse(require_stdin);"
          "console.log(JSON.stringify(d.modes.map(m=>E.simulateRebalance(d.rets,d.target,"
          "{mode:m,band:0.10,costBps:10}).end)));")
    js = js.replace("require_stdin", "(await new Promise(r=>{let s='';process.stdin.on("
                    "'data',c=>s+=c);process.stdin.on('end',()=>r(s));}))")
    p = subprocess.run([node, "--input-type=module", "-e", js], capture_output=True,
                       text=True, input=json.dumps(dict(rets=rets, target=target,
                                                        modes=list(MODES))))
    ends = json.loads(p.stdout)
    diff = max(abs(a - res[m]["end"]) for a, m in zip(ends, MODES))
    print(f"\nnode 로 부른 engine.js 와 끝 가치 최대 차이: {diff:.1e}")
else:
    print("\nnode 가 없어 엔진 대조는 건너뛴다")
