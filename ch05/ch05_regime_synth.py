"""5장: 월 자료 국면 이름표(합성 자료).
derive_etf.py 의 국면 규칙을 월 자료 창으로 옮겨 합성 계열에 붙인다.
  변동성: 12개월 롤링 표준편차 x sqrt(12)
  경계: 그달까지의 확장 창(최소 36개월) 1/3·2/3 분위수
  추세: 지수 > 12개월 이동평균 이면 up, 아니면 down
화면 엔진의 applyCalendar 가 달력마다 바꾸는 값도 표로 찍는다.
모든 수치는 합성 자료다.
"""
import math

import numpy as np
import pandas as pd

rng = np.random.default_rng(5)
N, ANN, W3, WY, MAW = 420, 12, 12, 36, 12
# 변동성이 느리게 오르내리는 월 수익률: 연 6%~24% 사이를 오간다
t = np.arange(N)
sig = (0.06 + 0.18 * (0.5 + 0.5 * np.sin(t / 30.0)) ** 3) / math.sqrt(ANN)
r = pd.Series(rng.normal(0.004, sig), index=pd.period_range("1990-01", periods=N,
                                                              freq="M"))
c = np.exp(r.cumsum())

v = r.rolling(W3).std() * math.sqrt(ANN)
lo = v.expanding(WY).quantile(1 / 3)
hi = v.expanding(WY).quantile(2 / 3)
ma = c.rolling(MAW).mean()
trend = np.where(c > ma, "up", "down")
band = np.where(v <= lo, "calm", np.where(v >= hi, "stormy", "normal"))
lab = pd.Series([f"{b}_{d}" if not (pd.isna(x) or pd.isna(y)) else None
                 for b, d, x, y in zip(band, trend, lo, ma)], index=r.index)

named = lab.notna()
print(f"이름표가 붙은 달 {int(named.sum())} / {N}, 첫 이름표 {lab.dropna().index[0]}")
print("국면            비중   달 수  그 달들의 연율 변동성")
for L in sorted(lab.dropna().unique()):
    m = lab == L
    print(f"{L:<14} {m.sum() / named.sum():>6.1%} {int(m.sum()):>6}"
          f" {r[m].std() * math.sqrt(ANN):>12.1%}")

# 미래 정보가 들어간 대안: 전체 이력의 3분위로 경계를 정하면
lo_all, hi_all = v.quantile(1 / 3), v.quantile(2 / 3)
band_all = np.where(v <= lo_all, "calm", np.where(v >= hi_all, "stormy", "normal"))
b_all = pd.Series(band_all, index=r.index)[named]
diff = b_all != pd.Series(band, index=r.index)[named]
print(f"\n전체 이력 3분위로 바꾸면 변동성 칸이 달라지는 달: {int(diff.sum())}개월"
      f" ({diff.mean():.0%})")

# engine2.js applyCalendar: 기본값(365일 달력)에 달력별 값을 덮는다
base = dict(ann=365, rv=30, mo=30, ma=200, ma2=50, slope=20, warm=220)
cal = {"기본(365일)": {},
       "trading": dict(ann=252, rv=21, mo=21),
       "monthly": dict(ann=12, rv=6, mo=1, ma=12, ma2=3, slope=3, warm=14)}
print("\n달력          " + " ".join(f"{k:>5}" for k in base))
for name, upd in cal.items():
    row = {**base, **upd}
    print(f"{name:<12}" + " ".join(f"{row[k]:>5}" for k in base))
