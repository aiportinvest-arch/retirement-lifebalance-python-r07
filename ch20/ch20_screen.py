"""P06 화면이 부르는 두 경로와, 필요 보장액이 화면끼리 같은지 확인한다."""
import os
import subprocess
import sys

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch20/out/ 출력을 읽는다")
    sys.exit(2)

JS = r"""
const fs=require("fs"),path=require("path"),vm=require("vm");
const R=process.env.AIPORT_ROOT, w={__LANG:"ko",Intl,Math,console};
w.window=w; vm.createContext(w);
const load=f=>vm.runInContext(
  fs.readFileSync(path.join(R,"site/assets",f),"utf8"),w);
load("lb-engine.js"); load("lb-model.js");
const LIFE=require(path.join(R,"site/data/lb_life.json"));
const nf=(x,d)=>new Intl.NumberFormat("ko-KR",
  {minimumFractionDigits:d,maximumFractionDigits:d}).format(x);
const F={n:nf,pct:(x,d=1)=>nf(x*100,d)+"%",money:x=>w.LBM.money(x)};
function run(id,age){
  let S; w.LBUI={mount:s=>S=s}; load("screens/"+id+".js");
  w.LBM.STORE.v={}; const v={}, P=w.LBM.profile();
  (S.shared||[]).map(w.LBM.def).concat(S.inputs?S.inputs():[])
    .forEach(d=>v[d.id]=d.value);
  const none=()=>"", ctx={F,LIFE,tx:{},t:none,W:360,age:age||P.x,short:F.money,
    hbars:none,NAME:{},href:none,charts:{table:none,line:none,cols:none}};
  return S.render(Object.assign({},P,v),ctx).kpis.map(k=>k[1]);
}
for(const id of ["P01","P03","P06","K03"]){
  const k=run(id); console.log(id,"필요 보장액", id==="K03"?k[2]:k[0]);
}
const E=w.LBE, v={x:35,surv:60}, P=w.LBM.params(v,LIFE);
const cb=w.LBM.coverBase(P,v), ap=E.agePath(P,62);
console.log("해마다 저축(보장 쪽)", cb.saving);
for(const age of [35,45,55,62]){
  const c=w.LBM.coverAt(cb,age), bs=ap[age-35].bs;
  const k=run("P06",age);
  console.log(age+"세 | 필요", F.money(c.need), "| 보장 FA", F.money(c.args.fa),
    "| 비중 FA", F.money(bs.assets.fa), "| 인적자본",
    F.money(bs.assets.hc), "| 주식", k[2]);
}
"""
node = os.environ.get("NODE", "node")
subprocess.run([node, "-"], input=JS, encoding="utf-8", check=True)
