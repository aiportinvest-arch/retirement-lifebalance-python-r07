"""사이트의 직업 자료 두 파일을 읽어 화면의 숫자를 다시 만든다. 요약값만 찍는다."""
import json, os, statistics, sys
from collections import Counter
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch06/out/ 출력을 읽는다")
    sys.exit(2)

data = Path(root) / "site" / "data"
ilo = json.loads((data / "occ_ilo.json").read_text(encoding="utf-8"))["occ"]
onet = json.loads((data / "occ_onet.json").read_text(encoding="utf-8"))["occ"]

me = next(o for o in ilo if o["c"] == "2413")
scores = sorted(o["m"] for o in ilo)
now = [t[2] for t in me["k"]]
print("ILO 직업 %d, 업무 %d" % (len(ilo), sum(len(o["k"]) for o in ilo)))
print("%s: 점수 %.2f (2023 판 %.2f), 업무 %d개" % (me["t"], me["m"], me["m23"], len(now)))
print("업무 점수 %.3f ~ %.3f, 0.5 이상 %d개" % (min(now), max(now), sum(s >= 0.5 for s in now)))
print("분위 %.1f%%" % (100 * sum(s < me["m"] for s in scores) / len(scores)))
print("분위값", "  ".join("%d%% %.2f" % (p, scores[int(p / 100 * (len(scores) - 1))]) for p in (10, 25, 50, 75, 90)))
rest = sorted(now, reverse=True)[1:]
print("가장 높은 업무를 뺀 평균 %.2f" % (sum(rest) / len(rest)))
gaps = [abs(o["m"] - sum(t[2] for t in o["k"]) / len(o["k"])) for o in ilo]
print("직업 점수와 업무 평균의 차이: 최대 %.3f, 0.006 넘는 직업 %d" % (max(gaps), sum(g > 0.006 for g in gaps)))
spread = [max(t[2] for t in o["k"]) - min(t[2] for t in o["k"]) for o in ilo]
print("직업 안 업무 점수 폭의 가운데값 %.2f, 0.3 이상인 직업 %d" % (statistics.median(spread), sum(s >= 0.3 for s in spread)))
print("갈래:", ", ".join("%s %d" % kv for kv in sorted(Counter(o["g"] for o in ilo).items())))

fa = next(o for o in onet if o["c"] == "13-2051.00")
has = [t for t in fa["k"] if t[2] is not None]
screen = sum(t[1] * t[2] for t in has) / sum(t[1] for t in has)
print("O*NET 직업 %d, 덮는 비율 가운데값 %.1f%%" % (len(onet), 100 * statistics.median(o["cov"] for o in onet)))
print("%s: 덮는 비율 %.1f%%, 자료 있는 업무 %d/%d" % (fa["t"], 100 * fa["cov"], len(has), len(fa["k"])))
print("실린 업무로 낸 자동화 %.1f%%, 파일에 저장된 전체 업무 값 %.1f%%" % (100 * screen, 100 * fa["a"]))
print("중요도가 모두 3.0 인 직업 %d" % sum(all(t[1] == 3 for t in o["k"]) for o in onet))
print("실린 업무에 사용 기록이 하나도 없는 직업 %d" % sum(all(t[2] is None for t in o["k"]) for o in onet))
both, gap = 0, 0
for o in onet:
    k = [t for t in o["k"] if t[2] is not None]
    if o["a"] is None or not k:
        continue
    both += 1
    gap += abs(sum(t[1] * t[2] for t in k) / sum(t[1] for t in k) - o["a"]) > 0.1
print("두 값이 10%%p 넘게 다른 직업 %d / %d" % (gap, both))
