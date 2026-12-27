"""사이트의 humanCapital 을 node 로 불러 분해, 민감도, 나이 곡선의 정점을 확인한다."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch02/out/ 출력을 읽는다")
    sys.exit(2)

JS = r"""
const fs=require("fs"),vm=require("vm"),path=require("path"),D=process.argv[1];
const w={__LANG:"ko",Intl,Math}; w.window=w; vm.createContext(w);
for(const f of ["lb-engine.js","lb-model.js"])
  vm.runInContext(fs.readFileSync(path.join(D,"site","assets",f),"utf8"),w);
const LIFE=JSON.parse(fs.readFileSync(path.join(D,"site","data","lb_life.json"),"utf8"));
const P=w.LBM.params({},LIFE), E=w.LBE, none=new Array(111).fill(0);
const base={q:P.q,x:P.x,R:P.R,y0:P.income,g:P.g,r:P.r,e:P.e};
const hc=o=>E.humanCapital(Object.assign({},base,o||{})).pv;
const inc=a=>P.income*Math.pow(1+P.g,a-P.x)*E.ageCurve(a)/E.ageCurve(P.x);
const peak=()=>{let b=20; for(let a=21;a<=70;a++) if(E.ageCurve(a)>E.ageCurve(b)) b=a; return b;};
const out={income:P.income, n:P.R-P.x, inc45:inc(45),
  steps:[hc({q:none,e:1,r:0}), hc({e:1,r:0}), hc({r:0}), hc()],
  moves:[hc({e:P.e-0.01}), hc({g:P.g-0.01}), hc({r:P.r+0.01})],
  e98:hc({e:0.98}), both:hc({r:P.r+0.01,rh:0.01}), late:hc({R:P.R+2}), peakKR:peak()};
E.setAgePoints(null); out.peakQuad=peak(); out.quad=hc(); console.log(JSON.stringify(out));
"""
node = os.environ.get("NODE", "node")
d = json.loads(subprocess.run([node, "-e", JS, str(Path(root))], capture_output=True,
                              text=True, encoding="utf-8", check=True).stdout)

def eok(v):
    return "%.2f억원" % (v / 10000) if abs(v) >= 10000 else "{:,.0f}만원".format(v)

gross, alive, keep, base = d["steps"]
print("연소득 x %d년 %s  성장·곡선 단순 합 %s" % (d["n"], eok(d["income"] * d["n"]), eok(gross)))
print("생존 %s  소득지속 %s  할인 %s" % (eok(gross - alive), eok(alive - keep), eok(keep - base)))
print("인적자본 %s  연소득의 %.1f배  45세 소득 %s" % (eok(base), base / d["income"], eok(d["inc45"])))
for name, v in zip(("소득지속 -1%p", "성장률 -1%p", "할인율 +1%p"), d["moves"]):
    print("%s: %s" % (name, eok(v - base)))
print("소득지속 98%% %s  r 과 rh 각 +1%%p %s" % (eok(d["e98"]), eok(d["both"])))
print("은퇴 2년 늦춤 %s 증가" % eok(d["late"] - base))
print("곡선 정점: 한국 점 %d세, 2차 가정 곡선 %d세" % (d["peakKR"], d["peakQuad"]))
print("2차 가정 곡선으로 계산한 인적자본 %s (%s 차이)" % (eok(d["quad"]), eok(d["quad"] - base)))
