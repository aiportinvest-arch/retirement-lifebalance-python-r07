"""부부 가중치와 듀레이션을 가상 사망표로 다시 쓴다. 모든 수는 가상이다."""

def q_virtual(age, base):
    return 1.0 if age >= 100 else min(1.0, base * 1.095 ** (age - 30))

def surv_list(x, n, base):
    s = [1.0]
    for t in range(1, n + 1):
        s.append(s[-1] * (1 - q_virtual(x + t - 1, base)))
    return s

X, XS, R_AGE, SPEND, RET, SHARE = 40, 38, 62, 3000, 0.75, 0.67
N = 100 - X
MINE = surv_list(X, N, 0.0005)
SPOUSE = surv_list(XS, N, 0.0003)

def liability(r, couple=True):
    pv = weighted_t = 0.0
    for t in range(1, N + 1):
        a, b = MINE[t], SPOUSE[t]
        w = a * b + SHARE * (a * (1 - b) + b * (1 - a)) if couple else a
        spend = SPEND * (RET if X + t > R_AGE else 1)
        v = spend * w / (1 + r) ** t
        pv += v
        weighted_t += t * v
    return pv, weighted_t / pv / (1 + r)

for t in (10, 30, 45):
    a, b = MINE[t], SPOUSE[t]
    print("%2d년 뒤: 둘 다 %.3f  한 사람만 %.3f  가중치 %.3f" % (
        t, a * b, a * (1 - b) + b * (1 - a), a * b + SHARE * (a * (1 - b) + b * (1 - a))))

pv, dur = liability(0.015)
h = 0.0001
numeric = -(liability(0.015 + h)[0] - liability(0.015 - h)[0]) / (2 * h) / pv
print("부부 부채 %.0f만원  듀레이션 %.4f  수치 미분 %.4f" % (pv, dur, numeric))
solo, solo_dur = liability(0.015, couple=False)
print("본인만 %.0f만원  듀레이션 %.4f  차이 %.0f만원" % (solo, solo_dur, pv - solo))
print("혼자 사는 비율로 줄인 본인만 %.0f만원  차이 %.0f만원" % (solo * SHARE, pv - solo * SHARE))
for r in (0.0, 0.015, 0.03):
    print("할인율 %.1f%%: 부채 %.0f만원" % (r * 100, liability(r)[0]))
