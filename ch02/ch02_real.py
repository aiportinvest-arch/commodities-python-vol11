"""2장 실제 자료: 세계은행 월평균 금속 7계열을 cm_loader._wb 와 같은 규칙으로 읽어
위험 표를 다시 계산하고, 공개 파일 data/cm_metal_us/risk.json 과 맞춘다.
가격 수준은 찍지 않는다(지수·비율만)."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
pub = json.load(open(ROOT / "data" / "cm_metal_us" / "risk.json", encoding="utf-8"))
METALS = ["Gold", "Silver", "Platinum", "Copper", "Aluminum", "Nickel", "Zinc"]


def series(col):                     # cm_loader.py 의 _wb 와 같은 처리
    s = pd.to_numeric(wb[col], errors="coerce").dropna()
    s.index = pd.DatetimeIndex(s.index) + pd.offsets.MonthEnd(0)
    s = s[s > 0]
    return s[s.index >= "1990-01-01"]


asof = pd.Timestamp(pub["asof"])
closes = pd.DataFrame({m: series(m) for m in METALS}).ffill()
closes = closes[closes.index <= asof]
print(f"[1] 기준일 {asof.date()}, 관측 {len(closes)}개월")
print("  계열      지수  연성장  vol36   MDD   VaR95  CVaR95  최악(달)  첨도 | 공개값과")
diffs = []
for m in METALS:
    c = closes[m].dropna()
    r = np.log(c).diff().dropna()
    simple = np.expm1(r)
    q95 = simple.quantile(0.05)
    yrs = (c.index[-1] - c.index[0]).days / 365.25
    mine = {"cagr_all": (c.iloc[-1] / c.iloc[0]) ** (1 / yrs) - 1,
            "vol365": r.iloc[-36:].std() * np.sqrt(12),
            "mdd": (c / c.cummax() - 1).min(), "var95": q95,
            "cvar95": simple[simple <= q95].mean(), "worst_day": simple.min(),
            "kurt": simple.kurt()}
    p = pub["assets"][m]
    d = max(abs(round(mine[k], 4) - p[k]) for k in mine if k != "kurt")
    diffs.append(d)
    print(f"  {m:9s}{c.iloc[-1] / c.iloc[0] * 100:6.0f} {mine['cagr_all']:6.1%}"
          f" {mine['vol365']:6.1%} {mine['mdd']:6.0%} {mine['var95']:7.2%}"
          f" {mine['cvar95']:7.2%} {mine['worst_day']:6.1%} {simple.idxmin():%Y-%m}"
          f" {mine['kurt']:4.1f} | 최대 차 {d:.4f}")
print(f"  일곱 계열 모두 공개값과 4자리까지 같음: {max(diffs) < 1e-9}")


def episodes(close, k=3):            # derive_etf.py 의 episodes 와 같은 규칙
    dd = (close / close.cummax() - 1).values
    idx, eps, i, n = close.index, [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append((dd[t], idx[s], idx[t], idx[j] if j < n else None, j - s))
            i = j
        else:
            i += 1
    return sorted(eps, key=lambda e: e[0])[:k]


print("[2] 낙폭 구간 상위 3(고점 = 100 지수로)")
for m in ("Gold", "Copper"):
    c = closes[m]
    for depth, pk, tr, rec, under in episodes(c):
        r_txt = f"{rec:%Y-%m}" if rec is not None else "미회복"
        print(f"  {m:7s} 고점 {pk:%Y-%m}=100  저점 {tr:%Y-%m}={100 * (1 + depth):5.1f}"
              f"  회복 {r_txt}  물속 {under}개월")
pd_ = json.load(open(ROOT / "data" / "cm_metal_us" / "drawdowns.json",
                     encoding="utf-8"))["assets"]["Gold"][0]
print("[3] 공개 drawdowns.json 의 금 1위:", pd_["peak"], pd_["trough"],
      pd_["depth"], pd_["recovered"], "to_trough", pd_["to_trough_days"],
      "recovery", pd_["recovery_days"], "under", pd_["days_under"])
