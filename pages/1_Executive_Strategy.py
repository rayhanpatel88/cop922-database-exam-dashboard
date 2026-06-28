import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_exam_plan

st.set_page_config(page_title="Executive Strategy", layout="wide")
st.title("Executive Strategy")
st.caption("What this exam is really testing — and how to maximise your marks.")

plan = get_exam_plan()

st.markdown("---")
st.markdown("""
### What COP 922 is Really Testing

This is not a memory exam. The examiner is testing whether you can:
1. **Write correct, purposeful SQL** — not just the right clauses, but the right clauses *in the right places* with *justified choices*.
2. **Design a database from a business scenario** — entities, relationships, constraints, and triggers that reflect real-world rules.
3. **Normalise a flat schema** — identify FDs, candidate keys, violations, decompose step by step, verify results.
4. **Reason about transactions and concurrency** — apply ACID to a scenario, identify conflict conditions, link schema design to performance.

The exam rewards **scenario application** over abstract definitions. A definition scores a mark. A definition applied to the scenario scores two.
""")

st.markdown("---")
st.subheader("Priority Table")

priority_data = plan.get("priority_table", {})

must = priority_data.get("must_master", [])
medium = priority_data.get("medium_priority", [])
lower = priority_data.get("lower_priority", [])

tab1, tab2, tab3 = st.tabs(["Must-Master", "Medium Priority", "Lower Priority"])

with tab1:
    st.error("**Must-Master — Do not go into the exam weak on any of these.**")
    for item in must:
        with st.expander(f"**{item['topic']}**"):
            st.write(item["why"])

with tab2:
    st.warning("**Medium Priority — Solid understanding required.**")
    for item in medium:
        with st.expander(f"**{item['topic']}**"):
            st.write(item["why"])

with tab3:
    st.info("**Lower Priority — Review if time permits.**")
    for item in lower:
        with st.expander(f"**{item['topic']}**"):
            st.write(item["why"])

st.markdown("---")
st.subheader("What Separates Grade Levels")

grade_data = plan.get("what_separates_grade_levels", {})

cols = st.columns(5)
grades = [
    ("<60", "Below 60", "error"),
    ("60_69", "60–69 Pass", "warning"),
    ("70_79", "70–79 Good", "info"),
    ("80_89", "80–89 Strong", "success"),
    ("90_plus", "90+ Distinction", "success"),
]

for col, (key, label, colour) in zip(cols, grades):
    items = grade_data.get(key, [])
    with col:
        if colour == "error":
            st.error(f"**{label}**")
        elif colour == "warning":
            st.warning(f"**{label}**")
        elif colour == "success":
            st.success(f"**{label}**")
        else:
            st.info(f"**{label}**")
        for item in items:
            st.markdown(f"- {item}")

st.markdown("---")
st.subheader("What Earns Marks")

col1, col2 = st.columns(2)
with col1:
    st.success("**Examiner Rewards**")
    for item in plan.get("what_earns_marks", []):
        st.markdown(f"✓ {item}")

with col2:
    st.error("**Common Mark Loss**")
    for item in plan.get("common_mark_losses", []):
        st.markdown(f"✗ {item}")

st.markdown("---")
st.markdown("""
### Mock Exam Structure (COP 922)

| Question | Topic | Key Skills |
|----------|-------|------------|
| **Q1 (a-f)** | SQL queries on research schema | JOIN, LEFT JOIN, COALESCE, SUM, COUNT DISTINCT, UPDATE, SQL interpretation |
| **Q2 (a-b)** | Hospital ward ER diagram + schema | Entities, 1:1/M:N, temporal attributes, PKs, FKs, indexes, triggers |
| **Q3 (a-e)** | Library reading list normalisation | Redundancy, delete anomalies, FDs, BCNF decomposition |
| **Q4 (a-b)** | Grocery inventory concurrency | Performance bottlenecks, conflict conditions, schema redesign |

### Time Allocation Strategy (assuming 2-hour exam)
- Read all questions first: 5 minutes
- Q1 SQL (6 parts): ~35 minutes
- Q2 ER + Schema: ~35 minutes
- Q3 Normalisation: ~25 minutes
- Q4 Transactions: ~15 minutes
- Review + check: 5 minutes
""")
