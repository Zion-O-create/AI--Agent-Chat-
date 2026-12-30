import ast
import io
import operator
import sqlite3
import uuid
import wave
from datetime import datetime

import speech_recognition as sr
import streamlit as st
from ddgs import DDGS
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.prebuilt import create_react_agent
from piper import PiperVoice

load_dotenv()

st.set_page_config(page_title="AI Assistant", page_icon="🤖")
st.title("AI Chat-Agent")


# --- Cached Resources (loaded once, NOT on every rerun) ---
@st.cache_resource
def load_piper_voice():
    return PiperVoice.load("voices/en_US-lessac-medium.onnx")


@st.cache_resource
def load_llm():
    return ChatOllama(model="llama3.2:3b", temperature=0, base_url=os.getenv("OLLAMA_HOST", "http://localhost:11434"),)


# --- Voice Helpers (browser-friendly: no sounddevice needed) ---
def transcribe_audio_bytes(audio_bytes: bytes) -> str:
    """Transcribes WAV bytes from st.audio_input() using Google Speech Recognition."""
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio_data = recognizer.record(source)
        return recognizer.recognize_google(audio_data)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        st.error(f"Speech recognition error: {e}")
        return ""


def synthesize_speech(text: str) -> bytes:
    """Generates WAV bytes from text using cached Piper voice."""
    if not text.strip():
        return b""
    voice = load_piper_voice()
    clean_text = text.replace("*", "").replace("`", "")
    wav_buffer = io.BytesIO()
    with wave.open(wav_buffer, "wb") as wav_file:
        voice.synthesize_wav(clean_text, wav_file)
    wav_buffer.seek(0)
    return wav_buffer.read()


# --- Tools ---
@tool
def get_current_datetime() -> str:
    """Returns current local date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@tool
def calculate(expression: str) -> str:
    """Evaluates a basic mathematical expression (e.g., '25 * 4 + 10'). Use this for any math calculation."""
    allowed_ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
    }
    try:
        node = ast.parse(expression, mode="eval").body

        def _eval(n):
            if isinstance(n, ast.Constant):
                return n.value
            elif isinstance(n, ast.BinOp) and type(n.op) in allowed_ops:
                return allowed_ops[type(n.op)](_eval(n.left), _eval(n.right))
            raise ValueError("Unsupported operation")

        return str(_eval(node))
    except Exception as e:
        return f"Error calculating: {e}"


@tool
def read_file(filename: str) -> str:
    """Reads and returns the contents of a local text or code file."""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"


@tool
def read_uploaded_file() -> str:
    """Reads and returns the contents of the file the user uploaded in the sidebar."""
    name = st.session_state.get("uploaded_file_name")
    content = st.session_state.get("uploaded_file_content")
    if not content:
        return "No file has been uploaded yet."
    return f"Filename: {name}\n\n{content}"


@tool
def web_search(query: str) -> str:
    """Searches the web for current information or live events."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return "No search results found."
        return "\n\n".join(
            f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}"
            for r in results
        )
    except Exception as e:
        return f"Search error: {e}"


# --- SQLite Persistence & Memory Helpers ---
DB_PATH = "chat_history.db"


@st.cache_resource
def get_checkpointer():
    """Creates a persistent SQLite checkpointer for LangGraph memory."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    checkpointer = SqliteSaver(conn)
    return checkpointer


def init_sessions_table():
    """Creates a table to store human-readable chat titles and creation order."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_sessions (
            thread_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def save_session_title(thread_id: str, title: str):
    """Inserts or updates the title for a chat session."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        INSERT INTO chat_sessions (thread_id, title)
        VALUES (?, ?)
        ON CONFLICT(thread_id) DO UPDATE SET title = excluded.title
        """,
        (thread_id, title.strip()),
    )
    conn.commit()
    conn.close()


def get_all_sessions() -> dict[str, str]:
    """Returns {thread_id: title} ordered newest-first."""
    conn = sqlite3.connect(DB_PATH)
    try:
        rows = conn.execute(
            "SELECT thread_id, title FROM chat_sessions ORDER BY created_at DESC"
        ).fetchall()
        return {tid: title for tid, title in rows}
    except sqlite3.OperationalError:
        return {}
    finally:
        conn.close()


def delete_session(thread_id: str):
    """Deletes a chat's title metadata AND all its LangGraph checkpoints."""
    get_checkpointer().delete_thread(thread_id)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM chat_sessions WHERE thread_id = ?", (thread_id,))
    conn.commit()
    conn.close()


def load_thread_messages(agent, thread_id: str):
    """Loads saved message history for a thread directly from LangGraph's SQLite checkpointer."""
    config = {"configurable": {"thread_id": thread_id}}
    state = agent.get_state(config)
    messages = []
    if state and state.values.get("messages"):
        for msg in state.values["messages"]:
            if msg.type == "human" and msg.content:
                messages.append({"role": "user", "content": msg.content})
            elif msg.type == "ai" and msg.content:
                messages.append({"role": "assistant", "content": msg.content})
    return messages


def get_agent(enable_web_search: bool):
    """Builds the agent wired up with persistent SQLite memory."""
    model = load_llm()
    tools = [get_current_datetime, calculate, read_file, read_uploaded_file]
    if enable_web_search:
        tools.append(web_search)
    return create_react_agent(model, tools, checkpointer=get_checkpointer())


init_sessions_table()


# --- Unified Sidebar Controls ---
with st.sidebar:
    st.header("Settings")
    enable_web_search = st.toggle("Enable Web Search", value=False)
    enable_voice_reply = st.toggle("Auto-play Voice Reply", value=True)

    st.divider()
    st.header("Chats")
    sessions = get_all_sessions()

    if "thread_id" not in st.session_state:
        st.session_state.thread_id = (
            next(iter(sessions)) if sessions else str(uuid.uuid4())
        )

    col1, col2 = st.columns([3, 1])
    with col1:
        if st.button("+ New Chat", use_container_width=True):
            st.session_state.thread_id = str(uuid.uuid4())
            st.session_state.messages = []
            st.rerun()
    with col2:
        if st.button("🗑️", help="Delete selected chat", use_container_width=True):
            delete_session(st.session_state.thread_id)
            remaining = get_all_sessions()
            st.session_state.thread_id = (
                next(iter(remaining)) if remaining else str(uuid.uuid4())
            )
            st.session_state.messages = (
                load_thread_messages(
                    get_agent(enable_web_search), st.session_state.thread_id
                )
                if remaining
                else []
            )
            st.rerun()

    # Keep the active unsaved chat visible as "New Chat"
    if st.session_state.thread_id not in sessions:
        sessions = {st.session_state.thread_id: "New Chat", **sessions}

    thread_ids = list(sessions.keys())
    selected_thread = st.selectbox(
        "Chat History",
        options=thread_ids,
        index=thread_ids.index(st.session_state.thread_id),
        format_func=lambda tid: sessions.get(tid, f"Chat {tid[:8]}"),
    )

    if selected_thread != st.session_state.thread_id:
        st.session_state.thread_id = selected_thread
        agent = get_agent(enable_web_search)
        st.session_state.messages = load_thread_messages(agent, selected_thread)
        st.rerun()

    current_title = sessions.get(st.session_state.thread_id, "New Chat")

    with st.expander("Rename Chat"):
        with st.form("rename_chat_form", clear_on_submit=False):
            new_title = st.text_input(
                "New title",
                value=current_title,
                max_chars=60,
                label_visibility="collapsed",
            )
            submitted = st.form_submit_button("Save Title", use_container_width=True)

            if submitted and new_title.strip():
                save_session_title(st.session_state.thread_id, new_title.strip())
                st.rerun()

    st.divider()
    st.subheader("Voice Input")
    audio_input = st.audio_input("Record your question")

    st.divider()
    st.subheader("Upload File")
    uploaded_file = st.file_uploader(
        "Upload a text or code file",
        type=["txt", "py", "md", "json", "csv", "js", "html", "css"],
    )

    if uploaded_file is not None:
        file_content = uploaded_file.getvalue().decode("utf-8", errors="replace")
        st.session_state.uploaded_file_name = uploaded_file.name
        st.session_state.uploaded_file_content = file_content
        st.caption(f"Loaded: **{uploaded_file.name}** ({len(file_content)} chars)")
    else:
        st.session_state.pop("uploaded_file_name", None)
        st.session_state.pop("uploaded_file_content", None)


# --- Chat History Display ---
if "messages" not in st.session_state:
    st.session_state.messages = load_thread_messages(
        get_agent(enable_web_search), st.session_state.thread_id
    )

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("audio"):
            st.audio(msg["audio"], format="audio/wav")


# --- Handle Input (Voice or Text) ---
user_prompt = st.chat_input("Ask me anything...")

# Only process a new voice recording once
if audio_input is not None:
    audio_bytes = audio_input.getvalue()
    if audio_bytes != st.session_state.get("last_audio_bytes"):
        st.session_state.last_audio_bytes = audio_bytes
        with st.spinner("Transcribing..."):
            transcribed = transcribe_audio_bytes(audio_bytes)
        if transcribed:
            user_prompt = transcribed
        else:
            st.warning("Could not understand the audio. Please try again.")

if user_prompt:
    # Auto-title new chats using the first 40 characters of the first prompt
    if len(st.session_state.messages) == 0:
        auto_title = user_prompt.strip().replace("\n", " ")[:40]
        if len(user_prompt.strip()) > 40:
            auto_title += "..."
        save_session_title(st.session_state.thread_id, auto_title)

    # 1. Show & store user message
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    # 2. Run agent with thread_id config and stream response
    agent = get_agent(enable_web_search)
    config = {"configurable": {"thread_id": st.session_state.thread_id}}

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_reply = ""

        with st.spinner("Thinking..."):
            for chunk in agent.stream(
                {"messages": [HumanMessage(content=user_prompt)]},
                config=config,
            ):
                if "agent" in chunk and "messages" in chunk["agent"]:
                    for message in chunk["agent"]["messages"]:
                        if message.content:
                            full_reply += message.content
                            placeholder.markdown(full_reply)

        if not full_reply:
            full_reply = "I couldn't generate a response."
            placeholder.markdown(full_reply)

        # 3. Optional Piper TTS reply
        reply_audio = None
        if enable_voice_reply:
            with st.spinner("Generating voice..."):
                reply_audio = synthesize_speech(full_reply)
            if reply_audio:
                st.audio(reply_audio, format="audio/wav", autoplay=True)

    # 4. Save assistant reply + audio to history
    st.session_state.messages.append(
        {"role": "assistant", "content": full_reply, "audio": reply_audio}
    )