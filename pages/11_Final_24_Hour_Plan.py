import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_exam_plan

st.set_page_config(page_title="Final 24-Hour Plan", layout="wide")
st.title("Final 24-Hour Exam Plan")
st.caption("A structured, time-blocked revision plan for the 24 hours before the COP 922 resit exam.")

plan = get_exam_plan()
final = plan.get("final_24hr", {})

st.error("**This page is for the final 24 hours only. Do not start new topics. Do only active recall.**")

st.markdown("---")

# Phase blocks
phases = [
    ("morning", "Morning Session", "2-3 hours | Active Recall + Rewriting"),
    ("afternoon", "Afternoon Session", "2-3 hours | Full Timed Mock"),
    ("evening", "Evening Session", "1-2 hours | Flashcards + Final Consolidation"),
    ("exam_morning", "Exam Morning", "1 hour before exam | Final checks"),
]

for key, label, subtitle in phases:
    phase = final.get(key, {})
    tasks = phase.get("tasks", [])

    with st.expander(f"**{label}** — {subtitle}", expanded=True):
        time_str = phase.get("time", "")
        if time_str:
            st.caption(f"Duration: {time_str}")

        for task in tasks:
            st.checkbox(task, key=f"plan_{key}_{task[:30]}")

st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    st.error("### Do NOT Do")
    for item in final.get("do_not_do", []):
        st.markdown(f"✗ {item}")

with col2:
    st.success("### Exam-Ready Knowledge to Confirm")
    confirm_items = [
        "BCNF: for every non-trivial FD X→Y, X is a superkey",
        "2NF vs 3NF: partial dependency vs transitive dependency",
        "LEFT JOIN + COALESCE pattern for 'return 0 when no match'",
        "COUNT(DISTINCT col) for unique entity counts",
        "ACID: Atomicity=WAL, Consistency=constraints, Isolation=locking, Durability=WAL flush",
        "Conflict: same data item + at least one write",
        "Trigger needed when rule requires checking other rows/tables",
        "Temporal ER: start_date, end_date as relationship attributes",
        "Assumptions must be stated for every ER/schema question",
        "Update: Budget * 1.10 (not + 0.10, not * 0.10)"
    ]
    for item in confirm_items:
        st.checkbox(item, key=f"confirm_{item[:20]}")

st.markdown("---")
st.markdown("### Definitions to Write from Memory (no looking)")

defs_to_memorise = [
    ("Transaction", "A sequence of SQL operations treated as a single logical unit (BEGIN...COMMIT/ROLLBACK). Guarantees all-or-nothing execution."),
    ("ACID - Atomicity", "All operations in the transaction either ALL succeed (COMMIT) or NONE are applied (ROLLBACK). Achieved by write-ahead logging."),
    ("ACID - Consistency", "Transaction transforms database from one valid state to another. All constraints satisfied."),
    ("ACID - Isolation", "Concurrent transactions appear to execute serially. No transaction sees another's intermediate state."),
    ("ACID - Durability", "Committed changes survive system failures. Achieved by flushing WAL to persistent storage."),
    ("BCNF", "For every non-trivial FD X → Y, X must be a superkey. No exceptions for prime attributes."),
    ("3NF", "For every non-trivial FD X → Y, either X is a superkey OR Y is a prime attribute."),
    ("Candidate Key", "A minimal set of attributes that functionally determines all other attributes. Minimal = no proper subset also determines all."),
    ("Partial Dependency", "A non-prime attribute depends on only PART of a composite candidate key. Violates 2NF."),
    ("Transitive Dependency", "A non-prime attribute determines another non-prime attribute (via a non-superkey). Violates 3NF."),
    ("Concurrency Conflict", "Two transactions access the same data item AND at least one performs a write. Read-read = no conflict."),
]

for term, definition in defs_to_memorise:
    with st.expander(f"**{term}** — cover the definition and recall", expanded=False):
        st.success(definition)

st.markdown("---")
st.markdown("### SQL Patterns to Rewrite from Memory")

sql_patterns = [
    ("LEFT JOIN + COALESCE (return 0 for no match)",
     "SELECT L.Name, COALESCE(SUM(P.Budget), 0) AS Total\nFROM Labs L\nLEFT JOIN ProjectLocation PL ON L.Name = PL.Lname\nLEFT JOIN Project P ON PL.Pname = P.Name\nGROUP BY L.Name;"),
    ("COUNT DISTINCT per group",
     "SELECT P.FundingAgency, COUNT(DISTINCT RW.RAID)\nFROM Project P\nJOIN RA_Works_ON RW ON P.Name = RW.Pname\nWHERE P.Budget > 1000000\nGROUP BY P.FundingAgency;"),
    ("UPDATE with 10% increase",
     "UPDATE Project\nSET Budget = Budget * 1.10\nWHERE FundingAgency = 'UKRI';"),
    ("NOT EXISTS subquery",
     "SELECT S.StudentID, S.name\nFROM Student S\nWHERE NOT EXISTS (\n    SELECT 1 FROM Takes T\n    WHERE T.StudentID = S.StudentID\n);"),
    ("Three-table JOIN",
     "SELECT P.Name, P.Budget, P.FundingAgency\nFROM Project P\nJOIN ProjectLocation PL ON P.Name = PL.Pname\nJOIN Labs L ON PL.Lname = L.Name\nWHERE L.BuildingName = 'Scholfield Building';"),
]

for label, sql in sql_patterns:
    with st.expander(f"**{label}**", expanded=False):
        st.code(sql, language="sql")

st.markdown("---")
st.success("""
### Final Exam Strategy — Commit This to Memory

1. **Read all questions first** (5 min) — identify which you'll answer first
2. **Answer highest-confidence questions first** — secure known marks
3. **For every answer:** Define → Apply to scenario → Evaluate trade-offs
4. **SQL:** Check JOIN type, COALESCE, COUNT DISTINCT, GROUP BY, WHERE vs HAVING
5. **ER:** State assumptions before drawing; include start/end dates on temporal relationships
6. **Normalisation:** List ALL FDs first; identify ALL candidate keys; decompose step by step; verify each result
7. **Transactions:** Apply each ACID property to the scenario; mention ROLLBACK mechanism
8. **Never leave a question blank** — always define and attempt
""")
