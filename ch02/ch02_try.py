"""2장 직접 해 볼 것: 합성 계열 두 개를 지수로 바꾸고, 같은 경로를 일 자료와
'21일마다 뽑은 월 자료'로 놓고 위험 표와 낙폭 구간을 계산한다(합성 자료, numpy)."""
import numpy as np

rng = np.random.default_rng(11)
N = 1260                                    # 거래일 5년
lr_a = rng.normal(0.0001, 0.012, N)        # 합성 로그수익률
lr_b = rng.standard_t(4, N) * 0.011 + 0.0002
a = 85000.0 * np.exp(np.concatenate([[0], np.cumsum(lr_a)]))
b = 12.5 * np.exp(np.concatenate([[0], np.cumsum(lr_b)]))

print("[1] 수준이 다른 두 계열과 지수(첫 값 = 100)")
for name, s in (("A(큰 수준)", a), ("B(작은 수준)", b)):
    idx = s / s[0] * 100
    print(f"  {name:10s} 첫 값 {s[0]:>10,.2f}  마지막 {s[-1]:>10,.2f}  지수 {idx[-1]:6.1f}")


def risk(c, ann, w30, w90, wy):
    """derive_etf.py 위험 표의 일부를 같은 식으로(로그수익률 표준편차 x sqrt(ann))."""
    r = np.diff(np.log(c))
    simple = np.expm1(r)
    vol = lambda n: r[-n:].std(ddof=1) * np.sqrt(ann) if len(r) >= n else None
    q95 = np.quantile(simple, 0.05)
    peak = np.maximum.accumulate(c)
    return {"vol30": vol(w30), "vol90": vol(w90), "vol365": vol(wy),
            "mdd": (c / peak - 1).min(), "cur_dd": c[-1] / c.max() - 1,
            "var95": q95, "cvar95": simple[simple <= q95].mean(),
            "worst": simple.min(), "n": len(c)}


daily = risk(b, 252, 21, 63, 252)
monthly = risk(b[::21], 12, 6, 12, 36)     # 21거래일마다 한 점 = 월 자료 흉내
print("[2] 같은 경로 B, 같은 키 이름, 다른 창")
keys = ["n", "vol30", "vol90", "vol365", "mdd", "cur_dd", "var95", "cvar95", "worst"]
print("  " + " ".join(f"{k:>7s}" for k in keys))
for name, row in (("일", daily), ("월", monthly)):
    cells = [f"{row['n']:7d}"] + [f"{row[k] * 100:6.1f}%" for k in keys[1:]]
    print(f"{name} " + " ".join(cells))


def episodes(close, k=3):
    """derive_etf.py 의 episodes 와 같은 규칙(값이 0 아래인 연속 구간 = 한 구간)."""
    dd = close / np.maximum.accumulate(close) - 1
    eps, i, n = [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append({"depth": dd[t], "to_trough": t - s,
                        "recovery": (j - t) if j < n else None,
                        "under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    return sorted(eps, key=lambda e: e["depth"])[:k]


print("[3] B 일 자료 낙폭 구간 상위 3(거래일 수)")
for rk, e in enumerate(episodes(b), 1):
    rec = e["recovery"] if e["recovery"] is not None else "미회복"
    print(f"  {rk}  깊이 {e['depth'] * 100:6.1f}%  저점까지 {e['to_trough']:4d}"
          f"  회복까지 {rec!s:>5}  물속 {e['under']:4d}")

print("[4] 빠진 만큼 되돌리는 데 필요한 상승 = 1/(1+깊이) - 1")
for d in (-0.10, -0.20, -0.39, -0.50, -0.67, -0.84, -0.94):
    print(f"  {d * 100:5.0f}% -> +{(1 / (1 + d) - 1) * 100:7.0f}%")
