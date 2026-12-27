# 13장 (a) 의료비 곡선의 식을 가상 사망표로 다시 쓰기
import math


# 가상 사망표: 나이가 들수록 1년 사망확률이 지수로 커진다
q = [min(1.0, 0.0002 + 0.00002 * math.exp(0.095 * a)) for a in range(111)]
def surv(q, x, t):
    s = 1.0
    for a in range(x, x + t):
        s *= 1 - q[a]
    return s

def liability(q, x, base, grow=0.03, own=0.30, pi=0.0, r=0.015):
    """base = 40세 연 총진료비(만원). 돌려주는 값: (전체, 65세 이후)."""
    total = old = 0.0
    for t in range(1, 100 - x + 1):
        age = x + t
        cost = base * (1 + grow) ** (age - 40) * own
        v = cost * (1 + pi) ** t * surv(q, x, t) / (1 + r) ** t
        total += v
        if age >= 65:
            old += v
    return total, old


pv, old = liability(q, 35, 420)
print(f"가상 표, 35세: 부채 {pv:,.0f}만원, 65세 이후 {old / pv:.0%}")
for own in (0.10, 0.30, 1.00):
    print(f"  본인부담 {own:.0%}: {liability(q, 35, 420, own=own)[0]:,.0f}만원")
for g in (0.02, 0.03, 0.04):
    print(f"  한 살마다 {g:.0%}: {liability(q, 35, 420, grow=g)[0]:,.0f}만원")
z = liability(q, 35, 420)[0]
for pi in (0.0, 0.01, 0.02):
    v = liability(q, 35, 420, pi=pi)[0]
    print(f"  초과 물가 {pi:.0%}: {v:,.0f}만원 ({v / z:.2f}배)")

# 합계 곡선의 함정: 가상의 세 연령군
groups = [("45~54세", 900, 200), ("65~74세", 500, 400), ("85세 이상", 80, 700)]
print("연령군     사람(만 명)  1인당(만원)  합계(억원)")
for name, people, per in groups:
    print(f"{name:<8} {people:>8} {per:>10} {people * per:>12,}")
