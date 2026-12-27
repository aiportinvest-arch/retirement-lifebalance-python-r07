# 사이트 화면 코드를 node 안에서 돌려 값을 돌려받는 도우미. 25~28장도 이것을 불러 쓴다.
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch24/out/ 출력을 읽는다")
    sys.exit(2)
ROOT = Path(root)

JS = r"""
const fs=require("fs"),path=require("path"),vm=require("vm");
const [dir,id,age,over]=process.argv.slice(1);
const read=f=>fs.readFileSync(path.join(dir,"site",f),"utf8");
const w={__LANG:"ko",Intl,Math,console};w.window=w;vm.createContext(w);
["assets/lb-engine.js","assets/lb-model.js"].forEach(f=>vm.runInContext(read(f),w));
let S;w.LBUI={mount:s=>{S=s}};
vm.runInContext(read("assets/screens/"+id+".js"),w);
const v={};
(S.shared||[]).map(w.LBM.def).concat(S.inputs?S.inputs():[]).forEach(d=>v[d.id]=d.value);
const tx={};for(const k in S.t)tx[k]=S.t[k][0];
const ctx={tx,LIFE:JSON.parse(read("data/lb_life.json")),LANG:"ko",W:600,
 age:+age||w.LBM.profile().x, TESTS:JSON.parse(read("data/lb_tests.json")),
 t:(k,o)=>tx[k].replace(/\{(\w+)\}/g,(_,q)=>o[q]).replace(/<[^>]+>/g,""),
 F:{n:(x,d=2)=>x.toFixed(d),pct:(x,d=1)=>(x*100).toFixed(d)+"%",money:x=>w.LBM.money(x)},
 charts:{line:s=>s,table:(h,r)=>r},hbars:i=>i,href:x=>x,short:x=>x,
 NAME:new Proxy({},{get:()=>["","",""]})};
const r=S.render(Object.assign({},w.LBM.profile(),v,JSON.parse(over)),ctx);
console.log(JSON.stringify({concl:r.concl.replace(/<[^>]+>/g,""),kpis:r.kpis,
 panels:r.panels.map(p=>p.html),so:r.so}));
"""

def screen(sid, age=0, **over):
    node = os.environ.get("NODE", "node")
    cmd = [node, "-e", JS, "--", str(ROOT), sid, str(age), json.dumps(over)]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)

if __name__ == "__main__":
    base = screen("A06")
    k = {x[0]: x[1] for x in base["kpis"]}
    print(base["concl"])
    for name, value in k.items():
        print("  %s: %s" % (name, value))
    print("자원 내역:", ", ".join("%s %s" % tuple(r) for r in base["panels"][2]))
    print("남길 돈별:", ", ".join("%s → %s" % tuple(r) for r in base["panels"][1]))
    print(base["so"][3])
    level, now = base["panels"][0]
    print("나이  평탄(만원)  지금 가능(만원)")
    for a in (35, 45, 55, 62, 63, 65, 75, 95):
        i = level["xs"].index(a)
        print("%4d %11s %15s" % (a, format(round(level["ys"][i]), ","), format(round(now["ys"][i]), ",")))
    for liq in (0, 50):
        ys = screen("A06", liq=liq)["panels"][0][1]["ys"]
        print("꺼낼 수 있는 비율 %2d%%: 63세 지금 가능 %s만원" % (liq, format(round(ys[63 - 35]), ",")))
    later = screen("A06", 45)
    print("45세로 재생:", later["concl"])
    print("45세의 넷째 시사점:", later["so"][3])
    assert k["평탄 재량 소비(연)"] == "1,176만원" and k["나눠 쓸 자원"] == "3.83억원"
    print("확인: 평탄 1,176만원, 나눠 쓸 자원 3.83억원")
