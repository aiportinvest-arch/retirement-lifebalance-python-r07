"""사이트의 ILO 자료(site/data/occ_ilo.json)를 읽어 J03 화면의 숫자를 다시 만든다."""
import json
import math
import os
import statistics
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch07/out/ 출력을 읽는다")
    sys.exit(2)
occ = json.loads((Path(os.environ["AIPORT_ROOT"]) / "site" / "data" / "occ_ilo.json").read_text(encoding="utf-8"))["occ"]


def rank(v):
    return [1 + sum(y > x for y in v) + (sum(y == x for y in v) - 1) / 2 for x in v]


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    n = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx, dy = sum((a - mx) ** 2 for a in x), sum((b - my) ** 2 for b in y)
    return n / math.sqrt(dx * dy) if dx and dy else 0.0


def pairs(o):
    return [(k[1], k[2]) for k in o["k"] if k[1] is not None and k[2] is not None]


def report(code):
    o = next(x for x in occ if x["c"] == code)
    a, b = zip(*pairs(o))
    print("%s %s: 업무 %d개" % (o["c"], o["t"], len(a)))
    print("  순위 상관 %.2f, 점수 상관 %.2f" % (pearson(rank(a), rank(b)), pearson(a, b)))
    print("  평균 %.4f -> %.4f (직업 점수 %.2f -> %.2f)" % (sum(a) / len(a), sum(b) / len(b), o["m23"], o["m"]))
    print("  0.2 이상 %d개, 반올림 뒤 %d개" % (sum(abs(y - x) >= 0.2 for x, y in pairs(o)),
                                        sum(round(abs(y - x), 9) >= 0.2 for x, y in pairs(o))))


report("2413")
report("2212")
al = [p for o in occ for p in pairs(o)]
print("\n전체 직업 %d개, 두 판이 모두 있는 업무 %d개" % (len(occ), len(al)))
for label, key in (("그대로", lambda d: d >= 0.2), ("반올림 뒤", lambda d: round(d, 9) >= 0.2)):
    n = sum(key(abs(y - x)) for x, y in al)
    print("  0.2 이상(%s) %d개 = %.1f%%" % (label, n, n / len(al) * 100))
m23, m25 = [o["m23"] for o in occ], [o["m"] for o in occ]
print("  직업 평균 점수의 순위 상관 %.2f, 점수 상관 %.2f" % (pearson(rank(m23), rank(m25)), pearson(m23, m25)))
inner = []
for o in occ:
    p = pairs(o)
    if len(p) > 2:
        inner.append(pearson(rank([x for x, _ in p]), rank([y for _, y in p])))
print("  직업 안 업무 순위 상관(업무 3개 이상 %d개 직업): 중앙값 %.2f" % (len(inner), statistics.median(inner)))
print("  음수인 직업 %d개, -0.41 이하인 직업 %d개" % (sum(c < 0 for c in inner), sum(c <= -0.41 for c in inner)))
