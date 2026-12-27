"""한 사람에게 금융자산 경로가 둘 생기는 까닭을 가상 가구로 보인다."""

income, spend = 5000, 2800          # 가상 가구(만원)
debt, years_to_retire = 20000, 27
r, fa0 = 0.015, 8000
payment = debt / years_to_retire    # 균등 상환액


def path(saving_of, n):
    """해마다 FA = 전년 × (1+r) + 그해 저축."""
    fa, out = fa0, [fa0]
    for k in range(1, n + 1):
        fa = fa * (1 + r) + saving_of(k)
        out.append(fa)
    return out


half = round((income - spend) / 2 / 100) * 100      # 보장 계산의 저축
cover = path(lambda k: half, years_to_retire)
full = path(lambda k: income - spend - payment, years_to_retire)
print(f"보장 쪽 저축 {half:,}만원, 비중 쪽 저축 "
      f"{income - spend - payment:,.0f}만원(임금 성장 없음)")
for k in (0, 10, 20, 27):
    print(f"{35 + k}세: 보장 경로 {cover[k]:>9,.0f}  "
          f"비중 경로 {full[k]:>9,.0f}  차이 {full[k] - cover[k]:>8,.0f}")


def weight(fa, hc, mu=0.05, gamma=4, sigma=0.17, beta=0.1):
    k = (mu - r) / (gamma * sigma * sigma)
    raw = (k * (fa + hc) - beta * hc) / fa
    return raw, min(1.0, max(0.0, raw))


# 인적자본을 45세에 6억원이라 두고 두 금융자산을 각각 넣어 본다
for label, fa in (("보장 경로 FA", cover[10]), ("비중 경로 FA", full[10])):
    raw, w = weight(fa, 60000)
    print(f"{label} {fa:,.0f}: 자르기 전 {raw:.0%}, 주식 비중 {w:.0%}")
