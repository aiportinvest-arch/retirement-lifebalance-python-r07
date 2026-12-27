"""엔진의 처음 값과 나이별 상태를 node 로 받아 J05 화면의 식을 다시 계산한다."""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch09/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(os.environ["AIPORT_ROOT"]).resolve().as_posix()

JS = """
const R=process.argv[1]; global.window=global;
window.LBE=require(R+'/site/assets/lb-engine.js'); require(R+'/site/assets/lb-model.js');
const M=window.LBM, P=M.params({}, require(R+'/site/data/lb_life.json'));
const out=[35,45,55,62].map(a=>{const s=M.atAge(P,a); return {a, fa:s.fa, spend:s.spend};});
console.log(JSON.stringify({rows:out, sup:Math.round(M.CC.ko.d.spend/36)}));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, root], capture_output=True, text=True, check=True)
d = json.loads(out.stdout)
sup = d["sup"]


def screen(fa, spend, sup, mean=5.0, q=0.9, usable=0.5):
    liq, short = fa * usable, max(0, spend / 12 - sup)
    need = -mean * math.log(1 - q) * short
    return liq, short, liq / short if short else None, need


print("들어오는 돈 처음 값 %d만원" % sup)
print("나이  금융자산    유동자산   버티는 기간  90% 비상자금")
for r in d["rows"]:
    liq, short, months, need = screen(r["fa"], r["spend"], sup)
    print("%3d  %8.0f  %8.0f   %6.1f개월   %6.0f만원" % (r["a"], r["fa"], liq, months, need))

fa, spend = d["rows"][0]["fa"], d["rows"][0]["spend"]
liq, short, months, need = screen(fa, spend, sup)
print("\n35세 화면: 부족액 %.0f, 버티는 %.1f개월, 비상자금 %.0f" % (short, months, need))
print("평균 12개월: 비상자금 %.0f" % screen(fa, spend, sup, mean=12)[3])
print("들어오는 돈 0: 버티는 %.1f개월" % screen(fa, spend, 0)[2])
for usable in (0.25, 0.5, 1.0):
    print("쓸 수 있는 비율 %d%%: 버티는 %.1f개월" % (usable * 100, screen(fa, spend, sup, usable=usable)[2]))
