"""10장: 연준 H.10 원천을 사이트 규칙(_h10)대로 읽고 방향과 위험 숫자를 맞춘다.

universe_cm_fx_us.json 의 키로 h10_daily 의 열을 찾고, 0 이하를 빼고, invert 이면 1/x.
뒤집기 전후로 광의 달러 지수(BROAD)와의 일 로그수익률 상관을 보아 방향을 확인한다.
252일 변동성·최대낙폭을 risk.json 과 맞추고, 낙폭을 상대 통화 쪽 상승으로 바꾼다.
가격 수준은 찍지 않는다.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_fx_us.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data" / "cm_fx_us" / "risk.json"))["assets"]
h10 = pd.read_parquet(ROOT / "raw" / "parsed" / "h10_daily.parquet")
print(f"H.10 마지막 날: {h10.index[-1]:%Y-%m-%d}, 열 {h10.shape[1]}개")

raw, S = {}, {}
for s in uni["symbols"]:
    key, inv = s["src"]["key"], s["src"].get("invert", False)
    col = [c for c in h10.columns if c.startswith(key)][0]
    x = h10[col].dropna()
    x = x[x > 0]
    raw[s["base"]] = x
    S[s["base"]] = 1.0 / x if inv else x
broad = np.log(S["BROAD"]).diff()

print("\n계열  invert  원래 방향 상관  사용 방향 상관  252일   사이트   MDD     반대쪽 상승")
for s in uni["symbols"]:
    k, inv = s["base"], s["src"].get("invert", False)
    lr = np.log(S[k]).diff()
    c_raw = np.log(raw[k]).diff().corr(broad)
    c_use = lr.corr(broad)
    v = lr.dropna().iloc[-252:].std() * np.sqrt(252)
    mdd = (S[k] / S[k].cummax() - 1).min()
    ok = "일치" if abs(round(v, 4) - risk[k]["vol365"]) < 1e-4 else "다름"
    print(f"{k:<5} {str(inv):<6}{c_raw:+12.2f}{c_use:+14.2f}  {v:6.1%} {ok}"
          f"  {mdd:7.1%}  {1 / (1 + mdd) - 1:+9.0%}")

k = "KRW"
s = np.expm1(np.log(S[k]).diff().dropna())
print(f"\nKRW 최악의 날 {s.min():+.2%} ({s.idxmin():%Y-%m-%d}), "
      f"사이트 {risk[k]['worst_day']:+.2%} ({risk[k]['worst_day_date']})")
first = {k: f"{x.index[0]:%Y}" for k, x in S.items()}
print("시작 연도:", " ".join(f"{k}={v}" for k, v in first.items()))
