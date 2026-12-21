"""19장: build.py 의 manifest(파일별 sha256)를 흉내 내어 두 파일 묶음을 비교한다.

AIPORT_ROOT  = 사이트 소스(빌드 전)
AIPORT_BUILT = 빌드가 만든 배포 묶음 폴더(있으면; 그 안의 manifest.json 을 읽는다)
빌드는 자료(data/)는 그대로 복사하고 화면 코드 일부는 고쳐 쓰므로,
'같은 파일 / 다른 파일 / 빌드에만 있는 파일'로 나눠 보면 무엇이 바뀌었는지 보인다.
"""
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest(base, parts=("data", "app", "engine", "i18n")):
    """build.py 167~169행처럼 '상대경로: sha256' 사전을 만든다."""
    files = sorted(x for d in parts for x in (base / d).rglob("*") if x.is_file())
    return {str(x.relative_to(base)).replace("\\", "/"): sha(x) for x in files}


def diff(old, new):
    same = [k for k in new if old.get(k) == new[k]]
    changed = [k for k in new if k in old and old[k] != new[k]]
    added = [k for k in new if k not in old]
    removed = [k for k in old if k not in new]
    return same, changed, added, removed


def top(paths):
    return dict(Counter("/".join(k.split("/")[:2]) if k.startswith("app/reel")
                        else k.split("/")[0] for k in paths).most_common())


src = manifest(ROOT)
print("소스 쪽 파일 수:", len(src), "|", top(src))

# 1) 연습: 자료 파일 하나만 바뀐 두 번째 묶음을 흉내 낸다
fake = dict(src)
k = "data/cm_etf/risk.json"
fake[k] = hashlib.sha256(b"new data").hexdigest()
s, c, a, r = diff(src, fake)
print("연습 비교: 같음", len(s), "| 바뀜", c, "| 새로", len(a), "| 빠짐", len(r))

# 2) 실제: 빌드 묶음의 manifest.json 과 비교한다
if "AIPORT_BUILT" not in os.environ:
    print("AIPORT_BUILT 가 없으면 실제 비교는 건너뛴다")
    sys.exit(0)
built = json.load(open(Path(os.environ["AIPORT_BUILT"]) / "manifest.json",
                       encoding="utf-8"))
print()
print("빌드 manifest: built_utc", built["built_utc"], "| data_asof", built["data_asof"])
print("  빠진 번역", len(built["missing_i18n"]), "| 금지어", len(built["forbidden_terms"]),
      "| 가격 키 누출", len(built["price_key_leak"]), "| 파일", len(built["files"]))
s, c, a, r = diff(src, built["files"])
print("  소스와 바이트까지 같음", len(s), "|", top(s))
print("  같은 이름인데 내용이 다름", len(c), "|", top(c))
print("  빌드에만 있음", len(a), "|", dict(list(top(a).items())[:5]))
data_changed = [x for x in c if x.startswith("data/")]
print("  그중 data/ 에서 다른 파일:", len(data_changed))
