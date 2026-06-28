import streamlit as st
import json
import os
from pathlib import Path

PROGRESS_FILE = Path(__file__).parent.parent / "data" / "progress.json"


def _load_progress() -> dict:
    if PROGRESS_FILE.exists():
        try:
            with open(PROGRESS_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "attempted_questions": [],
        "scores": {},
        "weak_topics": [],
        "flashcards_wrong": [],
        "mock_exams_completed": 0,
    }


def _save_progress(data: dict):
    try:
        with open(PROGRESS_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass


def init_session_progress():
    if "progress" not in st.session_state:
        st.session_state.progress = _load_progress()


def record_question_attempt(question_id: str, score: float, topic: str):
    init_session_progress()
    p = st.session_state.progress
    if question_id not in p["attempted_questions"]:
        p["attempted_questions"].append(question_id)
    p["scores"][question_id] = score
    if score < 70 and topic not in p["weak_topics"]:
        p["weak_topics"].append(topic)
    elif score >= 70 and topic in p["weak_topics"]:
        p["weak_topics"].remove(topic)
    _save_progress(p)


def record_flashcard_result(card_id: str, result: str):
    init_session_progress()
    p = st.session_state.progress
    if result == "wrong":
        if card_id not in p["flashcards_wrong"]:
            p["flashcards_wrong"].append(card_id)
    else:
        if card_id in p["flashcards_wrong"]:
            p["flashcards_wrong"].remove(card_id)
    _save_progress(p)


def record_mock_exam():
    init_session_progress()
    st.session_state.progress["mock_exams_completed"] += 1
    _save_progress(st.session_state.progress)


def get_progress() -> dict:
    init_session_progress()
    return st.session_state.progress


def get_weak_topics() -> list:
    return get_progress().get("weak_topics", [])


def get_weak_flashcards(all_cards: list) -> list:
    wrong_ids = get_progress().get("flashcards_wrong", [])
    return [c for c in all_cards if c.get("id") in wrong_ids]
