import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="COP 922 — Database Exam Mastery",
    page_icon="🗄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load custom CSS
css_path = Path(__file__).parent / "assets" / "css_style.css"
if css_path.exists():
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.title("COP 922 — Database Systems Exam Mastery Dashboard")
st.caption("MSc Data Science | Loughborough University | Resit Preparation System")

st.markdown("---")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.info("**Navigate using the sidebar** to access each training module.")

with col2:
    st.warning("**Module:** COP 922 Database Systems")

with col3:
    st.success("**Exam format:** Written, in-person, closed-book")

with col4:
    st.error("**Target:** 90+ marks")

st.markdown("---")

st.markdown("""
### How to Use This Dashboard

| Page | Purpose | When to Use |
|------|---------|-------------|
| **1. Executive Strategy** | Priority topics, grade-level differences | First — orient yourself |
| **2. Topic Command Centre** | Deep-dive on every examinable concept | Review + definitions |
| **3. SQL Drill Engine** | Write SQL, self-mark, check keywords | Daily SQL practice |
| **4. ER & Schema Trainer** | ER design + schema conversion practice | ER question preparation |
| **5. Normalisation Gym** | FDs, candidate keys, BCNF decomposition | Normalisation preparation |
| **6. Transactions & Concurrency** | ACID, concurrency, conflict analysis | Q4-style questions |
| **7. Model Answer Bank** | Searchable distinction-level answers | Answer structure study |
| **8. Flashcards & Active Recall** | Definition drilling | Evenings, short sessions |
| **9. Timed Mock Mode** | Full timed exam simulation | 2 days before exam |
| **10. Mark-Maximising Checklists** | Per-question-type checklists | Exam morning review |
| **11. Final 24-Hour Plan** | Structured revision plan | Day before exam |

---

### Recommended Workflow

**7+ days out:** Pages 1 → 2 → 3 → 5 → 4 → 6 (learn concepts, drill questions)

**3-5 days out:** Pages 3 → 5 → 4 → 7 → 8 (active practice, model answers)

**Final 48 hours:** Page 9 (timed mock) → Page 10 (checklists) → Page 11 (final plan)
""")

st.markdown("---")
st.caption("Content grounded in COP 922 module materials: mock exam, lab sheets, lecture slides, normalisation notes. NotebookLM materials used only as explanation aids.")
