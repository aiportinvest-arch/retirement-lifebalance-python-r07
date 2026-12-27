"""엔진의 대차대조표와 riskWeight 를 node 로 불러 J09, A01 화면 값을 확인한다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(os.environ["AIPORT_ROOT"]).resolve().as_posix()

JS = """
const R=process.argv[1]; global.window=global;
const E=window.LBE=require(R+'/site/assets/lb-engine.js'); require(R+'/site/assets/lb-model.js');
const P=window.LBM.params({}, require(R+'/site/data/lb_life.json')), path=E.agePath(P,100);
const rows=[35,45,55,62].map(a=>{const b=path[a-P.x].bs; return {a,hc:b.assets.hc,fa:b.assets.fa,nw:b.nw};});
const w=[4,6].map(gamma=>rows.map(x=>E.riskWeight({mu:0.05,r:P.r,gamma,sigma:0.17,W:x.fa+x.hc,beta:0.1,hc:x.hc,fa:x.fa})));
console.log(JSON.stringify({rows,w,r:P.r}));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, root], capture_output=True, text=True, check=True)
d = json.loads(out.stdout)
s = d["rows"][0]
hc, fa = s["hc"], s["fa"]
for beta in (0.0, 0.1, 0.2, 0.35):
    print("β %2.0f%%: 주식 성분 %6.0f  채권 성분 %6.0f  금융자산의 %.1f배" % (beta * 100, beta * hc, (1 - beta) * hc, beta * hc / fa))
for gamma, ws in zip((4, 6), d["w"]):
    k = ws[0]["k"]
    for name, W in (("금융+인적", fa + hc), ("잉여", s["nw"])):
        print("γ %d %s: W %.2f억원, 구간 %.1f%% ~ %.1f%%" % (gamma, name, W / 1e4, (k * W - fa) / hc * 100, k * W / hc * 100))
print("\nβ 10%, γ 4 일 때 나이별(금융+인적 기준)")
print("나이  인적자본   금융자산  자르기 전  비중  구간 폭")
for r, w in zip(d["rows"], d["w"][0]):
    width = "%.0f%%p" % (r["fa"] / r["hc"] * 100) if r["hc"] > 0 else "-"
    print("%3d  %8.0f  %8.0f  %7.0f%%  %4.0f%%  %7s" % (r["a"], r["hc"], r["fa"], w["raw"] * 100, w["w"] * 100, width))
