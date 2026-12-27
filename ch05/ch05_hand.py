"""agePath 의 저축 규칙을 열 해짜리 가상 가구로 다시 쓴다. 모든 수는 가상이다."""

AGE0, RETIRE, PENSION_AGE, LAST = 50, 56, 59, 61
INCOME, SPEND, RET, PENSION = 5000, 3600, 0.8, 100
FA0, DEBT0, R = 1000, 12000, 0.02

def path(income=INCOME, spend=SPEND, debt0=DEBT0):
    rows, fa = [], FA0
    repay = debt0 / (RETIRE - AGE0)
    for age in range(AGE0, LAST + 1):
        k = age - AGE0
        if k:
            pay = income if age <= RETIRE else 0
            pension = 12 * PENSION if age >= PENSION_AGE else 0
            cost = spend * (RET if age > RETIRE else 1)
            fa = fa * (1 + R) + pay + pension - cost - (repay if age <= RETIRE else 0)
        debt = debt0 * max(0, 1 - k / (RETIRE - AGE0))
        shown_fa, shown_debt = max(fa, 0), debt + max(-fa, 0)
        rows.append((age, fa, shown_fa, debt, shown_debt))
    return rows

print("해마다 상환 %.0f만원" % (DEBT0 / (RETIRE - AGE0)))
print("나이  굴린값   자산칸  대출   부채칸")
for age, fa, shown, debt, total in path():
    print("%d  %7.0f %7.0f %6.0f %6.0f" % (age, fa, shown, debt, total))

low = min(path(), key=lambda row: row[1])
print("가장 낮은 나이 %d세, 굴린 값 %.0f" % (low[0], low[1]))
print("지출 10%% 많으면 %d세 굴린 값 %.0f" % (LAST, path(spend=SPEND * 1.1)[-1][1]))
print("대출이 없으면 %d세 굴린 값 %.0f" % (LAST, path(debt0=0)[-1][1]))
