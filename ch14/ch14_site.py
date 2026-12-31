# 14장 (b) 엔진의 careLiability 와 L05·L06 화면 파일을 node 에서 실행하기
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch14/out/ch14_site.txt 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

JS = r"""
const path = require("path"), fs = require("fs"), site = process.argv[1];
const load = p => require(path.join(site, p)), read = n => JSON.parse(fs.readFileSync(path.join(site, "data", n + ".json")));
globalThis.window = globalThis; const E = globalThis.LBE = load("assets/lb-engine.js"); load("assets/lb-model.js");
const S = {}; globalThis.LBUI = { mount: s => S[s.id] = s };
const LIFE = read("lb_life"), F = { money: LBM.money, n: (x, d) => x.toFixed(d), pct: (x, d) => (100 * x).toFixed(d) + "%" };
function run(id, set) {
  load("assets/screens/" + id + ".js"); const s = S[id]; if (s.load) s.load(read);
  const v = {}; s.shared.map(LBM.def).concat(s.inputs()).forEach(d => v[d.id] = d.value); Object.assign(v, set);
  const none = () => "", ctx = { t: none, tx: {}, F, charts: { line: none, cols: none, table: none }, hbars: none, LIFE, age: 35, W: 360 };
  return s.render(Object.assign({}, LBM.profile(), v), ctx).kpis.map(k => k[1]);
}
const base = { q: LIFE.q.ko.m, x: 35, monthly: 250, pi: 0.01, r: 0.015, need: 0.35, start: 83, spread: 5, dur: 5 };
const c = E.careLiability(base);
console.log(JSON.stringify({ L05: run("L05", {}), L06: run("L06", {}), L05_8: run("L05", { dur: "8" }), exp: c.expected, mean: c.mean,
  dur: [2, 5, 8].map(d => { const k = E.careLiability(Object.assign({}, base, { dur: d })); return [d, k.expected, k.reserve]; }),
  q: [50, 75, 90].map(p => [p, run("L06", { quant: p })[1]]), hi: E.careLiability(Object.assign({}, base, { monthly: 325 })).reserve,
  few: [1, 2, 3, 4, 5].map(s => E.careLiability(Object.assign({}, base, { paths: 2000, seed: s })).reserve) }));
"""
res = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(site)], capture_output=True, encoding="utf-8", check=True)
d = json.loads(res.stdout)
print("L05 (겪을 확률, 필요 연수, 지불 연수, 5년 이상):", " / ".join(d["L05"]))
print("L05 8년 시나리오:", " / ".join(d["L05_8"]))
print("L06 (평균 부채, 준비금, 0인 경로, 99% 분위):", " / ".join(d["L06"]))
print(f"닫힌 식 {d['exp']:,.1f}만원, 모의 평균 {d['mean']:,.1f}만원, 차이 {d['mean'] / d['exp'] - 1:+.2%}")
for dur, e, v in d["dur"]:
    print(f"  {dur}년: 기댓값 {e:,.0f}만원, 90% 준비금 {v:,.0f}만원")
print("목표 분위별 준비금:", ", ".join(f"{p}% {v}" for p, v in d["q"]))
print(f"월 간병비 30% 높으면 준비금 {d['hi']:,.0f}만원")
print("경로 2,000개, 시드 1~5:", ", ".join(f"{v:,.0f}" for v in d["few"]), "만원")
