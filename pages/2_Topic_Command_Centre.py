import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_topics

st.set_page_config(page_title="Topic Command Centre", layout="wide")
st.title("Topic Command Centre")
st.caption("Every examinable concept — exam core, plain-English explanation, and model paragraph.")

topics = get_topics()

PRIORITY_COLOUR = {
    "Must-Master": "error",
    "High": "warning",
    "Medium": "info",
}

# Sidebar filter
st.sidebar.header("Filter Topics")
priority_filter = st.sidebar.selectbox(
    "Priority",
    ["All", "Must-Master", "High", "Medium"],
)

if priority_filter != "All":
    topics = [t for t in topics if t.get("priority") == priority_filter]

if not topics:
    st.warning("No topics match the current filter.")
    st.stop()

for topic in topics:
    priority = topic.get("priority", "Unknown")
    colour = PRIORITY_COLOUR.get(priority, "info")

    with st.expander(f"**{topic.get('name', 'Unknown')}** — {priority}", expanded=False):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**Exam Weight:** {topic.get('exam_weight', 'Unknown')}")
        with col2:
            if priority == "Must-Master":
                st.error("Must-Master")
            elif priority == "High":
                st.warning("High Priority")
            else:
                st.info("Medium Priority")

        st.markdown("---")

        tab_core, tab_explain, tab_practice = st.tabs(["Exam Core", "Plain-English Explanation", "Practice & Exam Tips"])

        with tab_core:
            st.markdown("##### Definition")
            st.markdown(topic.get("definition", "No definition available."))

            st.markdown("##### Why It Matters")
            st.info(topic.get("why_it_matters", ""))

            st.markdown("##### Must-Know Terminology")
            terms = topic.get("must_know_terms", [])
            if terms:
                cols = st.columns(min(len(terms), 4))
                for i, term in enumerate(terms):
                    with cols[i % 4]:
                        st.markdown(f"`{term}`")

        with tab_explain:
            notebooklm = topic.get("notebooklm_plain_english", "")
            if notebooklm:
                st.info(f"**Plain-English Explanation (NotebookLM — supporting layer only):**\n\n{notebooklm}")
                st.caption("This is a simplified analogy to aid understanding. The Exam Core definition above is authoritative.")

            st.markdown("##### Common Exam Tasks")
            for task in topic.get("common_exam_tasks", []):
                st.markdown(f"- {task}")

            st.markdown("##### Distinction-Level Insight")
            st.success(topic.get("distinction_insight", ""))

        with tab_practice:
            st.markdown("##### Model Paragraph")
            st.markdown(
                f"""<div style="background:#f8f9fa;border-left:4px solid #1f77b4;padding:12px;border-radius:4px;font-family:monospace;font-size:0.9em">{topic.get("model_paragraph", "No model paragraph available.")}</div>""",
                unsafe_allow_html=True,
            )

            st.markdown("##### Common Mistakes")
            for mistake in topic.get("common_mistakes", []):
                st.error(f"✗ {mistake}")
