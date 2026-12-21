"""11장: 동반 하락 표(crash.json)를 읽고, 월 그룹은 월 수익률로 다시 센다.
기준치가 어디서 오는지(run_cm_data.py 의 monthly 표시)도 함께 확인한다.
"""
import ast, json, os, sys
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = ["cm_energy_us", "cm_metal_us", "cm_grain_us", "cm_fx_us",
          "cm_metal", "cm_energy", "cm_grain", "cm_fx"]

# 1) 실행기의 SETS 에서 monthly 표시가 붙은 그룹(= 기준치 -10%를 받는 그룹)
src = (ROOT / "pipeline" / "run_cm_data.py").read_text(encoding="utf-8")
sets = next(n.value for n in ast.parse(src).body
            if isinstance(n, ast.Assign) and n.targets[0].id == "SETS")
monthly = [k.value for k, v in zip(sets.keys, sets.values)
           if any(kw.arg == "monthly" for kw in v.keywords)]
print("monthly 표시가 있는 그룹:", monthly)

def J(g, name):
    return json.load(open(ROOT / "data" / g / f"{name}.json", encoding="utf-8"))

# 2) 저장된 동반 하락 표 요약
print("\n그룹            기준치  관측수  동반하락  비중")
for g in GROUPS:
    c, r = J(g, "crash"), J(g, "risk")["assets"]
    n_obs = r[c["ref"]]["days"]
    tot = sum(c["days_half_or_more_by_year"].values())
    print(f"{g:<14} {c['threshold']:+.2f} {n_obs:>7} {tot:>8} {tot / n_obs:6.1%}")

# 3) 에너지(일) 해마다 개수와 상위 날
c = J("cm_energy_us", "crash")
yrs = c["days_half_or_more_by_year"]
print("\n에너지 해마다:", ", ".join(f"{y} {n}" for y, n in yrs.items()))
big = {y: n for y, n in yrs.items() if n >= 20}
print(f"20일 이상인 해 {list(big)} 합 {sum(big.values())}일 "
      f"/ 전체 {sum(yrs.values())}일")
print("상위 날(앞 6개):")
for d in c["top_days"][:6]:
    print(f"  {d['date']} 몫 {d['share']:.0%} WTI {d['ref']:+.1%} n={d['n']}")

# 4) 월 그룹은 monthly.json 으로 같은 규칙을 다시 적용해 대조
for g in ("cm_metal_us", "cm_grain_us"):
    m = J(g, "monthly")
    R = pd.DataFrame(m["returns"], index=pd.PeriodIndex(m["months"], freq="M"),
                     dtype=float)
    th = J(g, "crash")["threshold"]
    live = R.notna().sum(axis=1)
    share = (R <= th).sum(axis=1) / live.where(live >= min(10, R.shape[1]))
    hit = share[share >= 0.5]
    print(f"\n{g} 다시 센 달 ({th:+.0%}): " +
          ", ".join(f"{p} {s:.0%}" for p, s in hit.items()))
    for th2 in (-0.03, -0.05, -0.10):
        k = int(((R <= th2).sum(axis=1) / live >= 0.5).sum())
        print(f"  기준치 {th2:+.0%}이면 {k}개월")
    saved = sum(J(g, "crash")["days_half_or_more_by_year"].values())
    print(f"  저장값 {saved}개월, 다시 센 값 {len(hit)}개월 ->",
          "일치" if saved == len(hit) else "불일치")
