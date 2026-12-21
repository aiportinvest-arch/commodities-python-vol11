"""17장: 보수 산수, 회전 비용, 보기 전에 정하는 점검 달력, 여섯 단계 기록 한 줄.

모든 숫자는 가정한 값이다(합성). 사이트 소스가 필요 없다(표준 라이브러리만).
"""
import datetime as dt
import json

FEES = [0.0010, 0.0025, 0.0050, 0.0100]   # 가정한 연 보수
YEARS = (5, 10)

print("[1] 연 보수가 펀드 값에서 덜어 내는 몫(가정한 보수, 수익 차이는 빼고)")
print(f"{'연 보수':>8} {'5년 뒤 남는 몫':>14} {'10년 뒤 남는 몫':>15} {'10년 단순합':>11}")
for f in FEES:
    left = [(1 - f) ** y for y in YEARS]
    print(f"{f:>8.2%} {left[0]:>14.2%} {left[1]:>15.2%} {10 * f:>11.2%}")

print()
print("[2] 슬롯 크기만큼만 포트폴리오가 보수를 느낀다(연 0.50% 가정)")
for slot in (0.05, 0.10, 0.20):
    print(f"  슬롯 {slot:>4.0%} -> 포트폴리오 전체 연 {0.005 * slot:.3%}")

print()
print("[3] 회전 비용: 비중이 날마다 0.10씩 바뀌고 편도 0.05%이면")
turn, oneway, days = 0.10, 0.0005, 252
print(f"  0.10 x 0.05% x 252 = 연 {turn * oneway * days:.2%}")
print(f"  같은 비용, 한 번 바꿀 때 = 자본의 {turn * oneway:.4%}")


def next_weekday(d):
    """d 가 토·일이면 다음 월요일로 민다(공휴일은 다루지 않는다)."""
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def review_days(year):
    """분기 말 다음 날(주말이면 월요일)을 점검일로 정한다."""
    firsts = [dt.date(year, m, 1) for m in (4, 7, 10)] + [dt.date(year + 1, 1, 1)]
    return [next_weekday(d) for d in firsts]


print()
print("[4] 보기 전에 정한 분기 점검일(분기 말 다음 첫 평일)")
for d in review_days(2027):
    print(f"  {d.isoformat()} ({'월화수목금토일'[d.weekday()]})")

print()
print("[5] 여섯 단계 기록 한 줄(빈칸은 그날 화면에서 읽어 채운다)")
STEPS = [
    ("1 변동성 추정", "volcone"),
    ("2 비중 조정", "voltarget"),
    ("3 비용 계산", "lab"),
    ("4 규칙대로 리밸런싱", "rebalance"),
    ("5 위험 점검", "drawdown"),
    ("6 기록", "메모"),
]
first = review_days(2027)[0].isoformat()
cap = 0.03 / 0.39            # 손실 한도 3% ÷ 최대 낙폭 39%(가정)
rec = {"date": first, "asof": "", "slot": "금(가정)", "cap": f"{cap:.1%}",
       "steps": {f"{s} ({p})": "" for s, p in STEPS}, "rule_change": "없음"}
print(json.dumps(rec, ensure_ascii=False, indent=1))
print(f"  기록 칸 {len(rec['steps'])}개, 한 줄로 저장하면 "
      f"{len(json.dumps(rec, ensure_ascii=False))}자")
