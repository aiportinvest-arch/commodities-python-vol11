"""9장: 국내/국제 모드 메뉴 규칙을 재현해 어느 화면이 개요로 돌아가는지 찾는다.

sets.py(19~23행)는 그룹마다 app/menus/<그룹>.json 의 pages 로 화면을 만들고,
<그룹>_us.json 이 있으면 그 menu 를 국제 모드 메뉴로 쓴다(pages 는 읽지 않는다).
common.js(105행)는 현재 모드 메뉴에 없는 화면 주소로 오면 overview.html 로 보낸다.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
M = ROOT / "app" / "menus"
HAS_US = ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]


def flat(menu):
    return [p for g in menu.values() for p in g]


def load(name):
    f = M / f"{name}.json"
    return json.load(open(f, encoding="utf-8")) if f.exists() else None


for st in HAS_US:
    dom = load(st)
    us = load(st + "_us")
    built = dom["pages"]                       # 실제로 만들어지는 화면
    menu_kr = flat(dom["menu"])
    menu_us = flat(us["menu"]) if us else menu_kr
    print(f"== {st}: 화면 {len(built)}개, 국제 메뉴 파일 {'있음' if us else '없음'}")
    to_ov_kr = [p for p in built if p != "overview" and p not in menu_kr]
    to_ov_us = [p for p in built if p != "overview" and p not in menu_us]
    print("  국내 모드에서 개요로:", to_ov_kr or "-")
    print("  국제 모드에서 개요로:", to_ov_us or "-")
    missing = [p for p in menu_us if p not in built]
    if missing:
        print("  메뉴에는 있으나 만들지 않는 화면:", missing)
    if us and "pages" in us:
        extra = [p for p in us["pages"] if p not in built]
        print("  _us.json pages 중 sets.py 가 쓰지 않는 항목:",
              extra or "-", f"(pages {len(us['pages'])}개)")
    if us and "note" in us:
        print("  note:", us["note"])

print("\n주소별 결과(곡물)")
for page in ("risk", "voltarget", "volcone", "food", "regimeview"):
    dom, us = load("cm_grain"), load("cm_grain_us")
    for mode, menu in (("국내", flat(dom["menu"])), ("국제", flat(us["menu"]))):
        if page not in dom["pages"]:
            res = "화면 파일 없음"
        elif page == "overview" or page in menu:
            res = "그대로"
        else:
            res = "overview.html 로 이동"
        print(f"  grains/{page}.html  {mode}: {res}")
