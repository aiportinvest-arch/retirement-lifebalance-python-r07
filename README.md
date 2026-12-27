# 생애 대차대조표, 증거만큼만 적어라 — 파이썬 코드판 (퇴직연금 시리즈 7권)의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 평생의 자산과 부채를 한 장에 적는다 | ch01_hand.py, ch01_site.py |
| `ch02/` | 2장 가장 큰 자산은 앞으로 벌 소득이다 | ch02_decomp.py, ch02_site.py |
| `ch03/` | 3장 연금도 자산이고, 꼭 쓸 돈은 부채다 | ch03_hand.py, ch03_site.py |
| `ch04/` | 4장 할인율이 바뀌면 표가 바뀐다 | ch04_hand.py, ch04_site.py |
| `ch05/` | 5장 나이가 들며 사람이 돈으로 바뀐다 | ch05_hand.py, ch05_site.py |
| `ch06/` | 6장 직업이 아니라 업무를 본다 | ch06_data.py, ch06_hand.py |
| `ch07/` | 7장 같은 지수도 판마다 답이 다르다: 노출은 실직 확률이 아니다 | ch07_data.py, ch07_rank.py |
| `ch08/` | 8장 노출의 손익분기: 인적자본이 줄려면 | ch08_bisect.py, ch08_engine.py |
| `ch09/` | 9장 공백을 버티는 돈 | ch09_quantile.py, ch09_screen.py |
| `ch10/` | 10장 다시 배우기와 옮겨 가기 | ch10_engine.py, ch10_similar.py |
| `ch11/` | 11장 내 소득은 채권인가 주식인가 | ch11_engine.py, ch11_split.py |
| `ch12/` | 12장 몇 살까지, 몇 년을 건강하게 | ch12_life.py, ch12_survival.py |
| `ch13/` | 13장 의료비 곡선과 의료비 물가 | ch13_curve.py, ch13_site.py |
| `ch14/` | 14장 간병의 확률과 비용: 자료가 없는 곳의 가정 | ch14_care.py, ch14_site.py |
| `ch15/` | 15장 공적연금이 줄어든다면 | ch15_cut.py, ch15_site.py |
| `ch16/` | 16장 가족이 돌볼 때의 숨은 비용 | ch16_family.py, ch16_site.py |
| `ch17/` | 17장 내가 없을 때와 일하지 못할 때 | ch17_need.py, ch17_site.py |
| `ch18/` | 18장 보장 필요액은 나이와 함께 줄어든다 | ch18_path.py, ch18_site.py |
| `ch19/` | 19장 종신연금과 간병보험을 공정가로 읽기 | ch19_fair.py, ch19_screen.py |
| `ch20/` | 20장 보장과 배분은 한 문제다 | ch20_paths.py, ch20_screen.py |
| `ch21/` | 21장 총자산 기준으로 위험을 센다 | ch21_screen.py, ch21_weight.py |
| `ch22/` | 22장 꼭 쓸 돈에 맞춘 바닥 | ch22_floor.py, ch22_screen.py |
| `ch23/` | 23장 모든 위험을 한 경로에: 생애 몬테카를로 | ch23_paired.py, ch23_screen.py |
| `ch24/` | 24장 필수지출 위에 얹는 재량 소비 | ch24_flat.py, ch24_screen.py |
| `ch25/` | 25장 무엇이 가장 흔드는가, 한꺼번에 오면 | ch25_site.py, ch25_tornado.py |
| `ch26/` | 26장 이미 답한 질문들 | ch26_order.py, ch26_site.py |
| `ch27/` | 27장 해마다 하는 점검: 가정 위에 세운 문턱만 색으로 | ch27_light.py, ch27_site.py |
| `ch28/` | 28장 근거·검증·데이터와 이 책의 한계 | ch28_hand.py, ch28_tests.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상(표준 라이브러리만 사용). 일부 스크립트는 Node.js(저자 환경 v24)도 씁니다(`node` 가 PATH 에 있거나 `NODE` 환경변수로 지정).

```
python -B ch01/ch01_hand.py
```

- 가상 자료를 쓰는 스크립트는 다른 자료 없이 돕니다.
- 사이트 자료를 읽는 스크립트는 환경변수 `AIPORT_ROOT`(사이트 소스 루트: `site/`, `test/`, `src/` 를 가진 폴더)를 지정해야 돕니다. 이 저장소에는 사이트 소스와 수집 자료가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B` 로 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
