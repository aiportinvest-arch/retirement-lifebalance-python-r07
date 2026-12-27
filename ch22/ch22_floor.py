"""바닥 = 은퇴 뒤 필수지출 현재가치 − 공적연금 현재가치 (가상 생명표)."""
import math

# 가상 사망확률(남·녀): 여성은 남성보다 5살 젊은 것처럼 둔다
def q(age, female=False):
    a = age - 5 if female else age
    return min(1.0, 0.0006 * math.exp(0.078 * (a - 30)))


def surv(x, n, female=False):
    s = [1.0]
    for t in range(1, n + 1):
        s.append(s[-1] * (1 - q(x + t - 1, female)))
    return s


def floor(x=35, xs=34, spend=2800, ratio=0.75, R=62, start=65,
          pension=100, r=0.015, couple=True, end=100):
    n = end - x
    me, sp = surv(x, n), surv(xs, n, female=True)
    L = dur = pa = 0.0
    for t in range(1, n + 1):
        d = (1 + r) ** t
        if x + t > R:                       # 은퇴 뒤 지출만
            both = me[t] * sp[t]
            one = me[t] * (1 - sp[t]) + sp[t] * (1 - me[t])
            w = both + 0.67 * one if couple else me[t]
            v = spend * ratio * w / d
            L += v
            dur += t * v
        if t >= start - x:                  # 공적연금은 본인 생존만
            pa += 12 * pension * me[t] / d
    return L, pa, max(0.0, L - pa), dur / L / (1 + r)


assets = 8000 + 3000
L, pa, f, dur = floor()
print(f"지출 {L:,.0f} − 연금 {pa:,.0f} = 바닥 {f:,.0f}(만원)")
print(f"듀레이션 {dur:.1f}년, 성장 몫 {assets - f:,.0f}")
for label, kw in (("금리 0.5%", dict(r=0.005)), ("금리 2.5%", dict(r=0.025)),
                  ("배우자 없음", dict(couple=False)),
                  ("은퇴 65세", dict(R=65))):
    f2 = floor(**kw)[2]
    print(f"{label:<8} 바닥 {f2:>8,.0f}  ({f2 / f - 1:+.0%})")
up, down = floor(r=0.025)[2] / f - 1, floor(r=0.005)[2] / f - 1
print(f"듀레이션 어림 ±{dur:.0f}% 대 실제 {down:+.0%} / {up:+.0%}")
