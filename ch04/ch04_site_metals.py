"""4장: 세계 금속 월 자료로 위험 표·낙폭 표를 다시 계산해 사이트 저장값과 맞춘다.
읽는 것: 사이트 소스의 raw/parsed/wb_monthly.parquet(공개 월평균 자료),
data/cm_metal_us/risk.json, drawdowns.json. 가격 수준은 출력하지 않는다.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
METALS = ["Gold", "Silver", "Platinum", "Copper", "Aluminum", "Nickel", "Zinc"]
WY = 36   # 월 자료의 '긴 창'(키 이름 vol365 는 그대로, 뜻은 36개월)

wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
closes = {}
for k in METALS:   # cm_loader._wb 와 같은 처리: 월말 날짜, 양수만, 1990년부터
    s = pd.to_numeric(wb[k], errors="coerce").dropna()
    s.index = pd.DatetimeIndex(s.index) + pd.offsets.MonthEnd(0)
    closes[k] = s[(s > 0) & (s.index >= "1990-01-01")]
C = pd.DataFrame(closes)
R = np.log(C).diff()


def episodes(close, k=3):
    """derive_etf.episodes 와 같은 규칙: 고점 아래 구간마다 가장 깊은 점."""
    dd = (close / close.cummax() - 1).values
    eps, i, n = [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append((float(round(dd[t], 4)), str(close.index[s].date())[:7],
                        str(close.index[j].date())[:7] if j < n else "아직",
                        (j if j < n else n - 1) - s))
            i = j
        else:
            i += 1
    return sorted(eps)[:k]


site_r = json.load(open(ROOT / "data/cm_metal_us/risk.json", encoding="utf-8"))
site_d = json.load(open(ROOT / "data/cm_metal_us/drawdowns.json", encoding="utf-8"))
print(f"자료 {C.index[0]:%Y-%m}~{C.index[-1]:%Y-%m}, {len(C)}개월")
print("계열      36개월변동성  고점대비   최대낙폭 | 저장값과 같은가")
bad = 0
for k in METALS:
    v = R[k].dropna().iloc[-WY:].std() * np.sqrt(12)
    cur = C[k].iloc[-1] / C[k].max() - 1
    mdd = (C[k] / C[k].cummax() - 1).min()
    s = site_r["assets"][k]
    same = all(abs(a - b) < 6e-5 for a, b in
               ((v, s["vol365"]), (cur, s["cur_dd"]), (mdd, s["mdd"])))
    bad += not same
    print(f"{k:<9} {v:>10.1%} {cur:>9.1%} {mdd:>9.1%} | {'같음' if same else '다름'}")

print("\n가장 깊은 낙폭 세 번(깊이, 고점 달, 회복 달, 물속 달 수)")
for k in ("Gold", "Copper", "Nickel"):
    mine = episodes(C[k])
    saved = [(e["depth"], e["days_under"]) for e in site_d["assets"][k][:3]]
    ok = [(a[0], a[3]) for a in mine] == saved
    bad += not ok
    print(f"{k}: {mine}  저장값과 {'같음' if ok else '다름'}")

# 원래 책 4.4의 표: 2006년 2월~2026년 10월 월 수익률 전 구간 상관
for name, X in (("로그 수익률", R), ("단순 수익률", C.pct_change())):
    X = X.loc["2006-02-01":]
    m = X.corr()
    up = m.values[np.triu_indices(len(METALS), 1)]
    print(f"{name}({len(X)}개월): 금-은 {m.loc['Gold', 'Silver']:.2f},"
          f" 구리-아연 {m.loc['Copper', 'Zinc']:.2f}, 21쌍 평균 {up.mean():.2f}")
print("다른 값 개수:", bad)
