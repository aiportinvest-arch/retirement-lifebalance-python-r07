"""한 해에 뽑는 난수의 수를 고정하면 조건 비교가 같은 경로끼리의 비교가 된다."""
import math
import random


def simulate(paths=4000, seed=41, job=0.02, share=0.4, sigma=0.17,
             spend=4300, fixed_draws=True):
    """가상 가구: 27년 일하고 30년 은퇴(생존은 단순화). 바닥난 경로 집합."""
    rng, broke = random.Random(seed), set()
    for i in range(paths):
        w = 11000.0
        for t in range(1, 58):
            market = 0.05 + sigma * rng.gauss(0, 1)
            if fixed_draws or (t <= 27 and job > 0):
                lost = rng.random() < job * (3 if market < 0.05 - sigma else 1)
            else:
                lost = False                  # 필요 없으면 뽑지 않는 방식
            ret = 0.015 + share * (market - 0.015)
            w *= 1 + (ret if w > 0 else 0.015)
            if t <= 27:
                w += 5000 * 1.01 ** t * (0.4 if lost else 1) - spend
            else:
                w += 1200 - spend * 0.75
            if w < 0:
                broke.add(i)
    return broke


for fixed in (True, False):
    a = simulate(fixed_draws=fixed)
    b = simulate(job=0.0, fixed_draws=fixed)
    print("난수 수 고정" if fixed else "난수 수 가변",
          f"| 실직 있음 {len(a) / 4000:.1%}, 없음 {len(b) / 4000:.1%}",
          f"| 실직을 뺐더니 새로 바닥난 경로 {len(b - a)}개")

# 변동성을 빼면 위험이 사라지는 동시에 복리 성장률도 올라간다
mu, sigma, sh, r = 0.05, 0.17, 0.4, 0.015
mean = r + sh * (mu - r)
rng = random.Random(7)
logs = [math.log(1 + mean + sh * sigma * rng.gauss(0, 1))
        for _ in range(20000)]
print(f"산술 평균 수익 {mean:.2%}, 복리 평균 "
      f"{math.exp(sum(logs) / len(logs)) - 1:.2%}")
for s in (0, 0.3, 0.6, 0.9):
    print(f"주식 {s:.0%}: 바닥날 비율 {len(simulate(share=s)) / 4000:.1%}")
