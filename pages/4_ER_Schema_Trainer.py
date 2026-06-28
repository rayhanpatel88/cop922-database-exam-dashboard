import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_er_questions
from utils.scoring import calculate_score, interpret_score
from utils.progress import record_question_attempt

st.set_page_config(page_title="ER & Schema Trainer", layout="wide")
st.title("ER & Schema Trainer")
st.caption("Design entity-relationship diagrams and relational schemas. Train for written exam answers.")

questions = get_er_questions()
if not questions:
    st.error("No ER questions found. Check data/er_questions.json.")
    st.stop()

st.sidebar.header("Question Selection")
q_titles = [f"{q.get('id','?')} — {q.get('title', 'Unknown')}" for q in questions]
selected_idx = st.sidebar.selectbox("Select Scenario", range(len(questions)), format_func=lambda i: q_titles[i])

q = questions[selected_idx]

st.markdown(f"## {q.get('title', 'ER Question')}")
st.markdown(f"**Topic:** {q.get('topic', 'ER')} | **Difficulty:** {q.get('difficulty', 'Unknown')} | **Source:** {q.get('source', 'Module')}")
st.markdown("---")

# Scenario
st.markdown("### Scenario")
st.markdown(q.get("scenario", "No scenario provided."))

# Questions
st.markdown("### Tasks")
for task in q.get("questions", []):
    st.markdown(f"- {task}")

st.markdown("---")

# Student answer area
tab_er, tab_schema = st.tabs(["Part (a): ER Diagram Plan", "Part (b): Relational Schema"])

with tab_er:
    st.info("In the exam you draw the ER diagram on paper. Use this area to plan your answer in text before you draw.")
    st.markdown("**Entities (one per line):**")
    entities = st.text_area("Entities + Primary Keys:", height=100,
        placeholder="Ward(WardName PK, BuildingName, NumBeds)\nPhysician(EmployeeID PK, ...)",
        key=f"entities_{selected_idx}")

    st.markdown("**Relationships:**")
    relationships = st.text_area("Relationship descriptions:", height=120,
        placeholder="AttendingPhysician: Ward — Physician (1:1, total from Ward). Attributes: StartDate, EndDate.",
        key=f"rels_{selected_idx}")

    st.markdown("**Assumptions you are stating:**")
    assumptions = st.text_area("Assumptions:", height=80,
        placeholder="Assumption 1: ...\nAssumption 2: ...",
        key=f"assumptions_{selected_idx}")

with tab_schema:
    st.info("Write your relational schema, specifying tables, PKs, FKs, constraints, indexes, and triggers.")
    schema_answer = st.text_area("Your Schema:", height=300,
        placeholder="Table: Ward(WardName VARCHAR PK, BuildingName VARCHAR, NumBeds INT)\nConstraints: NumBeds CHECK(NumBeds > 0)\n\nTable: AttendingPhysician(WardName FK, PhysicianID FK, StartDate, EndDate)\nPK: (WardName, StartDate)\nFK: WardName → Ward, PhysicianID → Physician\nConstraints: PhysicianID NOT NULL\n\nIndexes: Index on AttendingPhysician(PhysicianID)\n\nTriggers: BEFORE INSERT on AttendingPhysician — verify physician not currently assigned elsewhere",
        key=f"schema_{selected_idx}")

# Self-marking checklist
st.markdown("---")
st.markdown("### Self-Marking Checklist")
st.info("Work through both parts before ticking. Be honest — partial credit requires honest self-assessment.")

checklist = q.get("checklist", [])
ticked = []
for i, item in enumerate(checklist):
    checked = st.checkbox(item, key=f"er_chk_{selected_idx}_{i}")
    ticked.append(checked)

if ticked:
    score = calculate_score(ticked)
    interp = interpret_score(score)
    st.markdown(f"### Score: **{score}%** — {interp['label']}")
    fn = {"success": st.success, "warning": st.warning, "error": st.error, "info": st.info}
    fn.get(interp["colour"], st.info)(interp["feedback"])

    if st.button("Record Attempt"):
        record_question_attempt(q.get("id", "unknown"), score, "ER/Schema")
        st.success("Attempt recorded.")

# Model answer
st.markdown("---")
with st.expander("Reveal Model ER Design", expanded=False):
    model_er = q.get("model_er", {})
    st.markdown("#### Entities")
    for e in model_er.get("entities", []):
        st.code(e)

    st.markdown("#### Relationships")
    for r in model_er.get("relationships", []):
        st.markdown(f"- {r}")

    notes = model_er.get("notes", "")
    if notes:
        st.info(notes)

    assumptions_list = model_er.get("assumptions", [])
    if assumptions_list:
        st.markdown("#### Assumptions")
        for a in assumptions_list:
            st.markdown(f"- {a}")

with st.expander("Reveal Model Schema", expanded=False):
    model_schema = q.get("model_schema", {})
    tables = model_schema.get("tables", [])
    if tables:
        st.markdown("#### Tables")
        if isinstance(tables[0], dict):
            for t in tables:
                st.markdown(f"**{t.get('name', '')}**")
                st.code(t.get("columns", ""))
                st.markdown(f"PK: `{t.get('pk', '')}`")
                if t.get("fk"):
                    st.markdown(f"FK: {t.get('fk', '')}")
                if t.get("constraints"):
                    st.markdown(f"Constraints: {t.get('constraints', '')}")
                st.markdown("---")
        else:
            for t in tables:
                st.code(t)

    indexes = model_schema.get("indexes", [])
    if indexes:
        st.markdown("#### Recommended Indexes")
        for idx in indexes:
            st.markdown(f"- {idx}")

    triggers = model_schema.get("triggers", [])
    if triggers:
        st.markdown("#### Recommended Triggers")
        for trig in triggers:
            st.success(f"Trigger: {trig}")

st.markdown("---")
st.markdown("### Common Mistakes to Avoid")
for err in q.get("common_errors", []):
    st.error(f"✗ {err}")

assumptions_to_state = q.get("assumptions_to_state", [])
if assumptions_to_state:
    st.markdown("### Assumptions to State Explicitly")
    for a in assumptions_to_state:
        st.warning(f"State: {a}")
