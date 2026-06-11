from dataclasses import dataclass

GRADE_MAP = [
    (90, 100, "A", 4.0),
    (85, 89, "A-", 3.7),
    (82, 84, "B+", 3.3),
    (78, 81, "B", 3.0),
    (75, 77, "B-", 2.7),
    (72, 74, "C+", 2.3),
    (68, 71, "C", 2.0),
    (64, 67, "C-", 1.7),
    (60, 63, "D", 1.0),
    (0, 59, "F", 0.0),
]


def score_to_grade(score: float) -> tuple[str | None, float | None]:
    if score is None:
        return None, None
    for lo, hi, letter, point in GRADE_MAP:
        if lo <= score <= hi:
            return letter, point
    return None, None


@dataclass
class GpaResult:
    cumulative_gpa: float | None
    total_credits: float
    earned_points: float
    course_count: int


def calculate_gpa(grades_with_credits: list[tuple[float | None, float]]) -> GpaResult:
    total_points = 0.0
    total_credits = 0.0
    count = 0
    for gp, credits in grades_with_credits:
        if gp is not None:
            total_points += gp * credits
            total_credits += credits
            count += 1
    if total_credits == 0:
        return GpaResult(cumulative_gpa=None, total_credits=0.0, earned_points=0.0, course_count=0)
    return GpaResult(
        cumulative_gpa=round(total_points / total_credits, 2),
        total_credits=total_credits,
        earned_points=round(total_points, 2),
        course_count=count,
    )
