"""5장: 변동성 원뿔을 화면 엔진(engine2.js, node)과 파이썬으로 각각 계산해 맞춘다.
입력은 화면이 쓰는 data/<그룹>/lab.json(최근 504거래일 또는 120개월 지수열)이다.
월 자료 그룹은 창 목록 첫 값이 1개월이라 관측 하나로 표준편차를 구하게 된다.
"""
import json
import math
import os
import subprocess
import sys
import warnings
from pathlib import Path

import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

JS = """
import { pathToFileURL } from "node:url";
import { readFileSync } from "node:fs";
const R = process.env.AIPORT_ROOT, [g, k] = process.argv.slice(1);
const X = await import(pathToFileURL(R + "/engine/engine2.js").href);
const rd = p => JSON.parse(readFileSync(R + "/data/" + g + "/" + p, "utf8"));
X.applyCalendar(rd("meta.json"));
const c = rd("lab.json").assets[k].c;
console.log(JSON.stringify({ wins: X.CFG.wins, cone: X.volCone(c) }));
"""


def node_cone(group, asset):
    out = subprocess.run(["node", "--input-type=module", "-e", JS, group, asset],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def py_cone(c, wins, ann, qs=(0.05, 0.5, 0.95)):
    """engine2.volCone 과 같은 계산(표본표준편차, 선형 보간 분위수)."""
    lr = np.diff(np.log(np.asarray(c, float)))
    rows = []
    for n in wins:
        if len(lr) <= n + 30:
            continue
        with warnings.catch_warnings():   # 관측 1개의 표본표준편차 = NaN
            warnings.simplefilter("ignore")
            v = np.array([lr[i - n + 1:i + 1].std(ddof=1)
                          for i in range(n - 1, len(lr))]) * math.sqrt(ann)
        rows.append((n, [np.quantile(v, q) for q in qs], v[-1],
                     (v < v[-1]).mean()))
    return rows


for g, k in (("cm_energy_us", "Propane"), ("cm_energy_us", "HenryHub"),
             ("cm_metal_us", "Gold")):
    js = node_cone(g, k)
    ann = json.load(open(ROOT / "data" / g / "meta.json", encoding="utf-8"))["ann"]
    c = json.load(open(ROOT / "data" / g / "lab.json", encoding="utf-8"))
    mine = py_cone(c["assets"][k]["c"], js["wins"], ann)
    print(f"\n[{g} {k}] 관측 {len(c['assets'][k]['c'])}, 창 {js['wins']}")
    print("  창    5%     50%    95%   지금  지금보다 낮은 비중 | 파이썬과")
    for row, (n, q, now, rank) in zip(js["cone"], mine):
        jq = [x if x is not None else float("nan") for x in row["q"]]
        jn = row["now"] if row["now"] is not None else float("nan")
        same = np.allclose([jq[0], jq[2], jq[4], jn], [*q, now], equal_nan=True)
        cells = " ".join(f"{x:>6.0%}" if np.isfinite(x) else "   NaN"
                         for x in (jq[0], jq[2], jq[4], jn))
        print(f"  {n:>3} {cells} {row['rank']:>10.0%} | {'같음' if same else '다름'}")
