"""16장: 국면 화면 자료(regime.json)로 '폭풍 속 상관'을 그룹마다 읽는다.

derive_etf.py 가 국면(변동성 3분위 × 추세)별로 저장한 상위 10종 평균 상관(avg_corr_top10)을
추세를 합쳐 calm 과 stormy 로 묶는다(날 수 가중). 전 기간 설명 통계이며 H3 판정이 아니다.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = ["cm_etf", "cm_metal", "cm_metal_us", "cm_energy", "cm_energy_us",
          "cm_grain", "cm_grain_us", "cm_fx", "cm_fx_us"]

def pooled(stats, vol):
    """같은 변동성 분류의 up·down 을 날 수로 가중 평균한다."""
    parts = [s for k, s in stats.items() if k.startswith(vol + "_")]
    n = sum(s["days"] for s in parts)
    c = sum(s["avg_corr_top10"] * s["days"] for s in parts) / n
    v = sum(s["vol_ann"] * s["days"] for s in parts) / n
    return n, c, v

print("그룹         단위 | calm 상관(수)  | stormy 상관(수) | 차이")
for g in GROUPS:
    d = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))
    reg = json.load(open(ROOT / "sealed" / f"registry_{g}.json", encoding="utf-8"))
    unit = "월" if reg.get("calendar") == "monthly" else "일"
    nc, cc, vc = pooled(d["stats"], "calm")
    ns, cs, vs = pooled(d["stats"], "stormy")
    print(f"{g:13} {unit} | {cc:5.2f} ({nc:5d}) |"
          f" {cs:6.2f} ({ns:5d})  | {cs - cc:+.2f}")

print("\n칸 하나씩 고르면(calm_down 칸 대 둘 중 높은 stormy 칸)")
for g in ("cm_metal_us", "cm_energy_us", "cm_grain_us", "cm_fx_us", "cm_etf"):
    st = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))["stats"]
    hi = max(("stormy_up", "stormy_down"), key=lambda k: st[k]["avg_corr_top10"])
    c0, c1 = st["calm_down"]["avg_corr_top10"], st[hi]["avg_corr_top10"]
    print(f"{g:13} {c0:5.2f} → {c1:5.2f} ({hi})  차이 {c1 - c0:+.2f}")

print("\n국면 6칸 자세히: 국제 곡물(월)과 국내 금(일)")
for g in ("cm_grain_us", "cm_metal"):
    d = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))
    print(f"[{g}] 지금 국면 {d['current']}, 기준일 {d['asof']}")
    print("  국면         비중  관측  변동성  상관  이후 최악 낙폭(중앙값)")
    for k in sorted(d["stats"]):
        s = d["stats"][k]
        print(f"  {k:12} {s['share']:5.1%} {s['days']:5d}  {s['vol_ann']:5.1%}"
              f"  {s['avg_corr_top10']:.2f}  {s['worst_30d_dd_median']:+.1%}")

print("\nH3 등록 매개변수와 판정 구간")
for g in ("cm_metal", "cm_metal_us"):
    h3 = [s for s in json.load(open(ROOT / "sealed" / f"registry_{g}.json",
                                    encoding="utf-8"))["studies"] if s["id"] == "H3"][0]
    print(f"  {g}: 판정 구간 {h3['zones']}")
    for k, v in h3["params"].items():
        print(f"    {k} = {v}")
