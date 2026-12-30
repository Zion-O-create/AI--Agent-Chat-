<div align="center">

# 🤖 AI-Agent (Chat)

**A local-first, voice-enabled ReAct AI Agent with persistent SQLite memory, custom tool calling, and a Streamlit Web UI — engineered to run smoothly on an 8 GB RAM CPU machine.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-ReAct_Agent-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-llama3.2%3A3b-000000?style=for-the-badge)
![Streamlit](https://img.shields.io/badge/Streamlit-Web_UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Persistent_Memory-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Piper TTS](https://img.shields.io/badge/Piper_TTS-Offline_Neural_Voice-6A5ACD?style=for-the-badge)

</div>

---

## ✨ Why This Project Stands Out

Most AI agent demos rely on expensive cloud APIs and massive GPUs. **AI-Agent (Chat)** is intentionally engineered for **resource-constrained, privacy-first local hardware** (tested on an **Intel Core i5 8th-Gen CPU with 8 GB RAM**):

- **Zero API Costs for Core Reasoning:** Powered locally by `llama3.2:3b` via **Ollama**.
- **True Multi-Session Memory:** Uses **LangGraph's `SqliteSaver` checkpointer** paired with a custom `chat_sessions` metadata table — supporting auto-titled threads, session switching, inline renaming, and full deletion across restarts.
- **Natural Offline Voice Output:** Replaces robotic `espeak`/`pyttsx3` speech with **Piper TTS** (`en_US-lessac-medium` ONNX model), synthesizing natural audio in memory via `io.BytesIO`.
- **Two Interfaces, Shared Core:** Includes both a **CLI terminal agent (`main.py`)** with RMS silence-detection microphone streaming and a **Streamlit Web UI (`app.py`)** with browser-native voice I/O and resource caching (`@st.cache_resource`).

---

## 🛠️ Tech Stack & Architecture

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Agent Framework** | `LangGraph` + `LangChain` | ReAct (Reasoning + Acting) loop & tool orchestration |
| **Local LLM** | `Ollama` (`llama3.2:3b`) | Fast, low-RAM local inference on CPU |
| **Memory & State** | `SQLite` (`langgraph-checkpoint-sqlite`) | Persistent thread-level checkpoints & session metadata |
| **Speech-to-Text (STT)** | `SpeechRecognition` (Google) | Transcribes browser & microphone audio |
| **Text-to-Speech (TTS)** | `Piper TTS` (ONNX) | Fast, natural, 100% offline neural voice synthesis |
| **Web UI** | `Streamlit` | Chat interface, sidebar session manager, file uploader, voice I/O |
| **CLI Audio** | `sounddevice` + `NumPy` | Streaming mic capture with RMS silence detection |
| **Web Search** | `ddgs` (DuckDuckGo Search) | Live web retrieval toggled on/off per session |
| **Package Manager** | `uv` | Fast, reproducible Python dependency management |

### System Flow

```text
User (Text / Browser Mic / File Upload)
          │
          ▼
  ┌───────────────────┐      @st.cache_resource
  │  Streamlit Web UI │◄──── (Ollama LLM, Piper Voice, SQLite Conn)
  │     (app.py)      │
  └─────────┬─────────┘
            │  thread_id + HumanMessage
            ▼
  ┌───────────────────┐      Reads/Writes State
  │  LangGraph ReAct  │◄──────────────────────────► chat_history.db
  │   Agent Executor  │                             (Checkpoints + Titles)
  └─────────┬─────────┘
            │  Tool Calls (when needed)
            ▼
  ┌──────────────────────────────────────────────────────────┐
  │  get_current_datetime │ calculate │ read_file │ web_search │
  │                    read_uploaded_file                    │
  └──────────────────────────────────────────────────────────┘
            │
            ▼
    Streamed Text Reply ──► Piper TTS (ONNX, in-memory WAV) ──► Browser Audio Player
