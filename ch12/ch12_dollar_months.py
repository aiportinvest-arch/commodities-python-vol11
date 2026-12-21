"""12장: 광의 달러 지수가 오른 달·내린 달로 나눈 원자재 월 변화.
사이트가 공개한 월 수익률 파일(data/<그룹>/monthly.json)만 읽는다.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load(folder):
    d = json.load(open(ROOT / "data" / folder / "monthly.json", encoding="utf-8"))
    return pd.DataFrame(d["returns"], index=pd.PeriodIndex(d["months"], freq="M"),
                        dtype=float)

usd = load("cm_fx_us")["BROAD"].loc["2006-02":]
cm = pd.concat([load(g) for g in ("cm_metal_us", "cm_energy_us", "cm_grain_us")],
               axis=1).loc["2006-02":]
up = usd > 0                      # 달러 상승 달; 0 이하는 하락 달
print(f"달러 지수 월 {usd.notna().sum()}개 ({usd.index[0]}~{usd.dropna().index[-1]}),"
      f" 상승 {int(up.sum())}, 하락·보합 {int((~up & usd.notna()).sum())}")

print("\n계열          달 수(상/하)  상승달   하락달   차이  하락비중(상/하)  상관")
rows = []
for c in cm:
    x = pd.concat([cm[c], usd], axis=1, keys=["x", "u"]).dropna()
    a, b = x.x[x.u > 0], x.x[x.u <= 0]
    gap = (b.mean() - a.mean()) * 100
    rows.append((c, gap))
    print(f"{c:<13} {len(x):3} ({len(a)}/{len(b)}) {a.mean():+7.2%} {b.mean():+7.2%}"
          f" {gap:5.1f}   {(a < 0).mean():4.0%} / {(b < 0).mean():4.0%}"
          f"  {x.x.corr(x.u):+.2f}")
print("차이가 큰 다섯:", ", ".join(c for c, g in sorted(rows, key=lambda r: -r[1])[:5]))

print("\n[달러 월 변화 4분위] 평균(하락한 달 비중)")
q1, q3 = usd.quantile([0.25, 0.75])
print(f"가장 약한 4분위 <= {q1:+.2%}, 가장 강한 4분위 >= {q3:+.2%}")
for c in ("Gold", "Copper", "WTI", "CORN"):
    x = pd.concat([cm[c], usd], axis=1, keys=["x", "u"]).dropna()
    parts = {"강": x.x[x.u >= q3], "중": x.x[(x.u > q1) & (x.u < q3)],
             "약": x.x[x.u <= q1]}
    s = "  ".join(f"{k} {v.mean():+.2%}({(v < 0).mean():.0%})" for k, v in parts.items())
    print(f"{c:<7} {s}  전체 {x.x.mean():+.2%}")

print("\n[두 반쪽] 상관 / 간격(%p)")
for c in ("Gold", "Silver", "Copper", "WTI", "HenryHub", "CORN", "WHEAT"):
    out = []
    for a, b in (("2006-02", "2014-12"), ("2015-01", "2026-12")):
        x = pd.concat([cm[c], usd], axis=1, keys=["x", "u"]).loc[a:b].dropna()
        gap = x.x[x.u <= 0].mean() - x.x[x.u > 0].mean()
        out.append(f"{x.x.corr(x.u):+.2f} / {gap * 100:4.1f}")
    print(f"{c:<9} 앞 {out[0]}   뒤 {out[1]}")

print("\n[달러가 가장 크게 움직인 달]")
ext = usd.dropna().sort_values()
for p in list(ext.index[-6:][::-1]) + list(ext.index[:6]):
    v = cm.loc[p, ["Gold", "Copper", "WTI", "CORN"]]
    print(f"{p} 달러 {usd[p]:+.1%} | " + " ".join(f"{k} {x:+.1%}" for k, x in v.items()))
