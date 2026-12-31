# 18장 (b) 엔진의 coverPath 를 화면의 공통 가정(coverBase)으로 부르기
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch18/out/ch18_site.txt 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

JS = r"""
const path = require("path"), fs = require("fs"), site = process.argv[1];
globalThis.window = globalThis; const E = globalThis.LBE = require(path.join(site, "assets/lb-engine.js"));
require(path.join(site, "assets/lb-model.js"));
const LIFE = JSON.parse(fs.readFileSync(path.join(site, "data/lb_life.json")));
const P = LBM.params({}, LIFE), base = LBM.coverBase(P, { surv: 60 });
const run = o => E.coverPath(Object.assign({}, base, o));
const first = (rows, lim) => { const r = rows.find(p => p.need <= lim); return r ? r.age : null; };
const cases = [["처음 값", {}], ["저축 600", { saving: 600 }], ["저축 0", { saving: 0 }],
  ["유족연금 40", { survMonthly: 40 }], ["유족연금 0", { survMonthly: 0 }], ["지원 30년", { years: 30 }]];
const out = cases.map(([n, o]) => { const r = run(o); return [n, r[0].need, first(r, r[0].need / 2), first(r, 0), r[r.length - 1].need]; });
console.log(JSON.stringify({ saving: LBM.saving(), rows: run({}).filter((p, i) => i % 5 === 0 || i === 27), out,
  at: [35, 45, 55].map(a => [a, LBM.coverAt(base, a).need]) }));
"""
res = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(site)], capture_output=True, encoding="utf-8", check=True)
d = json.loads(res.stdout)
print(f"처음 저축 {d['saving']:,}만원")
print("나이  가족지출  교육비    부채  금융자산  유족연금  필요액")
for p in d["rows"]:
    print(f"{p['age']:>4}" + "".join(f"{p[k]:>8,.0f}" for k in ("spendPv", "eduPv", "debt", "fa", "penPv", "need")))
print("가정별: 35세 필요액, 절반 나이, 0 나이, 62세 필요액")
for n, a, h, z, e in d["out"]:
    print(f"  {n}: {a:,.0f} / {h} / {z} / {e:,.0f}")
print("coverAt:", ", ".join(f"{a}세 {v:,.0f}" for a, v in d["at"]))
