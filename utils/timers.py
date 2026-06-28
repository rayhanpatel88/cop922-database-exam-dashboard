import streamlit as st
import time


def start_timer(key: str, duration_seconds: int):
    if f"{key}_start" not in st.session_state:
        st.session_state[f"{key}_start"] = time.time()
        st.session_state[f"{key}_duration"] = duration_seconds


def get_elapsed(key: str) -> float:
    if f"{key}_start" not in st.session_state:
        return 0.0
    return time.time() - st.session_state[f"{key}_start"]


def get_remaining(key: str) -> float:
    duration = st.session_state.get(f"{key}_duration", 0)
    elapsed = get_elapsed(key)
    return max(0.0, duration - elapsed)


def is_time_up(key: str) -> bool:
    return get_remaining(key) <= 0


def reset_timer(key: str):
    for k in [f"{key}_start", f"{key}_duration"]:
        if k in st.session_state:
            del st.session_state[k]


def format_time(seconds: float) -> str:
    mins = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{mins:02d}:{secs:02d}"


def display_timer(key: str, label: str = "Time Remaining"):
    remaining = get_remaining(key)
    elapsed = get_elapsed(key)
    duration = st.session_state.get(f"{key}_duration", 1)
    pct = min(1.0, elapsed / duration)

    col1, col2 = st.columns([1, 3])
    with col1:
        if remaining <= 300:
            st.error(f"⏱ {label}: **{format_time(remaining)}**")
        else:
            st.info(f"⏱ {label}: **{format_time(remaining)}**")
    with col2:
        st.progress(pct)
