"""인적자본 식을 다시 쓰고, 빠지는 몫의 크기가 순서에 따라 어떻게 달라지는지 본다. 입력은 가상이다."""
from itertools import permutations

# 손계산 예: 연 100, 3년, 할인율 5%
pv3 = sum(100 / 1.05 ** t for t in (1, 2, 3))
print("손계산 3년 연금계수 %.6f" % (pv3 / 100))

INCOME, YEARS, G, E, R, Q = 6000.0, 25, 0.01, 0.99, 0.02, 0.004
# Q 는 해마다 같은 가상 사망확률이다

def human_capital(surv=True, keep=True, disc=True):
    total = 0.0
    for t in range(1, YEARS + 1):
        v = INCOME * (1 + G) ** t
        if surv:
            v *= (1 - Q) ** t
        if keep:
            v *= E ** t
        if disc:
            v /= (1 + R) ** t
        total += v
    return total

full = human_capital()
gross = human_capital(False, False, False)
print("성장만 넣은 합 %.0f  세 가지를 모두 넣은 값 %.0f" % (gross, full))

NAMES = {"surv": "생존", "keep": "소득지속", "disc": "할인"}
for order in permutations(("surv", "keep", "disc")):
    on = dict(surv=False, keep=False, disc=False)
    prev, parts = gross, []
    for key in order:
        on[key] = True
        cur = human_capital(**on)
        parts.append("%s %5.0f" % (NAMES[key], prev - cur))
        prev = cur
    print(" -> ".join(NAMES[k] for k in order).ljust(18), "|", ", ".join(parts))

base = human_capital()
for label, name, delta in (("소득지속 -1%p", "E", -0.01), ("성장률 -1%p", "G", -0.01),
                           ("할인율 +1%p", "R", 0.01)):
    old = globals()[name]
    globals()[name] = old + delta
    print("%s: %+.0f" % (label, human_capital() - base))
    globals()[name] = old
