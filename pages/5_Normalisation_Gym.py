import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_normalisation_questions, get_definitions
from utils.scoring import calculate_score, interpret_score
from utils.progress import record_question_attempt

st.set_page_config(page_title="Normalisation Gym", layout="wide")
st.title("Normalisation Gym")
st.caption("Functional dependencies, candidate keys, anomalies, and BCNF decomposition — the highest-value normalisation skills.")

tab_practice, tab_defs, tab_bcnf_method = st.tabs([
    "Practice Questions",
    "Core Definitions",
    "BCNF Step-by-Step Method"
])

with tab_defs:
    st.markdown("### Core Normalisation Definitions")
    st.info("Memorise these precisely. Vague definitions lose marks.")
    defs = [d for d in get_definitions() if d.get("category") == "Normalisation"]
    for d in defs:
        with st.expander(f"**{d.get('term', '')}**"):
            st.markdown(f"**Formal:** {d.get('formal', '')}")
            st.markdown(f"**Plain English:** {d.get('plain', '')}")

with tab_bcnf_method:
    st.markdown("### BCNF Decomposition — The Method You Must Follow")
    st.error("In the exam, always show every step. Partial decompositions lose marks.")

    steps = [
        ("Step 1: List all FDs", "Write down every functional dependency from the business description. Include trivial ones if helpful. Label them (FD1, FD2, ...)."),
        ("Step 2: Identify candidate keys", "Find all minimal sets of attributes that determine all other attributes. Verify minimality — removing any attribute must break the dependency."),
        ("Step 3: Classify prime/non-prime attributes", "Prime attributes = members of any candidate key. Non-prime = everything else."),
        ("Step 4: Find the BCNF violation", "For each non-trivial FD X → Y, check: is X a superkey? If not, it violates BCNF. Pick one violation to resolve first."),
        ("Step 5: Decompose", "Create a new relation R1 containing X and all attributes in Y (the FD's left and right sides). Remove Y from the original relation, keeping X as a link. The remaining attributes form R2."),
        ("Step 6: Check resulting relations", "Apply Steps 4-5 to each resulting relation. Check for new violations. Repeat until all relations are in BCNF."),
        ("Step 7: State final schema and WHY it's better", "List all resulting relations with PKs and FKs. State which anomaly is eliminated by the decomposition."),
    ]

    for i, (title, desc) in enumerate(steps):
        with st.expander(f"**{title}**", expanded=i < 2):
            st.markdown(desc)

    st.markdown("---")
    st.markdown("### BCNF Decision Checklist")
    bcnf_checks = [
        "Have I listed ALL FDs (not just the obvious ones)?",
        "Have I identified ALL candidate keys (there may be more than one)?",
        "For each FD X → Y, have I checked whether X is a superkey?",
        "When I decompose, does the new relation contain BOTH the determinant AND all its dependents?",
        "After decomposition, have I checked each resulting relation for further violations?",
        "Have I stated the final schema with PKs and FKs?",
        "Have I explained WHY the decomposition eliminates the anomaly?"
    ]
    for chk in bcnf_checks:
        st.checkbox(chk, key=f"method_{chk[:20]}")

with tab_practice:
    questions = get_normalisation_questions()
    if not questions:
        st.error("No normalisation questions found.")
        st.stop()

    st.sidebar.header("Question Selection")
    q_titles = [f"{q.get('id','?')} — {q.get('title', 'Unknown')}" for q in questions]
    selected_idx = st.sidebar.selectbox("Select Question", range(len(questions)), format_func=lambda i: q_titles[i])

    q = questions[selected_idx]

    st.markdown(f"## {q.get('title', 'Normalisation Question')}")
    st.markdown(f"**Topic:** {q.get('topic', '')} | **Difficulty:** {q.get('difficulty', '')} | **Source:** {q.get('source', 'Module')}")
    st.markdown("---")

    # Flat relation
    st.markdown("### Flat Relation")
    st.code(q.get("flat_relation", ""), language="sql")

    # Business rules
    rules = q.get("business_rules", [])
    if rules:
        st.markdown("### Business Rules")
        for rule in rules:
            st.markdown(f"- {rule}")

    # Schema description if present
    if q.get("schema_description"):
        st.markdown(q["schema_description"])

    st.markdown("---")
    st.markdown("### Your Answers")
    st.warning("Attempt all parts before revealing the model answer.")

    sub_questions = q.get("questions", [])
    answers = {}
    for i, sub_q in enumerate(sub_questions):
        st.markdown(f"**{sub_q}**")
        answers[i] = st.text_area(
            f"Answer {i+1}:",
            height=100,
            key=f"norm_ans_{selected_idx}_{i}",
            placeholder="Write your answer here..."
        )

    # Self-marking
    st.markdown("---")
    st.markdown("### Self-Marking Checklist")
    checklist = q.get("checklist", [])
    ticked = []
    for i, item in enumerate(checklist):
        checked = st.checkbox(item, key=f"norm_chk_{selected_idx}_{i}")
        ticked.append(checked)

    if ticked:
        score = calculate_score(ticked)
        interp = interpret_score(score)
        st.markdown(f"### Score: **{score}%** — {interp['label']}")
        fn = {"success": st.success, "warning": st.warning, "error": st.error, "info": st.info}
        fn.get(interp["colour"], st.info)(interp["feedback"])
        if st.button("Record Attempt"):
            record_question_attempt(q.get("id", "unknown"), score, "Normalisation")
            st.success("Attempt recorded.")

    # Model answer
    st.markdown("---")
    model = q.get("model_answers", {})

    with st.expander("Reveal Model Answer: Functional Dependencies", expanded=False):
        fds = model.get("functional_dependencies", [])
        if isinstance(fds, list):
            for fd in fds:
                st.markdown(f"- `{fd}`")
        else:
            st.markdown(str(fds))

    with st.expander("Reveal Model Answer: Candidate Keys", expanded=False):
        ck = model.get("candidate_keys", "")
        if isinstance(ck, list):
            for k in ck:
                st.markdown(k)
        else:
            st.markdown(str(ck))

    with st.expander("Reveal Model Answer: Anomalies & Redundancy", expanded=False):
        for key, label in [("redundancy_examples", "Redundancy Examples"),
                           ("delete_anomalies", "Delete Anomalies"),
                           ("update_anomalies", "Update Anomalies"),
                           ("insert_anomalies", "Insert Anomalies")]:
            items = model.get(key, [])
            if items:
                st.markdown(f"**{label}:**")
                if isinstance(items, list):
                    for item in items:
                        st.markdown(f"- {item}")
                else:
                    st.markdown(str(items))

        for key in ["2nf_violations", "bcnf_violations", "violation", "candidate_key"]:
            val = model.get(key, "")
            if val:
                st.markdown(f"**{key.replace('_', ' ').title()}:** {val}")

    with st.expander("Reveal Model Answer: BCNF Decomposition", expanded=False):
        decomp = model.get("bcnf_decomposition", {})
        if isinstance(decomp, dict):
            for step_key in sorted(decomp.keys()):
                val = decomp[step_key]
                if isinstance(val, list):
                    st.markdown(f"**{step_key.title()}:**")
                    for v in val:
                        st.markdown(f"- {v}")
                else:
                    st.markdown(f"**{step_key.title()}:** {val}")
        else:
            st.markdown(str(decomp))

        why = model.get("why_better", "")
        if why:
            st.success(f"**Why Better:** {why}")

    st.markdown("### Common Errors")
    for err in q.get("common_errors", []):
        st.error(f"✗ {err}")
