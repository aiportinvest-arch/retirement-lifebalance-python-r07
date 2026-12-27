"""듀레이션 어림과 다시 계산의 차이를 가상의 두 흐름으로 본다. 모든 수는 가상이다."""

def pv(flows, r):
    return sum(amount / (1 + r) ** t for t, amount in flows)

def duration(flows, r, h=0.0001):
    """수치 미분으로 낸 수정 듀레이션."""
    return -(pv(flows, r + h) - pv(flows, r - h)) / (2 * h) / pv(flows, r)

ASSET = [(t, 10000) for t in range(1, 21)]      # 20년 동안 해마다 10,000을 받는다
DEBT = [(t, 2500) for t in range(1, 51)]       # 50년 동안 해마다 2,500을 쓴다
R0 = 0.015

A, L = pv(ASSET, R0), pv(DEBT, R0)
da, dl = duration(ASSET, R0), duration(DEBT, R0)
print("자산 %.0f (듀레이션 %.1f)  부채 %.0f (듀레이션 %.1f)" % (A, da, L, dl))
print("순자산 %.0f" % (A - L))
print("1차 어림의 기울기(1%%p당) %+.0f" % (-(da * A - dl * L) * 0.01))
print()
print("이동     어림      다시 계산   차이")
for shift in (-0.015, -0.01, -0.005, 0.0, 0.005, 0.01, 0.015):
    approx = -(da * A - dl * L) * shift
    exact = pv(ASSET, R0 + shift) - pv(DEBT, R0 + shift) - (A - L)
    print("%+.1f%%p %+8.0f %+10.0f %+8.0f" % (shift * 100, approx, exact, exact - approx))

best = max((s / 1000 for s in range(-150, 151)),
           key=lambda s: pv(ASSET, R0 + s / 10) - pv(DEBT, R0 + s / 10))
value = pv(ASSET, R0 + best / 10) - pv(DEBT, R0 + best / 10)
print()
print("순자산이 가장 큰 이동 %+.2f%%p, 그때 순자산 %.0f" % (best * 10, value))
