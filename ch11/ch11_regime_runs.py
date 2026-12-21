"""11장: 국면 표(regime.json)를 읽고, 월 그룹의 이름표가 얼마나 머무는지 센다.
regime.json 의 labels 는 월 그룹에서 한 달에 하나, 일 그룹에서 한 주에 하나다.
"""
import json, os, sys
from itertools import groupby
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KO = {"calm": "조용함", "normal": "보통", "stormy": "거침", "up": "오름", "down": "내림"}
ORDER = ["calm_down", "calm_up", "normal_down", "normal_up",
         "stormy_down", "stormy_up"]

def ko(lab):
    a, b = lab.split("_")
    return f"{KO[a]},{KO[b]}"

def J(g):
    return json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))

# 1) 국면별 표: 비중, 기준 계열 변동성, 상위 10종 평균 상관
for g in ("cm_energy_us", "cm_metal_us", "cm_grain_us", "cm_fx_us", "cm_metal"):
    r = J(g)
    print(f"\n[{g}] 기준 {r['asset']}, 현재 {ko(r['current'])}")
    print("  국면          비중   변동성  평균상관")
    for L in ORDER:
        s = r["stats"].get(L)
        if s:
            print(f"  {ko(L):<10} {s['share']:6.1%} {s['vol_ann']:7.1%} "
                  f"{s['avg_corr_top10']:8.2f}")
    cs = [r["stats"][L]["avg_corr_top10"] for L in ORDER if L in r["stats"]]
    print(f"  평균상관 범위 {min(cs):.2f} ~ {max(cs):.2f}")

# 2) 월 그룹: 같은 이름표가 끊기지 않고 이어진 구간(머문 기간)
for g in ("cm_metal_us", "cm_grain_us"):
    labs = J(g)["labels"]
    named = [x for x in labs if x]
    runs = [(k, len(list(v))) for k, v in groupby(named)]
    print(f"\n[{g}] 이름 붙은 달 {len(named)}, 이름 없는 달 {len(labs) - len(named)}")
    print("  국면        횟수  평균(개월)  최장")
    for L in ORDER:
        ln = [n for k, n in runs if k == L]
        if ln:
            print(f"  {ko(L):<10} {len(ln):4} {sum(ln) / len(ln):10.1f} {max(ln):5}")
    same = sum(1 for a, b in zip(named, named[1:]) if a == b) / (len(named) - 1)
    print(f"  전체 평균 머문 기간 {len(named) / len(runs):.1f}개월, "
          f"앞 달과 같은 이름표 {same:.0%}")
