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




Here is the updated, complete `README.md` with your requested sections cleanly formatted in Markdown, including fixed `curl` and `git clone` URLs (so they copy-paste cleanly without stray Markdown link syntax) and the Docker section integrated.

```markdown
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

```

---

## 🚀 Key Features

* **🧠 Persistent Multi-Session Memory**
* Create new chats, switch between past conversations, auto-generate titles from the first prompt, rename sessions inline, and delete threads (wiping both metadata and LangGraph checkpoints).


* **🔧 Built-In Agent Tools**
* `get_current_datetime`: Returns current local date and time.
* `calculate`: Safe AST-based math evaluator (avoids unsafe `eval()`).
* `read_file`: Reads local text/code files from disk.
* `read_uploaded_file`: Inspects files uploaded through the Streamlit sidebar (`.py`, `.txt`, `.md`, `.json`, `.csv`, `.js`, `.html`, `.css`).
* `web_search`: Optional DuckDuckGo search toggle — when disabled, the tool is omitted from the agent graph entirely to prevent hallucinated tool calls.


* **🎙️ Voice Interaction**
* **Web UI (`app.py`):** Browser-native recording via `st.audio_input()` and auto-playing neural responses via `st.audio()`.
* **Terminal (`main.py`):** Real-time `sounddevice` streaming with configurable RMS volume threshold and silence duration so recording stops automatically when you pause.


* **⚡ Optimized for Low RAM**
* `@st.cache_resource` ensures Ollama, Piper ONNX, and SQLite load once instead of on every Streamlit rerun.



---

## 📂 Project Structure

```text
AI-Agent-Chat/
├── voices/
│   ├── en_US-lessac-medium.onnx       # Piper neural voice model (~63 MB)
│   └── en_US-lessac-medium.onnx.json  # Model configuration
├── app.py                             # Streamlit Web UI (memory, voice, file upload)
├── main.py                            # Terminal CLI agent with RMS silence detection
├── chat_history.db                    # Auto-generated SQLite DB (gitignored)
├── .env                               # Optional environment config (gitignored)
├── pyproject.toml                     # uv dependencies
├── Dockerfile                         # Container image for Streamlit + Piper TTS
├── docker-compose.yml                 # Multi-service setup (App + Ollama)
└── README.md

```

---

## 💻 Local Setup & Hosting Guide

### 1. Prerequisites

* **Python 3.11+** (tested on Python 3.14 on Linux)
* **[uv](https://docs.astral.sh/uv/)** package manager
* **[Ollama](https://ollama.com/)** installed locally

### 2. Clone the Repository

```bash
git clone [https://github.com/](https://github.com/)<your-username>/<your-repo-name>.git
cd <your-repo-name>

```

### 3. Pull the Local LLM with Ollama

```bash
ollama pull llama3.2:3b

```

*(Ensure the Ollama server is running in the background with `ollama serve`.)*

### 4. Install Dependencies

Using `uv`:

```bash
uv sync

```

Or install packages directly:

```bash
uv add langchain-core langchain-ollama langgraph langgraph-checkpoint-sqlite \
       python-dotenv ddgs numpy sounddevice speechrecognition piper-tts streamlit

```

### 5. Download the Offline Piper Voice Model

```bash
mkdir -p voices

curl -L -o voices/en_US-lessac-medium.onnx \
  [https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx](https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx)

curl -L -o voices/en_US-lessac-medium.onnx.json \
  [https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json](https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json)

```

*(Alternative voices: `en_US-amy-medium`, `en_US-ryan-medium`, `en_GB-alan-medium`.)*

### 6. Run the Application

**Option A: Streamlit Web UI (Recommended)**

```bash
uv run streamlit run app.py

```

Open the local URL shown in your terminal (typically `http://localhost:8501`).

**Option B: Terminal / CLI Voice Agent**

```bash
uv run python main.py

```

* Type normally to chat with text.
* Type `/voice` to speak (stops automatically when you pause).
* Type `quit` to exit.

**Option C: Docker Compose Deployment**

```bash
# Build and start both Streamlit and Ollama containers
docker compose up --build -d

# Pull llama3.2:3b inside the Ollama container (first time only)
docker compose exec ollama ollama pull llama3.2:3b

```

Open `http://localhost:8501` in your browser.

---

## 🗺️ Roadmap & Room for Improvement

Here is what's planned next to evolve this into a production-grade agentic system:

* [ ] **100% Offline STT:** Replace Google Speech Recognition with `faster-whisper` (tiny/base INT8) so both input and output voice run completely offline.
* [ ] **Smart Context Window Management:** Add LangGraph `trim_messages` / rolling summarization so long conversations stay fast on 8 GB RAM without overflowing the context window.
* [ ] **Modular Codebase:** Extract `@tool` definitions into a shared `tools.py` imported by both `app.py` and `main.py`, and migrate from `langgraph.prebuilt.create_react_agent` to `langchain.agents.create_agent`.
* [ ] **RAG (Retrieval-Augmented Generation):** Add chunking + local vector storage (`Chroma` / `FAISS`) for querying large PDFs and codebases instead of loading full files into the prompt.
* [ ] **Tool-Call Observability:** Render collapsible `st.status()` cards in the Streamlit UI showing real-time agent reasoning and tool outputs.
* [x] **Dockerized Deployment:** Add a `Dockerfile` + `docker-compose.yml` to spin up Ollama + Streamlit in one command.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to fork the repository and open a pull request.

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.

```

```
