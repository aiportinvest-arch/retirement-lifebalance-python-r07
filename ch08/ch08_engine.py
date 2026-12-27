"""사이트 엔진의 breakEven 을 node 로 불러 J04 화면 숫자를 확인한다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch08/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(os.environ["AIPORT_ROOT"]).resolve().as_posix()

JS = """
const R=process.argv[1]; global.window=global;
const E=window.LBE=require(R+'/site/assets/lb-engine.js'); require(R+'/site/assets/lb-model.js');
const P=window.LBM.params({}, require(R+'/site/data/lb_life.json'));
const b={q:P.q,x:P.x,R:P.R,y0:P.income,g:P.g,r:P.r,e:P.e};
const hc=o=>E.humanCapital(Object.assign({},b,o)).pv;
const rows=[0.1,0.2,0.3,0.4].map(t=>Object.assign({t},E.breakEven(b,t)));
console.log(JSON.stringify({base:hc({}),rows,both:1-hc({g:b.g-0.01,e:b.e-0.01})/hc({}),
  g1:1-hc({g:b.g-0.01})/hc({}),e1:1-hc({e:b.e-0.01})/hc({}),g:b.g,e:b.e,x:b.x,R:b.R}));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, root], capture_output=True, text=True, check=True)
d = json.loads(out.stdout)
print("처음 값: %d세, %d세 은퇴, 성장률 %.1f%%, 지속 확률 %.1f%%" % (d["x"], d["R"], d["g"] * 100, d["e"] * 100))
print("인적자본 %.2f억원" % (d["base"] / 1e4))
print("감소  금액      성장률 하락  그때 성장률  지속 확률")
for r in d["rows"]:
    dg = "없음" if r["dg"] is None else "%.2f%%p" % (r["dg"] * 100)
    g = "-" if r["dg"] is None else "%.2f%%" % ((d["g"] - r["dg"]) * 100)
    e = "없음" if r["e"] is None else "%.2f%%" % (r["e"] * 100)
    print("%3d%%  %.2f억원  %8s  %8s  %8s" % (r["t"] * 100, (r["base"] - r["goal"]) / 1e4, dg, g, e))
print("성장률만 1%%p 하락: %.1f%% 감소" % (d["g1"] * 100))
print("지속 확률만 1%%p 하락: %.1f%% 감소" % (d["e1"] * 100))
print("둘이 함께: %.1f%% 감소" % (d["both"] * 100))
screen = {"dg10": 0.83, "e10": 98.68, "dg20": 1.79, "e20": 97.74}
got = {"dg10": d["rows"][0]["dg"] * 100, "e10": d["rows"][0]["e"] * 100,
       "dg20": d["rows"][1]["dg"] * 100, "e20": d["rows"][1]["e"] * 100}
print("화면 값과 일치", all(abs(got[k] - v) < 0.005 for k, v in screen.items()))
