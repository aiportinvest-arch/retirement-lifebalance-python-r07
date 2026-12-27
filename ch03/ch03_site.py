"""사이트의 pensionAsset 과 spendLiability 를 node 로 불러 B03·B04 화면 값을 다시 만든다."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch03/out/ 출력을 읽는다")
    sys.exit(2)

JS = r"""
const fs=require("fs"),vm=require("vm"),path=require("path"),D=process.argv[1];
const w={__LANG:"ko",Intl,Math}; w.window=w; vm.createContext(w);
for(const f of ["lb-engine.js","lb-model.js"])
  vm.runInContext(fs.readFileSync(path.join(D,"site","assets",f),"utf8"),w);
const LIFE=JSON.parse(fs.readFileSync(path.join(D,"site","data","lb_life.json"),"utf8"));
const P=w.LBM.params({},LIFE), E=w.LBE;
const pa=o=>E.pensionAsset(Object.assign({q:P.q,x:P.x,s:P.s,monthly:P.pension,r:P.r},o||{}));
const sl=o=>E.spendLiability(Object.assign({q:P.q,x:P.x,annual:P.spend,retRatio:P.retRatio,
  R:P.R,r:P.r,qs:P.qs,xs:P.xs},o||{}));
const c=sl();
console.log(JSON.stringify({pa:pa().pv, reach:E.surv(P.q,P.x,P.s-P.x), cut:pa({cut:0.2}).pv,
  up:pa({r:P.r+0.01}).pv, start:[60,62,65,67,70].map(s=>[s,pa({s}).pv]),
  L:c.pv, dur:c.duration, before:c.rows.filter(z=>z.age<=P.R).reduce((s,z)=>s+z.v,0),
  nospouse:sl({qs:null}).pv, k4:sl({qs:null,annual:P.spend*E.SINGLE_RATIO}).pv,
  rates:[0,0.005,0.015,0.025,0.035].map(r=>[r,sl({r}).pv]), spend:P.spend}));
"""
node = os.environ.get("NODE", "node")
d = json.loads(subprocess.run([node, "-e", JS, str(Path(root))], capture_output=True,
                              text=True, encoding="utf-8", check=True).stdout)

def eok(v):
    return "%.2f억원" % (v / 10000) if abs(v) >= 10000 else "{:,.0f}만원".format(v)

pa, L = d["pa"], d["L"]
print("공적연금 %s  월액 100만원의 %.0f개월분  개시까지 살 확률 %.0f%%" % (eok(pa), pa / 100, 100 * d["reach"]))
print("20%% 감액 %s  할인율 +1%%p %s" % (eok(d["cut"] - pa), eok(d["up"] - pa)))
print("개시 나이:", "  ".join("%d세 %s" % (s, eok(v)) for s, v in d["start"]))
print("필수지출 부채 %s  듀레이션 %.1f년  연지출의 %.1f배" % (eok(L), d["dur"], L / d["spend"]))
after = L - d["before"]
print("은퇴 전 몫 %.1f%%  은퇴 뒤 몫 %s" % (100 * d["before"] / L, eok(after)))
print("연금/부채 %.1f%%  연금/은퇴 뒤 몫 %.1f%%  남는 부채 %s" % (100 * pa / L, 100 * pa / after, eok(L - pa)))
print("배우자 없음(지출 그대로) %s  차이 %s" % (eok(d["nospouse"]), eok(L - d["nospouse"])))
print("화면 B04 넷째 칸: 부부 %s - 한 사람 %s = %s" % (eok(L), eok(d["k4"]), eok(L - d["k4"])))
print("할인율별 부채:", "  ".join("%.1f%% %s" % (100 * r, eok(v)) for r, v in d["rates"]))
