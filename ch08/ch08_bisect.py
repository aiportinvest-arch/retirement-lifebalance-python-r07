"""손익분기를 이분법으로 찾는 식을 가상 입력과 가상 사망표로 다시 쓴다."""

# 가상 사망표: 나이가 오를수록 1년 사망확률이 9%씩 커진다
q = [min(1.0, 0.0002 * 1.09 ** a) for a in range(111)]


def human_capital(x, R, y0, g, r, e):
    s, pv = 1.0, 0.0
    for t in range(1, R - x + 1):
        s *= 1 - q[x + t - 1]
        pv += y0 * (1 + g) ** t * s * e ** t / (1 + r) ** t
    return pv


def bisect(f, lo, hi, it=80):
    flo = f(lo)
    trail = []
    for _ in range(it):
        m = (lo + hi) / 2
        fm = f(m)
        if (fm > 0) == (flo > 0):
            lo, flo = m, fm
        else:
            hi = m
        trail.append((lo + hi) / 2)
    return trail


base_in = dict(x=40, R=65, y0=6000, g=0.01, r=0.02, e=0.99)
base = human_capital(**base_in)
print("가상 가구 인적자본 %.0f만원" % base)
for target in (0.1, 0.2, 0.6):
    goal = base * (1 - target)
    fg = lambda d: human_capital(**dict(base_in, g=base_in["g"] - d)) - goal
    fe = lambda e: human_capital(**dict(base_in, e=e)) - goal
    print("\n목표 감소 %d%% (남길 금액 %.0f만원)" % (target * 100, goal))
    if fg(0.6) < 0:
        d = bisect(fg, 0, 0.6)
        print("  성장률 하락 %.4f%%p" % (d[-1] * 100))
        if target == 0.1:
            for k in (1, 2, 5, 10, 20, 40):
                print("    %2d번째 값 %.10f%%p" % (k, d[k - 1] * 100))
    else:
        print("  성장률 하락: 구간 안에 없음")
    if fe(0.5) < 0:
        print("  지속 확률 %.4f%%" % (bisect(fe, 0.5, base_in["e"])[-1] * 100))
    else:
        print("  지속 확률: 구간 안에 없음")

print("\n단조 확인(성장률을 낮출수록 인적자본이 준다)")
vals = [human_capital(**dict(base_in, g=0.01 - i * 0.05)) for i in range(6)]
print("  ", [round(v) for v in vals])
print("  계속 감소하는가", all(a > b for a, b in zip(vals, vals[1:])))
