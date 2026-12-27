# 17장 (a) 필요 보장액과 장해 공백을 가상 사망표로 다시 쓰기
import math

q = [min(1.0, 0.0002 + 0.00002 * math.exp(0.095 * a)) for a in range(111)]
q[-1] = 1.0
R = 0.015


def surv(x, n):
    s = [1.0]
    for t in range(1, n + 1):
        s.append(s[-1] * (1 - q[x + t - 1]))
    return s


def death_need(spend=2800, ratio=0.67, years=40, edu=800, edu_years=18,
               debt=20000, fa=8000, pension=60, xs=34):
    s = surv(xs, max(years, edu_years))
    family = sum(spend * ratio * s[t] / (1 + R) ** t for t in range(1, years + 1))
    school = sum(edu / (1 + R) ** t for t in range(1, edu_years + 1))
    survivor = sum(12 * pension * s[t] / (1 + R) ** t for t in range(1, years + 1))
    raw = family + school + debt - fa - survivor
    return dict(family=family, school=school, survivor=survivor, need=max(0.0, raw))


def disability_gap(years, rep=0.7, income=5000, benefit=50, fa=8000, x=35, retire=62):
    n = min(years, retire - x)
    s = surv(x, n)
    pv = sum(s[t] / (1 + R) ** t for t in range(1, n + 1))
    return max(0.0, (income * rep - 12 * benefit) * pv - fa)


c = death_need()
print(f"가상 표: 가족 지출 {c['family']:,.0f} + 교육 {c['school']:,.0f} + 부채 20,000"
      f" − 금융 8,000 − 유족연금 {c['survivor']:,.0f} = {c['need']:,.0f}만원")
for p in (60, 50, 40, 0):
    print(f"  유족연금 월 {p}만원: {death_need(pension=p)['need']:,.0f}만원")
for y in (10, 20, 30, 40, 50):
    print(f"  지원 {y}년: {death_need(years=y)['need']:,.0f}만원")
for years in (1, 3, 10, 27, 40):
    print(f"장해 {years:>2}년: 공백 {disability_gap(years):,.0f}만원")
