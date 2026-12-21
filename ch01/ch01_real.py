"""1장 실제 자료: 봉인 등록부 9개의 sha256 을 다시 계산해 원래 책의 표와 맞추고,
공개 파생 통계(data/cm_*)에 가격 키가 없는지, 지수열이 100 에서 시작하는지 본다."""
import hashlib
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

BOOK = {"cm_etf": "81b8930132a4a0bb", "cm_metal": "802c8717091e424c",
        "cm_metal_us": "31fda77ba2a41153", "cm_energy": "315bba361a55a17e",
        "cm_energy_us": "e78c26a8ac0b3ca5", "cm_grain": "05ad8e65fe9ec66b",
        "cm_grain_us": "b74f05992866cf25", "cm_fx": "d3b01d80f2c14ba0",
        "cm_fx_us": "7fb46e0caa12290f"}

print("[1] 봉인 등록부: 해시 앞 16자, 원래 책과 일치, 줄 끝, H1 목표, 목표/0.6")
n_studies = 0
for ds, book in BOOK.items():
    raw = (ROOT / "sealed" / f"registry_{ds}.json").read_bytes()
    h = hashlib.sha256(raw).hexdigest()[:16]
    lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()[:16]
    reg = json.loads(raw.decode("utf-8"))
    tgt = reg["studies"][0]["params"]["target"]
    n_studies += len(reg["studies"])
    eol = "CRLF" if b"\r\n" in raw else "LF"
    print(f"  {ds:13s} {h} {'같음' if h == book else '다름'} {eol}"
          f"  목표 {tgt:.2f}  중앙값 약 {tgt / 0.6:.2f}  (LF 로 바꾸면 {lf})")
print(f"  연구 수 {n_studies}, 하나 이상 우연 통과 {1 - 0.95 ** n_studies:.3f}")

print("[2] 공개 prereg.json: 등록부 사본이 봉인 파일과 같은가, 상태")
for ds in BOOK:
    p = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    sealed = json.load(open(ROOT / "sealed" / f"registry_{ds}.json",
                            encoding="utf-8"))
    print(f"  {ds:13s} 같음={p['registry'] == sealed!s:5} 기준일 {p['asof']}"
          f"  등록 뒤 관측 {p['out_of_sample_days_so_far']}  {p['status']}")

FORBID = {"close", "price", "ohlc", "open", "high", "low", "o", "h", "l",
          "qv_med30", "qv_med365", "amihud90", "adj_close", "last_price"}


def walk_keys(o, where, found):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in FORBID:
                found.append(f"{where}:{k}")
            walk_keys(v, where, found)
    elif isinstance(o, list):
        for v in o:
            walk_keys(v, where, found)


print("[3] 가격 없음 검사(build.py 와 같은 키 목록)")
for ds in BOOK:
    leak, nfile = [], 0
    for g in sorted((ROOT / "data" / ds).glob("*.json")):
        nfile += 1
        walk_keys(json.loads(g.read_text(encoding="utf-8")), g.name, leak)
    firsts = []
    for name in ("lab.json", "replay.json"):
        obj = json.load(open(ROOT / "data" / ds / name, encoding="utf-8"))
        for a, v in obj["assets"].items():
            f = next((x for x in v["c"] if x is not None), None)
            firsts.append(f)
    bad = [f for f in firsts if f is None or abs(f - 100) > 1e-6]
    meta = json.load(open(ROOT / "data" / ds / "meta.json", encoding="utf-8"))
    print(f"  {ds:13s} 파일 {nfile:2d}  금지 키 {len(leak)}  지수열 {len(firsts):2d}개"
          f" 첫 값 100 아님 {len(bad)}  price_mode={meta.get('price_mode')}")
