# 해마다 점검 화면(K03·K05)의 판정과 분해를 입력을 바꿔 확인한다.
from ch24_screen import screen

def k03(age=0, **over):
    r = screen("K03", age, **over)
    return [[c["v"] if isinstance(c, dict) else c for c in row] for row in r["panels"][0]], r

rows, r = k03()
print(r["concl"])
for row in rows:
    print("  " + " | ".join(row))
print(r["so"][3])
for mean in (5, 11, 11.2, 12):
    rows, _ = k03(mean=mean)
    print("평균 공백 %4s개월: %s / %s → %s" % (mean, rows[0][1], rows[0][2], rows[0][3]))
rows, _ = k03(cover=60000)
print("보장 6억원을 넣으면:", " | ".join(rows[2]))
for age in (45, 62):
    rows, _ = k03(age)
    print("%d세: 비상자금 %s개월, 충당률 %s, 부족액 %s" % (age, rows[0][1], rows[1][1], rows[2][1]))

def k05(age=0, **over):
    r = screen("K05", age, **over)
    return dict(x[:2] for x in r["kpis"]), r["panels"][0], r["so"][3]

for label, age, over in (("처음 값", 0, {}), ("저축 0", 0, {"saved": 0}),
                         ("작년 할인율 2%", 0, {"lr": 2}), ("45세로 재생", 45, {})):
    k, items, so4 = k05(age, **over)
    print("[%s] %s → %s, 변화 %s" % (label, k["작년 순자산"], k["올해 순자산"], k["변화"]))
    print("  " + ", ".join("%s %s" % (i[0], format(round(i[1]), "+,")) for i in items))
    assert len(items) == 6
print(k05()[2])
