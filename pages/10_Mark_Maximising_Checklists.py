import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_checklists

st.set_page_config(page_title="Mark-Maximising Checklists", layout="wide")
st.title("Mark-Maximising Checklists")
st.caption("Apply these checklists to every answer before you move on. Each missed item is a mark lost.")

checklists = get_checklists()

if not checklists:
    st.error("No checklists found. Check data/checklists.json.")
    st.stop()

# Quick-reference summary at the top
st.markdown("### Quick Reference: Universal Rules")
universal_rules = [
    "Define the key concept in the first sentence",
    "Apply to the SPECIFIC scenario — not in abstract",
    "Use correct technical terminology",
    "Include a concrete example",
    "State assumptions for design questions",
    "Evaluate trade-offs for 'discuss/compare/evaluate' questions",
    "Answer EVERY sub-part",
]
cols = st.columns(len(universal_rules))
for col, rule in zip(cols, universal_rules):
    with col:
        st.info(rule)

st.markdown("---")

# Render each checklist
checklist_order = ["universal", "sql", "er_diagram", "schema", "normalisation", "transactions", "critical_evaluation"]
checklist_labels = {
    "universal": "Universal Answer Checklist",
    "sql": "SQL Writing Checklist",
    "er_diagram": "ER Diagram Checklist",
    "schema": "Relational Schema Checklist",
    "normalisation": "Normalisation Checklist",
    "transactions": "Transactions & Concurrency Checklist",
    "critical_evaluation": "Critical/Evaluation Checklist",
}

for key in checklist_order:
    cl = checklists.get(key, {})
    if not cl:
        continue

    with st.expander(f"**{cl.get('title', checklist_labels.get(key, key))}**", expanded=key == "universal"):
        st.caption(cl.get("description", ""))
        items = cl.get("items", [])

        col1, col2 = st.columns([3, 1])
        with col1:
            ticked = []
            for i, item in enumerate(items):
                t = st.checkbox(item, key=f"cl_{key}_{i}")
                ticked.append(t)
        with col2:
            if ticked:
                score = round(100 * sum(ticked) / len(ticked), 1)
                if score >= 90:
                    st.success(f"**{score}%**\nDistinction-ready")
                elif score >= 70:
                    st.info(f"**{score}%**\nGood")
                elif score >= 50:
                    st.warning(f"**{score}%**\nNeeds work")
                else:
                    st.error(f"**{score}%**\nIncomplete")

st.markdown("---")
st.markdown("### Critical Mistakes That Cost Marks")
st.markdown("Print or memorise these before the exam.")

critical_mistakes = [
    ("SQL", "INNER JOIN when LEFT JOIN required", "Silent error — results look valid but are missing rows. Always ask: do I need ALL rows from the left table?"),
    ("SQL", "COUNT(*) instead of COUNT(DISTINCT col)", "Counts rows, not unique entities. A research associate working on 3 projects counts as 3."),
    ("SQL", "Missing COALESCE when 0 required", "SUM with no matching rows returns NULL, not 0. Wrap: COALESCE(SUM(...), 0)."),
    ("SQL", "UPDATE without WHERE clause", "Updates ALL rows in the table. Always verify the WHERE clause is present and correct."),
    ("SQL", "Budget * 0.10 instead of * 1.10", "* 0.10 sets budget TO 10% of current value. * 1.10 ADDS 10%."),
    ("Normalisation", "Stopping BCNF after one decomposition step", "Always verify each resulting relation is in BCNF before stopping."),
    ("Normalisation", "Vague anomaly descriptions", "Name the specific data lost/corrupted and the specific operation. Not 'data might be lost'."),
    ("Normalisation", "Confusing 3NF and BCNF definitions", "3NF: X superkey OR Y prime. BCNF: X must be superkey, no exceptions."),
    ("ER/Schema", "Missing relationship attributes (start/end dates)", "Temporal relationships require dates ON the relationship, not on either entity."),
    ("ER/Schema", "CHECK constraint for cross-row rules", "CHECK can only see the current row. Cross-row rules (e.g., physician not in two wards) require a trigger."),
    ("Transactions", "ACID definitions without scenario application", "Defining ACID in the abstract scores partial marks. Apply each property to the specific scenario."),
    ("Transactions", "Claiming all concurrent access conflicts", "Conflicts require same data item + at least one write. Read-read never conflicts."),
]

import pandas as pd
df = pd.DataFrame(critical_mistakes, columns=["Topic", "Mistake", "Why It Costs Marks"])
st.dataframe(df, use_container_width=True, hide_index=True)
