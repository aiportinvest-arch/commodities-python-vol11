"""15장: 월 수익률(monthly.json)로 나눠 넣기 대 일시 투자를 모든 시작 월에서 센다.

engine.js 의 dcaVsLump 를 그대로 옮겼다. 일시 = 0월에 전액, 나눠 넣기 = H개월 동안
매월 초 1/H 씩. 현금 이자 0, 비용 0. 비율은 일시 ÷ 나눠 넣기(1보다 크면 일시가 앞섬).
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def quantile(a, q):                      # engine.js 의 quantile(선형 보간)
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]

def dca_vs_lump(r, H):
    out = []
    for s in range(len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H; lump *= 1 + r[s + k]; dca *= 1 + r[s + k]
        out.append((lump, dca))
    return out

def common_start(r):                     # engine.js 의 commonWindow(계열 하나)
    s = len(r)
    for t in range(len(r) - 1, -1, -1):
        if r[t] is None: break
        s = t
    return s

def load(grp):
    return json.load(open(ROOT / "data" / grp / "monthly.json", encoding="utf-8"))

print("== 1. 설계 구간(2023-12까지 끝나는 창), 월 계열 14개 ==")
print("창 수, 나눠 넣기가 나은 비율(승), 일시 ÷ 나눠 넣기의 분위")
print("계열      | 36개월 창  승 중앙 | 60개월 창  승  10%  50%  90%")
for grp in ("cm_metal_us", "cm_grain_us"):
    M = load(grp)
    end = M["months"].index("2023-12") + 1
    for k, r in M["returns"].items():
        r = r[common_start(r):end]
        cells = []
        for H in (36, 60):
            w = dca_vs_lump(r, H)
            win = sum(d > l for l, d in w) / len(w)
            ratio = [l / d for l, d in w]
            qs = [quantile(ratio, q) for q in ((0.5,) if H == 36 else (0.1, 0.5, 0.9))]
            cells.append(f"{len(w):4d}{win:5.0%} " + " ".join(f"{x:.2f}" for x in qs))
        print(f"{k:9} | {cells[0]:>18} | {cells[1]:>27}")

print("\n== 2. 자료 끝까지(보류 구간 포함), 36개월 창 ==")
for grp, k in (("cm_metal_us", "Gold"), ("cm_grain_us", "CORN")):
    M = load(grp); r = M["returns"][k]; s0 = common_start(r)
    w = dca_vs_lump(r[s0:], 36)
    win = sum(d > l for l, d in w) / len(w)
    print(f"{k:5} {M['months'][s0]}~{M['months'][-1]} 창 {len(w)}개, 나눠 넣기 승 {win:.0%}")

print("\n== 3. 분할 대 일시 화면 재현: ETF 기준 자산, 12개월, 1,200만 원")
M = load("cm_etf"); k = "KODEXGoldF"; r = M["returns"][k]; s0 = common_start(r)
w = dca_vs_lump(r[s0:], 12); amt = 12_000_000
print(f"자료 {M['months'][s0]}~{M['months'][-1]}, 시작 월 {len(w)}개")
print(f"나눠 넣기가 나은 시작 월 {sum(d > l for l, d in w) / len(w):.0%}")
for name, xs, q in (("일시 중앙값", [l for l, _ in w], 0.5),
                    ("나눠 넣기 중앙값", [d for _, d in w], 0.5),
                    ("일시 10% 분위", [l for l, _ in w], 0.1),
                    ("나눠 넣기 10% 분위", [d for _, d in w], 0.1)):
    print(f"{name:12} {amt * quantile(xs, q):14,.0f}원")
ratio = [d / l for l, d in w]
print(f"화면 그래프(나눠 넣기 ÷ 일시) 범위 {min(ratio):.2f} ~ {max(ratio):.2f}")
