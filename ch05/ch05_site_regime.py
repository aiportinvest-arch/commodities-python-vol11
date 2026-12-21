"""5장: 세계 금 월 자료로 국면 표와 10년 보유 표를 다시 계산해 맞춘다.
읽는 것: 사이트 소스의 raw/parsed/wb_monthly.parquet(공개 월평균 자료),
data/cm_metal_us/regime.json, regime_outlook.json. 가격 수준은 출력하지 않는다.
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
ANN, W3, WY, MAW = 12, 12, 36, 12   # derive_etf.py 의 월 자료 창

wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
g = pd.to_numeric(wb["Gold"], errors="coerce").dropna()
g.index = pd.DatetimeIndex(g.index) + pd.offsets.MonthEnd(0)
g = g[(g > 0) & (g.index >= "1990-01-01")]
r = np.log(g).diff()

v = r.rolling(W3).std() * math.sqrt(ANN)
lo, hi = v.expanding(WY).quantile(1 / 3), v.expanding(WY).quantile(2 / 3)
ma = g.rolling(MAW).mean()
trend = np.where(g > ma, "up", "down")
band = np.where(v <= lo, "calm", np.where(v >= hi, "stormy", "normal"))
lab = pd.Series([f"{b}_{d}" if not (pd.isna(x) or pd.isna(y)) else None
                 for b, d, x, y in zip(band, trend, lo, ma)], index=g.index)

site = json.load(open(ROOT / "data/cm_metal_us/regime.json", encoding="utf-8"))
print(f"이름표 {int(lab.notna().sum())}개월, 지금 {lab.iloc[-1]}"
      f" (저장값 {site['current']})")
print("국면          비중   달 수  연율 변동성 | 저장값과 같은가")
for L, s in site["stats"].items():
    m = lab == L
    share, vol = m.mean() / lab.notna().mean(), r[m].std() * math.sqrt(ANN)
    same = (abs(share - s["share"]) < 6e-5 and int(m.sum()) == s["days"]
            and abs(vol - s["vol_ann"]) < 6e-5)
    print(f"{L:<12} {share:>6.1%} {int(m.sum()):>6} {vol:>10.1%} | "
          f"{'같음' if same else '다름'}")

out = json.load(open(ROOT / "data/cm_metal_us/regime_outlook.json",
                     encoding="utf-8"))
print(f"\nregime_outlook.json 계열 수 {len(out['assets'])}"
      f" (관측 {len(g)}개 < 600 이면 건너뜀)")


def windows(months, end="2023-12-31"):
    """시작월마다 months 개월 보유한 연율 변화(끝이 end 이전인 창만)."""
    s = g[g.index <= end]
    x = (s.shift(-months) / s).dropna() ** (12 / months) - 1
    return x


print("\n금, 보유 창(명목, 비용 없음, 2023년 12월까지 끝남)")
print("기간  창 수  하락 비율  10%    중앙값  90%    최악    최선")
for mo in (120, 60):
    x = windows(mo)
    q = np.percentile(x, [10, 50, 90])
    print(f"{mo // 12:>2}년 {len(x):>6} {(x < 0).mean():>8.0%}"
          f" {q[0]:>6.1%} {q[1]:>6.1%} {q[2]:>6.1%} {x.min():>6.1%} {x.max():>6.1%}")
nonover = len(g[g.index <= "2023-12-31"]) / 120
print(f"겹치지 않는 10년 창의 수: {nonover:.1f}개")
