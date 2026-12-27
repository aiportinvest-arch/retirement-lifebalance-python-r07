# 16장 (a) 가족 돌봄의 숨은 비용을 가상 가구로 다시 쓰기
import math

q = [min(1.0, 0.0002 + 0.00002 * math.exp(0.095 * a)) for a in range(111)]
q[-1] = 1.0


def alive(x, t):
    s = 1.0
    for a in range(x, x + t):
        s *= 1 - q[a]
    return s


def hidden_cost(x, income, pension, hours, years, work=0.6, pcut=0.03, retire=62, s=65, r=0.015):
    """돌려주는 값: (소득 손실, 연금 손실, 실제로 센 햇수)."""
    frac = min(1.0, hours * work / 40)
    n = min(years, max(0, retire - x))
    lost = sum(income * frac * alive(x, k) / (1 + r) ** k for k in range(1, n + 1))
    pen = 0.0
    if frac > 0 and n > 0:
        pen = sum(12 * pension * pcut * alive(x, t) / (1 + r) ** t
                  for t in range(max(1, s - x), 101 - x))
    return lost, pen, n


li, lp, n = hidden_cost(35, 5000, 100, 16, 4)
print(f"가상 가구: 소득 손실 {li:,.0f} + 연금 손실 {lp:,.0f} = {li + lp:,.0f}만원")
print(f"돌봄 1시간의 값 {(li + lp) / (16 * 52 * n) * 10000:,.0f}원")
print("주당 시간 × 햇수 (만원)")
print("  시간 " + "".join(f"{y:>8}년" for y in (1, 4, 10)))
for h in (8, 16, 24, 40):
    row = [sum(hidden_cost(35, 5000, 100, h, y)[:2]) for y in (1, 4, 10)]
    print(f"  {h:>3} " + "".join(f"{v:>9,.0f}" for v in row))
for x in (50, 60, 62):
    li, lp, n = hidden_cost(x, 5000, 100, 16, 4)
    print(f"{x}세에 시작: 센 햇수 {n}년, 비용 {li + lp:,.0f}만원")
