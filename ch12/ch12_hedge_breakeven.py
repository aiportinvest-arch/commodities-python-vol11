"""12장: 환헤지 시나리오 산식(app/fxhedge.html 의 calc)을 파이썬으로 옮기고,
합성 자료로 '헤지가 변동성을 어느 쪽으로든 바꾼다'를 확인한다.
사이트 소스가 필요 없다. 숫자는 모두 가정값이며 합성 자료다.
"""
import numpy as np

def calc(A, Y, r, h, fx0, fx1):
    """fxhedge.html 38~45행과 같은 산식. 비헤지 = 현지 수익 x 환율 변화, 헤지 = r-h 복리."""
    fx_at = lambda y: fx0 * (fx1 / fx0) ** (y / Y)
    un = [A * (1 + r) ** y * fx_at(y) / fx0 for y in range(Y + 1)]
    he = [A * (1 + r - h) ** y for y in range(Y + 1)]
    be_fx = fx0 * ((1 + r - h) / (1 + r)) ** Y      # 두 길이 같아지는 끝 환율
    return un, he, be_fx

A, Y, r, h, fx0 = 10_000_000, 5, 0.07, 0.005, 1350   # 화면의 기본 입력값
print(f"[가정] 원금 {A:,}원, {Y}년, 현지 수익 연 {r:.0%}, 헤지 비용 연 {h:.1%},"
      f" 시작 환율 {fx0}")
_, _, be = calc(A, Y, r, h, fx0, fx0)
print(f"손익분기 환율 {be:,.0f} (시작 대비 {be / fx0 - 1:+.1%})")
print("\n끝 환율 변화   비헤지 끝 값      헤지 끝 값        차이")
for c in (-0.2, -0.1, 0.0, 0.1, 0.2):
    un, he, _ = calc(A, Y, r, h, fx0, fx0 * (1 + c))
    print(f"{c:+5.0%} ({fx0 * (1 + c):5.0f}) {un[-1]:14,.0f} {he[-1]:14,.0f}"
          f" {un[-1] - he[-1]:+13,.0f}")

# ── 합성 자료: 달러 표시 금 월 수익과 원/달러 월 변화, 상관만 바꿔 본다 ──
rng = np.random.default_rng(12)
T, vol_g, vol_fx = 240, 0.15 / np.sqrt(12), 0.10 / np.sqrt(12)
print(f"\n[합성 {T}개월] 금(달러) 연 변동성 15%, 원/달러 10% 가정, 헤지 비용 연 1%")
print("금-환율 상관  비헤지 변동성  헤지 변동성  비헤지-헤지")
for rho in (-0.6, -0.3, 0.0, 0.3):
    z = rng.standard_normal((T, 2))
    g = 0.005 + vol_g * z[:, 0]
    fx = vol_fx * (rho * z[:, 0] + np.sqrt(1 - rho ** 2) * z[:, 1])
    un = (1 + g) * (1 + fx) - 1            # 원화 비헤지 수익
    he = g - 0.01 / 12                     # 헤지: 환율을 빼고 비용을 낸다
    vu, vh = un.std() * np.sqrt(12), he.std() * np.sqrt(12)
    print(f"{rho:+11.1f} {vu:13.1%} {vh:12.1%} {(vu - vh) * 100:+10.1f}%p")

print("\n이론값: 비헤지 분산 ~ 금 분산 + 환율 분산 + 2 x 상관 x 두 변동성")
for rho in (-0.6, -0.3, 0.0, 0.3):
    v = np.sqrt(0.15 ** 2 + 0.10 ** 2 + 2 * rho * 0.15 * 0.10)
    print(f"상관 {rho:+.1f}: 비헤지 {v:.1%}, 헤지 15.0%")
print(f"비헤지가 더 조용해지는 조건: 상관 < -환율 변동성/(2 x 금 변동성)"
      f" = {-0.10 / (2 * 0.15):+.2f}")
