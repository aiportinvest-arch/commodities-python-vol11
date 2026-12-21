"""6장: 국내 상장 상품·환율 ETF 40종을 이름에서 읽은 구조로 묶어 저장값을 센다.
읽는 것: 사이트 소스의 pipeline/universe_cm_etf.json(이름·그룹),
data/cm_etf/risk.json, liquidity.json, raw/etf_kr/<코드>.parquet(일 종가).
상품 이름·운용사·가격은 출력하지 않는다. 구조와 그룹, 통계만 찍는다.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline/universe_cm_etf.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data/cm_etf/risk.json", encoding="utf-8"))["assets"]
liq = json.load(open(ROOT / "data/cm_etf/liquidity.json", encoding="utf-8"))["assets"]


def structure(name):
    """이름 속 낱말로 구조를 읽는다(긴 낱말 먼저). 낱말이 없으면 선물 1배."""
    n = name.replace(" ", "")
    for word, label in (("인버스2X", "인버스 2배"), ("레버리지", "레버리지 2배"),
                        ("인버스", "인버스 1배"), ("커버드콜", "커버드콜"),
                        ("액티브", "현물·액티브"), ("현물", "현물·액티브"),
                        ("실물", "현물·액티브"), ("국제금", "현물·액티브")):
        if word in n:
            return label
    return "선물 1배"


rows = []
for s in uni["symbols"]:
    a = risk[s["base"]]
    rows.append(dict(group=s["group"].split("(")[0], st=structure(s["name"]),
                     code=s["code"], days=a["days"], vol=a["vol365"], mdd=a["mdd"],
                     cagr=a["cagr_all"], tier=liq[s["base"]]["tier"]))
df = pd.DataFrame(rows)
print(f"ETF {len(df)}종, 그룹별:", dict(Counter(df.group)))
print("구조별:", dict(Counter(df.st)))
print("유동성 등급:", dict(Counter(df.tier)))
print(f"이력 1,000거래일 미만 {int((df.days < 1000).sum())}종,"
      f" 252거래일 변동성 50% 초과 {int((df.vol > 0.5).sum())}종,"
      f" 최대낙폭 -50%보다 깊음 {int((df.mdd < -0.5).sum())}종")

print("\n그룹 / 구조          종수  252일 변동성   최대낙폭       연 성장률")
for (g, st), d in df.groupby(["group", "st"], sort=False):
    v = d.vol.dropna()
    vr = f"{v.min():.0%}~{v.max():.0%}" if len(v) else "—"
    c = d.cagr.dropna()
    cr = f"{c.min():+.1%}~{c.max():+.1%}" if len(c) else "—"
    print(f"{g:<5} / {st:<10} {len(d):>3}  {vr:>11}  {d.mdd.max():.0%}~{d.mdd.min():.0%}"
          f"  {cr:>15}")

inv = df[(df.group == "원유") & (df.st == "인버스 1배")].sort_values("cagr")
first_of = {s["code"]: risk[s["base"]]["first"] for s in uni["symbols"]}
print()
for _, r in inv.iterrows():
    yrs = (pd.Timestamp("2026-11-12") - pd.Timestamp(first_of[r.code])).days / 365.25
    print(f"원유 인버스: 연 {r.cagr:+.1%}, {yrs:.2f}년 복리 → 시작 가치의"
          f" {(1 + r.cagr) ** yrs:.2f}배")

print("\n최근 252거래일 분산 가운데 가장 큰 이틀의 몫이 50%를 넘는 펀드")
for _, r in df.iterrows():
    d = pd.read_parquet(ROOT / "raw" / "etf_kr" / f"{r.code}.parquet")
    c = pd.to_numeric(d.set_index(pd.to_datetime(d.basDt.astype(str)))["clpr"])
    x = np.log(c.sort_index()).diff().dropna().iloc[-252:]
    if len(x) < 252:
        continue
    dev = (x - x.mean()) ** 2
    share = dev.nlargest(2).sum() / dev.sum()
    if share > 0.5:
        rest = x.drop(dev.nlargest(2).index).std() * np.sqrt(252)
        days = ", ".join(str(t.date()) for t in dev.nlargest(2).index)
        print(f"  {r.group} / {r.st}: 변동성 {r.vol:.1%}, 이틀({days}) 몫 {share:.0%},"
              f" 이틀을 빼면 {rest:.1%}")
