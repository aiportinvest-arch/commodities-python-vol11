"""1장 직접 해 볼 것: 장난감 등록부의 해시, 평가 상태, 여러 번 시험의 산수, 가격 없음 검사.
합성 자료만 쓴다(표준 라이브러리). 사이트 소스가 없어도 돈다."""
import datetime as dt
import hashlib
import json


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def dump(reg, crlf=False):
    s = json.dumps(reg, ensure_ascii=False, indent=1) + "\n"
    return s.replace("\n", "\r\n") if crlf else s


# 1) 해시: 글자 하나, 키 순서, 줄 끝만 바꿔도 다른 부호가 나온다
reg = {"registered": "2026-11-15", "evaluation_months": 24,
       "studies": [{"id": "H1", "rule": "voltarget",
                    "params": {"target": 0.09, "lookback_days": 21}}]}
cases = {"원래 등록부(목표 0.09)": dump(reg)}
changed = json.loads(dump(reg))
changed["studies"][0]["params"]["target"] = 0.10
cases["목표만 0.10 으로"] = dump(changed)
reordered = {k: reg[k] for k in ("evaluation_months", "registered", "studies")}
cases["키 순서만 바꿈"] = dump(reordered)
cases["줄 끝만 CRLF"] = dump(reg, crlf=True)
print("[1] 등록부 해시(앞 16자)")
for name, text in cases.items():
    same = json.loads(text) == reg
    print(f"  {sha(text)[:16]}  내용 같음={same!s:5}  {name}")

# 2) 평가 상태: 등록일 뒤 관측 수 < 24 x 21(일) 또는 24 x 1(월)이면 대기
def status(n_after, months, monthly):
    need = months * (1 if monthly else 21)
    return n_after, need, "evaluation pending" if n_after < need else "due"


reg_day = dt.date(2026, 11, 15)
asof = dt.date(2026, 12, 11)
days = [reg_day + dt.timedelta(d) for d in range(1, (asof - reg_day).days + 1)]
weekdays = sum(1 for d in days if d.weekday() < 5)
month_ends = 0   # 11월 30일 월말 값은 12월 중순 이후에 발표된다고 가정
print("[2] 평가 상태(기준일", asof, ")")
print("  일 자료: 관측 %d / 필요 %d -> %s" % status(weekdays, 24, False))
print("  월 자료: 관측 %d / 필요 %d -> %s" % status(month_ends, 24, True))
print("  일 자료가 '평가할 때'가 되려면 평일 %d일이 더 필요" % (24 * 21 - weekdays))

# 3) 여러 번 시험: 연구 27개를 각각 5% 기준으로 판정할 때
for k in (1, 3, 9, 27):
    print(f"[3] 연구 {k:2d}개, 하나 이상 우연히 통과할 확률 {1 - 0.95 ** k:.3f}")

# 4) 가격 없음 검사(build.py 의 walk_keys·chk_index 와 같은 규칙)
FORBID = {"close", "price", "ohlc", "open", "high", "low", "o", "h", "l",
          "adj_close", "last_price"}


def walk_keys(o, where, found):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in FORBID:
                found.append(f"{where}:{k}")
            walk_keys(v, where, found)
    elif isinstance(o, list):
        for v in o:
            walk_keys(v, where, found)


files = {"risk.json": {"assets": {"WTI": {"vol30": 0.31, "mdd": -0.94}}},
         "bad.json": {"assets": {"WTI": {"close": 58.2}}},
         "lab.json": {"assets": {"GOLD": {"c": [100.0, 101.2]},
                                 "WTI": {"c": [97.0, 99.5]}}}}
leak = []
for name, obj in files.items():
    walk_keys(obj, name, leak)
for a, v in files["lab.json"]["assets"].items():
    f = next((x for x in v["c"] if x is not None), None)
    if f is None or abs(f - 100) > 1e-6:
        leak.append(f"lab.json:{a}: first value {f} is not 100")
print("[4] 가격 없음 검사:", leak)
