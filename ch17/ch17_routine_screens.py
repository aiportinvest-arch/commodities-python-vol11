"""17장: 여섯 단계 루틴에 쓰는 화면이 그룹·모드마다 메뉴에 있는지 센다.

sets.py 가 메뉴를 읽는 규칙(국제 모드는 <그룹>_us.json 이 있으면 그것,
없으면 국내 메뉴)을 그대로 따른다. 증권 판 화면 목록(ETF_PAGES)에만 있는
보수·환헤지·세금 화면이 원자재 판 메뉴에 있는지도 본다.
"""
import ast
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch17/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
MD = ROOT / "app" / "menus"

ORDER = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx"]   # sets.py 14행
HAS_US = ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]            # sets.py 16행
ROUTINE = [("1vc", "volcone"), ("2vt", "voltarget"), ("3lab", "lab"),
           ("4rb", "rebalance"), ("5dd", "drawdown"), ("5tl", "tail"), ("5cr", "corr")]
COST_TAX = ["etfcost", "fxhedge", "tax"]


def load(name):
    return json.load(open(MD / f"{name}.json", encoding="utf-8"))


menus = {}
for g in ORDER:
    menus[g] = load(g)
for g in HAS_US:
    f = MD / f"{g}_us.json"
    menus[g + "_us"] = load(g + "_us") if f.exists() else menus[g]

# sets.py 에서 증권 판 화면 목록 ETF_PAGES 를 읽는다(모듈을 실행하지 않고 구문만 푼다)
tree = ast.parse((ROOT / "sets.py").read_text(encoding="utf-8"))
etf_pages = next(ast.literal_eval(n.value) for n in tree.body
                 if isinstance(n, ast.Assign) and n.targets[0].id == "ETF_PAGES")
print("증권 판 화면 수:", len(etf_pages), "| 그중 보수·환헤지·세금:",
      [p for p in COST_TAX if p in etf_pages])
print()
print(f"{'dataset':<13}" + "".join(f"{s:>5}" for s, _ in ROUTINE) + "  빈 묶음")
for name, d in menus.items():
    in_menu = {p for ps in d["menu"].values() for p in ps}
    row = "".join(f"{('O' if p in in_menu else '-'):>5}" for _, p in ROUTINE)
    empty = [k for k, ps in d["menu"].items() if not ps]
    print(f"{name:<13}{row}  {','.join(empty) or '-'}")

print()
for name, d in menus.items():
    in_menu = {p for ps in d["menu"].values() for p in ps}
    hidden = [p for p in d["pages"] if p not in in_menu]
    cost = [p for p in COST_TAX if p in in_menu or p in d["pages"]]
    if hidden or cost:
        print(f"{name}: 만들지만 메뉴에 없는 화면 {hidden}, 보수·세금 화면 {cost}")
n_cost = sum(1 for d in menus.values()
             for p in COST_TAX if p in d["pages"])
print("원자재 판 9개 메뉴에 들어간 보수·환헤지·세금 화면 수:", n_cost)
note = menus["cm_grain_us"].get("note", "")
print("곡물 국제 메뉴의 메모:", note[:44])
print("                    ", note[44:])
