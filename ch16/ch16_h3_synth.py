"""16장: 합성 자료로 등록 가설 H3 의 판정 절차를 그대로 해 본다(실제 자료 아님).

H3: 주 1점(주의 마지막 거래일)으로, 기준 계열 63일 변동성의 확장 창 3분위로
calm·normal·stormy 를 나누고, 63일 쌍별 평균 상관 C 가 mean(C|stormy) > mean(C|calm)
이면 성공(각 분류 10주 이상, 동률은 실패).
"""
import numpy as np, pandas as pd

N_ASSET, DAYS, W3, WY = 5, 1500, 63, 252

def make(seed, linked):
    """공통 성분의 무게가 거친 국면에서 커지는(linked=True) 또는 그대로인 합성 계열."""
    g = np.random.default_rng(seed)
    storm = np.zeros(DAYS, bool); s = False
    for t in range(DAYS):
        if g.random() < 1 / 90: s = not s
        storm[t] = s
    sd = np.where(storm, 0.025, 0.010)
    beta = np.where(storm, 0.8, 0.4) if linked else np.full(DAYS, 0.6)
    f = g.normal(0, 1, DAYS)
    e = g.normal(0, 1, (DAYS, N_ASSET))
    r = sd[:, None] * (beta[:, None] * f[:, None] + np.sqrt(1 - beta[:, None] ** 2) * e)
    return pd.DataFrame(r, index=pd.bdate_range("2020-01-01", periods=DAYS))

def h3(r):
    v = r[0].rolling(W3).std() * np.sqrt(252)            # 기준 계열 = 첫째 열
    lo, hi = v.expanding(WY).quantile(1 / 3), v.expanding(WY).quantile(2 / 3)
    cls = pd.Series(np.where(v <= lo, "calm", np.where(v >= hi, "stormy", "normal")),
                    index=r.index).where(lo.notna())
    pairs = [(i, j) for i in range(N_ASSET) for j in range(i + 1, N_ASSET)]
    C = pd.concat([r[i].rolling(W3, min_periods=int(W3 * 0.9)).corr(r[j])
                   for i, j in pairs], axis=1).mean(axis=1)
    wk = r.index.to_series().groupby(r.index.to_period("W")).last().values
    tab = pd.DataFrame({"cls": cls.reindex(wk), "C": C.reindex(wk)}).dropna()
    m = tab.groupby("cls")["C"].agg(["count", "mean"])
    ok = all(m.loc[k, "count"] >= 10 for k in ("calm", "stormy") if k in m.index)
    win = ok and m.loc["stormy", "mean"] > m.loc["calm", "mean"]
    return m, ok, win

m, ok, win = h3(make(16, linked=True))
print("한 번 해 보기(합성 계열 5개, 1,500거래일, 폭풍에서 공통 성분이 큼)")
for k in ("calm", "normal", "stormy"):
    print(f"  {k:7} 주 {int(m.loc[k, 'count']):3d}  평균 63일 상관 {m.loc[k, 'mean']:.2f}")
print(f"  분류마다 10주 이상: {ok}  →  판정: {'예측 성공' if win else '예측 실패'}")

print("\n같은 판정을 100번(시드만 바꿈) 되풀이한 성공 비율")
for linked, name in ((True, "효과 있음(폭풍에서 공통 성분 0.8)"), (False, "효과 없음(언제나 0.6)")):
    wins = [h3(make(s, linked))[2] for s in range(100)]
    print(f"  {name:28} 성공 {np.mean(wins):5.1%}")
