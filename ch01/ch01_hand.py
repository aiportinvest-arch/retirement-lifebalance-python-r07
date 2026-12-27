"""가상 가구의 대차대조표를 표준 라이브러리로 다시 쓴다. 입력과 사망표는 모두 가상이다."""

def q_virtual(age):
    """가상 사망표: 나이가 들수록 한 해 사망확률이 9%씩 커진다."""
    return 1.0 if age >= 100 else min(1.0, 0.0004 * 1.09 ** (age - 30))

def survive(x, t):
    s = 1.0
    for a in range(x, x + t):
        s *= 1 - q_virtual(a)
    return s

def pv(x, r, amount, first, last, extra=1.0):
    """t = first..last 해에 amount(t)를 받을 때의 지금 가치."""
    total = 0.0
    for t in range(first, last + 1):
        total += amount(t) * survive(x, t) * extra ** t / (1 + r) ** t
    return total

HOUSE = dict(x=40, R=60, s=65, income=6000, spend=3000, ret=0.7,
             fa=10000, ra=5000, home=30000, debt=15000, pension=80)

def sheet(h, r=0.015, e=0.995):
    n, x = 100 - h["x"], h["x"]
    hc = pv(x, r, lambda t: h["income"], 1, h["R"] - x, e)
    pa = pv(x, r, lambda t: 12 * h["pension"], h["s"] - x, n)
    spend = pv(x, r, lambda t: h["spend"] * (h["ret"] if x + t > h["R"] else 1), 1, n)
    assets = dict(HC=hc, FA=h["fa"], RA=h["ra"], PA=pa, H=h["home"])
    debts = dict(D=h["debt"], L=spend)
    return assets, debts, sum(assets.values()) - sum(debts.values())

assets, debts, nw = sheet(HOUSE)
for name, v in {**assets, **debts}.items():
    print("%-3s %8.0f만원" % (name, v))
ledger = HOUSE["fa"] + HOUSE["ra"] + HOUSE["home"] - HOUSE["debt"]
print("가계부식 순자산 %6.0f만원" % ledger)
print("평생 순자산     %6.0f만원  차이 %6.0f만원" % (nw, nw - ledger))
for label, kw in (("할인율 +1%p", dict(r=0.025)), ("할인율 -1%p", dict(r=0.005)),
                  ("소득지속 -1%p", dict(e=0.985))):
    a2, d2, nw2 = sheet(HOUSE, **kw)
    print("%s  순자산 %+7.0f  (자산 %+7.0f, 부채 %+7.0f)" % (
        label, nw2 - nw, sum(a2.values()) - sum(assets.values()),
        sum(d2.values()) - sum(debts.values())))
