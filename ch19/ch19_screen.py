"""사이트 생명표로 공정가를 다시 세고, P04·P05 화면 함수와 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch19/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(os.environ["AIPORT_ROOT"])
life = json.loads((root / "site/data/lb_life.json").read_text(encoding="utf-8"))
q = life["q"]["ko"]["m"]

s, price = 1.0, 0.0
for t in range(1, 110 - 65 + 1):
    s *= 1 - q[65 + t - 1]
    price += s / 1.015 ** t
print(f"파이썬: 남 65세 공정가 {price:.6f}, 지급률 {1 / price:.2%}", flush=True)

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
  w.LBM.STORE.v={}; const v={}, P=w.LBM.profile();
  (S.shared||[]).map(w.LBM.def).concat(S.inputs()).forEach(d=>v[d.id]=d.value);
  for(const k in over){v[k]=over[k]; if(k in P) P[k]=over[k];}
  const none=()=>"", ctx={F,LIFE,tx:{},t:none,W:360,age:age||P.x,short:F.money,
    hbars:none,charts:{table:none,line:none,cols:none}};
  return S.render(Object.assign({},P,v),ctx).kpis.map(k=>k[1]).join(" | ");
}
console.log("P04 처음 값      ", run("P04"));
console.log("P04 변동성 0     ", run("P04",{vol:0}));
console.log("P04 초과수익 0   ", run("P04",{prem:0}));
console.log("P04 재생 바 45세 ", run("P04",{},45));
console.log("P05 처음 값      ", run("P05"));
console.log("P05 필요 확률 50 ", run("P05",{need:50}));
console.log("P05 납입 80세까지", run("P05",{payto:80}));
console.log("P05 재생 바 55세 ", run("P05",{},55));
"""
node = os.environ.get("NODE", "node")
subprocess.run([node, "-"], input=JS, encoding="utf-8", check=True)
