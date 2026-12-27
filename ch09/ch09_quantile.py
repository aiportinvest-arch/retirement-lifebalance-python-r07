"""소득 공백의 분위 식을 다시 쓰고, 평균이 같은 다른 분포와 견준다. 가구는 가상이다."""
import math
import random

spend_year, support, assets, usable = 3600, 60, 9000, 0.5
mean = 5.0


def quantile(m, p):
    """지수분포에서 확률 p 로 공백이 끝나는 개월 수."""
    return -m * math.log(1 - p)


short = max(0, spend_year / 12 - support)
liquid = assets * usable
print("월 부족액 %.0f만원, 유동자산 %.0f만원, 버티는 기간 %.1f개월" % (short, liquid, liquid / short))

random.seed(1)
N = 200000
samples = {
    "지수": [random.expovariate(1 / mean) for _ in range(N)],
    "감마(모양 4)": [random.gammavariate(4, mean / 4) for _ in range(N)],
    "감마(모양 0.5)": [random.gammavariate(0.5, mean / 0.5) for _ in range(N)],
}
print("\n평균 %.0f개월인 세 분포의 분위(개월)" % mean)
print("%-14s %6s %6s %6s %8s" % ("분포", "50%", "90%", "99%", "평균"))
for name, xs in samples.items():
    xs.sort()
    print("%-14s %6.1f %6.1f %6.1f %8.2f" % (name, xs[N // 2], xs[int(N * .9)], xs[int(N * .99)], sum(xs) / N))
print("%-14s %6.1f %6.1f %6.1f" % ("지수(식)", quantile(mean, .5), quantile(mean, .9), quantile(mean, .99)))

print("\n이미 k개월을 쉰 사람에게 남은 평균 개월(지수 표본)")
for k in (0, 3, 6, 12):
    rest = [x - k for x in samples["지수"] if x > k]
    print("  k=%2d  남은 평균 %.2f  해당 %.1f%%" % (k, sum(rest) / len(rest), len(rest) / N * 100))

print("\n유동자산이 90% 분위를 덮는 평균 개월의 상한")
limit = liquid / short / math.log(10)
print("  %.2f개월" % limit)
for m in (limit - 0.5, limit, limit + 0.5):
    print("  평균 %.2f -> 필요 자금 %.0f만원, 덮는 비율 %.0f%%" % (m, quantile(m, .9) * short, liquid / (quantile(m, .9) * short) * 100))
