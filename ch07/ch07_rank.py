"""두 판의 점수를 비교하는 세 가지 셈을 표준 라이브러리로 다시 쓴다. 입력은 가상 업무 점수다."""
import math


def rank(v):
    """큰 값이 1위. 같은 값은 차지하는 자리의 평균 순위를 나눠 갖는다."""
    return [1 + sum(y > x for y in v) + (sum(y == x for y in v) - 1) / 2 for x in v]


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    n = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx = sum((a - mx) ** 2 for a in x)
    dy = sum((b - my) ** 2 for b in y)
    return n / math.sqrt(dx * dy) if dx and dy else 0.0


def spearman(x, y):
    return pearson(rank(x), rank(y))


# 가상 직업: 업무 여섯 개의 옛 판 점수와 새 판 점수
old = [0.70, 0.70, 0.60, 0.50, 0.35, 0.15]
new = [0.50, 0.62, 0.62, 0.60, 0.55, 0.35]

print("옛 판 순위", rank(old))
print("새 판 순위", rank(new))
print("순위 상관 %.3f, 점수 상관 %.3f" % (spearman(old, new), pearson(old, new)))
print("평균 %.3f -> %.3f" % (sum(old) / 6, sum(new) / 6))

print("\n업무별 차이와 '0.2 이상' 판정")
for a, b in zip(old, new):
    d = b - a
    print("  %.2f -> %.2f  차이 %+.20f  %s" % (a, b, d, "셈" if abs(d) >= 0.2 else "안 셈"))
strict = sum(abs(b - a) >= 0.2 for a, b in zip(old, new))
loose = sum(round(abs(b - a), 9) >= 0.2 for a, b in zip(old, new))
print("그대로 비교 %d개, 소수 9자리에서 반올림하고 비교 %d개" % (strict, loose))

print("\n업무 하나를 뺐을 때 순위 상관")
for i in range(6):
    x = old[:i] + old[i + 1:]
    y = new[:i] + new[i + 1:]
    print("  %d번 빼기 %.3f" % (i + 1, spearman(x, y)))
