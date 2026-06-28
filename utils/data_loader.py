import json
import os
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def load_json(filename: str) -> list | dict:
    filepath = DATA_DIR / filename
    if not filepath.exists():
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def get_topics() -> list:
    return load_json("topics.json")


def get_definitions() -> list:
    return load_json("definitions.json")


def get_sql_questions() -> list:
    return load_json("sql_questions.json")


def get_er_questions() -> list:
    return load_json("er_questions.json")


def get_normalisation_questions() -> list:
    return load_json("normalisation_questions.json")


def get_transaction_questions() -> list:
    return load_json("transaction_questions.json")


def get_model_answers() -> list:
    return load_json("model_answers.json")


def get_flashcards() -> list:
    return load_json("flashcards.json")


def get_checklists() -> dict:
    data = load_json("checklists.json")
    return data if isinstance(data, dict) else {}


def get_weak_vs_strong() -> list:
    return load_json("weak_vs_strong_answers.json")


def get_exam_plan() -> dict:
    data = load_json("exam_plan.json")
    return data if isinstance(data, dict) else {}


def get_topic_by_id(topic_id: str) -> dict | None:
    for t in get_topics():
        if t.get("id") == topic_id:
            return t
    return None


def get_flashcards_by_category(category: str) -> list:
    if category == "All":
        return get_flashcards()
    return [fc for fc in get_flashcards() if fc.get("category") == category]


def get_all_flashcard_categories() -> list:
    cats = sorted(set(fc.get("category", "Other") for fc in get_flashcards()))
    return ["All"] + cats


def get_all_questions() -> list:
    """Return all question types in one list for mock exam building."""
    questions = []
    for q in get_sql_questions():
        q["type"] = "SQL"
        questions.append(q)
    for q in get_er_questions():
        q["type"] = "ER/Schema"
        questions.append(q)
    for q in get_normalisation_questions():
        q["type"] = "Normalisation"
        questions.append(q)
    for q in get_transaction_questions():
        q["type"] = "Transactions"
        questions.append(q)
    return questions
