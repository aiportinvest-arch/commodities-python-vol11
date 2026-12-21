"""9장: NASS 월 농가 가격 일곱 계열을 사이트와 같은 규칙으로 읽고 숫자를 맞춘다.

cm_loader._nass(중복은 마지막 값, 0 이하 제거)를 따라 계열을 만들고,
월 로그수익률로 36개월 변동성·최대낙폭을 다시 계산해 risk.json 과 맞춘다.
이어 전체 이력 쌍별 평균 상관, 옥수수 줄의 12·36개월 상관, 십 년 단위 변동성을 찍는다.
"""
import json, os, sys
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = ROOT / "data" / "cm_grain_us"
uni = json.load(open(ROOT / "pipeline" / "universe_cm_grain_us.json", encoding="utf-8"))
risk = json.load(open(D / "risk.json"))["assets"]
corr = json.load(open(D / "corr.json"))

S = {}
for s in uni["symbols"]:
    d = pd.read_parquet(ROOT / "raw" / "nass" / f"{s['src']['key']}.parquet")
    x = pd.Series(d["value"].values, index=pd.to_datetime(d["date"]))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    S[s["base"]] = x[x > 0]
px = pd.DataFrame(S).ffill()
ret = np.log(px).diff()
print(f"기간 {px.index[0]:%Y-%m} ~ {px.index[-1]:%Y-%m}, 관측 {len(px)}개월, "
      f"min_rows {uni['min_rows']}")

print("\n곡물      36개월   사이트   최대낙폭  사이트   고점 대비 현재")
for k in S:
    r = ret[k].dropna()
    v36 = r.iloc[-36:].std() * np.sqrt(12)
    c = px[k].dropna()
    mdd = (c / c.cummax() - 1).min()
    cur = c.iloc[-1] / c.max() - 1
    print(f"{k:<9}{v36:7.1%}{risk[k]['vol365']:9.1%}{mdd:10.1%}"
          f"{risk[k]['mdd']:9.1%}{cur:12.1%}")

C = ret.corr()
pairs = [C.loc[a, b] for a, b in combinations(S, 2)]
print(f"\n전체 이력 쌍별 평균 상관: {np.mean(pairs):.2f} ({len(pairs)}쌍)")
print("옥수수와: " + "  ".join(f"{k}={C.loc['CORN', k]:.2f}" for k in S if k != "CORN"))

names = corr["assets"]
i = names.index("CORN")
for key, n in (("m365", 36), ("m90", 12)):
    mine = ret.iloc[-n:].corr()
    row = corr[key][i]
    same = all(abs(round(mine.loc["CORN", k], 2) - row[j]) < 0.011
               for j, k in enumerate(names))
    print(f"{n}개월 창 옥수수 줄(사이트 {key}): "
          + " ".join(f"{v:.2f}" for v in row) + f"  다시 계산과 {'같음' if same else '다름'}")

print("\n십 년 단위 연율 변동성")
cuts = [("1990-01", "1999-12"), ("2000-01", "2009-12"),
        ("2010-01", "2019-12"), ("2020-01", "2026-12")]
print("곡물      " + "".join(f"{a[:4]}~{b[2:4]}  " for a, b in cuts))
for k in S:
    v = [ret[k].loc[a:b].std() * np.sqrt(12) for a, b in cuts]
    print(f"{k:<9}" + "".join(f"{x:9.1%}" for x in v))
n = [ret["CORN"].loc[a:b].dropna().size for a, b in cuts]
print("구간별 월 변화 수:", n)
