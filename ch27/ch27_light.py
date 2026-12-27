# 문턱 판정과 한 해 분해를 표준 라이브러리로 다시 쓴다. 금액은 가상이다(만원).
import math

def threshold(mean, q=0.9):          # 평균 mean 개월 지수분포의 q 분위
    return -mean * math.log(1 - q)

def months(fa, usable, monthly_spend, support):
    short = max(0.0, monthly_spend - support)
    return float("inf") if short == 0 else fa * usable / short

have = months(fa=6000, usable=0.5, monthly_spend=250, support=80)
print("버티는 개월 %.1f" % have)
print("평균 공백  필요 개월(90%)  판정")
for mean in (3, 5, 8, 12):
    need = threshold(mean)
    print("%6d개월 %12.1f     %s" % (mean, need, "문턱 위" if have >= need else "문턱 아래"))
print("판정이 뒤집히는 평균 공백 %.2f개월" % (have / math.log(10)))

# 한 해 순자산 변화의 분해: 여섯 몫을 더하면 전체와 같다
def value(income, years, rate):      # 남은 years 년 소득의 현재가치
    return sum(income / (1 + rate) ** t for t in range(1, years + 1))

last = dict(fa=8000, debt=15000, years=25, rate=0.015)
now = dict(fa=9500, debt=14200, years=24, rate=0.02)
saved, income = 1100, 5000
nw = lambda s, rate: s["fa"] - s["debt"] + value(income, s["years"], rate)
total = nw(now, now["rate"]) - nw(last, last["rate"])
parts = {
    "시장": now["fa"] - last["fa"] - saved,
    "저축": saved,
    "대출 상환": last["debt"] - now["debt"],
    "인적자본(같은 할인율)": value(income, now["years"], last["rate"]) - value(income, last["years"], last["rate"]),
    "가정 변경": value(income, now["years"], now["rate"]) - value(income, now["years"], last["rate"]),
}
for name, amount in parts.items():
    print("  %-20s %+9.0f" % (name, amount))
print("몫의 합 %+.0f, 전체 %+.0f" % (sum(parts.values()), total))
assert abs(sum(parts.values()) - total) < 1e-6

# 저축 입력만 바꾸면 시장 몫이 반대로 움직여 전체는 그대로다
for s in (0, 1100, 3000):
    print("저축 %4d: 시장 %+5d, 저축+시장 %+d" % (s, now["fa"] - last["fa"] - s, now["fa"] - last["fa"]))
