# 토네이도를 표준 라이브러리로 다시 쓴다. 가구와 사망표는 가상이다.
import math

def survival(x, n):
    s = [1.0]
    for t in range(1, n + 1):
        s.append(s[-1] * (1 - min(1.0, 0.0004 * math.exp(0.085 * (x + t - 31)))))
    return s

BASE = dict(x=40, R=60, claim=65, income=6000, spend=3200, fa=9000, home=30000,
            debt=12000, pension=90, g=0.01, r=0.015, e=0.995, cut=0.0)

def net_worth(p):
    n = 100 - p["x"]
    s = survival(p["x"], n)
    d = [(1 + p["r"]) ** -t for t in range(n + 1)]
    hc = sum(p["income"] * (1 + p["g"]) ** t * s[t] * p["e"] ** t * d[t]
             for t in range(1, max(0, p["R"] - p["x"]) + 1))
    pa = sum(12 * p["pension"] * (1 - p["cut"]) * s[t] * d[t]
             for t in range(p["claim"] - p["x"], n + 1))
    lb = sum(p["spend"] * (0.75 if p["x"] + t > p["R"] else 1) * s[t] * d[t]
             for t in range(1, n + 1))
    return hc + pa + p["fa"] + p["home"] - p["debt"] - lb

STEPS = {  # 이름: (바꿀 칸, 아래·위 값을 만드는 식)
    "임금 성장률": ("g", lambda v, s: v + s * 0.01),
    "필수지출": ("spend", lambda v, s: v * (1 + s * 0.1)),
    "소득 지속": ("e", lambda v, s: min(1.0, v + s * 0.005)),
    "집값": ("home", lambda v, s: v * (1 + s * 0.2)),
    "은퇴 나이": ("R", lambda v, s: v + s * 3),
    "할인율": ("r", lambda v, s: v + s * 0.01),
}

def tornado(size):
    base = net_worth(BASE)
    rows = []
    for name, (key, move) in STEPS.items():
        lo, hi = (net_worth(dict(BASE, **{key: type(BASE[key])(move(BASE[key], s * size))})) - base
                  if key == "R" else net_worth(dict(BASE, **{key: move(BASE[key], s * size)})) - base
                  for s in (-1, 1))
        rows.append((abs(hi - lo), name, lo, hi))
    return base, sorted(rows, reverse=True)

for size in (1, 2):
    base, rows = tornado(size)
    print("단계 ×%d, 기준 순자산 %.0f만원" % (size, base))
    for width, name, lo, hi in rows:
        print("  %-8s 폭 %7.0f  낮출 때 %+8.0f  높일 때 %+8.0f" % (name, width, lo, hi))
