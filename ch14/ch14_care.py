# 14장 (a) 간병비의 기댓값과 분포를 가상 사망표로 다시 쓰기
import math, random

q = [min(1.0, 0.0002 + 0.00002 * math.exp(0.095 * a)) for a in range(111)]
q[-1] = 1.0


def surv_vec(x, mult=None):
    s = [1.0]
    for t in range(1, 101 - x):
        s.append(s[-1] * (1 - q[x + t - 1]))
    return s


def expected(x, monthly, need, start, dur, pi=0.01, r=0.015):
    """닫힌 식: 해마다 (간병 중일 확률 × 생존) × 연 비용 ÷ 할인."""
    ages = range(start - 5, start + 6)
    s, total = surv_vec(x), 0.0
    for t in range(1, 101 - x):
        k = sum(1 for a in ages if a <= x + t < a + dur)
        pr = need * k / len(ages) * s[t]
        total += 12 * monthly * (1 + pi) ** t * pr / (1 + r) ** t
    return total


def simulate(x, monthly, need, start, dur, pi=0.01, r=0.015, n=20000):
    rnd, s, out = random.Random(7), surv_vec(x), []
    for _ in range(n):
        u_need, u_start, u_death = rnd.random(), rnd.random(), rnd.random()
        v = 0.0
        if u_need < need:
            a0 = start - 5 + int(u_start * 11)
            for a in range(a0, min(a0 + dur, 101)):
                t = a - x
                if s[t] > u_death:
                    v += 12 * monthly * ((1 + pi) / (1 + r)) ** t
        out.append(v)
    return sorted(out)


pv = simulate(35, 250, 0.35, 83, 5)
mean = sum(pv) / len(pv)
print(f"가상 표, 35세: 닫힌 식 {expected(35, 250, 0.35, 83, 5):,.0f}만원, 모의 평균 {mean:,.0f}만원")
print(f"한 푼도 안 드는 경로 {sum(v == 0 for v in pv) / len(pv):.0%}")
for p in (0.50, 0.80, 0.90, 0.99):
    print(f"  {p:.0%} 분위: {pv[int(p * (len(pv) - 1))]:,.0f}만원")
for dur in (2, 5, 8):
    a = simulate(35, 250, 0.35, 83, dur)
    print(f"기간 {dur}년: 평균 {sum(a) / len(a):,.0f}만원, 90% 준비금 {a[int(0.9 * (len(a) - 1))]:,.0f}만원")
