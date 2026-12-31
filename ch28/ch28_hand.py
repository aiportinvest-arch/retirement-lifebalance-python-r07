# 시험에 적힌 손계산 값을 시험 코드를 보지 않는 식으로 다시 낸다. 생명표는 요약값만 읽는다.
import json, os, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch28/out/ 출력을 읽는다")
    sys.exit(2)

def check(name, got, want, tol=1e-6):
    assert abs(got - want) <= tol, (name, got, want)
    print("  %-22s %11.6f (기대 %.9g)" % (name, got, want))

print("손계산")
check("인적자본 r=5% 3년", sum(100 / 1.05 ** t for t in (1, 2, 3)), 272.3248029370478)
check("생존 0.9 × 고용 0.99", 100 * 0.9 * 0.99, 89.1)
check("임금 성장 10% 2년", sum(100 * 1.1 ** t for t in (1, 2)), 231)
check("공적연금 2년", sum(12 * 10 for t in (2, 3)), 240)
check("공적연금 25% 감액", 240 * 0.75, 180)
check("부부 필수지출 1년", 100 * (0.9 * 1 + 0.67 * (0.1 * 1 + 0.9 * 0)), 96.7)
check("간병 확정 2년", sum(12 * 10 for t in (2, 3)), 240)
check("사망 보장 필요액", 100 * 0.67 * 2 + 50 * 2 + 30 - 40, 224)
k = (0.06 - 0.01) / (4 * 0.2 ** 2)
check("위험 비중 k", k, 0.3125)
check("위험 비중 w", (k * 1000 - 0.2 * 500) / 400, 0.53125)

q = json.loads((Path(root) / "site" / "data" / "lb_life.json").read_text(encoding="utf-8"))["q"]

def e65(rates):                      # 65세 기대여명(해 가운데 사망 가정 0.5)
    alive, years = 1.0, 0.5
    for a in range(65, len(rates)):
        alive *= 1 - rates[a]
        years += alive
    return years

print("65세 기대여명(년)")
for code, label in (("ko", "한국"), ("en", "미국"), ("es", "멕시코")):
    print("  %-4s 남 %.2f  여 %.2f" % (label, e65(q[code]["m"]), e65(q[code]["f"])))
check("미국 남 e65와 원천 18.12의 차", e65(q["en"]["m"]) - 18.12, 0, 0.15)
check("미국 여 e65와 원천 20.66의 차", e65(q["en"]["f"]) - 20.66, 0, 0.15)
