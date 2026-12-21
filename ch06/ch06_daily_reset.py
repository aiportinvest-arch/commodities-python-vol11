"""6장: 하루마다 배수를 다시 맞추는 펀드(레버리지·인버스)의 경로 의존성(합성 자료).
기초 자산의 하루 단순수익률 r 에 배수 L 을 곱한 L*r 을 날마다 복리로 쌓는다.
보수·롤·자금 조달 비용은 넣지 않았다. 모든 수치는 합성 자료다.
"""
import numpy as np


def grow(daily):
    """하루 수익률 배열 → 시작 1 인 가치 경로."""
    return np.concatenate([[1.0], np.cumprod(1 + np.asarray(daily))])


def stats(path, ann=252):
    r = path[1:] / path[:-1] - 1
    mdd = (path / np.maximum.accumulate(path) - 1).min()
    return r.std(ddof=1) * np.sqrt(ann), mdd, path[-1] - 1


# 1) 이틀짜리 예: 오르내림과 한 방향
print("이틀 경로       1배     2배    -1배    -2배")
for name, days in (("+10%, -10%", [0.10, -0.10]), ("+10%, +10%", [0.10, 0.10]),
                   ("-10%, -10%", [-0.10, -0.10])):
    out = [grow(L * np.array(days))[-1] - 1 for L in (1, 2, -1, -2)]
    print(f"{name:<12}" + "".join(f"{x:>8.1%}" for x in out))

# 2) 4년(1,008거래일) 합성 경로: 연 10% 변동성, 완만한 상승
rng = np.random.default_rng(6)
r = rng.normal(0.0005, 0.10 / np.sqrt(252), 1008)
print("\n구조         연 변동성  최대낙폭  4년 누적")
res = {}
for name, L in (("1배", 1), ("2배 레버리지", 2), ("-1배 인버스", -1),
                ("-2배 인버스", -2)):
    res[L] = stats(grow(L * r))
    v, mdd, tot = res[L]
    print(f"{name:<10} {v:>9.1%} {mdd:>9.1%} {tot:>9.1%}")

# 3) 배수와의 거리: 변동성은 정확히 |L| 배, 낙폭·누적은 아니다
print("\n1배 대비 배수: 변동성 / 최대낙폭 / 4년 누적")
for L in (2, -1, -2):
    print(f"  L={L:>2}: {res[L][0] / res[1][0]:.2f} / {res[L][1] / res[1][1]:.2f}"
          f" / {res[L][2] / res[1][2]:+.2f}")

# 4) 같은 경로를 '기초 4년 누적 x L' 로 근사하면 얼마나 틀리는가
base_tot = res[1][2]
for L in (2, -1, -2):
    print(f"  L={L:>2}: 단순 배수 근사 {L * base_tot:+.1%}, 실제 {res[L][2]:+.1%}")
