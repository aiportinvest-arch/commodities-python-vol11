"""7장: 월평균 자료는 일 자료보다 낙폭과 변동성을 얕게 보인다(합성 자료).

금·은 모양의 일 경로 20년(252일 x 20)을 만들고, 한 달(21거래일)의
평균값을 '월평균'으로 삼는다. 같은 경로를 두 방식으로 재 비교한다.
합성 자료이므로 숫자는 방법을 보여 줄 뿐 실제 금속의 값이 아니다.
"""
import numpy as np

rng = np.random.default_rng(7)
DAYS, M = 252 * 20, 21
# 일 변동성 금 16%, 은 28%, 일 수익률 상관 0.8 (만든 값)
vol = np.array([0.16, 0.28]) / np.sqrt(252)
cov = np.array([[1, 0.8], [0.8, 1]]) * np.outer(vol, vol)
r = rng.multivariate_normal([0.0002, 0.0002], cov, size=DAYS)
# 중간에 긴 하락 하나를 심는다(4년 동안 하루 평균 -0.06%)
r[1500:2500] -= 0.0006
px = 100 * np.exp(np.cumsum(r, axis=0))


def mdd(x):
    return float((x / np.maximum.accumulate(x) - 1).min())


def ann_vol(x, per_year):
    lr = np.diff(np.log(x))
    return float(lr.std(ddof=1) * np.sqrt(per_year))


def months_under(x):
    """가장 깊은 저점의 앞 고점부터 회복까지 개월 수(회복 못 하면 None)."""
    dd = x / np.maximum.accumulate(x) - 1
    t = int(np.argmin(dd))
    s = int(np.argmax(x[: t + 1]))
    after = np.nonzero(x[t:] >= x[s])[0]
    return (t + int(after[0]) - s) if len(after) else None


names = ["금(합성)", "은(합성)"]
print("계열       일MDD   월평균MDD  일변동성  월평균변동성  물속(개월)")
for c, nm in enumerate(names):
    d = px[:, c]
    mavg = d.reshape(-1, M).mean(axis=1)      # 한 달 21일 평균
    print(f"{nm:<8} {mdd(d):7.1%} {mdd(mavg):9.1%} "
          f"{ann_vol(d, 252):8.1%} {ann_vol(mavg, 12):10.1%}"
          f"  {months_under(mavg)}")

lr = np.diff(np.log(px.reshape(-1, M, 2).mean(axis=1)), axis=0)
print(f"\n월평균 수익률 상관(금, 은): {np.corrcoef(lr.T)[0, 1]:.2f}")
need = [0.21, 0.39, 0.67, 0.84]
print("회복에 필요한 상승: " + ", ".join(
    f"-{x:.0%} -> +{1 / (1 - x) - 1:.0%}" for x in need))
