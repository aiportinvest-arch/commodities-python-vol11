"""7장: 위험 화면 맨 위 막대(브라우저 계산)와 아래 표(파이프라인 계산)를 맞춘다.

화면 01 카드는 lab.json(최근 120개월)에서 관측 30개의 로그수익률로
변동성을 낸다(app/risk.html 30행). 표는 risk.json 의 vol30·vol90·vol365 로,
월 자료에서는 6·12·36개월 창이다(derive_etf.py 42행). 둘을 나란히 찍는다.
"""
import json, math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = ROOT / "data" / "cm_metal_us"
lab = json.load(open(D / "lab.json"))
risk = json.load(open(D / "risk.json"))["assets"]
meta = json.load(open(D / "meta.json"))
ANN = meta["ann"]
print("calendar:", meta["calendar"], "| ann:", ANN, "| wins:", meta["wins"])
print("lab 기간:", lab["dates"][0], "~", lab["dates"][-1],
      f"({len(lab['dates'])}개월)")


def screen_stats(a, n_obs):
    """risk.html 28~31행을 마지막 시점 하나에 대해 옮긴 것."""
    c = [None] * n_obs
    for j, v in enumerate(a["c"]):
        c[a["start"] + j] = v
    g = n_obs - 1
    hi = max(c[q] for q in range(max(a["start"], g - (ANN - 1)), g + 1))
    dd = c[g] / hi - 1
    r = [math.log(c[q] / c[q - 1]) for q in range(g - 29, g + 1)]
    m = sum(r) / 30
    vol = math.sqrt(sum((x - m) ** 2 for x in r) / 29 * ANN)
    return vol, dd, c[g] / c[g - 30] - 1


print("\n자산      화면30   표6개월  표12개월  표36개월  화면dd(12)  화면ret(30)")
for k, a in lab["assets"].items():
    v, dd, ret = screen_stats(a, len(lab["dates"]))
    x = risk[k]
    print(f"{k:<9}{v:7.1%}  {x['vol30']:7.1%}  {x['vol90']:7.1%}  "
          f"{x['vol365']:7.1%}  {dd:9.1%}  {ret:+10.1%}")

print("\n표의 '36개월 수익률' = risk.json ret1y:",
      " ".join(f"{k}={risk[k]['ret1y']:+.1%}" for k in ["Gold", "Silver"]))
