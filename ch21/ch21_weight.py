"""총자산 기준 주식 비중 식과 β 전환 구간을 파이썬으로 다시 쓴다."""


def risk_weight(mu, r, gamma, sigma, W, beta, hc, fa):
    k = (mu - r) / (gamma * sigma * sigma)
    if fa > 0:
        raw = (k * W - beta * hc) / fa
    else:
        raw = float("inf") if k * W - beta * hc > 0 else 0.0
    return k, raw, min(1.0, max(0.0, raw))


# 시험의 손계산: k=0.3125, w=0.53125
k, raw, w = risk_weight(0.06, 0.01, 4, 0.2, 1000, 0.2, 500, 400)
print(f"손계산 확인: k={k}, w={w}")

# 가상 가구(만원): 금융자산 8,000, 인적자본 125,000
fa, hc = 8000, 125000
W = fa + hc
base = dict(mu=0.05, r=0.015, gamma=4, sigma=0.17, W=W, hc=hc, fa=fa)
k, _, _ = risk_weight(beta=0, **base)
lo = (k * W - fa) / hc          # 비중이 100% 아래로 내려오기 시작하는 β
hi = k * W / hc                 # 비중이 0%가 되는 β
print(f"k={k:.4f}, 주식 목표 k×W={k * W:,.0f}")
print(f"전환 구간 β {lo:.2%} ~ {hi:.2%}, 폭 {hi - lo:.2%} (= FA/HC)")
for b in (0.0, 0.1, 0.25, 0.28, 0.30, 0.34):
    _, raw, w = risk_weight(beta=b, **base)
    print(f"β {b:>4.0%}: 자르기 전 {raw:>5.0%}  비중 {w:>4.0%}")

# 금융자산이 늘수록 전환 구간이 넓어진다(총자산은 그대로)
for f in (8000, 33000, 66000):
    h = W - f
    lo, hi = (k * W - f) / h, k * W / h
    print(f"FA {f:>6,}: β {max(lo, 0):>5.1%} ~ {hi:>5.1%}")

# 기대수익·위험 회피·변동성은 k 하나로만 들어간다
for label, mu, g, s in (("처음", .05, 4, .17), ("γ 2", .05, 2, .17),
                        ("σ 12%", .05, 4, .12), ("μ 4%", .04, 4, .17)):
    kk = (mu - 0.015) / (g * s * s)
    print(f"{label:<6} k={kk:.3f}")
