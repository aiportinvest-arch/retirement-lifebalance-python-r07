# 16장 (b) L08 화면 파일을 node 에서 실행해 값 맞추기
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch16/out/ch16_site.txt 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

JS = r"""
const path = require("path"), fs = require("fs"), site = process.argv[1];
const load = p => require(path.join(site, p)), read = n => JSON.parse(fs.readFileSync(path.join(site, "data", n + ".json")));
globalThis.window = globalThis; const E = globalThis.LBE = load("assets/lb-engine.js"); load("assets/lb-model.js");
let S; globalThis.LBUI = { mount: s => S = s }; load("assets/screens/L08.js");
const LIFE = read("lb_life"), F = { money: LBM.money, n: (x, d) => x.toFixed(d), pct: (x, d) => (100 * x).toFixed(d) + "%" };
function run(set, age) {
  const v = {}; S.shared.map(LBM.def).concat(S.inputs()).forEach(d => v[d.id] = d.value); Object.assign(v, set);
  const tabs = [], ctx = { t: () => "", tx: {}, F, LIFE, age: age || 35, W: 360, LANG: "ko", hbars: () => "",
    charts: { table: (h, rows) => { tabs.push(rows); return ""; } } };
  return { k: S.render(Object.assign({}, LBM.profile(), v), ctx).kpis.map(k => k[1]), tabs };
}
const a = run({});
console.log(JSON.stringify({ k: a.k, years: a.tabs[0], hours: a.tabs[1], full: run({ hours: 40, work: 100 }).k[0],
  ages: [35, 45, 50, 60, 62].map(x => [x, run({}, x).k]), pcut: [0, 3, 10].map(p => [p, run({ pcut: p }).k[0]]) }));
"""
res = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(site)], capture_output=True, encoding="utf-8", check=True)
d = json.loads(res.stdout)
print("L08 (숨은 비용, 소득 손실, 연금 감소, 1시간의 값):", " / ".join(d["k"]))
print("햇수별:", ", ".join(f"{y}년 {v}" for y, v in d["years"]))
print("주당 시간별:", ", ".join(f"{h}시간 {v}" for h, v in d["hours"]))
print("주 40시간, 일에서 100% 빠짐:", d["full"])
print("재생 나이별(숨은 비용 / 소득 손실 / 연금 감소)")
for x, k in d["ages"]:
    print(f"  {x}세: {k[0]} / {k[1]} / {k[2]}")
print("연금 감소 비율별:", ", ".join(f"{p}% {v}" for p, v in d["pcut"]))
