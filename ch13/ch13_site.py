# 13장 (b) L03·L04 화면 파일을 node 에서 그대로 실행해 값 맞추기
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch13/out/ch13_site.txt 출력을 읽는다")
    sys.exit(2)

JS = r"""
const path = require("path"), fs = require("fs"), site = process.argv[1];
const load = p => require(path.join(site, p)), read = n => JSON.parse(fs.readFileSync(path.join(site, "data", n + ".json")));
globalThis.window = globalThis; globalThis.LBE = load("assets/lb-engine.js"); load("assets/lb-model.js");
const S = {}; globalThis.LBUI = { mount: s => S[s.id] = s };
const LIFE = read("lb_life"), F = { money: LBM.money, n: (x, d) => x.toFixed(d), pct: (x, d) => (100 * x).toFixed(d) + "%" };
function run(id, set) {
  load("assets/screens/" + id + ".js"); const s = S[id], v = {}; if (s.load) s.load(read);
  s.shared.map(LBM.def).concat(s.inputs()).forEach(d => v[d.id] = d.value);
  const none = () => "", ctx = { t: none, tx: {}, F, charts: { line: none, cols: none, table: none }, LIFE, age: 35, W: 360 };
  return s.render(Object.assign({}, LBM.profile(), v, set), ctx).kpis.map(k => k[1]);
}
const h = read("lb_stats").hira, keys = Object.keys(h.total), sum = (o, ks) => ks.reduce((a, k) => a + o[k], 0);
console.log(JSON.stringify({ L03: run("L03"), L04: run("L04"), own: [10, 100].map(o => run("L03", { own: o })[0]), g4: run("L03", { grow: 4 })[0],
  total: sum(h.total, keys), old: sum(h.total, keys.filter(k => +k.slice(0, 2) >= 14)), self: sum(h.own, keys) }));
"""
cmd = [os.environ.get("NODE", "node"), "-e", JS, str(Path(root) / "site")]
d = json.loads(subprocess.run(cmd, capture_output=True, encoding="utf-8", check=True).stdout)
print("L03:", " / ".join(d["L03"]))
print("L04:", " / ".join(d["L04"]))
print("본인부담 10%:", d["own"][0], "| 100%:", d["own"][1], "| 한 살마다 4%:", d["g4"])
print(f"합계 표: 총액 {d['total'] / 1e12:.1f}조원, 65세 이상 {d['old'] / d['total']:.1%}, "
      f"본인부담 비율 {d['self'] / d['total']:.1%}")
