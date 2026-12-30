from copy import deepcopy
from pathlib import Path
import os

import streamlit as st
from dotenv import load_dotenv

st.set_page_config(page_title="AI Learning Assistant", page_icon="🎓", layout="wide")
load_dotenv(Path(__file__).with_name(".env"))

st.markdown("""
<style>
.stApp {background: radial-gradient(ellipse at 75% 0%, #202044 0%, #101222 42%, #0c0e19 100%); }
[data-testid="stMainBlockContainer"] {max-width: 960px; padding-top: 2.5rem; padding-bottom: 5rem;}
[data-testid="stSidebar"] {background: #111323; border-right: 1px solid #2a2c43;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top: 1rem;}
.brand {display:flex; align-items:center; gap:12px; margin: 0 0 20px;}
.brand-icon {display:grid; place-items:center; width:42px; height:42px; border-radius:13px;
background:linear-gradient(135deg,#7064f4,#397ee8); color:white; box-shadow:0 4px 20px #6256e044;}
.brand-name {font-weight:700; font-size:1.05rem; color:#f1f0ff; line-height:1.3;}
.brand-sub {font-size:.72rem; color:#a5a8c5; letter-spacing:.08em;}
.hero {border:1px solid #343752; border-radius:24px; padding:34px 32px 30px;
background:linear-gradient(120deg,#20223c 0%,#191b30 60%,#25214a 100%);
position:relative; overflow:hidden; margin: 8px 0 14px;}
.hero:after {content:""; position:absolute; width:200px; height:200px; right:-70px; top:-95px;
border:1px solid #8178d666; border-radius:50%; box-shadow:0 0 0 20px #7468d514,0 0 0 42px #7468d50b;}
.eyebrow {color:#b4abff; font-size:.72rem; font-weight:700; letter-spacing:.14em;}
.hero h1 {font-size:clamp(1.9rem,4vw,2.8rem); line-height:1.14; margin:12px 0 10px;
color:#f6f5ff; font-weight:750;}
.hero p {color:#c3c4dc; font-size:1rem; line-height:1.6; margin:0; max-width:580px;}
.section-label {font-size:.73rem; font-weight:700; letter-spacing:.12em; color:#a9a9c7; margin:10px 0 2px;}
.topline {display:flex; align-items:center; gap:12px; padding:12px 0 18px; border-bottom:1px solid #30324b;}
.topline strong {font-size:1.2rem; color:#f1f0ff;}
.dot {width:10px; height:10px; border-radius:50%; background:#8d83ff; box-shadow:0 0 12px #8d83ff;}
.side-note {padding:14px; border:1px solid #30334b; border-radius:14px; color:#b9bbd3; font-size:.85rem; line-height:1.6;}
[data-testid="stChatMessage"] {border:1px solid #30334b; border-radius:18px; padding:16px; background:#191c30;}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {background:#222340;}
[data-testid="stButton"] button {border-radius:12px; border:1px solid #3b3d59; min-height:44px;}
[data-testid="stButton"] button:hover {border-color:#9085ff; color:#ddd8ff; background:#29274b;}
[data-testid="stChatInput"] {border:1px solid #454768; border-radius:17px; background:#191c30;}
@media(max-width:640px) {
  [data-testid="stMainBlockContainer"] {padding:1.25rem 1rem 5rem;}
  .hero {padding:24px 20px;}
}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state or "chat_display" not in st.session_state:
    st.session_state.chat_display = []

from conversation import add_message, initialize_conversation

if "messages" not in st.session_state:
    st.session_state.messages = initialize_conversation()

def new_chat():
    st.session_state.messages = initialize_conversation()
    st.session_state.chat_display = []
    st.session_state.pop("selected_mode", None)
    st.session_state.pop("submitted_prompt", None)

def select_mode(mode):
    st.session_state.selected_mode = mode

with st.sidebar:
    st.markdown("""
    <div class="brand">
      <div class="brand-icon">
        <svg width="25" height="25" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.7" stroke-linejoin="round">
          <path d="M3 5.5c3.5-1 6.5-.5 9 1.5 2.5-2 5.5-2.5 9-1.5v13c-3.5-1-6.5-.5-9 1.5-2.5-2-5.5-2.5-9-1.5z"/>
          <path d="M12 7v13"/>
        </svg>
      </div>
      <div><div class="brand-name">Learning Assistant</div><div class="brand-sub">AI WORKSPACE</div></div>
    </div>
    """, unsafe_allow_html=True)
    st.button("＋  New chat", use_container_width=True, on_click=new_chat)
    st.markdown('<div class="section-label">SESSION</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="side-note">Your conversation stays available during this session. '
        'Start a new chat to clear it.</div>', unsafe_allow_html=True
    )
    st.markdown('<div class="section-label">CAPABILITIES</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="side-note">Concept explanations<br>Practical examples<br>Calculator tools</div>',
        unsafe_allow_html=True
    )

if st.session_state.chat_display:
    st.markdown('<div class="topline"><span class="dot"></span><strong>Learning Assistant</strong></div>',
                unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">YOUR AI LEARNING WORKSPACE</div>
      <h1>What would you like to learn?</h1>
      <p>Explore ideas in plain English, work through examples, and solve calculations in one conversation.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="section-label">CHOOSE A STARTING POINT</div>', unsafe_allow_html=True)
    examples = [
        ("💡 Explain a concept", "explain"),
        ("🧮 Solve a calculation", "calculate"),
        ("📚 Compare ideas", "compare"),
    ]
    for column, (label, mode) in zip(st.columns(3), examples):
        with column:
            st.button(label, use_container_width=True, on_click=select_mode, args=(mode,))

    mode = st.session_state.get("selected_mode")
    if mode:
        labels = {
            "explain": ("Which concept should I explain?", "e.g. gradient descent"),
            "calculate": ("What should I calculate?", "e.g. 24 × 17"),
            "compare": ("Which two ideas should I compare?", "e.g. supervised and unsupervised learning"),
        }
        label, placeholder = labels[mode]
        with st.form("topic_" + mode, clear_on_submit=True):
            detail = st.text_input(label, placeholder=placeholder, max_chars=3900)
            submitted = st.form_submit_button("Send question")
        if submitted and detail.strip():
            prompts = {
                "explain": f"Explain {detail.strip()} with a simple example.",
                "calculate": f"Calculate {detail.strip()}.",
                "compare": f"Compare {detail.strip()}.",
            }
            st.session_state.submitted_prompt = prompts[mode]
            st.session_state.pop("selected_mode", None)
            st.rerun()
        elif submitted:
            st.info("Enter your question first.")

for message in st.session_state.chat_display:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

typed_prompt = st.chat_input("Ask a learning question…", max_chars=4000)
prompt = typed_prompt or st.session_state.pop("submitted_prompt", None)
if prompt and prompt.strip():
    if not os.getenv("API_KEY"):
        st.info("Add your Groq API key as API_KEY in the project's .env file, then reload.")
        st.stop()
    from agent import run_agent

    st.session_state.chat_display.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    turn_messages = deepcopy(st.session_state.messages)
    add_message(turn_messages, "user", prompt)
    with st.chat_message("assistant"):
        status = st.empty()
        output = st.empty()
        chunks = []

        def reset_stream():
            chunks.clear()
            output.empty()
            status.caption("Thinking…")

        def show_token(token):
            chunks.append(token)
            status.empty()
            output.markdown("".join(chunks) + " ▌")

        def show_tool(name):
            status.caption(f"🧮 Using calculator · {name}…")

        try:
            response = run_agent(turn_messages, on_token=show_token,
                                 on_reset=reset_stream, on_tool=show_tool)
            if (turn_messages[-1].get("role") == "assistant"
                    and not turn_messages[-1].get("tool_calls")):
                st.session_state.messages = turn_messages
        except Exception:
            response = "Something went wrong. Please try again."
        status.empty()
        output.markdown(response or "No response received. Please try again.")
    st.session_state.chat_display.append({
        "role": "assistant", "content": response or "No response received. Please try again."
    })
