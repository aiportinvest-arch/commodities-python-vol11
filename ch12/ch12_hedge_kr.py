"""12장: 같은 금을 원화로 담는 두 길(비헤지 현물시장, 환헤지 선물 펀드)과 원/달러.
공개 파생 통계(risk.json)와 월 수익률(monthly.json)만 읽는다.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda g, f: json.load(open(ROOT / "data" / g / f"{f}.json", encoding="utf-8"))

def monthly(g):
    d = J(g, "monthly")
    return pd.DataFrame(d["returns"], index=pd.PeriodIndex(d["months"], freq="M"),
                        dtype=float)

ROWS = [("cm_metal", "GOLD", "금 현물 1kg"), ("cm_metal", "GOLD100", "금 현물 100g"),
        ("cm_metal", "KODEXGoldF", "헤지 펀드 A"), ("cm_metal", "TIGERGoldF", "헤지 펀드 B"),
        ("cm_fx", "USDKRW", "원/달러")]
print("[위험 표] 변동성 21/63/252거래일, 최대낙폭, 연 성장, 가장 나쁜 날")
for g, k, name in ROWS:
    a = J(g, "risk")["assets"][k]
    print(f"{name:<9} {a['vol30']:5.1%} {a['vol90']:5.1%} {a['vol365']:5.1%}"
          f" {a['mdd']:5.0%} {a['cagr_all']:6.1%} {a['worst_day']:6.1%}"
          f" ({a['worst_day_date']}) 첨도 {a['kurt']}")

M = pd.concat([monthly("cm_metal")[["GOLD", "GOLD100", "KODEXGoldF", "TIGERGoldF"]],
               monthly("cm_fx")["USDKRW"]], axis=1).dropna()
print(f"\n월 자료 {len(M)}개월 ({M.index[0]}~{M.index[-1]})")

print("\n[해마다] 현물, 펀드 A, 펀드 B, 환율, A+환율, 현물-(A+환율)")
Y = (1 + M).groupby(M.index.year).prod() - 1
Y["A+FX"] = (1 + Y.KODEXGoldF) * (1 + Y.USDKRW) - 1
for y, r in Y.iterrows():
    print(f"{y} {r.GOLD:+7.1%} {r.KODEXGoldF:+7.1%} {r.TIGERGoldF:+7.1%}"
          f" {r.USDKRW:+6.1%} {r['A+FX']:+7.1%} {(r.GOLD - r['A+FX']) * 100:+5.1f}")
sign = ((Y.GOLD - Y.KODEXGoldF) * Y.USDKRW > 0).sum()
print(f"현물-펀드 차이와 환율 변화의 부호가 같은 해: {sign}/{len(Y)}")

print("\n[월 상관]")
C = M.corr()
for a, b in (("GOLD", "GOLD100"), ("KODEXGoldF", "TIGERGoldF"), ("GOLD", "KODEXGoldF"),
             ("GOLD", "TIGERGoldF"), ("GOLD", "USDKRW"), ("KODEXGoldF", "USDKRW")):
    print(f"{a}-{b}: {C.loc[a, b]:+.2f}")
d = M.GOLD - M.KODEXGoldF
print(f"현물-펀드A 월 차이: 평균 {d.mean():+.2%}, 표준편차 {d.std():.2%},"
      f" 현물이 앞선 달 {(d > 0).mean():.0%}")

print("\n[같은 달로 맞춘 세계 계열과 국내 계열] 연 변동성, 세계 계열과의 월 상관")
W = {"Gold": ["GOLD", "KODEXGoldF"], "Silver": ["KODEXSilverF"],
     "Copper": ["KODEXCopperF", "TIGERCopperSpot"]}
world = monthly("cm_metal_us")
dom = monthly("cm_metal")
pairs = [(world[w], dom[k], w, k) for w, ks in W.items() for k in ks]
pairs.append((monthly("cm_energy_us")["WTI"], monthly("cm_energy")["KODEXWTI"],
              "WTI", "KODEXWTI"))
for ws, ds, wn, dn in pairs:
    x = pd.concat([ws, ds], axis=1, keys=["w", "d"]).loc["2020-02":"2026-10"].dropna()
    v = x.std() * np.sqrt(12)
    print(f"{wn:<7}{v.w:6.1%} | {dn:<16}{v.d:6.1%} | 상관 {x.w.corr(x.d):+.2f}"
          f" ({len(x)}개월)")
