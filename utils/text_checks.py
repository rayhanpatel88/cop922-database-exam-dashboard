"""Lightweight keyword checks for SQL answers."""


def check_sql_keywords(answer: str, required_keywords: list[str]) -> dict:
    """Check which required keywords appear in the student's SQL answer."""
    answer_upper = answer.upper()
    results = {}
    for kw in required_keywords:
        results[kw] = kw.upper() in answer_upper
    return results


def check_has_left_join(answer: str) -> bool:
    return "LEFT JOIN" in answer.upper() or "LEFT OUTER JOIN" in answer.upper()


def check_has_coalesce(answer: str) -> bool:
    return "COALESCE" in answer.upper()


def check_has_group_by(answer: str) -> bool:
    return "GROUP BY" in answer.upper()


def check_has_distinct(answer: str) -> bool:
    return "DISTINCT" in answer.upper()


def check_has_having(answer: str) -> bool:
    return "HAVING" in answer.upper()


def check_has_where(answer: str) -> bool:
    return "WHERE" in answer.upper()


def check_has_sum(answer: str) -> bool:
    return "SUM(" in answer.upper()


def check_has_count(answer: str) -> bool:
    return "COUNT(" in answer.upper()


def auto_check_sql(answer: str, expected: dict) -> list[dict]:
    """
    Auto-checks for common SQL patterns.
    expected: dict of pattern_name -> bool (whether it's required)
    Returns a list of {check, required, found} dicts.
    """
    checks = {
        "LEFT JOIN": check_has_left_join(answer),
        "COALESCE": check_has_coalesce(answer),
        "GROUP BY": check_has_group_by(answer),
        "COUNT DISTINCT": "COUNT(DISTINCT" in answer.upper(),
        "HAVING": check_has_having(answer),
        "WHERE": check_has_where(answer),
        "SUM": check_has_sum(answer),
        "UPDATE": "UPDATE" in answer.upper(),
        "ROLLBACK": "ROLLBACK" in answer.upper(),
        "BEGIN/START TRANSACTION": "BEGIN" in answer.upper() or "START TRANSACTION" in answer.upper(),
    }

    results = []
    for name, found in checks.items():
        if name in expected:
            results.append({
                "check": name,
                "required": expected[name],
                "found": found,
                "pass": not expected[name] or found,
            })
    return results
