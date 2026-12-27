"""업무 설명의 낱말로 비슷한 직업을 찾는 식을 가상 직업으로 다시 쓰고, 실제 자료의 한 직업을 읽는다."""
import collections
import json
import math
import os
import re
import sys
from pathlib import Path

# 가상 직업: (중요도, 업무 설명)
jobs = {
    "가상 분석가": [(4.5, "analyze financial data and prepare reports"), (3.0, "forecast market trends")],
    "가상 위험담당": [(4.0, "analyze risk data and prepare reports"), (3.5, "model market risk")],
    "가상 상담사": [(4.0, "advise clients on financial plans"), (3.0, "prepare reports")],
    "가상 요리사": [(4.5, "prepare meals and clean kitchen"), (2.0, "order food supplies")],
}
STOP = {"and", "the", "for", "with"}
tf = {}
for name, tasks in jobs.items():
    c = collections.Counter()
    for w, text in tasks:
        for word in re.findall(r"[a-z]{3,}", text):
            if word not in STOP:
                c[word] += w
    tf[name] = c
df = collections.Counter(word for c in tf.values() for word in c)
vec = {}
for name, c in tf.items():
    x = {w: (1 + math.log(n)) * math.log(len(tf) / df[w]) for w, n in c.items()}
    z = math.sqrt(sum(v * v for v in x.values())) or 1
    vec[name] = {w: v / z for w, v in x.items()}
me = "가상 분석가"
print("'prepare' 의 가중값:", round(vec[me].get("prepare", 0), 3), "(네 직업 모두에 있는 낱말)")
for other in jobs:
    if other != me:
        print("  %s: 유사도 %.3f" % (other, sum(v * vec[other].get(w, 0) for w, v in vec[me].items())))

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 출력을 읽는다")
    sys.exit(2)
occ = json.loads((Path(os.environ["AIPORT_ROOT"]) / "site" / "data" / "occ_onet.json").read_text(encoding="utf-8"))["occ"]
o = next(x for x in occ if x["c"] == "13-2051.00")
print("\n%s %s" % (o["c"], o["t"]))
print("  자료 포괄 %.1f%%, 자동화 %.1f%%" % (o["cov"] * 100, o["a"] * 100))
print("  실린 업무의 중요도 값 종류:", sorted({k[1] for k in o["k"]}))
for i, s in o["n"]:
    n = occ[i]
    print("  %.3f  자동화 %.1f%%  포괄 %.1f%%  %s" % (s, n["a"] * 100, n["cov"] * 100, n["t"]))
back = sum(1 for i, x in enumerate(occ) for j, _ in x["n"] if i in [k for k, _ in occ[j]["n"]])
print("\n직업 %d개, 자동화 값이 없는 직업 %d개" % (len(occ), sum(x["a"] is None for x in occ)))
print("  자료 포괄 20%% 미만인 직업 %d개" % sum(x["cov"] < 0.2 for x in occ))
print("  서로를 여섯 후보에 넣은 연결 %.0f%%" % (back / sum(len(x["n"]) for x in occ) * 100))
