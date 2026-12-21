"""10장: 국제 환율 묶음의 정의 세 곳(생성 스크립트, 묶음 파일, 원천 열)을 맞춰 본다.

pipeline/make_universes_cm.py 의 cm_fx_us 블록에서 h10(...) 호출을 글자로 뽑고,
pipeline/universe_cm_fx_us.json 의 종목과 비교한다. 이어 H.10 원천 열 이름에서
'$US'(통화 한 단위당 달러) 표시가 있는 열과 invert 표시가 서로 맞는지 점검한다.
스크립트 파일은 실행하지 않고 글자로만 읽는다.
"""
import json, os, re, sys
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "pipeline" / "make_universes_cm.py").read_text(encoding="utf-8")
block = src[src.index('"cm_fx_us"'):src.index('"cm_energy"')]
pat = re.compile(r'h10\("(\w+)", "([^"]+)", "[^"]*"(, True)?\)')
made = {m.group(1): (m.group(2), bool(m.group(3))) for m in pat.finditer(block)}

uni = json.load(open(ROOT / "pipeline" / "universe_cm_fx_us.json", encoding="utf-8"))
used = {s["base"]: (s["src"]["key"], s["src"].get("invert", False))
        for s in uni["symbols"]}
print(f"생성 스크립트의 cm_fx_us: {len(made)}개, 묶음 파일: {len(used)}개")
print("묶음 파일에만 있는 종목:", [k for k in used if k not in made])
print("생성 스크립트에만 있는 종목:", [k for k in made if k not in used] or "-")
diff = [k for k in made if k in used and made[k] != used[k]]
print("둘 다 있는데 키·invert 가 다른 종목:", diff or "-")

cols = list(pd.read_parquet(ROOT / "raw" / "parsed" / "h10_daily.parquet").columns)
print("\n종목  원천 열 접두어        $US 표시  invert  맞음")
bad = 0
for k, (key, inv) in used.items():
    col = [c for c in cols if c.startswith(key)][0]
    usd_per = "$US" in col.split("|")[1]
    ok = usd_per == inv
    bad += not ok
    print(f"{k:<5} {key:<22}{str(usd_per):>8}{str(inv):>8}  {'예' if ok else '아니오'}")
print(f"방향이 어긋난 종목: {bad}개")
print("이름과 키 접두어가 다른 종목:",
      [k for k, (key, _) in used.items() if not key.startswith(k)
       and k not in ("BROAD",)])

taken = {[c for c in cols if c.startswith(key)][0] for key, _ in used.values()}
rest = [c.split("|")[0] for c in cols if c not in taken]
print("\n원천에 있으나 쓰지 않는 열:", rest)
