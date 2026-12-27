"""사이트 엔진을 node 로 불러 처음 값 가구의 표를 읽고, 파이썬에서 합계를 다시 맞춘다."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch01/out/ 출력을 읽는다")
    sys.exit(2)

JS = r"""
const fs=require("fs"),vm=require("vm"),path=require("path"),D=process.argv[1];
const w={__LANG:"ko",Intl,Math}; w.window=w; vm.createContext(w);
for(const f of ["lb-engine.js","lb-model.js"])
  vm.runInContext(fs.readFileSync(path.join(D,"site","assets",f),"utf8"),w);
const LIFE=JSON.parse(fs.readFileSync(path.join(D,"site","data","lb_life.json"),"utf8"));
const P=w.LBM.params({},LIFE), E=w.LBE;
const at=o=>E.balance(Object.assign({},P,o||{}));
console.log(JSON.stringify({base:at(), row0:E.agePath(P,100)[0].bs,
  rUp:at({r:P.r+0.01}), rDn:at({r:P.r-0.01}), eDn:at({e:P.e-0.01}),
  sp:at({spend:3200})}));
"""
node = os.environ.get("NODE", "node")
out = subprocess.run([node, "-e", JS, str(Path(root))], capture_output=True,
                     text=True, encoding="utf-8", check=True).stdout
d = json.loads(out)

def eok(v):
    return "%.2f억원" % (v / 10000) if abs(v) >= 10000 else "%.0f만원" % v

b = d["base"]
a, l = b["assets"], b["liab"]
for key, val in list(a.items()) + list(l.items()):
    print("%-6s %s" % (key, eok(val)))
nw = sum(a.values()) - sum(l.values())
print("자산 합 %s  부채 합 %s  순자산 %s" % (eok(sum(a.values())), eok(sum(l.values())), eok(nw)))
print("파이썬 합계와 엔진 nw 의 차이 %.6f" % abs(nw - b["nw"]))
print("경로 첫 줄과 balance 의 차이 %.6f" % abs(d["row0"]["nw"] - b["nw"]))
print("인적자본 비중 %.1f%%" % (100 * a["hc"] / sum(a.values())))
print("가계부식 순자산 %s" % eok(a["fa"] + a["ra"] + a["h"] - l["debt"]))
for label, key in (("할인율 +1%p", "rUp"), ("할인율 -1%p", "rDn"),
                   ("소득지속 -1%p", "eDn"), ("필수지출 3,200만원", "sp")):
    o = d[key]
    parts = " ".join("%s %+.0f" % (k, o["assets"][k] - a[k]) for k in ("hc", "pa"))
    print("%s: 순자산 %+.0f (%s spend %+.0f)" % (label, o["nw"] - b["nw"], parts,
                                                  o["liab"]["spend"] - l["spend"]))
