"""사이트 생명표로 바닥을 따로 세고 A02 화면 함수와 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch22/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(os.environ["AIPORT_ROOT"])
q = json.loads((root / "site/data/lb_life.json").read_text("utf-8"))["q"]["ko"]

me = sp = 1.0
L = pa = 0.0
for t in range(1, 100 - 35 + 1):
    me *= 1 - q["m"][35 + t - 1]
    sp *= 1 - q["f"][34 + t - 1]
    d = 1.015 ** t
    if 35 + t > 62:
        L += 2100 * (me * sp + 0.67 * (me + sp - 2 * me * sp)) / d
    if 35 + t >= 65:
        pa += 1200 * me / d
print(f"파이썬: 지출 {L:,.0f} − 연금 {pa:,.0f} = 바닥 {L - pa:,.0f}",
      flush=True)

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
  let S; w.LBUI={mount:s=>S=s}; load("screens/A02.js");
  w.LBM.STORE.v={}; const v={}, P=w.LBM.profile();
  S.shared.map(w.LBM.def).concat(S.inputs()).forEach(d=>v[d.id]=d.value);
  for(const k in over){v[k]=over[k]; if(k in P) P[k]=over[k];}
  const none=()=>"", ctx={F,LIFE,tx:{},t:none,W:360,age:age||P.x,short:F.money,
    hbars:none,charts:{table:none,line:none}};
  return S.render(Object.assign({},P,v),ctx).kpis.map(k=>k[1]).join(" | ");
}
console.log("바닥 | 듀레이션 | 성장 자산 | 충당률");
console.log("처음 값    ", run());
for(const [t,o] of [["금리 0.5% ",{r:0.5}],["금리 2.5% ",{r:2.5}],
  ["지출 80%  ",{ess:80}],["지금부터  ",{from:"all"}],["은퇴 65세 ",{R:65}],
  ["배우자 없음",{spouse:"no"}],["연금 150  ",{pension:150}]])
  console.log(t, run(o));
for(const a of [45,62,75]) console.log("재생 "+a+"세  ", run({},a));
"""
node = os.environ.get("NODE", "node")
subprocess.run([node, "-"], input=JS, encoding="utf-8", check=True)
