# 18장 (a) 나이별 보장 곡선을 가상 사망표로 다시 쓰기
import math

q = [min(1.0, 0.0002 + 0.00002 * math.exp(0.095 * a)) for a in range(111)]
q[-1] = 1.0
R = 0.015


def need_at(xs, fa, debt, edu_years, pension=60, spend=2800, years=40, edu=800):
    alive, family, survivor = 1.0, 0.0, 0.0
    for t in range(1, years + 1):
        alive *= 1 - q[min(xs + t - 1, 110)]
        family += spend * 0.67 * alive / (1 + R) ** t
        survivor += 12 * pension * alive / (1 + R) ** t
    school = sum(edu / (1 + R) ** t for t in range(1, edu_years + 1))
    return max(0.0, family + school + debt - fa - survivor)


def cover_path(saving=1100, pension=60, x=35, xs=34, retire=62, fa=8000, debt=20000, edu=18):
    rows, money = [], fa
    for k in range(retire - x + 1):
        if k > 0:
            money = money * (1 + R) + saving
        left = debt * max(0.0, 1 - k / (retire - x))
        rows.append((x + k, need_at(xs + k, money, left, max(0, edu - k), pension), money, left))
    return rows


def first(rows, limit):
    return next((age for age, need, *_ in rows if need <= limit), None)


path = cover_path()
for age, need, money, left in path[::5]:
    print(f"{age}세: 필요 {need:>7,.0f}  금융자산 {money:>7,.0f}  남은 부채 {left:>7,.0f}")
print(f"절반 아래 {first(path, path[0][1] / 2)}세, 0 이 되는 나이 {first(path, 0)}세")
for label, kw in (("저축 0", dict(saving=0)), ("저축 600", dict(saving=600)),
                  ("유족연금 40", dict(pension=40))):
    r = cover_path(**kw)
    print(f"{label}: 0 이 되는 나이 {first(r, 0)}, 62세 필요액 {r[-1][1]:,.0f}만원")
