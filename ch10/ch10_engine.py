"""엔진의 인적자본 행(rows)을 node 로 받아 J07 화면의 값을 다시 만든다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(os.environ["AIPORT_ROOT"]).resolve().as_posix()

JS = """
const R=process.argv[1]; global.window=global;
const E=window.LBE=require(R+'/site/assets/lb-engine.js'); require(R+'/site/assets/lb-model.js');
const M=window.LBM, P0=M.params({}, require(R+'/site/data/lb_life.json')), out={};
for (const age of [35,40,45,50,55]) { const P=M.atAge(P0,age);
  const y0=P0.income*Math.pow(1+P0.g,age-P0.x)*E.ageCurve(age)/E.ageCurve(P0.x);
  out[age]=E.humanCapital({q:P.q,x:age,R:P.R,y0,g:P.g,r:P.r,e:P.e}).rows.map(r=>[r.age,r.v]); }
console.log(JSON.stringify({rows:out, r:P0.r, cost:Math.round(M.CC.ko.d.income*0.4)}));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, root], capture_output=True, text=True, check=True)
d = json.loads(out.stdout)


def run(age, up=0.10, length=1, lost=0.6):
    cum, gain, paid, be = 0.0, 0.0, 0.0, None
    for t, (a, v) in enumerate(d["rows"][str(age)], 1):
        if t <= length:
            f = -(d["cost"] / length / (1 + d["r"]) ** t + v * lost)
            paid -= f
        else:
            f = v * up
            gain += f
        cum += f
        if be is None and t > length and cum >= 0:
            be = a
    return gain - paid, gain, paid, be


c = run(35)
print("비용 %d만원. 35세: 순현재가치 %.0f, 이득 %.0f, 비용+공백 %.0f, 손익분기 %s" % (d["cost"], *c))
print("시작 나이별:", ", ".join("%d세 %.1f" % (a, run(a)[0]) for a in (35, 40, 45, 50, 55)))
print("소득 변화별:", ", ".join("%d%% %.0f" % (u, run(35, u / 100)[0]) for u in (0, 5, 10, 20, 30)))
for n in (1, 2, 3):
    r = run(35, length=n)
    print("과정 %d년: 순현재가치 %.1f, 손익분기 %s, 본전 소득 변화 %.1f%%" % (n, r[0], r[3], r[2] / run(35, 1.0, n)[1] * 100))
print("과정 3년, 줄어드는 소득 30%%: 순현재가치 %.0f" % run(35, length=3, lost=0.3)[0])
screen = {35: 6995, 40: 5030, 45: 2580, 50: 70.8, 55: -2626}
print("화면 시작 나이 표와 일치", all(abs(run(a)[0] - v) < 0.6 for a, v in screen.items()))
