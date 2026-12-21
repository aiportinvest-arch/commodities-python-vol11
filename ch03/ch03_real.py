"""3장 실제 자료: 아홉 자료 묶음의 크기·기준일·지연을 공개 meta.json 에서 읽고,
cm_loader.py 의 달력 규칙(ECOS 거래일 맞추기, EIA 절반 규칙)을 원천 사본에 다시 걸어
공개된 관측치 수가 그대로 나오는지 본다. 가격 수준은 찍지 않는다."""
import collections
import json
import os
import sys
from pathlib import Path

import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
CUT = pd.Timestamp("2026-11-16")
SETS = ["cm_etf", "cm_metal", "cm_metal_us", "cm_energy", "cm_energy_us",
        "cm_grain", "cm_grain_us", "cm_fx", "cm_fx_us"]
meta = {s: json.load(open(ROOT / "data" / s / "meta.json", encoding="utf-8"))
        for s in SETS}

print("[1] 묶음  달력  계열  관측 최소/최대  기준일  11-16까지  최악의 날 최다(공유 수)")
for s in SETS:
    m = meta[s]
    days = [a["days"] for a in m["assets"]]
    risk = json.load(open(ROOT / "data" / s / "risk.json", encoding="utf-8"))
    top = collections.Counter(v["worst_day_date"]
                              for v in risk["assets"].values()).most_common(1)[0]
    lag = (CUT - pd.Timestamp(m["asof"])).days
    print(f"  {s:13s}{m['calendar']:8s}{len(days):3d} {min(days):6,d}/{max(days):6,d}"
          f"  {m['asof']} {lag:4d}일  {top[0]} ({top[1]})")


def eia(sid):                        # cm_loader.py 의 _eia 와 같은 처리
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{sid}.parquet")
    s = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s[s > 0]


uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json",
                     encoding="utf-8"))["symbols"]
asof = pd.Timestamp(meta["cm_energy_us"]["asof"])
raw = {u["base"]: eia(u["src"]["id"]) for u in uni}
raw = {k: v[v.index <= asof] for k, v in raw.items()}
cnt = pd.concat([v.rename(k) for k, v in raw.items()], axis=1).notna().sum(axis=1)
cal = cnt[cnt >= (len(raw) + 1) // 2].index
pub = {a["base"]: a["days"] for a in meta["cm_energy_us"]["assets"]}
print(f"[2] EIA 7계열: 어느 하나라도 값 있는 날 {len(cnt)}, 공통 달력 {len(cal)}일,"
      f" 4계열 미만이라 빠진 날 {len(cnt) - len(cal)}")
for k, s in raw.items():
    on_cal = s.reindex(cal).ffill()
    on_cal = on_cal[on_cal.index >= s.index[0]].dropna()
    lost = int((~s.index.isin(cal)).sum())
    print(f"  {k:12s} 원천 {len(s):5d}행  달력에 맞춘 뒤 {len(on_cal):5d}행  공개 {pub[k]:5d}"
          f"  버린 관측 {lost:3d}  직전 값으로 채운 날 {len(on_cal) - len(s) + lost:3d}")
w = pd.read_parquet(ROOT / "raw" / "eia" / "RWTC.parquet")
neg = w[w["value"] <= 0]
print("  WTI 원천의 0 이하 값:", ", ".join(f"{p:%Y-%m-%d}" for p in neg["period"]))

e = pd.read_parquet(ROOT / "raw" / "ecos_731Y003.parquet")
ecos = pd.Series(pd.to_numeric(e["DATA_VALUE"], errors="coerce").values,
                 index=pd.to_datetime(e["TIME"].astype(str)))
fx = json.load(open(ROOT / "pipeline" / "universe_cm_fx.json", encoding="utf-8"))
kr_days = None
for u in fx["symbols"]:
    if u["src"]["type"] != "etf_kr":
        continue
    d = pd.read_parquet(ROOT / "raw" / "etf_kr" / f"{u['src']['code']}.parquet")
    ix = pd.DatetimeIndex(pd.to_datetime(d["basDt"].astype(str)))
    kr_days = ix if kr_days is None else kr_days.union(ix)
asof_fx = pd.Timestamp(meta["cm_fx"]["asof"])
ecos = ecos[(ecos > 0) & (ecos.index <= asof_fx)]
extra = ecos.index[~ecos.index.isin(kr_days)]
kept = int(ecos.index.isin(kr_days).sum())
pub_fx = {a["base"]: a["days"] for a in meta["cm_fx"]["assets"]}["USDKRW"]
print(f"[3] ECOS 원/달러 {len(ecos)}행, 국내 상장 종목 거래일에 없는 날 {len(extra)}개,"
      f" 남긴 행 {kept}, 공개 {pub_fx}")
print("  뺀 날:", ", ".join(f"{x:%Y-%m-%d}" for x in extra))
