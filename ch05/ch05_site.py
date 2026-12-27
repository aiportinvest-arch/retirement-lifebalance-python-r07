"""사이트의 agePath 를 node 로 불러 전환 나이와 나이별 칸을 확인한다."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch05/out/ 출력을 읽는다")
    sys.exit(2)

JS = r"""
const fs=require("fs"),vm=require("vm"),path=require("path"),D=process.argv[1];
const w={__LANG:"ko",Intl,Math}; w.window=w; vm.createContext(w);
for(const f of ["lb-engine.js","lb-model.js"])
  vm.runInContext(fs.readFileSync(path.join(D,"site","assets",f),"utf8"),w);
const LIFE=JSON.parse(fs.readFileSync(path.join(D,"site","data","lb_life.json"),"utf8"));
const P=w.LBM.params({},LIFE), E=w.LBE;
const run=o=>{const Q=Object.assign({},P,o||{}), p=E.agePath(Q,100);
  const c=p.find(r=>r.bs.assets.fa>=r.bs.assets.hc), atR=p[Q.R-Q.x];
  return {cross:c?c.age:null, faR:atR.fa,
    rows:p.map(r=>[r.age,r.bs.assets.hc,r.bs.assets.fa,r.bs.assets.ra,r.bs.liab.debt,r.bs.nw])};};
const half=E.coverPath({qs:P.spouseQ,x:P.x,xs:P.xs,R:P.R,spend:P.spend,r:P.r,debt:P.debt,
  fa:P.fa,saving:(P.income-P.spend)/2});
console.log(JSON.stringify({base:run(), early:run({R:55}), more:run({spend:P.spend*1.1}),
  flat:run({g:0}), half45:half[45-P.x].fa}));
"""
node = os.environ.get("NODE", "node")
d = json.loads(subprocess.run([node, "-e", JS, str(Path(root))], capture_output=True,
                              text=True, encoding="utf-8", check=True).stdout)

def eok(v):
    return "%.2f억원" % (v / 10000) if abs(v) >= 10000 else "{:,.0f}만원".format(v)

rows = {r[0]: r[1:] for r in d["base"]["rows"]}
print("나이  인적자본    금융자산    대출        순자산")
for age in (35, 45, 51, 52, 62, 63, 64, 65, 100):
    hc, fa, ra, debt, nw = rows[age]
    print("%3d  %-10s %-10s %-10s %s" % (age, eok(hc), eok(fa), eok(debt), eok(nw)))
print("퇴직자산 값의 종류:", sorted({r[3] for r in d["base"]["rows"]}))
print("전환 나이 %d  은퇴 때 금융자산 %s" % (d["base"]["cross"], eok(d["base"]["faR"])))
for label, key in (("55세 은퇴", "early"), ("지출 10% 증가", "more"), ("임금 성장 0", "flat")):
    print("%s: 전환 %s  은퇴 때 %s" % (label, d[key]["cross"], eok(d[key]["faR"])))
print("저축을 절반으로 본 경로의 45세 금융자산 %s (B06 경로 %s)" % (eok(d["half45"]), eok(rows[45][1])))
