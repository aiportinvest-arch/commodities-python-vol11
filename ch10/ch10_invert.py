"""10장: 환율을 뒤집으면 무엇이 바뀌고, 바구니는 왜 조용한가(합성 자료).

1) 달러/유로 표시 값 몇 개를 1/x 로 뒤집어 단순 수익률과 로그수익률을 비교한다.
2) 달러의 가장 큰 하락을 상대 통화 쪽 상승으로 바꾸는 산수(1 / (1 + d) - 1)를 한다.
3) 공통 달러 성분과 통화별 성분을 섞은 통화쌍 여덟 개를 만들어,
   하나하나의 변동성과 동일가중 바구니의 변동성을 비교한다.
합성 자료이므로 숫자는 방법을 보여 줄 뿐 실제 환율의 값이 아니다.
"""
import numpy as np

eur = np.array([1.10, 1.12, 1.08, 1.05])          # 통화 한 단위당 달러(만든 값)
inv = 1.0 / eur                                   # 달러 한 단위당 통화
print("날  원래 수익률  뒤집은 수익률  원래 로그  뒤집은 로그")
for t in range(1, len(eur)):
    s0, s1 = eur[t] / eur[t - 1] - 1, inv[t] / inv[t - 1] - 1
    l0, l1 = np.log(eur[t] / eur[t - 1]), np.log(inv[t] / inv[t - 1])
    print(f"{t:>2}  {s0:+10.2%}  {s1:+12.2%}  {l0:+9.4f}  {l1:+10.4f}")
print("로그수익률의 크기는 같고 부호만 바뀐다. 단순 수익률은 크기도 바뀐다.")

print("\n달러의 하락  상대 통화 쪽 상승")
for d in (-0.10, -0.194, -0.483, -0.539, -0.789, -0.831):
    print(f"{d:+10.1%}  {1 / (1 + d) - 1:+14.0%}")
up_down = 1.10 * 0.90
print(f"10% 오르고 10% 내리면: {up_down:.2f}배")

rng = np.random.default_rng(10)
N, K = 252 * 10, 8
common = rng.normal(0, 0.035 / np.sqrt(252), N)        # 달러 공통 성분(연 3.5%)
own = rng.normal(0, 0.09 / np.sqrt(252), (N, K))       # 통화별 성분(연 9%)
pairs = common[:, None] + own                          # 일 로그수익률, 오르면 달러 강세
vol = pairs.std(axis=0, ddof=1) * np.sqrt(252)
basket = pairs.mean(axis=1)                            # 동일가중 바구니
vb = basket.std(ddof=1) * np.sqrt(252)
print(f"\n통화쌍 {K}개 변동성: 최저 {vol.min():.1%}, 중앙 {np.median(vol):.1%}, "
      f"최고 {vol.max():.1%}")
print(f"동일가중 바구니 변동성: {vb:.1%}")
c = np.corrcoef(pairs.T)
avg = c[np.triu_indices(K, 1)].mean()
print(f"쌍끼리 평균 상관: {avg:.2f}")
cb = [np.corrcoef(pairs[:, i], basket)[0, 1] for i in range(K)]
print(f"각 쌍과 바구니의 상관: {min(cb):.2f} ~ {max(cb):.2f}")
theory = np.sqrt(0.035 ** 2 + 0.09 ** 2 / K)
print(f"이론값 sqrt(공통^2 + 개별^2 / {K}) = {theory:.1%}")
