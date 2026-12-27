"""A01 화면 함수를 나이별·기준별로 불러 책의 숫자와 맞춘다."""
import os
import subprocess
import sys

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch21/out/ 출력을 읽는다")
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
function run(over={},age){
  let S; w.LBUI={mount:s=>S=s}; load("screens/A01.js");
  w.LBM.STORE.v={}; const v={}, P=w.LBM.profile();
  S.shared.map(w.LBM.def).concat(S.inputs()).forEach(d=>v[d.id]=d.value);
  for(const k in over){v[k]=over[k]; if(k in P) P[k]=over[k];}
  const none=()=>"", ctx={F,LIFE,tx:{},t:none,W:360,age:age||P.x,
    charts:{table:none,line:none}};
  return S.render(Object.assign({},P,v),ctx).kpis.map(k=>k[1]);
}
console.log("나이 | 총자산 기준(자르기 전, W) | 잉여 기준(자르기 전, W)");
for(const a of [35,43,44,45,55,62,70]){
  const g=run({},a), n=run({basis:"net"},a);
  console.log(a, "|", g[0], `(${g[1]}, ${g[3]})`, "|", n[0],
    `(${n[1]}, ${n[3]})`);
}
for(const [t,o] of [["γ 8",{gamma:8}],["β 30%",{beta:0.3}],["μ 4%",{mu:4}],
    ["σ 25%",{sigma:25}],["여성 생명표",{sex:"f"}]]){
  const g=run(o), n=run(Object.assign({basis:"net"},o));
  console.log(t, "| 총자산", g[0], g[1], "| 잉여", n[0], n[1]);
}
"""
node = os.environ.get("NODE", "node")
subprocess.run([node, "-"], input=JS, encoding="utf-8", check=True)
