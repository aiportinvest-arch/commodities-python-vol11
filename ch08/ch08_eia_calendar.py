"""8장: EIA 일곱 계열을 사이트와 같은 규칙으로 읽고 공통 달력에 맞춘다.

cm_loader._eia(0 이하 값 제거)와 load_cm 의 EIA 달력(절반 이상 계열에 값이 있는 날,
빠진 날은 직전 값)을 따라 만든 뒤, 로그수익률로 위험 표 몇 칸을 다시 계산해
data/cm_energy_us/risk.json 과 맞춘다. 가격 수준은 찍지 않고 수익률만 찍는다.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch08/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json", encoding="utf-8"))
site = json.load(open(ROOT / "data" / "cm_energy_us" / "risk.json"))["assets"]

raw, dropped = {}, {}
for s in uni["symbols"]:
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{s['src']['id']}.parquet")
    x = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    dropped[s["base"]] = x[x <= 0].index.strftime("%Y-%m-%d").tolist()
    raw[s["base"]] = x[x > 0]
print("0 이하라서 뺀 날:", {k: v for k, v in dropped.items() if v})

# load_cm 157~169행: 절반 이상(7개 중 4개) 계열에 값이 있는 날 = 공통 달력
cnt = pd.concat(raw, axis=1).notna().sum(axis=1)
need = (len(raw) + 1) // 2
cal = cnt[cnt >= need].index
print(f"공통 달력: {len(cal)}일 (계열 {need}개 이상에 값이 있는 날)")
C = {}
for k, x in raw.items():
    r = x.reindex(cal.union(x.index[:0])).ffill()
    C[k] = r[r.index >= x.index[0]].dropna()
print("\n계열          원래 행   달력 행")
for k in raw:
    print(f"{k:<13}{len(raw[k]):8d}{len(C[k]):9d}")

px = pd.DataFrame(C).ffill()
ret = np.log(px).diff()
w = ret.loc["2020-04-15":"2020-04-23", "WTI"]
print("\nWTI 일 수익률(단순), 2020년 4월 중순")
for d, v in w.items():
    print(f"  {d:%Y-%m-%d}  {np.expm1(v):+7.1%}")

print("\n계열          vol21  vol63  vol252  사이트252  최악의 날")
for k in raw:
    r = ret[k].dropna()
    v = [r.iloc[-n:].std() * np.sqrt(252) for n in (21, 63, 252)]
    s = np.expm1(r)
    ok = abs(round(v[2], 4) - site[k]["vol365"]) < 1e-4
    print(f"{k:<13}{v[0]:6.1%}{v[1]:7.1%}{v[2]:8.1%}{site[k]['vol365']:10.1%}"
          f"  {s.min():+.1%} {s.idxmin():%Y-%m-%d} {'일치' if ok else '다름'}")

s = np.expm1(ret["WTI"].dropna())
print(f"\nWTI 초과 첨도: {s.kurt():.1f} (사이트 {site['WTI']['kurt']})")
s2 = s.drop(pd.Timestamp("2020-04-21"))
print(f"2020-04-21 하루를 빼면: {s2.kurt():.1f}")
