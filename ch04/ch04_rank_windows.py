"""4장: 창을 바꾸면 위험 순위가 바뀐다(합성 자료).
다섯 계열의 일 로그 수익률을 만들고, 사이트 위험 표처럼 21·63·252거래일
변동성을 연율화해 순위를 매긴다. 상관은 63·252거래일 창에서 계산하고,
창 안 관측이 80%에 못 미치는 칸은 비운다(사이트 corr.json 과 같은 규칙).
모든 수치는 합성 자료이며 실제 시장 자료가 아니다.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(4)
N, ANN = 600, 252
idx = pd.bdate_range("2024-01-01", periods=N)

# 공통 요인 하나 + 고유 잡음: 금·은·구리는 공통 요인을 나눠 갖는다
common = rng.normal(0, 0.012, N)
spec = {"GOLD": (0.6, 0.006), "SILVER": (0.9, 0.011), "COPPER": (0.5, 0.011),
        "WTI": (0.0, 0.017), "CORN": (0.1, 0.017)}
rets = pd.DataFrame({k: b * common + rng.normal(0, s, N)
                     for k, (b, s) in spec.items()}, index=idx)
# 끝에서 80~40거래일 전 사이에만 원유를 거칠게(일 변동 4배)
rets.iloc[N - 80:N - 40, rets.columns.get_loc("WTI")] *= 4.0
# 상장한 지 40거래일 된 계열: 그 전은 관측 없음
rets["NEW"] = 0.8 * common + rng.normal(0, 0.010, N)
rets.iloc[:N - 40, rets.columns.get_loc("NEW")] = np.nan


def vol(r, n):
    """최근 n개 관측의 표준편차 x sqrt(252). 관측이 n개 미만이면 None."""
    x = r.dropna().iloc[-n:]
    return x.std() * np.sqrt(ANN) if len(x) >= n else None


print("창별 변동성 순위(높은 순, 연율)")
for n in (21, 63, 252):
    v = {k: vol(rets[k], n) for k in spec}
    order = sorted(v, key=v.get, reverse=True)
    print(f"  {n:>3}거래일:", " > ".join(f"{k} {v[k]:.0%}" for k in order))
print("  NEW 의 252거래일 변동성:", vol(rets["NEW"], 252))


def corr_matrix(n, cols):
    """사이트 derive_etf.py 의 cm(): 최근 n행, 최소 관측 int(n*0.8)."""
    return rets[cols].iloc[-n:].corr(min_periods=int(n * 0.8))


cols = list(spec) + ["NEW"]
for n in (63, 252):
    m = corr_matrix(n, cols)
    print(f"\n{n}거래일 상관 행렬(앞 세 줄, 최소 관측 {int(n * 0.8)})")
    print(m.iloc[:3].round(2).to_string())

m63, m252 = corr_matrix(63, cols), corr_matrix(252, cols)
for a, b in (("GOLD", "SILVER"), ("GOLD", "COPPER")):
    print(f"{a}-{b}: 63일 {m63.loc[a, b]:.2f}, 252일 {m252.loc[a, b]:.2f}")

# 주 1점 수중 곡선: 각 주의 마지막 거래일 값만 남긴다
wk = idx.to_series().groupby(idx.to_period("W")).last().values
level = np.exp(rets["WTI"].cumsum())
uw = (level / level.cummax() - 1).reindex(pd.DatetimeIndex(wk))
print(f"\nWTI 수중 곡선 점 수 {len(uw)}, 가장 깊은 주 {uw.min():.1%}")
