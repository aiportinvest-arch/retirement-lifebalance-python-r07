# 평탄 재량 소비를 표준 라이브러리로 다시 쓴다. 사망표와 가구는 가상이다.
import math

# 가상 사망표: 나이 a 의 1년 사망확률(지수적으로 커지는 꼴), 100세 이후는 셈하지 않는다
def q(a):
    return min(1.0, 0.0004 * math.exp(0.085 * (a - 30)))

def survival(x, n):
    s = [1.0]
    for t in range(1, n + 1):
        s.append(s[-1] * (1 - q(x + t - 1)))
    return s

X, R, CLAIM = 40, 60, 65                     # 가상 가구: 나이, 은퇴, 연금 개시
INCOME, SPEND, FA, DEBT, PENSION = 6000, 3200, 9000, 12000, 90   # 만원(연금은 월액)
RATE, KEEP = 0.015, 0.995

def resources(keep=KEEP, bequest=0.0):
    n = 100 - X
    s = survival(X, n)
    disc = [(1 + RATE) ** -t for t in range(n + 1)]
    hc = sum(INCOME * s[t] * keep ** t * disc[t] for t in range(1, R - X + 1))
    pa = sum(12 * PENSION * s[t] * disc[t] for t in range(CLAIM - X, n + 1))
    lb = sum(SPEND * (0.75 if X + t > R else 1) * s[t] * disc[t] for t in range(1, n + 1))
    factor = sum(s[t] * disc[t] for t in range(1, n + 1))
    res = FA + hc + pa - lb - DEBT - bequest * disc[n]
    return res, factor, hc

def level_now(keep=KEEP, bequest=0.0, liquid=0.05):
    res, factor, _ = resources(keep, bequest)
    level = max(0.0, res / factor)
    now = max(0.0, min(level, INCOME - SPEND + FA * liquid))
    return level, now

res, factor, hc = resources()
level, now = level_now()
print("나눠 쓸 자원 %.0f만원, 연금계수 %.2f" % (res, factor))
print("평탄 %.0f만원, 올해 상한 %.0f만원, 지금 가능 %.0f만원" % (level, INCOME - SPEND + FA * 0.05, now))

# 확인: 평탄액을 살아 있는 해마다 쓰면 현재가치가 자원과 같다
s = survival(X, 100 - X)
spent = sum(level * s[t] / (1 + RATE) ** t for t in range(1, 101 - X))
assert abs(spent - res) < 1e-6
print("평탄액 지출의 현재가치 %.0f만원 = 자원" % spent)

print("\n소득 지속 확률  인적자본  평탄 재량 소비")
for keep in (0.999, 0.995, 0.99, 0.98, 0.97):
    print("%11.1f%% %8.0f %10.0f" % (keep * 100, resources(keep)[2], level_now(keep)[0]))

print("\n남길 돈(오늘 가치)  평탄 재량 소비")
for b in (0, 10000, 20000, 40000):
    print("%10d만원 %12.0f" % (b, level_now(bequest=b)[0]))
