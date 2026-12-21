"""14장: 합성 자료로 변동성 목표의 회전율과 비용 부담을 센다(실제 자료 아님).

비용 부담(연) = 회전율(연) × 편도 비용. 회전율 = 한 해 동안 |비중 변화|의 합.
"""
import math, random

random.seed(14)
ANN, YEARS, LOOK, TARGET = 252, 12, 21, 0.10

# 합성 '원유 비슷한' 일 수익률: 조용한 국면(연 30%)과 거친 국면(연 80%)이 번갈아 온다
r, storm = [], False
for t in range(ANN * YEARS):
    if random.random() < 1 / 120:
        storm = not storm
    sd = (0.80 if storm else 0.30) / math.sqrt(ANN)
    r.append(random.gauss(0.0002, sd))

def weights(rets, every):
    """every 거래일마다 비중을 다시 정한다(1 = 매일, 21 = 매월)."""
    w, cur = [0.0] * len(rets), 0.0
    for t in range(LOOK, len(rets)):
        if (t - LOOK) % every == 0:
            x = rets[t - LOOK:t]
            m = sum(x) / LOOK
            sd = math.sqrt(sum((v - m) ** 2 for v in x) / (LOOK - 1)) * math.sqrt(ANN)
            cur = min(1.0, TARGET / sd)
        w[t] = cur
    return w

def run(w, bps):
    eq, peak, mdd, turn = 1.0, 1.0, 0.0, 0.0
    for t in range(LOOK, len(r)):
        dw = abs(w[t] - (w[t - 1] if t > LOOK else 0.0))
        turn += dw
        eq *= 1 + w[t] * r[t] - dw * bps / 1e4
        peak = max(peak, eq); mdd = min(mdd, eq / peak - 1)
    yrs = (len(r) - LOOK) / ANN
    return eq ** (1 / yrs) - 1, mdd, turn / yrs

print(f"합성 계열 {YEARS}년, 목표 {TARGET:.0%}, 되돌아보기 {LOOK}일, 상한 100%")
print("갱신   비용   연 성장률   최대낙폭   연 회전율   연 비용 부담")
for name, every in (("매일", 1), ("매월", 21)):
    w = weights(r, every)
    for bps in (0, 5, 10, 30):
        g, mdd, tv = run(w, bps)
        drag = tv * bps / 1e4
        print(f"{name}  {bps:3d}bp   {g:8.2%}   {mdd:8.1%}   {tv:8.0%}   {drag:9.2%}")

print("\n비용 부담 표(가정한 회전율 × 편도 비용)")
print("회전율   0.05%   0.10%   0.30%   | 1만 달러, 0.05%")
for tv in (0.5, 2.0, 5.0):
    cells = "  ".join(f"{tv * c:6.2%}" for c in (0.0005, 0.0010, 0.0030))
    print(f"{tv:5.0%}   {cells}   | {10_000 * tv * 0.0005:6.2f}달러")

edge, tv = 0.004, 2.0
print(f"\n이점이 0이 되는 편도 비용: {edge:.1%} ÷ {tv:.0%} = {edge / tv:.2%}")

print("\n가정한 예: 1만 달러 슬롯, 목표 10%")
prev = None
for m, vol in enumerate((0.40, 0.60, 1.00, 0.20), 1):
    w = min(1, TARGET / vol); amt = 10_000 * w
    trade = "(시작)" if prev is None else f"{amt - prev:+,.0f}"
    print(f"{m}달 변동성 {vol:4.0%} 비중 {w:5.1%} 계열 {amt:5,.0f}"
          f" 현금 {10_000 - amt:5,.0f} 거래 {trade}")
    prev = amt
