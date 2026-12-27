"""사이트 생명표를 읽어 L01, L02 값을 다시 만들고, 고연령 연장 가정과 100세 절단의 크기를 잰다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(os.environ["AIPORT_ROOT"]).resolve()
ko = json.loads((root / "site" / "data" / "lb_life.json").read_text(encoding="utf-8"))["q"]["ko"]


def surv(q, x, n):
    v = [1.0]
    for t in range(1, n + 1):
        v.append(v[-1] * (1 - q[x + t - 1]))
    return v


def remaining(q, x):
    return sum(surv(q, x, 110 - x)[1:]) + 0.5


def plans(qm, c):
    a = surv(qm, 35, 75)
    b = surv(ko["f"], 34, 75)
    e = [1 - (1 - p) * (1 - s) for p, s in zip(a, b)]
    first = lambda S: 35 + next((i for i, v in enumerate(S) if v <= c), len(S) - 1)
    return first(a), first(e)


m = ko["m"]
print("35세 남성 남은 기간 %.1f년, 여성 %.1f년" % (remaining(m, 35), remaining(ko["f"], 35)))
e = remaining(m, 35)
print("건강하지 않은 기간 14%% %.1f년, 24%% %.1f년" % (e * 0.14, e * 0.24))
print("계획 나이(본인, 둘 중 한 명): 10%", plans(m, 0.10), " 25%", plans(m, 0.25))

start = 110
while start > 1 and abs(m[start - 1] / m[start - 2] - 1.08) < 1e-3:
    start -= 1
print("\n8%% 연장이 시작되는 나이 %d세 근처" % start)
for g in (1.05, 1.08, 1.12):
    q = m[:start] + [min(1.0, m[start - 1] * g ** (a - start + 1)) for a in range(start, 110)] + [1.0]
    s = surv(q, 35, 75)
    print("  연 %2.0f%% 상승: 남은 기간 %.2f년, 95세 %.1f%%, 100세 %.2f%%" % ((g - 1) * 100, remaining(q, 35), s[60] * 100, s[65] * 100))

JS = """
const R=process.argv[1]; global.window=global;
const E=window.LBE=require(R+'/site/assets/lb-engine.js'); require(R+'/site/assets/lb-model.js');
const P=window.LBM.params({}, require(R+'/site/data/lb_life.json'));
const f=omega=>E.spendLiability({q:P.q,x:P.x,annual:P.spend,retRatio:P.retRatio,R:P.R,r:P.r,qs:P.qs,xs:P.xs,omega}).pv;
console.log(JSON.stringify([E.OMEGA,f(100),f(110)]));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, root.as_posix()], capture_output=True, text=True, check=True)
omega, at100, at110 = json.loads(out.stdout)
print("\n엔진 상한 %d세: 필수지출 부채 %.0f만원, 110세까지 %.0f만원, 차이 %.0f만원(%.2f%%)" % (omega, at100, at110, at110 - at100, (at110 / at100 - 1) * 100))
