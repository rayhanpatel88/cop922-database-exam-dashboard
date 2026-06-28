import streamlit as st
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_sql_questions
from utils.scoring import calculate_score, interpret_score
from utils.progress import record_question_attempt
from utils.text_checks import check_sql_keywords

st.set_page_config(page_title="SQL Drill Engine", layout="wide")
st.title("SQL Drill Engine")
st.caption("Write SQL under exam conditions. Self-mark using checklists. Identify gaps before the exam.")

questions = get_sql_questions()
if not questions:
    st.error("No SQL questions found. Check data/sql_questions.json.")
    st.stop()

# Sidebar controls
st.sidebar.header("Question Selection")
q_titles = [f"{q.get('id','?')} — {q.get('title', 'Unknown')}" for q in questions]
selected_idx = st.sidebar.selectbox("Select Question", range(len(questions)), format_func=lambda i: q_titles[i])

if st.sidebar.button("Random Question"):
    selected_idx = random.randint(0, len(questions) - 1)
    st.sidebar.success(f"Loaded: {questions[selected_idx].get('title', '')}")

q = questions[selected_idx]

# Display question
st.markdown(f"## {q.get('title', 'SQL Question')}")
col1, col2 = st.columns([2, 1])
with col1:
    st.markdown(f"**Topic:** {q.get('topic', 'SQL')} | **Difficulty:** {q.get('difficulty', 'Unknown')} | **Source:** {q.get('source', 'Module')}")
with col2:
    diff = q.get("difficulty", "Medium")
    if diff == "Hard":
        st.error("Hard")
    elif diff == "Medium":
        st.warning("Medium")
    else:
        st.success("Easy")

st.markdown("---")

# Schema
with st.expander("Show Schema", expanded=True):
    schema_text = q.get("schema", "No schema provided.")
    st.code(schema_text, language="sql")

# Question
st.markdown("### Question")
st.markdown(q.get("question", "No question text."))

# Answer area
st.markdown("### Your SQL Answer")
st.markdown("*Write your SQL below. Do not look at the model answer until you have finished.*")

answer_key = f"sql_answer_{q.get('id', selected_idx)}"
user_answer = st.text_area(
    "Your SQL:",
    value=st.session_state.get(answer_key, ""),
    height=180,
    placeholder="SELECT ...\nFROM ...\nJOIN ...\nWHERE ...\nGROUP BY ...;",
    key=answer_key,
)

st.markdown("---")

# Auto keyword check
if user_answer.strip():
    st.markdown("### Automatic Keyword Detection")
    expected = q.get("expected_concepts", [])
    kw_map = {
        "LEFT JOIN": "LEFT JOIN" in user_answer.upper() or "LEFT OUTER JOIN" in user_answer.upper(),
        "COALESCE": "COALESCE" in user_answer.upper(),
        "GROUP BY": "GROUP BY" in user_answer.upper(),
        "COUNT(DISTINCT": "COUNT(DISTINCT" in user_answer.upper(),
        "SUM": "SUM(" in user_answer.upper(),
        "HAVING": "HAVING" in user_answer.upper(),
        "WHERE": "WHERE" in user_answer.upper(),
        "JOIN": "JOIN" in user_answer.upper(),
        "UPDATE": "UPDATE" in user_answer.upper(),
        "DISTINCT": "DISTINCT" in user_answer.upper(),
    }
    relevant = {k: v for k, v in kw_map.items() if any(k.lower() in c.lower() for c in expected)}
    if relevant:
        kw_cols = st.columns(min(len(relevant), 5))
        for i, (kw, found) in enumerate(relevant.items()):
            with kw_cols[i % 5]:
                if found:
                    st.success(f"✓ {kw}")
                else:
                    st.error(f"✗ {kw}")

# Self-marking
st.markdown("### Self-Marking Checklist")
st.info("Tick each item you included in your answer. Be honest — this is for your benefit, not the examiner's.")

checklist = q.get("checklist", [])
ticked = []
for i, item in enumerate(checklist):
    checked = st.checkbox(item, key=f"chk_{q.get('id', selected_idx)}_{i}")
    ticked.append(checked)

if ticked:
    score = calculate_score(ticked)
    interp = interpret_score(score)
    st.markdown("---")
    st.markdown(f"### Score: **{score}%** — {interp['label']}")

    colour_fn = {"success": st.success, "warning": st.warning, "error": st.error, "info": st.info}
    colour_fn.get(interp["colour"], st.info)(interp["feedback"])

    if st.button("Record Attempt"):
        record_question_attempt(q.get("id", "unknown"), score, q.get("topic", "SQL"))
        st.success("Attempt recorded.")

# Model answer reveal
st.markdown("---")
with st.expander("Reveal Model Answer & Explanation", expanded=False):
    st.markdown("#### Model SQL")
    st.code(q.get("model_sql", "No model SQL available."), language="sql")

    st.markdown("#### Explanation")
    st.markdown(q.get("explanation", ""))

    st.markdown("#### Common Errors")
    for err in q.get("common_errors", []):
        st.error(f"✗ {err}")

    note = q.get("high_mark_note", "")
    if note:
        st.success(f"**Distinction Note:** {note}")
