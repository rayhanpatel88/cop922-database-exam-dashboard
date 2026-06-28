import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_model_answers, get_weak_vs_strong

st.set_page_config(page_title="Model Answer Bank", layout="wide")
st.title("Model Answer Bank")
st.caption("Distinction-level answer structures. Academic, concise, examiner-friendly.")

tab_models, tab_wvs = st.tabs(["Model Answers", "Weak vs Strong Comparison"])

with tab_models:
    answers = get_model_answers()
    if not answers:
        st.warning("No model answers found.")
        st.stop()

    st.sidebar.header("Filter")
    topics = sorted(set(a.get("topic", "Unknown") for a in answers))
    topic_filter = st.sidebar.selectbox("Filter by Topic", ["All"] + topics)

    if topic_filter != "All":
        answers = [a for a in answers if a.get("topic") == topic_filter]

    for ans in answers:
        with st.expander(
            f"**{ans.get('question', 'Unknown question')[:80]}{'...' if len(ans.get('question',''))>80 else ''}**",
            expanded=False
        ):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"**Topic:** {ans.get('topic', '')}")
            with col2:
                st.markdown(f"**Type:** {ans.get('type', '')}")
            with col3:
                marks = ans.get("marks_estimate")
                if marks:
                    st.markdown(f"**Marks:** ~{marks}")

            diff = ans.get("difficulty", "Medium")
            if diff == "Hard":
                st.error(f"Difficulty: {diff}")
            elif diff == "Medium":
                st.warning(f"Difficulty: {diff}")
            else:
                st.success(f"Difficulty: {diff}")

            st.markdown("---")
            st.markdown("##### Concise Plan")
            st.info(ans.get("concise_plan", "No plan available."))

            st.markdown("##### Model Answer")
            model_text = ans.get("model_answer", "No model answer.")
            st.markdown(
                f"""<div style="background:#f8f9fa;border-left:4px solid #28a745;padding:16px;border-radius:4px;white-space:pre-wrap;font-size:0.92em">{model_text}</div>""",
                unsafe_allow_html=True,
            )

            st.markdown("---")
            st.markdown("##### Examiner Checklist")
            for item in ans.get("examiner_checklist", []):
                st.markdown(f"✓ {item}")

            warning = ans.get("weak_answer_warning", "")
            if warning:
                st.error(f"**Common Mark Loss:** {warning}")

            upgrade = ans.get("distinction_upgrade", "")
            if upgrade:
                st.success(f"**Distinction Upgrade:** {upgrade}")

with tab_wvs:
    wvs_data = get_weak_vs_strong()
    if not wvs_data:
        st.warning("No comparison data found.")
        st.stop()

    st.markdown("### Weak vs Strong Answer Comparisons")
    st.info("These comparisons show exactly what separates a 90-level answer from a weak one. Study the distinction upgrades.")

    for wvs in wvs_data:
        with st.expander(f"**{wvs.get('question', 'Unknown')}**", expanded=False):
            st.markdown(f"**Topic:** {wvs.get('topic', '')}")
            st.markdown("---")

            weak = wvs.get("weak_answer", {})
            if weak:
                st.error(f"**{weak.get('grade', 'Weak')} — Weak Answer:**")
                st.markdown(
                    f"""<div style="background:#fff3f3;border-left:4px solid #dc3545;padding:12px;border-radius:4px">{weak.get('text', '')}</div>""",
                    unsafe_allow_html=True,
                )
                st.markdown("**Problems with this answer:**")
                for prob in weak.get("problems", []):
                    st.markdown(f"- ✗ {prob}")

            st.markdown("---")
            pass_ans = wvs.get("pass_answer", {})
            if pass_ans:
                st.warning(f"**{pass_ans.get('grade', '60-69')} — Pass-Level Answer:**")
                st.markdown(
                    f"""<div style="background:#fffbee;border-left:4px solid #ffc107;padding:12px;border-radius:4px">{pass_ans.get('text', '')}</div>""",
                    unsafe_allow_html=True,
                )
                cols = st.columns(2)
                with cols[0]:
                    st.markdown("**Strengths:**")
                    for s in pass_ans.get("strengths", []):
                        st.markdown(f"+ {s}")
                with cols[1]:
                    st.markdown("**Still Missing:**")
                    for w in pass_ans.get("weaknesses", []):
                        st.markdown(f"- {w}")

            st.markdown("---")
            good_ans = wvs.get("good_answer", {})
            if good_ans:
                st.info(f"**{good_ans.get('grade', '70-79')} — Good Answer:**")
                st.markdown(
                    f"""<div style="background:#f0f8ff;border-left:4px solid #17a2b8;padding:12px;border-radius:4px">{good_ans.get('text', '')}</div>""",
                    unsafe_allow_html=True,
                )

            st.markdown("---")
            dist = wvs.get("distinction_answer", {})
            if dist:
                st.success(f"**{dist.get('grade', '90+')} — Distinction Answer:**")
                st.markdown(
                    f"""<div style="background:#f0fff4;border-left:4px solid #28a745;padding:12px;border-radius:4px;white-space:pre-wrap">{dist.get('text', '')}</div>""",
                    unsafe_allow_html=True,
                )
                st.markdown("**What makes this 90+:**")
                for s in dist.get("strengths", []):
                    st.markdown(f"✓ {s}")
