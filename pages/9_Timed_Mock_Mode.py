import streamlit as st
import time
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_all_questions, get_sql_questions, get_er_questions, get_normalisation_questions, get_transaction_questions
from utils.scoring import calculate_score, interpret_score
from utils.progress import record_mock_exam
from utils.timers import format_time

st.set_page_config(page_title="Timed Mock Mode", layout="wide")
st.title("Timed Mock Mode")
st.caption("Full exam simulation. Set your timer, attempt all sections, then self-mark.")

# Timer configuration
st.sidebar.header("Mock Exam Settings")
duration_mins = st.sidebar.slider("Exam Duration (minutes)", min_value=30, max_value=180, value=90, step=15)
include_sql = st.sidebar.checkbox("Include SQL Section", value=True)
include_er = st.sidebar.checkbox("Include ER/Schema Section", value=True)
include_norm = st.sidebar.checkbox("Include Normalisation Section", value=True)
include_tx = st.sidebar.checkbox("Include Transactions Section", value=True)

# Session state init
if "mock_started" not in st.session_state:
    st.session_state.mock_started = False
    st.session_state.mock_start_time = None
    st.session_state.mock_duration = duration_mins * 60
    st.session_state.mock_submitted = False
    st.session_state.mock_questions = []

# Timing guidance
if not st.session_state.mock_started:
    st.markdown("### Before You Start")
    st.info("""
**Exam Strategy:**
1. Read ALL questions before writing anything (5 minutes)
2. Answer highest-confidence questions first
3. Allocate time proportional to marks
4. For each answer: Define → Apply to scenario → Evaluate
5. Reserve 5 minutes at the end to check SQL syntax and definitions
""")
    st.markdown("### Timing Guidance")

    sections = []
    if include_sql:
        sections.append(("SQL (6 sub-parts)", "~35 minutes", "35% of marks"))
    if include_er:
        sections.append(("ER Diagram + Schema", "~30 minutes", "30% of marks"))
    if include_norm:
        sections.append(("Normalisation", "~20 minutes", "25% of marks"))
    if include_tx:
        sections.append(("Transactions/Concurrency", "~15 minutes", "15% of marks"))

    import pandas as pd
    if sections:
        df = pd.DataFrame(sections, columns=["Section", "Time", "Weight"])
        st.table(df)

    if st.button("Start Mock Exam", type="primary"):
        # Load questions for each section
        mock_q = []
        if include_sql:
            sql_qs = get_sql_questions()
            mock_q.extend([{"section": "SQL", "q": q} for q in sql_qs[:3]])
        if include_er:
            er_qs = get_er_questions()
            mock_q.extend([{"section": "ER/Schema", "q": q} for q in er_qs[:1]])
        if include_norm:
            norm_qs = get_normalisation_questions()
            mock_q.extend([{"section": "Normalisation", "q": q} for q in norm_qs[:2]])
        if include_tx:
            tx_qs = get_transaction_questions()
            mock_q.extend([{"section": "Transactions", "q": q} for q in tx_qs[:2]])

        st.session_state.mock_questions = mock_q
        st.session_state.mock_started = True
        st.session_state.mock_start_time = time.time()
        st.session_state.mock_duration = duration_mins * 60
        st.session_state.mock_submitted = False
        st.session_state.mock_answers = {}
        st.rerun()

else:
    # Live timer
    elapsed = time.time() - st.session_state.mock_start_time
    remaining = max(0, st.session_state.mock_duration - elapsed)
    pct = min(1.0, elapsed / st.session_state.mock_duration)

    col_timer, col_reset = st.columns([4, 1])
    with col_timer:
        if remaining < 300:
            st.error(f"⏱ Time Remaining: **{format_time(remaining)}**")
        elif remaining < 900:
            st.warning(f"⏱ Time Remaining: **{format_time(remaining)}**")
        else:
            st.info(f"⏱ Time Remaining: **{format_time(remaining)}**")
        st.progress(pct)

    with col_reset:
        if st.button("Reset Exam"):
            for key in ["mock_started", "mock_start_time", "mock_duration",
                        "mock_submitted", "mock_questions", "mock_answers"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

    if not st.session_state.mock_submitted:
        st.markdown("---")
        st.markdown("### Mock Exam Paper")
        st.warning("**Exam conditions.** Write full answers below. Do not refer to notes.")

        mock_q = st.session_state.mock_questions
        answers_key = "mock_answers"
        if answers_key not in st.session_state:
            st.session_state[answers_key] = {}

        current_section = None
        for i, item in enumerate(mock_q):
            section = item.get("section", "Unknown")
            q = item.get("q", {})

            if section != current_section:
                st.markdown(f"---\n## Section: {section}")
                current_section = section

            st.markdown(f"### Question {i+1}: {q.get('title', 'Question')}")
            st.markdown(f"*Source: {q.get('source', 'Module')} | Difficulty: {q.get('difficulty', 'Unknown')}*")

            schema = q.get("schema", q.get("flat_relation", q.get("scenario", "")))
            if schema:
                with st.expander("Show Context/Schema"):
                    st.code(schema, language="sql")

            st.markdown(q.get("question", "No question text."))

            ans_key = f"mock_ans_{i}"
            st.session_state[answers_key][ans_key] = st.text_area(
                f"Your answer to Q{i+1}:",
                value=st.session_state[answers_key].get(ans_key, ""),
                height=150,
                key=f"mock_input_{i}",
                placeholder="Write your complete answer here..."
            )

        st.markdown("---")
        if st.button("Submit Mock Exam", type="primary"):
            st.session_state.mock_submitted = True
            record_mock_exam()
            st.rerun()

    else:
        st.success("Mock exam submitted. Now self-mark using the checklists below.")
        st.markdown("---")
        st.markdown("### Self-Marking")

        mock_q = st.session_state.mock_questions
        all_scores = []

        for i, item in enumerate(mock_q):
            q = item.get("q", {})
            checklist = q.get("checklist", [])

            with st.expander(f"Q{i+1}: {q.get('title', 'Question')} — Mark Here", expanded=False):
                st.markdown(f"**Your answer:**")
                ans = st.session_state.get("mock_answers", {}).get(f"mock_ans_{i}", "No answer written.")
                st.markdown(
                    f"""<div style="background:#f8f9fa;border:1px solid #dee2e6;padding:12px;border-radius:4px;white-space:pre-wrap">{ans}</div>""",
                    unsafe_allow_html=True,
                )

                st.markdown("**Checklist:**")
                ticked = []
                for j, item_text in enumerate(checklist):
                    t = st.checkbox(item_text, key=f"mock_mark_{i}_{j}")
                    ticked.append(t)

                if ticked:
                    score = calculate_score(ticked)
                    interp = interpret_score(score)
                    all_scores.append(score)
                    fn = {"success": st.success, "warning": st.warning, "error": st.error, "info": st.info}
                    fn.get(interp["colour"], st.info)(f"Q{i+1} Score: **{score}%** — {interp['label']}")

        if all_scores:
            st.markdown("---")
            avg = round(sum(all_scores) / len(all_scores), 1)
            overall = interpret_score(avg)
            st.markdown(f"## Overall Mock Score: **{avg}%** — {overall['label']}")
            fn = {"success": st.success, "warning": st.warning, "error": st.error, "info": st.info}
            fn.get(overall["colour"], st.info)(overall["feedback"])
