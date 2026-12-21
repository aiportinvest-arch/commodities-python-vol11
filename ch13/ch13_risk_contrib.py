"""13장: 포트폴리오 화면(app/portfolio.html)의 계산을 파이썬으로 옮겨 같은 값을 내고,
node 가 있으면 engine/engine.js 를 직접 불러 맞춘다. 공개 파일 risk.json·corr.json 만 읽는다.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda g, f: json.load(open(ROOT / "data" / g / f"{f}.json", encoding="utf-8"))

def cov_from(vols, corr):                    # engine.js covFrom
    v = np.asarray(vols); return np.outer(v, v) * np.asarray(corr)

def port_vol(w, cov):                        # engine.js portVol
    w = np.asarray(w); return float(np.sqrt(max(w @ cov @ w, 0)))

def risk_contrib(w, cov):                    # engine.js riskContrib (합 = 1)
    w = np.asarray(w); s = cov @ w; v = w @ s
    return w * s / v if v > 0 else np.zeros_like(w)

def screen(group, picks, ws=0.55, wb=0.40, sv=0.16, bv=0.06,
           ccs=0.3, ccb=0.05, csb=0.1, amount=100_000_000):
    """portfolio.html run() 과 같은 순서: 선택 자산 + 주식 + 채권."""
    risk, C = J(group, "risk")["assets"], J(group, "corr")
    pool = C["assets_all"]; m365, m90 = C["m365_all"], C["m90_all"]
    n = len(picks); w = [p[1] for p in picks] + [ws, wb]
    vols = [risk[a]["vol365"] if risk[a]["vol365"] is not None else risk[a]["vol90"]
            for a, _ in picks] + [sv, bv]
    corr = np.eye(n + 2)
    for i in range(n + 2):
        for j in range(n + 2):
            if i == j: continue
            if i < n and j < n:
                a, b = pool.index(picks[i][0]), pool.index(picks[j][0])
                corr[i, j] = m365[a][b] if m365[a][b] is not None else m90[a][b]
            elif i < n or j < n:
                corr[i, j] = ccs if n in (i, j) else ccb
            else:
                corr[i, j] = csb
    cov = cov_from(vols, corr); rc = risk_contrib(w, cov)
    stress = sum(wt * (risk[a]["worst_week"] or 0) for a, wt in picks) * amount
    return w, vols, corr, port_vol(w, cov), rc, stress

picks = [("GOLD", 0.03), ("GOLD100", 0.015), ("KODEXGoldAct", 0.005)]   # 화면 기본값
w, vols, corr, v, rc, stress = screen("cm_metal", picks)
print("[국내 금속, 화면 기본 입력] 비중:", ", ".join(f"{a} {x:.1%}" for a, x in picks))
print("변동성:", ", ".join(f"{x:.1%}" for x in vols))
print(f"ETF 가중치 {sum(w[:3]):.1%}, 포트폴리오 변동성 {v:.1%}, "
      f"ETF 위험 기여 {rc[:3].sum():.0%}, 스트레스 {stress:,.0f}원")
print("위험 몫:", ", ".join(f"{x:.0%}" for x in rc))

node = shutil.which("node")
if node:
    eng = (ROOT / "engine" / "engine.js").resolve().as_uri()
    js = (f"const E = await import('{eng}'); const [w,c] = JSON.parse(process.argv[1]);"
          "const k = E.covFrom(c.vols, c.corr);"
          "console.log(JSON.stringify([E.portVol(w,k), E.riskContrib(w,k)]));")
    arg = json.dumps([w, {"vols": vols, "corr": corr.tolist()}])
    out = subprocess.run([node, "--input-type=module", "-e", js, arg],
                         capture_output=True, text=True).stdout
    jv, jrc = json.loads(out)
    print(f"node engine.js: 변동성 {jv:.6f}, 파이썬 {v:.6f}, "
          f"위험 몫 최대 차이 {np.abs(np.array(jrc) - rc).max():.1e}")
else:
    print("node 가 없어 engine.js 대조는 건너뛴다")

print("\n[슬롯 상한과 위험 몫] 국내 금속 GOLD 를 한 자산으로, 나머지는 화면 기본값")
for wt in (0.019, 0.05, 0.076, 0.15):
    rest = (1 - wt) / 0.95                   # 주식:채권 = 55:40 을 유지하며 합을 1로
    w, vols, corr, v, rc, _ = screen("cm_metal", [("GOLD", wt)],
                                     ws=0.55 * rest, wb=0.40 * rest)
    print(f"GOLD {wt:5.1%}: 포트폴리오 변동성 {v:.2%}, GOLD 위험 몫 {rc[0]:5.1%}")
