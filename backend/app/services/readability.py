import textstat


def calculate_readability(text: str) -> dict:
    return {
        "readability_score": textstat.flesch_reading_ease(text or ""),
        "grade_level": textstat.flesch_kincaid_grade(text or ""),
    }
