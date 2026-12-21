"""15장: 슬롯이 0인 기준선과 비교할 때의 산술. 가정한 입력이며 자료가 아니다.

포트폴리오 변동성 = √(wᵀΣw), 슬롯의 위험 몫 = w_i (Σw)_i ÷ wᵀΣw (engine.js riskContrib).
뒷부분은 '변동성 목표' 화면의 maxCryptoWeight 를 옮겨 화면 숫자를 다시 낸다.
"""
import math

def port(w, vols, corr):
    n = len(w)
    cov = [[vols[i] * vols[j] * corr[i][j] for j in range(n)] for i in range(n)]
    s = [sum(w[j] * cov[i][j] for j in range(n)) for i in range(n)]
    var = sum(w[i] * s[i] for i in range(n))
    return math.sqrt(var), [w[i] * s[i] / var for i in range(n)]

def two(slot_vol, rho, w, rest_vol=0.12):
    """나머지(변동성 12%)와 슬롯 둘로 된 포트폴리오."""
    return port([1 - w, w], [rest_vol, slot_vol], [[1, rho], [rho, 1]])

print("슬롯          변동성  상관   비중 | 포트폴리오 변동성  위험 몫")
cases = [("없음(기준선)", 0.15, 0.2, 0.00), ("금 비슷", 0.15, 0.2, 0.05),
         ("금 비슷", 0.15, 0.2, 0.10), ("원유 비슷", 0.60, 0.3, 0.05),
         ("원유 비슷", 0.60, 0.3, 0.10), ("원유 비슷", 0.60, 0.0, 0.05),
         ("원유 비슷", 0.60, 0.6, 0.05), ("중간 변동", 0.30, 0.3, 0.05),
         ("금 비슷", 0.15, 0.3, 0.05), ("금 비슷", 0.15, -0.2, 0.05)]
for name, sv, rho, w in cases:
    v, rc = two(sv, rho, w)
    pad = " " * (12 - len(name) - sum(ord(c) > 0x1100 for c in name))   # 한글은 두 칸
    print(f"{name}{pad} {sv:6.0%} {rho:5.1f} {w:6.0%} | {v:15.2%} {rc[1]:8.1%}")

print("\n위험 몫 5%를 주는 비중(원유 비슷, 60%, 상관 0.3): 이분법")
lo, hi = 0.0, 0.10
for _ in range(60):
    mid = (lo + hi) / 2
    if two(0.60, 0.3, mid)[1][1] < 0.05: lo = mid
    else: hi = mid
print(f"비중 {lo:.2%} → 위험 몫 {two(0.60, 0.3, lo)[1][1]:.2%}")

# ── '변동성 목표' 화면: 주식·채권 비율을 둔 채 자산 비중 c 를 늘릴 때 목표 이하인 최대 c ──
def weight_for(c, a):
    w = [c, (1 - c) * a["ss"], (1 - c) * (1 - a["ss"])]
    corr = [[1, a["ccs"], a["ccb"]], [a["ccs"], 1, a["csb"]], [a["ccb"], a["csb"], 1]]
    return port(w, [a["cv"], a["sv"], a["bv"]], corr)

def max_weight(a, cap=1.0):
    best, bv = 0.0, float("inf")
    for i in range(int(cap * 1000) + 1):
        v = weight_for(i / 1000, a)[0]
        if v < bv: bv, best = v, i / 1000
    if bv > a["target"]: return None
    if weight_for(cap, a)[0] <= a["target"]: return cap
    lo, hi = best, cap
    for _ in range(60):
        m = (lo + hi) / 2
        if weight_for(m, a)[0] <= a["target"]: lo = m
        else: hi = m
    return lo

screen = dict(target=0.12, cv=0.28, sv=0.16, bv=0.06, ss=0.60,
              ccs=0.3, ccb=0.05, csb=0.1)       # 화면 기본값, 자산 변동성 28%
c = max_weight(screen)
print("\n변동성 목표 화면 기본값(목표 12%, 자산 변동성 28%)")
print(f"최대 비중 {c:.1%}, 자산 없을 때 {weight_for(0, screen)[0]:.1%}, "
      f"그때 위험 몫 {weight_for(c, screen)[1][0]:.0%}")
for x in (0, 0.03, 0.05, 0.10, 0.20):
    v, rc = weight_for(x, screen)
    print(f"  자산 비중 {x:4.0%}  포트폴리오 변동성 {v:5.1%}  위험 몫 {rc[0]:4.0%}")
