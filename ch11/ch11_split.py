"""인적자본을 주식 성분과 채권 성분으로 나누고 위험 비중을 자르는 식을 가상 가구로 다시 쓴다."""


def weight(beta, hc, fa, mu=0.06, r=0.02, gamma=5.0, sigma=0.18):
    k = (mu - r) / (gamma * sigma ** 2)
    raw = (k * (fa + hc) - beta * hc) / fa
    return k, raw, min(1.0, max(0.0, raw))


def band(hc, fa, **kw):
    """비중이 100%에서 0%로 내려가는 β 의 두 끝."""
    k = weight(0, hc, fa, **kw)[0]
    W = fa + hc
    return (k * W - fa) / hc, k * W / hc


hc, fa = 90000, 10000  # 만원, 가상
print("β    주식 성분  채권 성분  자르기 전  비중")
for beta in (0.0, 0.1, 0.2, 0.3, 0.4):
    k, raw, w = weight(beta, hc, fa)
    print("%.1f  %8.0f  %8.0f  %7.0f%%  %4.0f%%" % (beta, beta * hc, (1 - beta) * hc, raw * 100, w * 100))
lo, hi = band(hc, fa)
print("k %.1f%%, 전환 구간 β %.1f%% ~ %.1f%% (폭 %.1f%%p)" % (k * 100, lo * 100, hi * 100, (hi - lo) * 100))

print("\n구간의 폭은 금융자산/인적자본 이다")
for f in (5000, 10000, 30000, 90000):
    lo, hi = band(hc, f)
    print("  금융자산 %6d: %6.1f%% ~ %5.1f%%, 폭 %5.1f%%p" % (f, lo * 100, hi * 100, (hi - lo) * 100))

print("\n위험 회피 계수를 바꾸면")
for g in (3.0, 5.0, 8.0):
    lo, hi = band(hc, fa, gamma=g)
    print("  γ %.0f: %.1f%% ~ %.1f%%" % (g, lo * 100, hi * 100))
