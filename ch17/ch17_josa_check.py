"""17장: 화면 문구의 조사(은/는)를 고르는 josa() 를 사이트 문구와 종목 이름에 대 본다.

josa() 는 i18n/make_cm_i18n.py 에 있다. 그 파일은 실행하면 문구 파일을 다시 쓰므로
import 하지 않고, 구문 트리에서 함수 하나만 꺼내 실행한다.
"""
import ast
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch17/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
I18N = ROOT / "i18n"

src = (I18N / "make_cm_i18n.py").read_text(encoding="utf-8")
fn = next(n for n in ast.parse(src).body
          if isinstance(n, ast.FunctionDef) and n.name == "josa")
ns = {}
exec(compile(ast.Module([fn], []), "josa", "exec"), ns)
josa = ns["josa"]
print(f"josa() = make_cm_i18n.py {fn.lineno}~{fn.end_lineno}행")

GROUPS = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx",
          "cm_fx_us", "cm_energy_us", "cm_grain_us", "cm_metal_us"]
print()
print("[1] 개요 화면 헤드라인(home.concl)에 붙은 조사")
ok = 0
for g in GROUPS:
    d = json.load(open(I18N / f"{g}.ko.json", encoding="utf-8"))
    m = re.match(r"(.+)(은|는) \{regime\}", d["home.concl"])
    ref, used = m.group(1), m.group(2)
    again = josa(ref, "은", "는")
    ok += used == again
    print(f"  {g:<13} {ref + used:<22} 다시 계산 {again}")
print(f"  일치 {ok}/{len(GROUPS)}")

print()
print("[2] 같은 함수를 종목 이름(영문 약칭)에 쓰면")
names = []
for g in GROUPS:
    uni = ROOT / "pipeline" / f"universe_{g}.json"
    names += [s["base"] for s in json.load(open(uni, encoding="utf-8-sig"))["symbols"]]
names = sorted(set(names))
eun = [n for n in names if josa(n, "은", "는") == "은"]
print(f"  이름 {len(names)}개 중 '은'을 받는 이름 {len(eun)}개:")
for i in range(0, len(eun), 6):
    print("   ", ", ".join(eun[i:i + 6]))
er = [n for n in eun if n.lower().endswith("er")]
print(f"  그중 -er 로 끝나 '...버는/...퍼는'으로 읽히는 이름 {len(er)}개: {er}")

print()
print("[3] 이름이 들어가는 타임머신 문구(tm.short)는 조사를 쓰지 않는다")
for g in ("cm_etf", "cm_metal_us"):
    d = json.load(open(I18N / f"{g}.ko.json", encoding="utf-8"))
    t = d["tm.short"]
    print(f"  {g}: {t[:40]}")
    print(f"  {'':<{len(g)}}  {t[40:]}")
print("  {list} 바로 뒤가 마침표라 조사가 필요 없다:", "{list}." in t)
