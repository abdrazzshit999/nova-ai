import streamlit as st
from google import genai
from google.genai import types
from datetime import datetime
import io

st.set_page_config(
    page_title="Nova AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #0b1020; color: #eef2ff; }
[data-testid="stHeader"] { background: rgba(11,16,32,.92); }
[data-testid="stSidebar"] { background: #10182b; border-right: 1px solid #26324b; }
.hero { padding: 2.4rem 1rem 1.4rem; text-align:center; }
.hero h1 { font-family: Manrope,sans-serif; font-size: clamp(2.2rem,5vw,3.5rem); font-weight:800;
  letter-spacing:-.06em; color:#f5f7ff; margin:0; }
.gradient { background:linear-gradient(90deg,#8b9cff,#d4a7ff,#70e1d1);
  -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.hero p { color:#9aa8c4; font-size:1.05rem; margin-top:.6rem; }
div[data-testid="stChatMessage"] { background:#121c31; border:1px solid #25324c; border-radius:18px; padding:1rem; }
.stChatInput textarea { background:#121c31 !important; color:#f5f7ff !important; }
div.stButton > button { border-radius:12px; border:1px solid #344361; background:#17233b; color:#eef2ff; }
div.stButton > button:hover { border-color:#9aabff; color:white; }
.small-note { color:#8290ad; font-size:.82rem; }
div[data-testid="stFileUploader"] { background:#121c31; border-radius:14px; padding:.5rem; }
</style>
""", unsafe_allow_html=True)

# ---------- Helpers ----------
def get_api_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return ""

def make_client(key):
    return genai.Client(api_key=key)

def make_contents(messages, current_prompt, attachment=None):
    contents = []
    for msg in messages:
        role = "user" if msg["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])]))
    parts = [types.Part.from_text(text=current_prompt)]
    if attachment is not None:
        parts.append(types.Part.from_bytes(data=attachment.getvalue(), mime_type=attachment.type))
    contents.append(types.Content(role="user", parts=parts))
    return contents

def reset_chat():
    st.session_state.messages = []
    st.session_state.chat_title = "New chat"

# ---------- State ----------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_title" not in st.session_state:
    st.session_state.chat_title = "New chat"
if "api_key_input" not in st.session_state:
    st.session_state.api_key_input = ""

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## ✦ Nova AI")
    st.caption("Your personal AI workspace")
    if st.button("＋  New chat", use_container_width=True):
        reset_chat()
        st.rerun()

    st.markdown("---")
    st.markdown("### Settings")
    model = st.selectbox(
        "AI model",
        ["gemini-3.8-flash", "gemini-3.1-flash-lite"],
        help="Availability and free quotas depend on your Google AI Studio project."
    )
    st.markdown("### API key")
    saved_key = get_api_key()
    api_key = st.text_input(
        "Gemini API key",
        value=saved_key,
        type="password",
        placeholder="Paste your Google AI Studio key",
        help="For deployment, add GEMINI_API_KEY in Streamlit app Secrets."
    )
    st.markdown('<p class="small-note">Your key is used by this app to call Google Gemini. Do not share it or commit it to GitHub.</p>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### Your chats")
    if st.session_state.messages:
        st.caption("Current conversation")
        st.write(st.session_state.chat_title)
        if st.button("Clear conversation", use_container_width=True):
            reset_chat()
            st.rerun()
        transcript = "\n\n".join(
            ("You: " if m["role"] == "user" else "Nova: ") + m["content"]
            for m in st.session_state.messages
        )
        st.download_button("⬇ Download chat", transcript, file_name="nova_chat.txt",
                           mime="text/plain", use_container_width=True)
    else:
        st.caption("Your current conversation will appear here.")

# ---------- Main ----------
st.markdown("""
<div class="hero">
  <h1>Meet <span class="gradient">Nova AI</span></h1>
  <p>Think, create, learn and explore — all in one place.</p>
</div>
""", unsafe_allow_html=True)

if not api_key:
    st.info("Add your Gemini API key in the left sidebar to start chatting. Get one free (subject to Google's model and usage limits) from Google AI Studio.")
    st.markdown("[Open Google AI Studio →](https://aistudio.google.com/apikey)")

if not st.session_state.messages:
    st.markdown("#### What would you like to do today?")
    suggestions = [
        ("💡", "Explain something", "Explain a difficult topic in simple words, with examples."),
        ("✍️", "Write something", "Help me write a clear, engaging article about: "),
        ("💻", "Build with code", "Help me create a small website. Explain the code step by step."),
        ("📚", "Study smarter", "Create a study plan for an upcoming exam."),
    ]
    cols = st.columns(4)
    for col, (emoji, title, prompt) in zip(cols, suggestions):
        with col:
            if st.button(f"{emoji}  {title}", use_container_width=True):
                st.session_state.pending_prompt = prompt
                st.rerun()

# Render conversation
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Attachment and prompt
with st.container():
    uploaded = st.file_uploader(
        "Attach an image or PDF (optional)",
        type=["png", "jpg", "jpeg", "webp", "pdf"],
        accept_multiple_files=False,
        label_visibility="collapsed"
    )
    if uploaded:
        st.caption(f"Attached: {uploaded.name}")

pending = st.session_state.pop("pending_prompt", None)
prompt = st.chat_input("Message Nova AI…")
if pending and not prompt:
    prompt = pending

if prompt:
    if not api_key:
        st.error("Please add your Gemini API key in the sidebar first.")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            if uploaded:
                st.caption(f"📎 {uploaded.name}")

        with st.chat_message("assistant"):
            placeholder = st.empty()
            try:
                client = make_client(api_key)
                system_instruction = (
                    "You are Nova, a helpful, accurate, friendly AI assistant. "
                    "Answer clearly and adapt detail to the user's needs. "
                    "For coding questions, provide runnable code and explain how to use it. "
                    "If uncertain, say so rather than inventing facts."
                )
                history = st.session_state.messages[:-1]
                contents = make_contents(history, prompt, uploaded)
                stream = client.models.generate_content_stream(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.7,
                    ),
                )
                answer = ""
                for chunk in stream:
                    if chunk.text:
                        answer += chunk.text
                        placeholder.markdown(answer + "▌")
                if not answer:
                    answer = "I couldn't generate a text response. Please try again."
                placeholder.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
                if st.session_state.chat_title == "New chat":
                    st.session_state.chat_title = prompt[:36] + ("…" if len(prompt) > 36 else "")
            except Exception as e:
                st.error(f"Something went wrong: {e}")
                st.caption("Check that your API key is valid, the selected model is available to your project, and your API quota has not been reached.")
                # Remove the unanswered user turn so it can be retried cleanly.
                if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
                    st.session_state.messages.pop()

st.markdown('<div class="small-note" style="text-align:center;margin-top:2rem;">Nova AI is an independent demo powered by Google Gemini. It is not an official Google product.</div>', unsafe_allow_html=True)
