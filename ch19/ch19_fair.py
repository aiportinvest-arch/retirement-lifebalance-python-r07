"""종신연금 공정가와 스스로 꺼내기를 가상 생명표로 다시 쓴다."""
import math
import random

# 가상 사망확률: 나이가 9년 늘 때마다 약 두 배(110세에 1)
q = [min(1.0, 0.0006 * math.exp(0.078 * (a - 30))) if a < 110 else 1.0
     for a in range(111)]


def surv(x, n):
    """x세가 0..n년 뒤 살아 있을 확률 목록."""
    s = [1.0]
    for t in range(1, n + 1):
        s.append(s[-1] * (1 - q[x + t - 1]))
    return s


def price(x, r, end=110):
    """해마다 살아 있으면 1을 받는 흐름의 지금 가치."""
    s = surv(x, end - x)
    return sum(s[t] / (1 + r) ** t for t in range(1, len(s)))


def ruin(x, r, prem, vol, paths=4000, seed=1):
    """공정가만큼의 돈에서 해마다 1/공정가를 꺼낼 때 살아서 바닥날 비율."""
    pay, s, rng, bad = 1 / price(x, r), surv(x, 110 - x), random.Random(seed), 0
    for _ in range(paths):
        u, w, k = rng.random(), 1.0, 1
        while k < len(s) and s[k] > u:          # 뽑은 u 보다 생존확률이 크면 생존
            w = w * (1 + r + prem + vol * rng.gauss(0, 1)) - pay
            if w < -1e-9:
                bad += 1
                break
            k += 1
    return bad / paths


for r in (0.0, 0.015, 0.03):
    p = price(65, r)
    print(f"금리 {r:.1%}: 공정가 {p:6.2f}, 지급률 {1 / p:.2%}")
print(f"100세에서 끊으면 {price(65, 0.015, 100):.2f}")
print(f"80세 사망 크레딧 q/(1-q) = {q[80] / (1 - q[80]):.2%}")
for prem, vol in ((0.01, 0.08), (0.0, 0.0), (0.0, 0.08)):
    print(f"초과 {prem:.0%}, 변동 {vol:.0%}: 바닥날 비율 "
          f"{ruin(65, 0.015, prem, vol):.1%}")

