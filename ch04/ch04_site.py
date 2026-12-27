"""화면 B05 의 계산 순서를 node 에서 사이트 balance 로 따라간다."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch04/out/ 출력을 읽는다")
    sys.exit(2)

JS = r"""
const fs=require("fs"),vm=require("vm"),path=require("path"),D=process.argv[1];
const w={__LANG:"ko",Intl,Math}; w.window=w; vm.createContext(w);
for(const f of ["lb-engine.js","lb-model.js"])
  vm.runInContext(fs.readFileSync(path.join(D,"site","assets",f),"utf8"),w);
const LIFE=JSON.parse(fs.readFileSync(path.join(D,"site","data","lb_life.json"),"utf8"));
const P=w.LBM.params({},LIFE), E=w.LBE, h=0.0001;
const at=r=>E.balance(Object.assign({},P,{r}));
const pick=b=>({hc:b.assets.hc,pa:b.assets.pa,spend:b.liab.spend,debt:b.liab.debt,nw:b.nw});
const shifts=[-1.5,-1,-0.5,0,0.5,1,1.5];
console.log(JSON.stringify({b:pick(at(P.r)),up:pick(at(P.r+h)),dn:pick(at(P.r-h)),h,
  shifts:shifts.map(s=>[s,pick(at(P.r+s/100))])}));
"""
node = os.environ.get("NODE", "node")
d = json.loads(subprocess.run([node, "-e", JS, str(Path(root))], capture_output=True,
                              text=True, encoding="utf-8", check=True).stdout)

def eok(v):
    if abs(v) >= 10000:
        return "%.2f억원" % (v / 10000)
    return "{:,.0f}만원".format(v) if abs(v) >= 100 else "%.1f만원" % v

b, DD = d["b"], 3.0
dur = {k: -(d["up"][k] - d["dn"][k]) / (2 * d["h"]) / b[k] for k in ("hc", "pa", "spend")}
dur["debt"] = DD
sign = {"hc": 1, "pa": 1, "spend": -1, "debt": -1}
print("듀레이션", "  ".join("%s %.1f" % (k, v) for k, v in dur.items()))
print("듀레이션 x 값", "  ".join("%s %.0f" % (k, dur[k] * b[k] / 10000) for k in dur), "(억원·년)")

def change(n, shift, dd):
    return (n["hc"] - b["hc"]) + (n["pa"] - b["pa"]) - (n["spend"] - b["spend"]) + dd * b["debt"] * shift

print("이동   어림        다시 계산(대출 3년)  대출 0년     순자산")
for s, n in d["shifts"]:
    shift = s / 100
    approx = -sum(sign[k] * dur[k] * b[k] * shift for k in dur) + 0.0
    full = change(n, shift, DD)
    print("%+.1f%%p  %-10s  %-10s  %-10s  %s" % (s, eok(approx), eok(full), eok(change(n, shift, 0)), eok(b["nw"] + full)))
