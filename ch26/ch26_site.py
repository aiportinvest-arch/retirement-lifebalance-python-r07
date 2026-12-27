# B08 화면의 순서를 나이별로 확인한다. 연결 주소는 읽지 않고 칸 이름과 금액만 본다.
# 나이를 넘기면 재생 막대를 그 나이까지 옮긴 것과 같다.
from ch24_screen import screen

def amounts(age, **over):
    return screen("B08", age, **over)["panels"][1]

def names(rows, n=6):
    return ", ".join(r[0] for r in rows[:n])

base = screen("B08")
print(base["concl"])
print("35세 칸:", ", ".join("%s %s" % tuple(r) for r in amounts(35)))
print("연결 줄 수:", len(base["panels"][0]))
print("주제:", " / ".join(r[1] for r in base["panels"][0]))

previous, first_fa = None, None
print("앞 셋이 바뀌는 나이")
for age in range(35, 101):
    top = names(amounts(age), 3)
    if top != previous:
        print("  %d세: %s" % (age, top))
        previous = top
    if first_fa is None and top.startswith("금융자산"):
        first_fa = age
ra = {amounts(a)[[r[0] for r in amounts(a)].index("퇴직·개인연금")][1] for a in (35, 55, 75)}
print("35·55·75세의 퇴직·개인연금 칸:", ", ".join(ra))
print("주택 8억원을 넣은 35세:", names(amounts(35, home=80000)))
assert first_fa == 53
print("확인: 금융자산이 처음 맨 앞에 오는 나이 53세")
