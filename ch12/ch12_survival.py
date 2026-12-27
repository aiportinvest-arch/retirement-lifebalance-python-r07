"""생존 확률, 부부 생존, 계획 나이를 가상 사망표로 다시 쓴다."""

# 가상 사망표: 남편 쪽과 아내 쪽. 110세에 1
qa = [min(1.0, 0.00003 * 1.095 ** a) for a in range(110)] + [1.0]
qb = [min(1.0, 0.000015 * 1.097 ** a) for a in range(110)] + [1.0]


def surv(q, x, n):
    v = [1.0]
    for t in range(1, n + 1):
        v.append(v[-1] * (1 - q[x + t - 1]))
    return v


x, xs = 40, 38
n = 110 - x
Sa, Sb = surv(qa, x, n), surv(qb, xs, n)
either = [1 - (1 - a) * (1 - b) for a, b in zip(Sa, Sb)]
both = [a * b for a, b in zip(Sa, Sb)]


def plan(S, c):
    i = 0
    while i < len(S) - 1 and S[i] > c:
        i += 1
    return x + i


print("기대 나이 %.1f세" % (x + sum(Sa[1:]) + 0.5))
print("나이  본인   둘 중 한 명  둘 다")
for age in (70, 80, 90, 95, 100):
    t = age - x
    print("%3d  %4.1f%%   %5.1f%%     %4.1f%%" % (age, Sa[t] * 100, either[t] * 100, both[t] * 100))
print("더 오래 살 확률  본인  둘 중 한 명")
for c in (0.5, 0.25, 0.1, 0.05):
    print("  %3.0f%%          %3d    %3d" % (c * 100, plan(Sa, c), plan(either, c)))
print("항등식 either = Sa + Sb - both :", all(abs(e - (a + b - ab)) < 1e-12 for e, a, b, ab in zip(either, Sa, Sb, both)))
end = plan(Sa, 0.5)
print("중앙값 나이 %d세를 넘겨 살 확률 %.1f%%" % (end, Sa[end - x] * 100))
