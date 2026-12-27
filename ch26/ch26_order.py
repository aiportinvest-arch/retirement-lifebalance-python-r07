# 칸을 금액 순서로 세우는 식과, 그 순서가 뒤집히는 조건을 다시 쓴다. 금액은 가상이다(만원).

def order(amounts):
    return [k for k, _ in sorted(amounts.items(), key=lambda kv: -kv[1])]

NOW = {"주택": 30000, "부채": 12000, "퇴직연금": 2000,
       "공적연금": 14000, "필수지출": 70000, "금융자산": 9000}
print("지금 순서:", " > ".join(order(NOW)))

# 금융자산은 해마다 저축이 쌓이고, 필수지출 부채와 대출은 남은 해가 줄어 작아진다(가상 규칙)
def later(years, saving=2200, pay=600, shrink=1500):
    a = dict(NOW)
    a["금융자산"] = NOW["금융자산"] + saving * years
    a["부채"] = max(0, NOW["부채"] - pay * years)
    a["필수지출"] = max(0, NOW["필수지출"] - shrink * years)
    return a

for years in (5, 10, 15, 20):
    print("%2d년 뒤 앞 셋: %s" % (years, ", ".join(order(later(years))[:3])))

first = next(y for y in range(60) if order(later(y))[0] == "금융자산")
print("금융자산이 처음 맨 앞에 오는 해:", first)
for saving in (1200, 2200, 3200):
    f = next(y for y in range(80) if order(later(y, saving=saving))[0] == "금융자산")
    print("  연 저축 %d만원이면 %d년 뒤" % (saving, f))

# 순자산에 주는 부호를 붙이면 '크기 순'과 '순자산을 깎는 순'은 다른 목록이 된다
SIGN = {"부채": -1, "필수지출": -1}
signed = {k: v * SIGN.get(k, 1) for k, v in NOW.items()}
print("부호를 붙인 순서:", " > ".join(order(signed)))
