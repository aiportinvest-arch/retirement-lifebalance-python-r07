# 15장 (b) L07 화면 파일을 node 에서 실행해 값 맞추기
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch15/out/ch15_site.txt 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

JS = r"""
const path = require("path"), fs = require("fs"), site = process.argv[1];
const load = p => require(path.join(site, p)), read = n => JSON.parse(fs.readFileSync(path.join(site, "data", n + ".json")));
globalThis.window = globalThis; const E = globalThis.LBE = load("assets/lb-engine.js"); load("assets/lb-model.js");
let S; globalThis.LBUI = { mount: s => S = s }; load("assets/screens/L07.js");
const LIFE = read("lb_life"), F = { money: LBM.money, n: (x, d) => x.toFixed(d), pct: (x, d) => (100 * x).toFixed(d) + "%" };
function run(set) {
  const v = {}; S.shared.map(LBM.def).concat(S.inputs()).forEach(d => v[d.id] = d.value); Object.assign(v, set);
  let tab, so = {};
  const ctx = { t: (k, a) => { so[k] = a; return ""; }, tx: {}, F, LIFE, age: 35, W: 360,
    charts: { line: () => "", table: (h, rows) => { tab = rows; return ""; } } };
  const k = S.render(Object.assign({}, LBM.profile(), v), ctx).kpis.map(k => k[1]);
  return { k, tab, save: so.so3 && so.so3.s };
}
const a = run({}), b = run({ after: 30 }), p = LBM.params({}, LIFE);
const bs = E.balance(p), c85 = run({ after: 50 });
console.log(JSON.stringify({ k: a.k, tab: a.tab, save: a.save, save30: b.save, late: c85.k, nw: bs.nw, pv: bs.assets.pa,
  cuts: [10, 20, 30].map(c => [c, run({ cut: c }).k[2]]) }));
"""
res = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(site)], capture_output=True, encoding="utf-8", check=True)
d = json.loads(res.stdout)
print("L07 (감액 없는 값, 반영 값, 줄어드는 금액, 비율):", " / ".join(d["k"]))
loss = float(d["k"][2].replace(",", "").replace("만원", ""))
print(f"순자산 {d['nw'] / 10000:.2f}억원, 줄어드는 몫 {loss / d['nw']:.1%}")
print("해마다 저축: 10년에 나누면", d["save"], "| 30년에 나누면", d["save30"])
print("50년 뒤(85세)부터 감액:", d["late"][2])
print("감액률별 줄어드는 금액:", ", ".join(f"{c}% {v}" for c, v in d["cuts"]))
print("화면의 감액률 × 시작 시점 표(30, 35, 40, 50년 뒤)")
for row in d["tab"]:
    print("  " + " | ".join(row))
