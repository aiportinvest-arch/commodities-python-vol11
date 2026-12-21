"""3장 직접 해 볼 것: cm_loader.py·derive_etf.py 의 달력 규칙을 장난감 자료에 건다.
합성 자료만 쓴다(pandas)."""
import pandas as pd

D = pd.to_datetime
# 1) ECOS 는 국내 상장 종목의 거래일만 남긴다
ecos = pd.Series(1.0, index=D(["2026-02-13", "2026-02-16", "2026-02-17",
                               "2026-02-18", "2026-02-19", "2026-02-20"]))
etf_days = D(["2026-02-13", "2026-02-19", "2026-02-20"])
kept = ecos[ecos.index.isin(etf_days)]
print(f"[1] ECOS {len(ecos)}일 -> {len(kept)}일, 뺀 날:",
      ", ".join(f"{x:%Y-%m-%d}" for x in ecos.index.difference(kept.index)))

# 2) EIA 절반 규칙: 절반 이상(3계열이면 2개 이상)에 값이 있는 날만 공통 달력
eia = {"WTI": pd.Series([100.0, 101.3, None, 99.1, 100.2]),
       "GAS": pd.Series([100.0, None, 106.5, 104.8, 109.7]),
       "PROP": pd.Series([None, None, 100.0, None, 102.8])}
days = D(["2026-03-02", "2026-03-03", "2026-03-04", "2026-03-05", "2026-03-06"])
out = {}
for k, s in eia.items():
    s.index = days
    out[k] = s.dropna()
cnt = pd.concat([v.rename(k) for k, v in out.items()], axis=1).notna().sum(axis=1)
cal = cnt[cnt >= (len(out) + 1) // 2].index
print("[2] 날짜       값 있는 계열  공통 달력   WTI    GAS   PROP")
fit = {}
for k, s in out.items():
    r = s.reindex(cal).ffill()
    fit[k] = r[r.index >= s.index[0]]
for d in days:
    cells = []
    for k in out:
        v = fit[k].get(d)
        cells.append(f"{v:6.1f}" if v is not None and pd.notna(v) else "     -")
    print(f"  {d:%Y-%m-%d}  {cnt.get(d, 0):5d}       {'예' if d in cal else '아니오':4s}"
          + " ".join(cells))

# 3) 0 이하 가격은 그 날만 뺀다: 다음 변화율이 이틀치를 한 번에 담는다
p = pd.Series([20.0, -5.0, 10.0, 15.3],   # 합성 값
              index=D(["2020-04-17", "2020-04-20", "2020-04-21", "2020-04-22"]))
q = p[p > 0]
print("[3] 0 이하 값을 뺀 뒤의 단순 수익률")
for (d0, a), (d1, b) in zip(q.items(), list(q.items())[1:]):
    print(f"  {d0:%Y-%m-%d} -> {d1:%Y-%m-%d}  {b / a - 1:+.1%}")
print("  빼지 않으면:", ", ".join(f"{x:+.0%}" for x in p.pct_change().dropna()))

# 4) 월 자료는 관측일을 월 말일로
m = D(["2024-02-01", "2025-12-01"]) + pd.offsets.MonthEnd(0)
print("[4] 월 관측 표기:", ", ".join(f"{x:%Y-%m-%d}" for x in m))

# 5) 기준일: 가장 늦은 마지막 날에서 5일 안에 끝난 계열 가운데 가장 이른 날
last = {"A": D("2026-12-11"), "B": D("2026-12-09"), "C": D("2026-11-28")}
lastmax = max(last.values())
asof = min(d for d in last.values() if d >= lastmax - pd.Timedelta(days=5))
print(f"[5] 마지막 날 {', '.join(f'{k}={v:%m-%d}' for k, v in last.items())}"
      f" -> 기준일 {asof:%Y-%m-%d}")
print("  C 는 기준일 앞에서 끝나므로 마지막",
      (asof - last["C"]).days, "일은 직전 값으로 이어진다(수익률 0)")

# 6) 주기를 섞으면: 월 값을 한 달 내내 반복해 일 달력에 펼친 경우
mon = pd.Series([100.0, 104.0, 99.0, 103.0, 101.0, 106.0],
                index=pd.period_range("2025-01", periods=6, freq="M"))
r_m = mon.pct_change().dropna()
spread = pd.Series([v for v in mon for _ in range(21)])
r_d = spread.pct_change().dropna()
print(f"[6] 월 수익률 연율 변동성 {r_m.std() * 12 ** 0.5:.1%}, 같은 값을 일로 펼친 뒤"
      f" {r_d.std() * 252 ** 0.5:.1%}, 0 인 날 비중 {(r_d == 0).mean():.0%}")
