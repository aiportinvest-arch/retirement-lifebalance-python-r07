# 위험 지도 화면(K01·K02·K04)을 나이와 입력을 바꿔 가며 돌린다.
from ch24_screen import screen

def val(cell):
    return cell["v"] if isinstance(cell, dict) else cell

def rows_of(r):
    return [[val(c) for c in row] for row in r["panels"][1]]

print("K01 나이별 1~3위(폭)")
for age in (35, 45, 55, 62, 75):
    print("  %d세: %s" % (age, " > ".join("%s %s" % (a[0], a[3]) for a in rows_of(screen("K01", age))[:3])))

print("K01 흔드는 폭을 바꾼 35세")
for size in (0.5, 1, 2):
    rows = rows_of(screen("K01", size=size))
    e = next(a for a in rows if a[0] == "소득 지속 확률")
    print("  ×%s: %s / 소득 지속 낮출 때 %s, 높일 때 %s"
          % (size, ", ".join(a[0] for a in rows[:4]), e[1], e[2]))
rh = next(a for a in rows_of(screen("K01")) if a[0] == "인적자본 할인 가산")
print("  인적자본 할인 가산: 낮출 때 %s, 높일 때 %s" % (rh[1], rh[2]))

print("K02 네 충격")
for age in (35, 45, 55):
    r = screen("K02", age)
    parts = ", ".join("%s %s만원" % (a[0], format(round(a[1]), ",")) for a in r["panels"][0])
    k = dict(x[:2] for x in r["kpis"])
    print("  %d세: %s | 합 %s, 버티는 %s" % (age, parts, k["충격 합"], k["버티는 개월"]))

r = screen("K04")
print("K04 35세 (칸, A, B, B−A)")
for row in r["panels"][0]:
    print("  " + " | ".join(row))
a, b = r["panels"][2]
cross = next(x for x, p, q in zip(a["xs"], a["ys"], b["ys"]) if q > p)
print("가정 B의 순자산이 A를 처음 넘는 나이: %d세" % cross)
assert rows_of(screen("K01"))[0][3] == "3.23억원"
print("확인: 35세 1위 폭 3.23억원")
