"""19장: 빌드의 문구 점검(build.py 85~91행) 일부를 다시 하고, 월 자료 화면에 남은 일 자료 문구를 찾는다.

화면 문구는 세 겹으로 덮인다(build.py 99행): 공통 <언어>.json -> site.<언어>.json
-> <묶음>.<언어>.json. 겹친 결과를 만든 뒤 데이터·방법 화면의 공식 칸을 본다.
"""
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
I = ROOT / "i18n"
LANGS = ["en", "es", "ko"]
DATASETS = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx",
            "cm_fx_us", "cm_energy_us", "cm_grain_us", "cm_metal_us"]


def j(name):
    p = I / name
    return json.load(open(p, encoding="utf-8")) if p.exists() else {}


en = j("en.json")
missing = unit = hanzi = 0
for l in LANGS:
    d = j(f"{l}.json")
    missing += sum(k not in d for k in en)                       # 87행
    if l == "ko":
        unit += sum(bool(re.search(r"%\s*(개월|개)(?=[에를은는이가])", v))
                    for v in d.values())                         # 90행(일부)
        hanzi += sum(bool(re.search(r"[一-鿿]", v)) for v in d.values())  # 91행
print(f"공통 문구: 빠진 번역 {missing}, 단위 겹침 {unit}, 한자 {hanzi}")

gmiss = 0
for ds in DATASETS:
    ov = {l: j(f"{ds}.{l}.json") for l in LANGS}
    gmiss += sum(k not in ov[l] for l in LANGS for k in ov["en"])  # 81행
print(f"묶음별 덮어쓰기 {len(DATASETS)}개 x 3언어: 빠진 번역 {gmiss}")

print()
print("데이터·방법 화면 '공식' 표(data.html 17행의 열 칸)를 묶음별로 겹쳐 본다")
KEYS = ["vol", "park", "mdd", "var", "cvar", "amihud", "taker", "corr", "regime", "crash"]
base = {**j("ko.json"), **j("site_cm.ko.json")}
for ds in ("cm_etf", "cm_grain_us", "cm_metal_us"):
    d = {**base, **j(f"{ds}.ko.json")}
    left = [k for k in KEYS if re.search(r"252|거래일|H/L", d["data.f." + k])]
    print(f"  {ds}: 일 자료 표현(252·거래일·H/L)이 남은 칸 {len(left)}개")
    if ds.endswith("_us"):
        for k in left:
            print(f"    {d['data.m.' + k]:<10} {d['data.f.' + k][:72]}")
        own = [k for k in KEYS if "data.f." + k in j(f"{ds}.ko.json")]
        print(f"    이 묶음이 직접 덮어쓴 공식 칸: {len(own)}/{len(KEYS)}")
