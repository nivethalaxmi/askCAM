import re, os, sqlite3
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("GEMINI_API_KEY"),
                base_url="https://generativelanguage.googleapis.com/v1beta/openai/")


def flash_models():
    """List of Gemini flash models to try."""
    names = [m.id.replace("models/", "") for m in client.models.list()]
    bad = ["image", "tts", "live", "audio", "embedding", "vision", "robotics"]
    flash = [n for n in names if "flash" in n and not any(b in n for b in bad)]
    flash.sort(reverse=True)
    return flash[:6]


def ask_llm(prompt):
    """Tries each model until one works (handles 429 limit)."""
    if "models" not in st.session_state:
        st.session_state.models = flash_models()
    last_err = None
    for name in st.session_state.models:
        try:
            msg = client.chat.completions.create(
                model=name, messages=[{"role": "user", "content": prompt}])
            st.session_state.models.remove(name)
            st.session_state.models.insert(0, name)   # remember the working one
            return msg.choices[0].message.content
        except Exception as err:
            last_err = err
    raise last_err


st.title("AskCam: Talk to Your CCTV Video")

db = sqlite3.connect("events.db")
db.execute("CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, time TEXT, type TEXT, obj TEXT, image TEXT)")
rows = db.execute("SELECT id, time, type, obj, image FROM events").fetchall()

with st.sidebar:
    st.header("Events found")
    if rows:
        st.table([r[1:4] for r in rows])
    else:
        st.info("No events yet. Run detector.py first.")

if "chat" not in st.session_state:
    st.session_state.chat = []

for m in st.session_state.chat:
    with st.chat_message(m["role"]):
        st.write(m["text"])
        for img, cap in m.get("images", []):
            st.image(img, width=400, caption=cap)

q = st.chat_input("Ask about the video... (example: Who entered the zone?)")

if q:
    st.session_state.chat.append({"role": "user", "text": q})
    if not rows:
        reply, imgs = "No events yet. Please run detector.py first.", []
    else:
        try:
            events = "\n".join(f"{r[0]} | {r[1]} | {r[2]} | {r[3]}" for r in rows)
            prompt = f"""Events (id | video time mm:ss | type | object):
{events}

Rules: Answer ONLY from these events, in simple words.
If the events do not answer it, say exactly: No event found.
On the last line write IDS: and the event ids you used, like IDS: 2,3

Question: {q}"""
            lines = ask_llm(prompt).strip().split("\n")
            ids = []
            if lines[-1].startswith("IDS:"):
                ids = [int(x) for x in re.findall(r"\d+", lines[-1])]
                lines = lines[:-1]
            reply = "\n".join(lines)
            imgs = [(r[4], f"{r[1]} | {r[2]} | {r[3]}") for r in rows if r[0] in ids]
        except Exception as err:
            reply, imgs = f"Error: {err}", []
    st.session_state.chat.append({"role": "assistant", "text": reply, "images": imgs})
    st.rerun()