"""J01 의 분위와 평균, J02 의 가중 평균을 가상 자료로 다시 쓴다."""

def pct(scores, mine):
    """mine 보다 점수가 낮은 직업의 비율."""
    return sum(1 for s in scores if s < mine) / len(scores)

def qv(sorted_scores, p):
    """정렬한 점수에서 p% 자리의 값(아래로 자른다)."""
    return sorted_scores[int(p / 100 * (len(sorted_scores) - 1))]

toy = sorted([0.10, 0.20, 0.30, 0.40, 0.62, 0.62, 0.70])
print("가상 직업 7개: 0.62 의 분위 %.0f%%, 50%% 지점 %.2f, 90%% 지점 %.2f" % (
    100 * pct(toy, 0.62), qv(toy, 50), qv(toy, 90)))

def share(row):
    """다섯 갈래 대화 비중에서 자동화 몫을 낸다."""
    a = row["directive"] + row["feedback_loop"]
    h = row["validation"] + row["task_iteration"] + row["learning"]
    return a / (a + h) if a + h > 0 else None

TASKS = [  # (업무, 중요도, 가상의 다섯 갈래 비중)
    ("A", 4.5, dict(directive=.30, feedback_loop=.10, validation=.05, task_iteration=.30, learning=.15)),
    ("B", 3.5, dict(directive=.10, feedback_loop=.05, validation=.10, task_iteration=.40, learning=.25)),
    ("C", 2.0, dict(directive=.60, feedback_loop=.20, validation=.02, task_iteration=.08, learning=.05)),
    ("D", 4.0, dict(directive=0, feedback_loop=0, validation=0, task_iteration=0, learning=0)),
]
known = [(n, w, share(r)) for n, w, r in TASKS if share(r) is not None]
for name, weight, value in known:
    print("업무 %s 중요도 %.1f 자동화 %.3f" % (name, weight, value))
weighted = sum(w * v for _, w, v in known) / sum(w for _, w, _ in known)
simple = sum(v for *_, v in known) / len(known)
equal = sum(3.0 * v for *_, v in known) / (3.0 * len(known))
print("중요도 가중 %.3f  단순 %.3f  중요도를 모두 3.0 으로 %.3f" % (weighted, simple, equal))
cov = sum(w for _, w, _ in known) / sum(w for _, w, _ in TASKS)
print("자료가 덮는 비율(중요도 기준) %.1f%%" % (100 * cov))
