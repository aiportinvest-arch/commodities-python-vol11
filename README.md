# 원자재, 증거만큼만 재라 — 파이썬 코드판 10권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 이 책이 약속하는 것: 측정과 사전 등록 | ch01_real.py, ch01_try.py |
| `ch02/` | 2장 기본 위험 숫자 읽기: 지수, 변동성, 낙폭, 꼬리 | ch02_real.py, ch02_try.py |
| `ch03/` | 3장 자료는 무엇이며 무엇을 보여 줄 수 없는가: 주기와 시장을 섞지 않는 법 | ch03_real.py, ch03_try.py |
| `ch04/` | 4장 사이트의 위험 도구: 개요, 위험 표, 낙폭, 상관 | ch04_headline.py, ch04_rank_windows.py, ch04_site_metals.py |
| `ch05/` | 5장 국면, 변동성 원뿔, 타임머신, 전략 실험실: 숫자 하나를 범위로 바꾸는 네 화면 | ch05_regime_synth.py, ch05_site_regime.py, ch05_volcone_node.py |
| `ch06/` | 6장 펀드 구조 읽기: 국내 상장 상품·환율 ETF 40종 | ch06_daily_reset.py, ch06_keys.py, ch06_site_etf.py |
| `ch07/` | 7장 금속: 금, 은, 백금, 산업금속 | ch07_month_avg.py, ch07_screen_vol.py, ch07_wb_episodes.py |
| `ch08/` | 8장 에너지: 원유, 천연가스, 연료, 탄소 | ch08_big_days.py, ch08_eia_calendar.py, ch08_hh_share.py |
| `ch09/` | 9장 곡물: 느리고 매끈하지만 위험하다 | ch09_menu_rule.py, ch09_nass_check.py, ch09_survey_avg.py |
| `ch10/` | 10장 달러와 통화: 가격인가, 비율인가 | ch10_h10_check.py, ch10_invert.py, ch10_universe_diff.py |
| `ch11/` | 11장 함께 움직임: 분산, 위기, 국면 | ch11_corr_blocks.py, ch11_crash_check.py, ch11_regime_runs.py |
| `ch12/` | 12장 달러와 원자재를 함께 보기: 한국 투자자의 환 노출 | ch12_dollar_months.py, ch12_hedge_breakeven.py, ch12_hedge_kr.py |
| `ch13/` | 13장 슬롯: 원자재가 포트폴리오에 들어오는 방식 | ch13_risk_contrib.py, ch13_slot_caps.py, ch13_slots_together.py |
| `ch14/` | 14장 슬롯 크기 정하기: 손실 한도, 변동성 목표, 비용 | ch14_cost_turnover.py, ch14_slot_cap.py, ch14_voltarget_check.py |
| `ch15/` | 15장 리밸런싱, 나눠 넣기, 기준선: 아무것도 하지 않는 것과 비교하기 | ch15_dca_windows.py, ch15_rebalance.py, ch15_risk_share.py |
| `ch16/` | 16장 네 가지 투자 성향: 처방이 아니라 가설 | ch16_h3_synth.py, ch16_regime_corr.py, ch16_underwater.py |
| `ch17/` | 17장 실무: 계좌와 보수, 세금 자리표시, 점검 일정, 여섯 단계 | ch17_fee_calendar.py, ch17_josa_check.py, ch17_routine_screens.py |
| `ch18/` | 18장 사전 등록 연구: 설계 공개 | ch18_holm_check.py, ch18_registry_check.py, ch18_target_recalc.py |
| `ch19/` | 19장 이 책이 알려 줄 수 없는 것, 그리고 최신으로 유지하는 법 | ch19_asof_age.py, ch19_i18n_check.py, ch19_manifest_diff.py |

각 장 폴더의 `out/`에 스크립트별 실행 출력이 있습니다.

## 실행

환경: Python 3.10 이상, numpy, pandas 2.2 이상. Node.js(저자 환경 v24)는 화면 엔진을 부르는 스크립트(ch05_volcone_node.py, ch13_risk_contrib.py, ch15_rebalance.py, ch18_holm_check.py)에만 필요합니다.

```
pip install -r requirements.txt
python -B ch01/ch01_try.py
```

- 사이트 소스를 읽는 스크립트는 환경변수 `AIPORT_ROOT`(사이트 소스 루트: `app/`, `engine/`, `pipeline/`, `data/`, `sealed/`를 가진 폴더)가 있어야 돕니다. 이 저장소에는 사이트 소스가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2로 끝납니다. 이때는 `out/`의 출력을 읽으십시오.
- `ch19/ch19_manifest_diff.py`는 빌드가 만든 배포 묶음 폴더를 가리키는 `AIPORT_BUILT`도 받습니다(없으면 비교를 건너뜁니다).
- 이름에 `_synth`가 붙었거나 환경변수를 요구하지 않는 스크립트는 합성 자료로 돌고, 그 숫자는 실제 성과가 아닙니다.
- `out/`의 파일은 저자의 환경에서 실제로 돌려 얻은 출력입니다. 스크립트는 읽는 폴더에 쓰지 않으므로 `python -B`로 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
