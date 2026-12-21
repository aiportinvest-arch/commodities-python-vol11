"""18장: 연구 화면의 Holm 보정을 파이썬으로 옮겨 사이트 값과 맞추고, 27개 연구의 우연을 센다.

[1][2] 은 data/<묶음>/seasonality.json 의 p값을 읽는다(사이트 자료).
node 가 있으면 engine/engine2.js 의 holm() 을 직접 불러 같은 값인지 본다.
[3] 은 합성 실험이다: 효과가 전혀 없는 연구 27개를 여러 번 흉내 낸다.
"""
import json
import os
import random
import shutil
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch18/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def holm(ps):
    """engine2.js 191~195행과 같은 계산: 작은 p 부터 (m - 순위) x p, 단조 유지."""
    idx = sorted((p, i) for i, p in enumerate(ps) if p is not None)
    m, out, run = len(idx), [None] * len(ps), 0.0
    for r, (p, i) in enumerate(idx):
        run = max(run, min(1.0, (m - r) * p))
        out[i] = run
    return out


def holm_js(ps):
    if not shutil.which("node"):
        return None
    url = (ROOT / "engine" / "engine2.js").as_uri()
    code = (f"import {{ holm }} from '{url}';"
            "console.log(JSON.stringify(holm(JSON.parse(process.argv[1]))));")
    r = subprocess.run(["node", "--input-type=module", "-e", code, json.dumps(ps)],
                       capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


for n, (ds, asset) in enumerate([("cm_metal_us", "Gold"), ("cm_etf", "KODEXGoldF")], 1):
    S = json.load(open(ROOT / "data" / ds / "seasonality.json", encoding="utf-8"))
    a = S["assets"][asset]
    keys = ["월화수목금토일"[int(k)] + "요일" for k in a["dow"]] + [f"{k}월" for k in a["month"]]
    ps = [x["p"] for x in a["dow"].values()] + [x["p"] for x in a["month"].values()]
    adj, js = holm(ps), holm_js(ps)
    live = [p for p in ps if p is not None]
    print(f"[{n}] {ds} {asset}: 검정 {len(live)}개(빈칸 {len(ps) - len(live)}개),"
          f" 원 p<0.05 {sum(p < 0.05 for p in live)}개,"
          f" 보정 뒤 {sum(p is not None and p < 0.05 for p in adj)}개")
    for k, p, q in zip(keys, ps, adj):
        if p is not None and (p < 0.2 or k == "금요일"):
            print(f"    {k:<6} p={p:.3f} -> Holm {q:.3f}")
    print("    node 의 engine2.holm 과 같은가:",
          "node 없음" if js is None else
          all(abs((x or 0) - (y or 0)) < 1e-12 for x, y in zip(adj, js)))
    print("    자료 파일의 method 뒷부분:", S["method"].split("; ", 1)[1][:38])

print()
print("[3] 합성: 효과가 없는 독립 연구 27개를 20,000번 흉내 낸다(seed 7)")
rnd, K, T = random.Random(7), 27, 20000
raw_any = holm_any = 0
raw_cnt = 0
for _ in range(T):
    ps = [rnd.random() for _ in range(K)]
    hits = sum(p < 0.05 for p in ps)
    raw_cnt += hits
    raw_any += hits > 0
    holm_any += any(q < 0.05 for q in holm(ps))
print(f"    식: 1 - 0.95^27 = {1 - 0.95 ** K:.3f}, 기대 통과 수 27 x 0.05 = {K * 0.05:.2f}")
print(f"    흉내: 하나라도 통과 {raw_any / T:.3f}, 평균 통과 수 {raw_cnt / T:.2f}")
print(f"    Holm 보정 뒤 하나라도 통과 {holm_any / T:.3f}")
