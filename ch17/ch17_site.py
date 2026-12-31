# 17장 (b) P01·P02 화면 파일을 node 에서 실행해 값 맞추기
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch17/out/ch17_site.txt 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

JS = r"""
const path = require("path"), fs = require("fs"), site = process.argv[1];
const load = p => require(path.join(site, p)), read = n => JSON.parse(fs.readFileSync(path.join(site, "data", n + ".json")));
globalThis.window = globalThis; const E = globalThis.LBE = load("assets/lb-engine.js"); load("assets/lb-model.js");
const S = {}; globalThis.LBUI = { mount: s => S[s.id] = s };
const LIFE = read("lb_life"), F = { money: LBM.money, n: (x, d) => x.toFixed(d), pct: (x, d) => (100 * x).toFixed(d) + "%" };
function run(id, set) {
  load("assets/screens/" + id + ".js"); const s = S[id];
  const v = {}; s.shared.map(LBM.def).concat(s.inputs()).forEach(d => v[d.id] = d.value); Object.assign(v, set);
  const tabs = [], ctx = { t: () => "", tx: {}, F, LIFE, age: 35, W: 360, charts: { line: () => "", table: (h, r) => { tabs.push(r); return ""; } } };
  return { k: s.render(Object.assign({}, LBM.profile(), v), ctx).kpis.map(k => k[1]), tabs };
}
const p1 = run("P01", {}), p2 = run("P02", {});
const P = LBM.params({}, LIFE), c = E.deathNeed(LBM.coverAt(LBM.coverBase(P, { surv: 60 }), 35).args);
console.log(JSON.stringify({ p1: p1.k, y: p1.tabs[0], ratio: p1.tabs[1], c, surv: [60, 50, 40, 0].map(v => [v, run("P01", { surv: v }).k[0]]),
  p2: p2.k, rep: p2.tabs[0], dur: [1, 3, 5, 10, 20, 27].map(d => [d, run("P02", { dur: d }).k[0]]) }));
"""
res = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(site)], capture_output=True, encoding="utf-8", check=True)
d = json.loads(res.stdout)
c = d["c"]
print("P01 (필요 보장액, 써야 할 돈, 있는 것, 연지출의 몇 배):", " / ".join(d["p1"]))
print(f"  가족 지출 {c['spendPv']:,.0f}, 교육비 {c['eduPv']:,.0f}, 유족연금 {c['penPv']:,.0f} (만원)")
print("지원 햇수:", ", ".join(f"{y}년 {v}" for y, v in d["y"]))
print("한 사람 지출 비율:", ", ".join(f"{y} {v}" for y, v in d["ratio"]))
print("유족연금 월액:", ", ".join(f"{p}만원 {v}" for p, v in d["surv"]))
print("P02 (모자라는 금액, 지킬 소득, 장해 연금, 버티는 햇수):", " / ".join(d["p2"]))
print("대체 비율:", ", ".join(f"{a} {b}" for a, b in d["rep"]))
print("장해 햇수:", ", ".join(f"{y}년 {v}" for y, v in d["dur"]))
