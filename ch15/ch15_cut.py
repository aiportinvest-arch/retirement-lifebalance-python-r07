# 15장 (a) 감액 시나리오를 가상 사망표로 다시 쓰기
import math

q = [min(1.0, 0.0002 + 0.00002 * math.exp(0.095 * a)) for a in range(111)]
q[-1] = 1.0


def pension_rows(x, s, monthly, r=0.015):
    """(나이, 그해 연금의 지금 가치) 목록."""
    alive, rows = 1.0, []
    for t in range(1, 101 - x):
        alive *= 1 - q[x + t - 1]
        if t >= s - x:
            rows.append((x + t, 12 * monthly * alive / (1 + r) ** t))
    return rows


def with_cut(rows, x, cut, after):
    return sum(v * (1 - cut if age - x >= after else 1) for age, v in rows)


def yearly(d, n, r=0.015):
    """지금 가치 d 를 n 년 저축으로 바꾼 해마다의 금액."""
    return d / sum(1 / (1 + r) ** t for t in range(1, n + 1))


x = 35
rows = pension_rows(x, 65, 100)
base = sum(v for _, v in rows)
w = with_cut(rows, x, 0.20, 10)
print(f"가상 표, 35세: 감액 없음 {base:,.0f}만원, 감액 {w:,.0f}만원, 차이 {base - w:,.0f}만원")
print(f"10년 저축 {yearly(base - w, 10):,.0f}만원, 30년 저축 {yearly(base - w, 30):,.1f}만원")
print("감액 시작(년 뒤)별 줄어드는 값(감액률 20%)")
for after in (0, 10, 30, 35, 40, 50):
    print(f"  {after:>2}년 뒤: {base - with_cut(rows, x, 0.20, after):>7,.0f}만원")
print("개시 나이를 바꾼 경우(10년 뒤부터 20%)")
for s in (60, 65, 70):
    r = pension_rows(x, s, 100)
    b = sum(v for _, v in r)
    print(f"  {s}세 개시: {b:,.0f}만원 -> {with_cut(r, x, 0.20, 10):,.0f}만원")
