"""A03·A04·A05 화면 함수를 불러 책의 숫자와 반올림까지 맞춘다."""
import os
import subprocess
import sys

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch23/out/ 출력을 읽는다")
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
function run(id,over={},age){
  let S; w.LBUI={mount:s=>S=s}; load("screens/"+id+".js");
  w.LBM.STORE.v={}; const v={}, P=w.LBM.profile(), tabs=[];
  S.shared.map(w.LBM.def).concat(S.inputs()).forEach(d=>v[d.id]=d.value);
  for(const k in over){v[k]=over[k]; if(k in P) P[k]=over[k];}
  const none=()=>"", ctx={F,LIFE,tx:{},t:none,W:360,age:age||P.x,short:F.money,
    hbars:none,charts:{line:none,table:(h,r)=>{tabs.push(r);return""}}};
  const o=S.render(Object.assign({},P,v),ctx);
  return {kpi:o.kpis.map(k=>k[1]).join(" | "), tabs};
}
console.log("A03 처음 값:", run("A03").kpi);
const a=run("A03",{spend:4500});
console.log("A03 지출 4,500:", a.kpi);
console.log("  조건 빼기", a.tabs[0].map(r=>r[1]).join(" / "),
  "| 주식 0·30·60·90", a.tabs[1].map(r=>r[1]).join(" / "));
for(const [t,o] of [["실직 5%",{job:5}],["간병 70%",{need:70}],["μ 3%",{mu:3}]])
  console.log("  "+t, run("A03",Object.assign({spend:4500},o)).kpi.split(" |")[0]);
for(const age of [35,62]) console.log("A04", age+"세:", run("A04",{},age).kpi);
console.log("A05 처음:", run("A05").kpi);
console.log("A05 지출 4,500:", run("A05",{spend:4500}).kpi);
console.log("353/2000 → toFixed:", (353/2000*100).toFixed(1),
  "| 화면 형식:", F.pct(353/2000,1));
"""
node = os.environ.get("NODE", "node")
subprocess.run([node, "-"], input=JS, encoding="utf-8", check=True)
