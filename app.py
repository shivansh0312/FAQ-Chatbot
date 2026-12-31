import hashlib
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
import speech_recognition as sr
import streamlit as st
from src.chatbot import FAQChatbot

FEEDBACK_FILE = Path("feedback.jsonl")
UNANSWERED_FILE = Path("unanswered.jsonl")


def load_feedback_stats() -> tuple[int, int, float]:
    if not FEEDBACK_FILE.exists():
        return 0, 0, 0.0
    up = 0
    down = 0
    for line in FEEDBACK_FILE.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if row.get("vote") == "up":
                up += 1
            elif row.get("vote") == "down":
                down += 1
        except json.JSONDecodeError:
            continue
    total = up + down
    rate = (up / total * 100) if total else 0.0
    return total, up, rate


def load_recent_unanswered(limit: int = 3) -> list[dict]:
    if not UNANSWERED_FILE.exists():
        return []
    rows = []
    for line in UNANSWERED_FILE.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows[-limit:][::-1]


def append_jsonl(path: Path, payload: dict) -> None:
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=False) + "\n")


st.set_page_config(page_title="FAQ Chatbot Pro", page_icon="💬", layout="wide")
st.title("FAQ Support Chatbot")
st.caption("NLP Preprocessing (NLTK) • Hybrid TF-IDF + Fuzzy Matching • Analytics & Export")

@st.cache_resource
def load_bot():
    return FAQChatbot()

if "bot" not in st.session_state:
    st.session_state.bot = load_bot()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "user_name" not in st.session_state:
    st.session_state.user_name = None
if "last_audio_id" not in st.session_state:
    st.session_state.last_audio_id = None
if "voice_draft" not in st.session_state:
    st.session_state.voice_draft = ""
if "form_nonce" not in st.session_state:
    st.session_state.form_nonce = 0
if "queued_query" not in st.session_state:
    st.session_state.queued_query = None

bot = st.session_state.bot

with st.sidebar:
    st.header("Controls")
    selected_category = st.selectbox("Category Filter", ["All"] + bot.categories)
    threshold = st.slider("Confidence Threshold", 0.15, 0.70, 0.30, 0.05)
    st.metric("Total FAQs Loaded", len(bot.faqs))

    total_votes, up_votes, pos_rate = load_feedback_stats()
    st.divider()
    st.subheader("Feedback Analytics")
    c_a, c_b = st.columns(2)
    c_a.metric("Total Votes", total_votes)
    c_b.metric("Positive %", f"{pos_rate:.0f}%")

    recent_gaps = load_recent_unanswered(limit=3)
    if recent_gaps:
        st.caption("Recent Low-Confidence Queries:")
        for item in recent_gaps:
            st.write(f"• {item.get('query', '')} ({item.get('score', 0)})")

    st.divider()
    if st.session_state.messages:
        chat_json = json.dumps(st.session_state.messages, indent=2, ensure_ascii=False)
        chat_txt = "\n".join(
            f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages
        )
        st.download_button(
            "Download Chat (.json)",
            data=chat_json,
            file_name="chat_history.json",
            mime="application/json",
            use_container_width=True,
        )
        st.download_button(
            "Download Chat (.txt)",
            data=chat_txt,
            file_name="chat_history.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.divider()
    confirm_reset = st.checkbox("Confirm analytics reset")
    if st.button("Reset Analytics", use_container_width=True, disabled=not confirm_reset):
        for f in (FEEDBACK_FILE, UNANSWERED_FILE):
            if f.exists():
                f.unlink()
        st.toast("Feedback & unanswered logs cleared")
        st.rerun()

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_audio_id = None
        st.session_state.voice_draft = ""
        st.session_state.form_nonce += 1
        st.session_state.queued_query = None
        st.rerun()

st.markdown("**Quick Sample Questions:**")
samples = [
    "How do I reset my password?",
    "How long does a refund take?",
    "Do you offer COD?",
    "Can I change my delivery address?",
]
cols = st.columns(len(samples))
pending_prompt = None
for col, sample in zip(cols, samples):
    if col.button(sample, use_container_width=True):
        pending_prompt = sample

for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "assistant" and msg.get("loggable"):
            c1, c2, _ = st.columns([1, 1, 8])
            if c1.button("👍", key=f"up_{i}"):
                append_jsonl(
                    FEEDBACK_FILE,
                    {
                        "time": datetime.now(timezone.utc).isoformat(),
                        "vote": "up",
                        "query": msg.get("query", ""),
                        "score": msg.get("score", 0.0),
                    },
                )
                st.toast("Feedback saved (👍)")
                st.rerun()
            if c2.button("👎", key=f"down_{i}"):
                append_jsonl(
                    FEEDBACK_FILE,
                    {
                        "time": datetime.now(timezone.utc).isoformat(),
                        "vote": "down",
                        "query": msg.get("query", ""),
                        "score": msg.get("score", 0.0),
                    },
                )
                st.toast("Feedback saved (👎)")
                st.rerun()

# Voice recording -> fills voice_draft once (does NOT auto-send)
audio_data = st.audio_input("🎤 Bolkar record karein (text box mein aayega)")
if audio_data is not None:
    audio_bytes = audio_data.getvalue()
    audio_id = hashlib.md5(audio_bytes).hexdigest()
    if audio_id != st.session_state.last_audio_id:
        st.session_state.last_audio_id = audio_id
        recognizer = sr.Recognizer()
        try:
            with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
                audio = recognizer.record(source)
            recognized = recognizer.recognize_google(audio, language="en-IN")
            st.session_state.voice_draft = recognized
            st.session_state.form_nonce += 1
            st.toast("Transcript ready — edit karein aur Enter ya Send dabayein")
            st.rerun()
        except sr.UnknownValueError:
            st.warning("Aawaz saaf samajh nahi aayi, dubara bolein.")
        except sr.RequestError:
            st.error("Internet connection ya speech service available nahi hai.")
        except Exception:
            st.warning("Audio format process nahi ho saka; text input use karein.")

# Single unified input form: Enter in text box submits immediately
with st.form(f"chat_form_{st.session_state.form_nonce}", clear_on_submit=False):
    in_col, btn_col = st.columns([6, 1])
    with in_col:
        entered_text = st.text_input(
            "Ask your question",
            value=st.session_state.voice_draft,
            label_visibility="collapsed",
            placeholder="Ask your question or record voice above, then press Enter...",
        )
    with btn_col:
        submitted = st.form_submit_button("Send", use_container_width=True)

    if submitted and entered_text.strip():
        st.session_state.queued_query = entered_text.strip()
        st.session_state.voice_draft = ""
        st.session_state.form_nonce += 1
        st.rerun()

user_input = pending_prompt or st.session_state.queued_query
st.session_state.queued_query = None

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    name_match = re.search(
        r"\b(?:my name is|i am|mera naam|naam)\s+([a-zA-Z]+)\b",
        user_input.strip(),
        re.IGNORECASE,
    )
    if name_match:
        saved_name = name_match.group(1).title()
        st.session_state.user_name = saved_name
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"Nice to meet you, **{saved_name}**! Main aapka naam yaad rakhunga.",
                "loggable": False,
            }
        )
        st.rerun()

    if re.search(r"\b(what is my name|mera naam kya hai|my name)\b", user_input.lower()):
        if st.session_state.user_name:
            reply = f"Aapka naam **{st.session_state.user_name}** hai."
        else:
            reply = "Mujhe abhi aapka naam nahi pata. Aap 'mera naam ... hai' likh kar bata sakte hain."
        st.session_state.messages.append(
            {"role": "assistant", "content": reply, "loggable": False}
        )
        st.rerun()

    res = bot.get_response(user_input, category=selected_category, threshold=threshold)

    parts = [res["answer"]]
    if res["matched_question"]:
        parts.append(f"**Matched FAQ ({res['category']}):** {res['matched_question']}")
    parts.append(f"*Confidence score: {res['score']}*")

    if not res["matched_question"]:
        if res["score"] > 0:
            append_jsonl(
                UNANSWERED_FILE,
                {
                    "time": datetime.now(timezone.utc).isoformat(),
                    "query": user_input,
                    "category": selected_category,
                    "score": res["score"],
                },
            )
        if res["suggestions"]:
            sug_text = "\n".join(f"- {s['question']} ({s['score']})" for s in res["suggestions"])
            parts.append(f"**Closest FAQs:**\n{sug_text}")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": "\n\n".join(parts),
            "loggable": True,
            "query": user_input,
            "score": res["score"],
        }
    )
    st.rerun()