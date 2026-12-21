"""4장: 개요 화면의 첫 문장과 지표 칸을 저장된 JSON 으로 다시 만든다.
overview.html 의 계산(고점 대비 -50% 이하 계열 수, 상위 10종 63일 상관의 평균,
기준 자산 국면과 그 국면이 이어진 점 수)을 파이썬으로 옮기고, 문구 틀은
사이트 소스의 i18n/ko.json 위에 그룹 파일 cm_<그룹>.ko.json 을 덮어 채운다.
"""
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def load(p):
    return json.load(open(ROOT / p, encoding="utf-8"))


def josa(word, with_batchim, without_batchim):
    """i18n/make_cm_i18n.py 의 josa 와 같은 규칙(받침 있으면 앞의 조사)."""
    for ch in reversed(word):
        if "가" <= ch <= "힣":
            return with_batchim if (ord(ch) - 0xAC00) % 28 else without_batchim
        if ch.isalnum():
            return with_batchim if ch.upper() in "LMNR013678" else without_batchim
    return without_batchim


print("조사 고르기:", ", ".join(w + josa(w, "은", "는")
                            for w in ("금 가격", "금 선물 ETF", "WTI", "옥수수")))

for g in ("cm_metal_us", "cm_energy_us", "cm_etf", "cm_fx"):
    T = {**load("i18n/ko.json"), **load(f"i18n/{g}.ko.json")}
    t = lambda k, **v: re.sub(r"\{(\w+)\}", lambda m: str(v.get(m[1], m[0])), T[k])
    meta, risk = load(f"data/{g}/meta.json"), load(f"data/{g}/risk.json")["assets"]
    corr, reg = load(f"data/{g}/corr.json"), load(f"data/{g}/regime.json")
    names = [a["base"] for a in meta["assets"]]
    deep = sum(1 for k in names
               if risk[k]["cur_dd"] is not None and risk[k]["cur_dd"] <= -0.5)
    m = corr["m90"][:10]
    off = [v for i, r in enumerate(m) for j, v in enumerate(r[:10])
           if j > i and v is not None]
    run = 0
    for lab in reversed(reg["labels"]):
        if lab != reg["current"]:
            break
        run += 1
    ref = risk[meta["ref"]]
    print(f"\n[{g}] 달력 {meta['calendar']}, 계열 {len(names)}개")
    print(" ", t("home.concl", regime=t("regime." + reg["current"]), deep=deep,
                 total=len(names), corr=f"{sum(off) / len(off):.2f}"))
    print(f"  {t('home.k.btcvol')}: {ref['vol90']:.0%}"
          f" ({t('home.k.vs1y', v=format(ref['vol365'], '.0%'))})")
    print(f"  {t('home.k.regime')}: {t('regime.' + reg['current'])},"
          f" {t('home.k.for', n=run)}")
    print("  수익률 칸 이름:", " / ".join(t("home.per." + p)
                                    for p in ("ret7", "ret30", "ret90", "ret1y")))
