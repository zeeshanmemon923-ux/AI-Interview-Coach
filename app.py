import random
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from coach import create_coach_chain, parse_feedback
from prompts import get_system_prompt
from questions import QUESTIONS

# ─── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Interview Coach — Pakistan",
    page_icon="📒",
    layout="centered",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-title {
        font-size: 28px;
        font-weight: 600;
        margin-bottom: 0px;
    }
    .subtitle {
        font-size: 14px;
        color: #888;
        margin-bottom: 24px;
    }
    .question-box {
        background: #f0f4ff;
        border-left: 4px solid #4A6CF7;
        border-radius: 8px;
        padding: 14px 18px;
        font-size: 15px;
        font-weight: 500;
        margin-bottom: 20px;
        color: #1a1a2e;
    }
    .score-great { color: #22c55e; font-size: 22px; font-weight: 700; }
    .score-ok    { color: #f59e0b; font-size: 22px; font-weight: 700; }
    .score-low   { color: #ef4444; font-size: 22px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ─── Session state init ──────────────────────────────────────────────────────
defaults = {
    "chain": None,
    "messages": [],
    "current_question": None,
    "score_history": [],
    "role": None,
    "language": "English",
    "session_started": False,
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Session Setup")

    role = st.selectbox(
        "Target role",
        list(QUESTIONS.keys()),
        help="Choose the role you are interviewing for.",
    )

    language = st.radio(
        "Feedback language",
        ["English", "Urdu"],
        horizontal=True,
    )

    if st.button("▶ Start new session", use_container_width=True, type="primary"):
        q = random.choice(QUESTIONS[role])
        system_prompt = get_system_prompt(role, q, language)
        st.session_state.chain = create_coach_chain(system_prompt)
        st.session_state.messages = []
        st.session_state.score_history = []
        st.session_state.current_question = q
        st.session_state.role = role
        st.session_state.language = language
        st.session_state.session_started = True
        st.rerun()

    if st.session_state.score_history:
        st.divider()
        st.markdown("### 📊 Session Scores")
        total = len(st.session_state.score_history)
        avg = sum(h["score"] for h in st.session_state.score_history) / total
        st.metric("Average score", f"{avg:.1f} / 10")
        st.markdown("---")
        for i, h in enumerate(st.session_state.score_history, 1):
            score = h["score"]
            emoji = "🟢" if score >= 7 else "🟡" if score >= 5 else "🔴"
            st.markdown(f"{emoji} **Q{i}:** {score}/10 — *{h['question'][:45]}...*")

    st.divider()
    st.markdown(
        "<small>Built with Gemini · Streamlit<br>Made for Pakistani tech interviews 🇵🇰</small>",
        unsafe_allow_html=True,
    )

# ─── Main area ───────────────────────────────────────────────────────────────
st.markdown('<p class="main-title">🎯 AI Interview Coach</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Practice for 10Pearls · Arbisoft · Systems Ltd · Netsol · Contour</p>',
    unsafe_allow_html=True,
)

if not st.session_state.session_started:
    st.info("👈 Select your role and click **Start new session** to begin.")
    st.stop()

# Show current question
st.markdown(
    f'<div class="question-box">🎤 {st.session_state.current_question}</div>',
    unsafe_allow_html=True,
)

# Display conversation history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ─── Input section ───────────────────────────────────────────────────────────
user_answer = st.chat_input("Type your answer here...")

# ─── Process answer ──────────────────────────────────────────────────────────
if user_answer:
    st.session_state.messages.append({"role": "user", "content": user_answer})
    with st.chat_message("user"):
        st.markdown(user_answer)

    with st.spinner("Evaluating your answer..."):
        try:
            response = st.session_state.chain.predict(input=user_answer)
        except Exception as e:
            st.error(f"API error: {e}. Check your GEMINI_API_KEY in the .env file.")
            st.stop()

    feedback = parse_feedback(response)

    if feedback["score"] is not None:
        st.session_state.score_history.append({
            "question": st.session_state.current_question,
            "score": feedback["score"],
        })

    st.session_state.messages.append({"role": "assistant", "content": response})

    with st.chat_message("assistant"):
        if feedback["score"] is not None:
            score = feedback["score"]
            css_class = "score-great" if score >= 7 else "score-ok" if score >= 5 else "score-low"
            emoji = "🌟" if score >= 9 else "✅" if score >= 7 else "⚠️" if score >= 5 else "❌"
            st.markdown(
                f'<p class="{css_class}">{emoji} Score: {score}/10</p>',
                unsafe_allow_html=True,
            )

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**✅ What worked**")
            if feedback["worked"]:
                for point in feedback["worked"]:
                    st.success(point)
            else:
                st.caption("No strong points detected.")

        with col2:
            st.markdown("**⚠️ Needs improvement**")
            if feedback["improve"]:
                for point in feedback["improve"]:
                    st.warning(point)
            else:
                st.caption("No major weaknesses detected.")

        if feedback["ideal"]:
            with st.expander("💡 Ideal answer outline"):
                st.info(feedback["ideal"])

        if feedback["followup"]:
            st.markdown("---")
            st.markdown(f"**🔁 Follow-up:** *{feedback['followup']}*")

        if not feedback["worked"] and not feedback["improve"]:
            st.markdown("---")
            st.markdown(response)

    st.divider()
    col_a, col_b = st.columns([1, 1])
    with col_a:
        if st.button("➡️ Next question", use_container_width=True):
            remaining = [
                q for q in QUESTIONS[st.session_state.role]
                if q != st.session_state.current_question
            ]
            new_q = random.choice(remaining if remaining else QUESTIONS[st.session_state.role])
            new_prompt = get_system_prompt(st.session_state.role, new_q, st.session_state.language)
            st.session_state.chain = create_coach_chain(new_prompt)
            st.session_state.current_question = new_q
            st.rerun()

    with col_b:
        if st.button("🔄 Retry same question", use_container_width=True):
            st.session_state.messages = []
            new_prompt = get_system_prompt(
                st.session_state.role,
                st.session_state.current_question,
                st.session_state.language,
            )
            st.session_state.chain = create_coach_chain(new_prompt)
            st.rerun()
