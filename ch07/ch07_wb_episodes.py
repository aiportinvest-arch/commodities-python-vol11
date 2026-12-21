"""7장: 세계은행 월 자료로 금속 낙폭 구간을 다시 세고, 사이트 파일과 맞춘다.

cm_loader._wb 의 규칙(월 말일, 0 이하 제거, 1990년부터)을 따라 계열을 만들고,
derive_etf.episodes 와 같은 규칙으로 가장 깊은 구간을 센다.
사이트의 data/cm_metal_us/drawdowns.json 과 깊이·날짜를 비교한다.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
METALS = ["Gold", "Silver", "Platinum", "Copper", "Aluminum", "Nickel", "Zinc"]

wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
S = {}
for m in METALS:
    s = pd.to_numeric(wb[m], errors="coerce").dropna()
    s.index = pd.DatetimeIndex(s.index) + pd.offsets.MonthEnd(0)
    s = s[s > 0]
    S[m] = s[s.index >= "1990-01-01"]
print("관측 수:", sorted({len(s) for s in S.values()}), "개월(일곱 금속)")


def episodes(c, k=3):
    dd = (c / c.cummax() - 1).values
    idx, out, i, n = c.index, [], 0, len(c)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            out.append({"peak": idx[s], "trough": idx[t], "depth": dd[t],
                        "to_trough": t - s,
                        "rec": j - t if j < n else None,
                        "under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    return sorted(out, key=lambda e: e["depth"])[:k]


site = json.load(open(ROOT / "data" / "cm_metal_us" / "drawdowns.json"))
print("\n금속     고점~저점        깊이  고점~회복(개월)  사이트와 일치")
for m in METALS:
    for e, se in zip(episodes(S[m]), site["assets"][m]):
        if e["rec"] is None:
            span = f"지금까지 {e['under']}"
        else:
            span = str(e["to_trough"] + e["rec"])
        ok = abs(e["depth"] - se["depth"]) < 1e-4 and \
            str(e["peak"].date()) == se["peak"]
        print(f"{m:<9}{e['peak']:%Y-%m}~{e['trough']:%Y-%m} "
              f"{e['depth']:6.1%}  {span:>12}  {'예' if ok else '아니오'}")

gold = S["Gold"]
print("\n금 최근 고점 대비:", f"{gold.iloc[-1] / gold.max() - 1:.1%}",
      "| 마지막 관측:", f"{gold.index[-1]:%Y-%m}")
lr = pd.DataFrame({m: np.log(S[m]).diff() for m in METALS}).dropna()
c = lr.corr()
print("\n전체 이력 월 로그수익률 상관(금 줄):",
      " ".join(f"{m}={c.loc['Gold', m]:.2f}" for m in METALS[1:]))
print("구리-알루미늄:", f"{c.loc['Copper', 'Aluminum']:.2f}",
      "구리-아연:", f"{c.loc['Copper', 'Zinc']:.2f}")
