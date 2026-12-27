# 엔진 시험을 다시 돌려 화면이 읽는 결과 파일과 대 보고, 시험과 검산이 닿는 범위를 센다.
import json, os, re, subprocess
from pathlib import Path
from ch24_screen import ROOT

RUN = r"""
const fs=require("fs"),path=require("path"),vm=require("vm");
const file=path.join(process.argv[1],"test","engine.test.js");
let out;
const fakeFs={readFileSync:fs.readFileSync,writeFileSync:(f,s)=>{out=s}};
const req=n=>n==="fs"?fakeFs:require(n.startsWith(".")?path.join(path.dirname(file),n):n);
vm.runInNewContext(fs.readFileSync(file,"utf8"),{require:req,__dirname:path.dirname(file),
 console:{log(){}},process:{exit(){}}});
const E=require(path.join(process.argv[1],"site","assets","lb-engine.js"));
console.log(JSON.stringify({run:JSON.parse(out),api:Object.keys(E).filter(k=>typeof E[k]==="function")}));
"""
node = os.environ.get("NODE", "node")

def node_out(*args):
    return subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout

got = json.loads(node_out("-e", RUN, "--", str(ROOT)))
saved = json.loads((ROOT / "site" / "data" / "lb_tests.json").read_text(encoding="utf-8"))
run = got["run"]
print("다시 돌린 시험 %d개, 통과 %d개" % (run["total"], run["pass"]))
print("화면이 읽는 파일과 이름·결과가 같은가:", run["list"] == saved["list"])

text = (ROOT / "test" / "engine.test.js").read_text(encoding="utf-8")
used = set(re.findall(r"E\.(\w+)", text))
print("엔진 함수 %d개, 시험이 직접 부르지 않는 것: %s"
      % (len(got["api"]), ", ".join(f for f in got["api"] if f not in used) or "없음"))
print("화면 ID가 이름에 든 시험:", ", ".join(sorted(set(
    m.group(0) for t in run["list"] for m in [re.match(r"[BJLPA]\d\d", t["name"])] if m))))

print("값 대조 시험:", node_out(str(ROOT / "test" / "xc_values.test.js")).strip().splitlines()[-1])

SAME = r"""
const fs=require("fs"),path=require("path"),vm=require("vm");
const file=path.join(process.argv[1],"test","consistency.test.js");
const at=f=>f.replace(/src([\\/])screens/,"site$1assets$1screens");
const fakeFs={readFileSync:(f,e)=>fs.readFileSync(at(f),e)},log=[];
const req=n=>n==="fs"?fakeFs:require(n);
vm.runInNewContext(fs.readFileSync(file,"utf8"),{require:req,__dirname:path.dirname(file),
 console:{log:(...a)=>log.push(a.join(" "))},process:{exit(){}},Intl});
console.log(log.join("\n"));
"""
print("화면 사이 값 일치 시험:", node_out("-e", SAME, "--", str(ROOT)).strip().splitlines()[-1])

screens = ROOT / "site" / "assets"
listed = re.search(r"const XON = \[(.*?)\]", (screens / "screens" / "E02.js").read_text(encoding="utf-8")).group(1)
listed = set(re.findall(r'"(\w+)"', listed))
bind = (screens / "xc" / "xc-bind-lb.js").read_text(encoding="utf-8")
bound = set(re.findall(r"\b([BAJKLPV]\d\d): function", bind))
print("E02 목록의 검산 화면 %d개, 검산 연결 코드의 화면 %d개" % (len(listed), len(bound)))
print("연결 코드에는 있고 목록에는 없는 화면:", ", ".join(sorted(bound - listed)))
