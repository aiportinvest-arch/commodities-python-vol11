"""6장: 긴 ETF 이름을 짧은 화면 키로 바꾸는 규칙과 유동성 등급 규칙(장난감 이름).
MAP 과 키 규칙은 pipeline/make_universes_cm.py, 등급 규칙은 derive_etf.py 와 같다.
운용사 이름은 'A사'처럼 가렸고 종목코드도 지어낸 것이다.
"""
import re

MAP = [("KRX금현물", "KRXGold"), ("국제금커버드콜액티브", "IntlGoldCC"),
       ("국제금", "IntlGold"), ("금액티브", "GoldAct"), ("금은선물", "GoldSilverF"),
       ("골드선물레버리지", "GoldFLev"), ("골드선물인버스", "GoldFInv"),
       ("골드선물", "GoldF"), ("은선물", "SilverF"), ("은액티브", "SilverAct"),
       ("팔라듐선물인버스", "PalladiumInv"), ("팔라듐선물", "PalladiumF"),
       ("구리선물", "CopperF"), ("구리실물", "CopperSpot"),
       ("WTI원유선물인버스", "WTIInv"), ("WTI원유선물", "WTI"),
       ("미국달러선물인버스2X", "USDInv2X"), ("미국달러선물레버리지", "USDLev"),
       ("미국달러선물인버스", "USDInv"), ("미국달러선물", "USDF")]

TOY = {"100001": "A사 골드선물(H)", "100002": "B사 골드선물(H)",
       "100003": "A사 골드선물 레버리지(합성 H)", "100004": "A사 골드선물인버스2X(H)",
       "100005": "A사 골드선물인버스(H)", "100006": "C사 미국달러선물인버스2X",
       "100007": "C사 미국달러선물인버스", "100008": "D사 WTI원유선물(H)",
       "100009": "D사 WTI원유선물인버스(H)"}


def make_keys(names, table):
    """make_universes_cm.py 13~20행과 같은 순서: 표의 앞쪽 낱말이 먼저 걸린다."""
    keys = {}
    for code, name in names.items():
        n0, b0 = name.replace(" ", ""), code
        for k0, v0 in table:
            if k0 in n0:
                b0 = name.split()[0] + v0
                break
        b0 = re.sub(r"[^A-Za-z0-9]", "", b0)
        if b0 in keys.values():        # 겹치면 종목코드 끝 세 자리를 붙인다
            b0 += code[-3:]
        keys[code] = b0
    return keys


print("코드    화면 키         이름")
for code, key in make_keys(TOY, MAP).items():
    print(f"{code}  {key:<15} {TOY[code]}")

# 짧은 낱말이 먼저 오면 레버리지 상품이 1배 키를 받는다
bad = [("골드선물", "GoldF")] + [m for m in MAP if m[0] != "골드선물"]
print("\n'골드선물'을 맨 앞에 둔 표:", make_keys({"100003": TOY["100003"]}, bad))


def tier(median_value_30d, krw=True):
    """derive_etf.py: 30거래일 중앙 거래대금, 원화는 1300으로 나눠 달러 근사."""
    x = median_value_30d / 1300.0 if krw else median_value_30d
    return "A" if x >= 1e9 else "B" if x >= 1e8 else "C" if x >= 1e7 else "D"


print("\n30거래일 중앙 거래대금(원)  달러 근사       등급")
for v in (2.0e12, 2.0e11, 1.5e10, 1.3e10, 9.0e9):
    print(f"{v:>24,.0f}  {v / 1300:>14,.0f}  {tier(v)}")
