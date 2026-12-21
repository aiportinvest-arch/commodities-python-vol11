"""9장: 조사 평균(한 달 평균)과 월말 값은 위험을 다르게 보인다(합성 자료).

곡물 모양의 일 경로 37년(252일 x 37)을 세 계열 만들고, 같은 경로에서
'월말 값'과 '한 달 평균'(농가 수취가격처럼 그달 받은 값의 평균) 두 월 계열을 뽑는다.
변동성·최대낙폭·상관을 비교하고, 거친 달과 조용한 달로 나눠 상관을 다시 잰다.
합성 자료이므로 숫자는 방법을 보여 줄 뿐 실제 곡물의 값이 아니다.
"""
import numpy as np

rng = np.random.default_rng(9)
M, YEARS = 21, 37
N = 252 * YEARS
names = ["옥수수형", "대두형", "밀형"]
# 바탕 변동성 연 16%, 상관 0.45. 열 해 가운데 세 해는 '거친 해'(변동성 2.5배, 상관 0.75)
base = np.array([0.16, 0.16, 0.16]) / np.sqrt(252)
calm = np.full((3, 3), 0.45) + np.eye(3) * 0.55
rough = np.full((3, 3), 0.75) + np.eye(3) * 0.25
r = np.empty((N, 3))
rough_day = np.zeros(N, bool)
for y in range(YEARS):
    sl = slice(y * 252, (y + 1) * 252)
    is_rough = y % 10 in (3, 6, 8)
    cov = (rough if is_rough else calm) * np.outer(base, base) * (6.25 if is_rough else 1)
    r[sl] = rng.multivariate_normal([0.0001] * 3, cov, size=252)
    rough_day[sl] = is_rough
px = 100 * np.exp(np.cumsum(r, axis=0))

end = px[M - 1::M]                              # 월말 값
avg = px.reshape(-1, M, 3).mean(axis=1)         # 한 달 평균(조사 평균 흉내)


def stats(x):
    lr = np.diff(np.log(x), axis=0)
    vol = lr.std(axis=0, ddof=1) * np.sqrt(12)
    mdd = (x / np.maximum.accumulate(x, axis=0) - 1).min(axis=0)
    return lr, vol, mdd


lr_e, v_e, d_e = stats(end)
lr_a, v_a, d_a = stats(avg)
print("계열      월말 변동성  평균 변동성  월말 MDD  평균 MDD")
for i, n in enumerate(names):
    print(f"{n:<8}{v_e[i]:10.1%}{v_a[i]:12.1%}{d_e[i]:10.1%}{d_a[i]:10.1%}")

rough_m = rough_day.reshape(-1, M).all(axis=1)[1:]
print(f"\n월 수 {len(lr_a)}, 거친 달 {rough_m.sum()}, 조용한 달 {(~rough_m).sum()}")
print("쌍(한 달 평균)     전체   조용한 달  거친 달")
for i, j in ((0, 1), (0, 2), (1, 2)):
    c_all = np.corrcoef(lr_a[:, i], lr_a[:, j])[0, 1]
    c_q = np.corrcoef(lr_a[~rough_m, i], lr_a[~rough_m, j])[0, 1]
    c_r = np.corrcoef(lr_a[rough_m, i], lr_a[rough_m, j])[0, 1]
    print(f"{names[i]}-{names[j]:<6}{c_all:7.2f}{c_q:10.2f}{c_r:9.2f}")

# 한 달 평균은 이웃한 달끼리 겹치는 정보를 가져 자기상관이 생긴다
ac = [np.corrcoef(x[:-1, 0], x[1:, 0])[0, 1] for x in (lr_e, lr_a)]
print(f"\n옥수수형 월 수익률 1차 자기상관: 월말 {ac[0]:.2f}, 한 달 평균 {ac[1]:.2f}")
