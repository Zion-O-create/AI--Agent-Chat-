from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from langchain.tools import tool
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv
from datetime import datetime
import ast
import operator
from ddgs import DDGS
import numpy as np
import sounddevice as sd
import speech_recognition as sr
import wave
import io
from piper import PiperVoice
import streamlit as st

load_dotenv()

#---VOICE HELPERS-----

# Load the voice model once at startup (uses ~60-100 MB RAM)
VOICE_MODEL = "voices/en_US-lessac-medium.onnx"
piper_voice = PiperVoice.load(VOICE_MODEL)


def speak(text: str):
    """Synthesizes natural offline speech with Piper and plays it directly via sounddevice."""
    if not text.strip():
        return

    # Synthesize to an in-memory WAV buffer
    wav_buffer = io.BytesIO()
    with wave.open(wav_buffer, "wb") as wav_file:
        piper_voice.synthesize_wav(text, wav_file)

    # Read raw audio samples and play them with sounddevice
    wav_buffer.seek(0)
    with wave.open(wav_buffer, "rb") as wav_file:
        sample_rate = wav_file.getframerate()
        raw_audio = wav_file.readframes(wav_file.getnframes())

    audio_array = np.frombuffer(raw_audio, dtype=np.int16)
    sd.play(audio_array, samplerate=sample_rate)
    sd.wait()



def listen(
    sample_rate: int = 16000,
    silence_threshold: float = 500.0,
    silence_duration: float = 1.5,
    max_duration: float = 20.0,
    chunk_duration: float = 0.1,
) -> str:
    """Records from the microphone and stops automatically after silence is detected."""
    chunk_samples = int(sample_rate * chunk_duration)
    silence_chunks_needed = int(silence_duration / chunk_duration)
    max_chunks = int(max_duration / chunk_duration)

    frames = []
    speech_started = False
    silent_chunks = 0

    print("Listening... Start speaking (recording stops when you pause).")

    with sd.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
        blocksize=chunk_samples,
    ) as stream:
        for _ in range(max_chunks):
            chunk, _ = stream.read(chunk_samples)
            frames.append(chunk.copy())

            # Calculate RMS volume of the current chunk
            volume = np.sqrt(np.mean(chunk.astype(np.float32) ** 2))

            if volume > silence_threshold:
                speech_started = True
                silent_chunks = 0
            elif speech_started:
                silent_chunks += 1
                if silent_chunks >= silence_chunks_needed:
                    break

    if not speech_started:
        print("No speech detected.")
        return ""

    print("Transcribing...")
    recording = np.concatenate(frames, axis=0)
    audio_data = sr.AudioData(recording.tobytes(), sample_rate, 2)
    recognizer = sr.Recognizer()

    try:
        text = recognizer.recognize_google(audio_data)
        print(f"You (voice): {text}")
        return text
    except sr.UnknownValueError:
        print("Could not understand audio.")
        return ""
    except sr.RequestError as e:
        print(f"Speech recognition error: {e}")
        return ""

#TOOLS
@tool
def get_current_datetime() ->  str:
    """Returns current local date and time"""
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
def web_search(query: str) -> str:
    """Searches the web for current information or live events. Only use when the user explicitly asks to search the web or needs up-to-date info."""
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





def main():
    model = ChatOllama(model="llama3.2:3b", temperature=0)


   

    tools = [get_current_datetime, calculate, read_file, web_search]
    agent_executor = create_react_agent(model, tools) 

    print("Welcome to AI land, I will be your assistant. Type a question, type '/voice' to speak, or 'quit' to exit.")

    while True:
        user_input = input("\nYou: ").strip()
        use_voice = False

        if user_input.lower() == "quit":
            break

        if user_input.lower() == "/voice":
            use_voice = True
            user_input = listen()
            if not user_input:
                continue

        print("\nAssistant: ", end="")
        full_reply = ""
        for chunk in agent_executor.stream(
            {"messages": [HumanMessage(content=user_input)]}
        ):
            if "agent" in chunk and "messages" in chunk["agent"]:
                for message in chunk["agent"]["messages"]:
                    if message.content:
                        print(message.content, end="", flush=True)
                        full_reply += message.content

        print()

        if use_voice and full_reply:
            speak(full_reply)

if __name__ == "__main__":
    main()
    