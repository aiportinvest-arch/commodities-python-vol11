"""8장: 큰 하루 몇 개가 창 변동성을 얼마나 지배하나(합성 자료).

일 3.5%로 흔들리는 300일 경로를 만들고, 끝에서 약 30일 전 사흘에
+62%, -30%, +25%의 로그수익률을 넣는다. derive_etf 의 위험 표처럼
최근 n개 로그수익률의 표준편차 x sqrt(252)로 21·63·252일 변동성을 잰다.
합성 자료이므로 숫자는 방법을 보여 줄 뿐 실제 에너지 계열의 값이 아니다.
"""
import numpy as np

rng = np.random.default_rng(8)
r = rng.normal(0.0, 0.035, 300)
BIG = {222: 0.62, 223: -0.30, 226: 0.25}   # 0부터 센 위치: 끝에서 77~74일 전
for i, x in BIG.items():
    r[i + 50] = x                          # 끝에서 약 30일 전으로 옮겨 넣는다
ANN = 252


def vol(x, n):
    w = x[-n:]
    return float(w.std(ddof=1) * np.sqrt(ANN))


print("창(거래일)   연율 변동성")
for n in (21, 63, 252):
    print(f"{n:>9}   {vol(r, n):9.0%}")

w = r[-252:]
dev2 = (w - w.mean()) ** 2
share = dev2 / dev2.sum()
top = np.argsort(share)[::-1][:3]
print("\n창 안 위치  일 로그수익률  252일 분산에서 차지하는 몫")
for i in sorted(top):
    print(f"{i + 1:>9}   {w[i]:+11.1%}   {share[i]:14.1%}")

mask = np.ones(len(w), bool)
mask[top] = False
print(f"\n큰 세 날을 뺀 252일 변동성: {w[mask].std(ddof=1) * np.sqrt(ANN):.0%}")
print(f"가장 큰 하루의 몫: {share.max():.1%}")

# 같은 사흘이 21일 창 밖으로 나가는 시점을 찾는다
first_big = len(r) - 1 - max(BIG) - 50
print(f"마지막 큰 날은 끝에서 {first_big}일 전: 21일 창에는 없고 63일 창에는 있다")

# 창 길이를 바꿔 가며 큰 날 포함 여부와 변동성
print("\n창   큰 날 포함   변동성")
for n in (21, 42, 63, 126, 252):
    inside = sum(1 for i in BIG if i + 50 >= len(r) - n)
    print(f"{n:>3}   {inside:>8}개   {vol(r, n):6.0%}")
