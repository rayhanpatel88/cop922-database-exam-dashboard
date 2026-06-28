import streamlit as st
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.data_loader import get_flashcards, get_all_flashcard_categories
from utils.progress import record_flashcard_result, get_weak_flashcards, init_session_progress

st.set_page_config(page_title="Flashcards & Active Recall", layout="wide")
st.title("Flashcards & Active Recall")
st.caption("Active recall is the most effective revision method. Cover the answer, recall, reveal, judge honestly.")

init_session_progress()

all_cards = get_flashcards()
categories = get_all_flashcard_categories()

# Sidebar
st.sidebar.header("Settings")
category = st.sidebar.selectbox("Category", categories)
mode = st.sidebar.radio("Mode", ["Standard", "Weak Cards Only", "Cram Mode (All)"])
show_difficulty = st.sidebar.checkbox("Show Difficulty", value=True)

# Card selection
if mode == "Weak Cards Only":
    cards = get_weak_flashcards(all_cards)
    if not cards:
        st.info("No weak cards recorded yet. Complete some sessions and mark cards as 'Wrong' to build your weak list.")
        st.stop()
elif mode == "Cram Mode (All)":
    cards = all_cards
else:
    if category == "All":
        cards = all_cards
    else:
        cards = [c for c in all_cards if c.get("category") == category]

if not cards:
    st.warning("No flashcards match the current selection.")
    st.stop()

# Session state for current card
if "fc_index" not in st.session_state:
    st.session_state.fc_index = 0
    st.session_state.fc_order = list(range(len(cards)))
    random.shuffle(st.session_state.fc_order)
    st.session_state.fc_revealed = False
    st.session_state.fc_session_results = []

# Sync if cards list changed
if st.session_state.fc_index >= len(cards):
    st.session_state.fc_index = 0
    st.session_state.fc_order = list(range(len(cards)))
    random.shuffle(st.session_state.fc_order)
    st.session_state.fc_revealed = False

# Current card
card_idx = st.session_state.fc_order[st.session_state.fc_index % len(cards)]
card = cards[card_idx]

# Progress indicator
total = len(cards)
done = st.session_state.fc_index % total
st.progress(done / total)
st.caption(f"Card {(done % total) + 1} of {total} | Category: {card.get('category', 'Unknown')}")

# Card display
st.markdown("---")
col_card, col_controls = st.columns([3, 1])

with col_card:
    if show_difficulty:
        diff = card.get("difficulty", "Medium")
        if diff == "Hard":
            st.error(f"Difficulty: {diff}")
        elif diff == "Easy":
            st.success(f"Difficulty: {diff}")
        else:
            st.warning(f"Difficulty: {diff}")

    st.markdown("### Question")
    st.markdown(
        f"""<div style="background:#1e3a5f;color:white;padding:20px;border-radius:8px;font-size:1.1em;min-height:80px">
        {card.get('front', 'No question')}
        </div>""",
        unsafe_allow_html=True,
    )

    # Recall box
    st.markdown("#### Your Recall (write from memory before revealing):")
    recall_key = f"recall_{card.get('id', card_idx)}"
    st.text_area("Your answer:", height=80, key=recall_key, placeholder="Write your answer before clicking Reveal...")

    if not st.session_state.fc_revealed:
        if st.button("Reveal Answer", type="primary"):
            st.session_state.fc_revealed = True
            st.rerun()
    else:
        st.markdown("### Answer")
        st.markdown(
            f"""<div style="background:#f0fff4;border-left:4px solid #28a745;padding:16px;border-radius:4px;font-size:1.0em">
            {card.get('back', 'No answer')}
            </div>""",
            unsafe_allow_html=True,
        )

        st.markdown("#### How did you do?")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Correct", type="primary"):
                record_flashcard_result(card.get("id", ""), "correct")
                st.session_state.fc_session_results.append("correct")
                st.session_state.fc_index += 1
                st.session_state.fc_revealed = False
                st.rerun()
        with col2:
            if st.button("Partial"):
                record_flashcard_result(card.get("id", ""), "partial")
                st.session_state.fc_session_results.append("partial")
                st.session_state.fc_index += 1
                st.session_state.fc_revealed = False
                st.rerun()
        with col3:
            if st.button("Wrong"):
                record_flashcard_result(card.get("id", ""), "wrong")
                st.session_state.fc_session_results.append("wrong")
                st.session_state.fc_index += 1
                st.session_state.fc_revealed = False
                st.rerun()

with col_controls:
    st.markdown("#### Navigation")
    if st.button("Skip Card"):
        st.session_state.fc_index += 1
        st.session_state.fc_revealed = False
        st.rerun()

    if st.button("Shuffle & Restart"):
        st.session_state.fc_index = 0
        st.session_state.fc_order = list(range(len(cards)))
        random.shuffle(st.session_state.fc_order)
        st.session_state.fc_revealed = False
        st.session_state.fc_session_results = []
        st.rerun()

    st.markdown("---")
    st.markdown("#### Session Stats")
    results = st.session_state.fc_session_results
    if results:
        correct = results.count("correct")
        partial = results.count("partial")
        wrong = results.count("wrong")
        total_done = len(results)
        st.success(f"✓ Correct: {correct}")
        st.warning(f"~ Partial: {partial}")
        st.error(f"✗ Wrong: {wrong}")
        if total_done > 0:
            pct = round(100 * correct / total_done, 1)
            st.metric("Score", f"{pct}%")
    else:
        st.info("No cards completed yet.")

st.markdown("---")
st.markdown("### All Flashcards in Current Set")
with st.expander("Browse All Cards (for reference, not active recall)", expanded=False):
    for c in cards:
        st.markdown(f"**Q:** {c.get('front', '')}  \n**A:** {c.get('back', '')}")
        st.markdown("---")
