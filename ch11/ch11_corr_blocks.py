"""11장: 그룹 안·그룹 사이 쌍별 평균 상관과 같은 비중 바구니의 변동성.
사이트가 공개한 월 수익률 파일(data/<그룹>/monthly.json)만 읽는다.
"""
import json, os, sys
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = {"금속": "cm_metal_us", "에너지": "cm_energy_us", "곡물": "cm_grain_us"}
START, END = "2006-02", "2026-09"     # 세 그룹이 함께 있는 달

def load(folder):
    d = json.load(open(ROOT / "data" / folder / "monthly.json", encoding="utf-8"))
    idx = pd.PeriodIndex(d["months"], freq="M")
    return pd.DataFrame(d["returns"], index=idx, dtype=float)

frames = {g: load(f) for g, f in GROUPS.items()}
M = pd.concat(frames.values(), axis=1).loc[START:END]
member = {c: g for g, f in frames.items() for c in f.columns}
C = M.corr()
print(f"월 수: {len(M)} ({M.index[0]} ~ {M.index[-1]}), 계열 {M.shape[1]}개")

def avg(ga, gb):
    a = [c for c in M if member[c] == ga]; b = [c for c in M if member[c] == gb]
    pairs = combinations(a, 2) if ga == gb else ((x, y) for x in a for y in b)
    v = [C.loc[x, y] for x, y in pairs]
    return np.mean(v), len(v), min(v), max(v)

print("\n[그룹 안·사이 쌍별 평균 상관]")
names = list(GROUPS)
print("        " + "".join(f"{g:>8}" for g in names))
for ga in names:
    print(f"{ga:<6}" + "".join(f"{avg(ga, gb)[0]:8.2f}" for gb in names))

print("\n[그룹 사이 쌍의 범위]")
for ga, gb in combinations(names, 2):
    m, n, lo, hi = avg(ga, gb)
    print(f"{ga}-{gb}: {n}쌍, 최저 {lo:+.2f}, 최고 {hi:+.2f}, 평균 {m:.2f}")

print("\n[구간별 그룹 안 평균 상관]")
for a, b in (("2006-02", "2012-12"), ("2013-01", "2019-12"), ("2020-01", END)):
    Ck = M.loc[a:b].corr()
    row = []
    for g in names:
        cols = [c for c in M if member[c] == g]
        row.append(np.mean([Ck.loc[x, y] for x, y in combinations(cols, 2)]))
    print(f"{a}~{b}: " + ", ".join(f"{g} {v:.2f}" for g, v in zip(names, row)))

def basket(cols):
    R = M[cols].dropna()
    vols = R.std() * np.sqrt(12)
    w = np.full(len(cols), 1 / len(cols))
    bv = np.sqrt(w @ (R.cov().values * 12) @ w)
    return len(R), vols, bv

print("\n[같은 비중 바구니, 연 변동성]")
for cols in (["Gold", "WTI", "CORN"], ["Gold", "Silver", "Copper"]):
    n, vols, bv = basket(cols)
    each = ", ".join(f"{c} {v:.1%}" for c, v in vols.items())
    print(f"{'+'.join(cols)} ({n}개월): {each}")
    print(f"  구성 평균 {vols.mean():.1%} -> 바구니 {bv:.1%}, "
          f"줄어든 폭 {(vols.mean() - bv) * 100:.1f}%p")
