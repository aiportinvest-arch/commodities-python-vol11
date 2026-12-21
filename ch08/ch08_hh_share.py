"""8장: 천연가스 252일 변동성은 며칠이 만드는가, 원유와는 얼마나 같이 움직이나.

사이트 소스의 EIA 원천을 읽어 Henry Hub 의 최근 252일 로그수익률에서
날마다 창 분산에 보태는 몫을 계산하고, 큰 날을 빼면 변동성이 얼마인지 본다.
이어 일곱 계열의 월말 수익률 상관(전체 이력)에서 WTI 줄을 찍는다.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch08/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data" / "cm_energy_us" / "risk.json"))["assets"]

S = {}
for s in uni["symbols"]:
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{s['src']['id']}.parquet")
    x = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    S[s["base"]] = x[x > 0]
cnt = pd.concat(S, axis=1).notna().sum(axis=1)
cal = cnt[cnt >= 4].index
px = {}
for k, x in S.items():
    r = x.reindex(cal.union(x.index[:0])).ffill()
    px[k] = r[r.index >= x.index[0]]
px = pd.DataFrame(px).ffill()
ret = np.log(px).diff()

w = ret["HenryHub"].dropna().iloc[-252:]
dev2 = (w - w.mean()) ** 2
share = (dev2 / dev2.sum()).sort_values(ascending=False)
print(f"Henry Hub 252일 창: {w.index[0]:%Y-%m-%d} ~ {w.index[-1]:%Y-%m-%d}")
print(f"252일 변동성 {w.std() * np.sqrt(252):.1%} (사이트 {risk['HenryHub']['vol365']:.1%})")
print("\n분산 몫이 큰 다섯 날   일 수익률(단순)   몫    누적")
acc = 0.0
for d in share.index[:5]:
    acc += share[d]
    print(f"  {d:%Y-%m-%d}        {np.expm1(w[d]):+9.1%}   {share[d]:5.1%}  {acc:5.1%}")
for n in (1, 3, 5):
    rest = w.drop(share.index[:n])
    print(f"큰 {n}일을 빼면 252일 변동성: {rest.std() * np.sqrt(252):.1%}")
for n, key in ((21, "vol30"), (63, "vol90")):
    v = ret["HenryHub"].dropna().iloc[-n:].std() * np.sqrt(252)
    print(f"{n}일 변동성: {v:.1%} (사이트 {risk['HenryHub'][key]:.1%})")
worst = np.expm1(ret["HenryHub"]).idxmin()
print(f"역대 최악의 날 {worst:%Y-%m-%d}: 252일 창 안에 {'있음' if worst in w.index else '없음'}")

m = np.log(px.resample("ME").last()).diff().dropna(how="all")
c = m.corr()
print("\n월말 로그수익률 상관, 전체 이력(WTI 줄)")
print("  " + "  ".join(f"{k}={c.loc['WTI', k]:.2f}" for k in c.columns if k != "WTI"))
print(f"디젤-항공유 {c.loc['NYHDiesel', 'GulfJet']:.2f}, "
      f"천연가스 평균 {c['HenryHub'].drop('HenryHub').mean():.2f}")
