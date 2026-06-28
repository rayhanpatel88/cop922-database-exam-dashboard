import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_transaction_questions, get_definitions
from utils.scoring import calculate_score, interpret_score
from utils.progress import record_question_attempt

st.set_page_config(page_title="Transactions & Concurrency", layout="wide")
st.title("Transactions & Concurrency")
st.caption("ACID properties, conflict identification, performance bottlenecks, and schema design trade-offs.")

tab_ref, tab_practice = st.tabs(["Reference & Definitions", "Practice Questions"])

with tab_ref:
    st.markdown("### What is a Transaction?")
    st.code(
        "BEGIN;\n"
        "  -- SQL operations here\n"
        "  UPDATE Account SET balance = balance - 500 WHERE acctno = 'A';\n"
        "  UPDATE Account SET balance = balance + 500 WHERE acctno = 'B';\n"
        "COMMIT;  -- or ROLLBACK if something fails",
        language="sql"
    )
    st.info(
        "A transaction is a sequence of SQL operations treated as a **single logical unit** "
        "(all-or-nothing). Two independent motivations: **(1) concurrent access** — transactions "
        "appear isolated; **(2) system failures** — changes are either fully applied or fully undone."
    )

    st.markdown("---")
    st.markdown("### ACID Properties — Precise Definitions")

    acid = {
        "Atomicity": {
            "definition": "All operations in the transaction either ALL succeed (COMMIT) or NONE are applied (ROLLBACK). The database is never left half-updated.",
            "mechanism": "Achieved by write-ahead logging (WAL): the DBMS logs operations before applying them. On failure, uncommitted operations are UNDONE using the log.",
            "example": "Rent payment: if the system crashes after debiting the tenant but before crediting the landlord, ROLLBACK restores the tenant's debit. Neither account is affected.",
        },
        "Consistency": {
            "definition": "A transaction moves the database from one valid state to another. All integrity constraints and business rules are satisfied before and after.",
            "mechanism": "Enforced by constraint checking (NOT NULL, FK, CHECK) at COMMIT time. Application logic also contributes.",
            "example": "A bank transfer cannot leave total money in the system changed. If sum(balance) before = sum(balance) after, consistency is maintained.",
        },
        "Isolation": {
            "definition": "Concurrent transactions appear to execute serially. No transaction sees the intermediate (partial) state of another.",
            "mechanism": "Achieved by concurrency control — typically locking (shared/exclusive locks) or MVCC (multi-version concurrency control).",
            "example": "While the rent payment transaction is in progress, a concurrent balance-check sees either pre-payment or post-payment balances — never the state where the debit has occurred but the credit has not.",
        },
        "Durability": {
            "definition": "Once a transaction is committed, its effects are permanent and survive any subsequent system failure.",
            "mechanism": "Achieved by flushing the write-ahead log to persistent storage before acknowledging COMMIT. On recovery, committed transactions are REDONE.",
            "example": "After a flight booking commits, the seat is reserved permanently even if the server crashes one second later.",
        },
    }

    for prop, data in acid.items():
        with st.expander(f"**{prop}**", expanded=False):
            st.markdown(f"**Definition:** {data['definition']}")
            st.success(f"**Mechanism:** {data['mechanism']}")
            st.info(f"**Exam Example:** {data['example']}")

    st.markdown("---")
    st.markdown("### Concurrency Conflicts — The Three Levels")

    st.markdown("""
| Level | What conflicts | Example |
|-------|---------------|---------|
| **Attribute-level** | Two transactions update different attributes of the same row | T1 adds £1000 to all April birthdays; T2 subtracts £500 from same rows — interleaved Get-Modify-Put corrupts both |
| **Tuple-level** | Two transactions update the same row | T1 sets Sales.status = 'processing'; T2 sets Sales.amount = amt * 0.8 — same row, last write wins |
| **Table-level** | Cross-table dependency between concurrent transactions | T1 checks account balance to decide a sale; T2 simultaneously updates balances — T1 reads stale data |
| **Multi-statement** | An operation requires multiple statements; concurrent access in between | INSERT into Archive + DELETE from Sales — if another transaction reads Sales between these two steps, it sees records in both places |
""")

    st.info("**Key rule:** A conflict requires the SAME data item AND at least one WRITE. Read-read is NEVER a conflict.")

    st.markdown("---")
    st.markdown("### COMMIT vs ROLLBACK vs Autocommit")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.success("**COMMIT**\n\nMakes all changes in the current transaction permanent and visible to other transactions.")
    with col2:
        st.error("**ROLLBACK**\n\nUndoes all changes in the current transaction. Database returns to pre-BEGIN state.")
    with col3:
        st.warning("**Autocommit**\n\nEach individual SQL statement is treated as its own transaction (default in many DBMSs). Disables multi-statement atomicity unless explicitly disabled.")

with tab_practice:
    questions = get_transaction_questions()
    if not questions:
        st.error("No transaction questions found.")
        st.stop()

    st.sidebar.header("Question Selection")
    q_titles = [f"{q.get('id','?')} — {q.get('title', 'Unknown')}" for q in questions]
    selected_idx = st.sidebar.selectbox("Select Question", range(len(questions)), format_func=lambda i: q_titles[i])

    q = questions[selected_idx]

    st.markdown(f"## {q.get('title', 'Transaction Question')}")
    st.markdown(f"**Topic:** {q.get('topic', '')} | **Difficulty:** {q.get('difficulty', '')} | **Source:** {q.get('source', 'Module')}")
    st.markdown("---")

    st.markdown("### Scenario")
    st.markdown(q.get("scenario", "No scenario."))

    st.markdown("### Question")
    st.markdown(q.get("question", "No question."))

    st.markdown("---")
    st.markdown("### Your Answer")
    user_answer = st.text_area(
        "Write your answer:",
        height=200,
        key=f"tx_ans_{selected_idx}",
        placeholder="Structure: Define → Apply to scenario → Evaluate"
    )

    st.markdown("---")
    st.markdown("### Self-Marking Checklist")
    checklist = q.get("checklist", [])
    ticked = []
    for i, item in enumerate(checklist):
        checked = st.checkbox(item, key=f"tx_chk_{selected_idx}_{i}")
        ticked.append(checked)

    if ticked:
        score = calculate_score(ticked)
        interp = interpret_score(score)
        st.markdown(f"### Score: **{score}%** — {interp['label']}")
        fn = {"success": st.success, "warning": st.warning, "error": st.error, "info": st.info}
        fn.get(interp["colour"], st.info)(interp["feedback"])
        if st.button("Record Attempt"):
            record_question_attempt(q.get("id", "unknown"), score, "Transactions")
            st.success("Attempt recorded.")

    # Model answer
    st.markdown("---")
    model = q.get("model_answer", {})
    with st.expander("Reveal Model Answer", expanded=False):
        if isinstance(model, dict):
            for key, val in model.items():
                label = key.replace("_", " ").title()
                st.markdown(f"**{label}:**")
                if isinstance(val, dict):
                    for sub_k, sub_v in val.items():
                        st.markdown(f"*{sub_k.replace('_',' ').title()}:* {sub_v}")
                elif isinstance(val, list):
                    for v in val:
                        st.markdown(f"- {v}")
                else:
                    st.markdown(str(val))
                st.markdown("---")
        else:
            st.markdown(str(model))

        note = q.get("distinction_upgrade", "")
        if note:
            st.success(f"**Distinction Upgrade:** {note}")

    st.markdown("### Common Errors")
    for err in q.get("common_errors", []):
        st.error(f"✗ {err}")
