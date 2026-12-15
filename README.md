<div align="center">

# 🎥 AskCam

### Talk to Your CCTV Video

**Live event detection with OpenCV and YOLOv8, plus a chatbot that answers only from what the camera really saw.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?logo=opencv&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-00A3E0)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Chat%20UI-FF4B4B?logo=streamlit&logoColor=white)
![LLM](https://img.shields.io/badge/LLM-Gemini%20API-4285F4?logo=google&logoColor=white)

</div>

---

## 📑 Table of Contents
- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [How It Works](#-how-it-works)
- [Event Rules](#-event-rules)
- [Chatbot: No Made-up Answers](#-chatbot-no-made-up-answers)
- [Why Not Just Upload the Video to a Chatbot?](#-why-not-just-upload-the-video-to-a-chatbot)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Try These Questions](#-try-these-questions)
- [Results](#-results)
- [Limitations](#-limitations)
- [Roadmap](#-roadmap)
- [Author](#-author)

---

## 🚨 The Problem

CCTV cameras **only record**. They do not understand anything.

| Pain point | What happens |
|---|---|
| ⏳ Hours of video | To find one event, a person scrubs through hours of footage |
| 😴 Human fatigue | Guards watching many screens miss a person entering or a bag left behind |
| 🔕 No live alert | Video is checked only after something has already happened |

Faced by: shops, offices, factories, schools and apartment gates.

## ✅ The Solution

AskCam turns **video into events**, and **events into answers**.

- 👁️ The camera runs live and YOLOv8 detects people and bags
- 🧠 My own rules turn detections into events
- 🗄️ Every event is saved in SQLite with the time and a screenshot
- 💬 A chatbot answers questions only from the saved events
- 🖼️ The answer comes with screenshot proof

> **Hours of watching video becomes one question and a few seconds.**

---

## ⚙️ How It Works

```mermaid
flowchart LR
    A[📷 Camera] --> B[OpenCV<br/>reads frames]
    B --> C[YOLOv8<br/>detect + track]
    C --> D[Event Rules<br/>my own logic]
    D --> E[(SQLite<br/>events.db)]
    E --> F[🤖 LLM Chatbot]
    F --> G[Streamlit<br/>chat page]
```

| Part | File | Job |
|---|---|---|
| 🛡️ Part 1: the guard | `detector.py` | Watches the camera, applies the rules, saves events and screenshots |
| 💬 Part 2: the chat page | `app.py` | Reads saved events and answers your questions |

---

## 📐 Event Rules

These rules are written in `detector.py`. They turn boxes on a screen into meaningful events.

| Event | Rule | Setting |
|---|---|---|
| `entered` | A person's feet point moves inside the zone | zone box |
| `stayed_long` | A person stays inside the zone for 10 seconds | `STAY_SEC = 10` |
| `left` | A person moves out of the zone | zone box |
| `bag_left_alone` | A bag has no person within 150 pixels for 30 seconds | `BAG_SEC = 30` |

**Classes used (pretrained `yolov8n.pt`):** person = 0, backpack = 24, handbag = 26, suitcase = 28

---

## 🛡️ Chatbot: No Made-up Answers

LLMs can guess. AskCam stops that:

1. Saved events are sent to the LLM as short text
2. The prompt says: **answer only from these events**
3. If nothing matches, it must say **`No event found`**
4. The screenshots of the events it used are shown as proof

**Example**

| You ask | AskCam answers |
|---|---|
| Who entered the zone? | Person 3 entered at 00:00 and Person 8 at 00:24. |
| Did anyone enter after 99:00? | No event found. |

---

## 🆚 Why Not Just Upload the Video to a Chatbot?

| | Upload video to a chatbot | **AskCam** |
|---|---|---|
| Long CCTV video | Too long and costly | ✅ Only short event text goes to the LLM |
| Live detection | ❌ Upload after the event | ✅ Camera runs live |
| Privacy | Video goes to an outside service | ✅ Video stays on your laptop |
| Your own rules | ❌ No | ✅ Stay time, bag left alone |
| Wrong answers | Can guess | ✅ Only from saved events, with proof |

---

## 🧰 Tech Stack

| Tool | Used for |
|---|---|
| **Python** | Main language |
| **OpenCV** | Opens the camera, reads frames, draws the zone, saves screenshots |
| **YOLOv8 (ultralytics)** | Detects and tracks people and bags |
| **SQLite** | Stores events with time, type, ID and screenshot path |
| **Streamlit** | Chat page: `chat_input`, `chat_message`, sidebar |
| **Gemini API (openai library)** | LLM that writes answers from events |
| **python-dotenv** | Reads the API key from the `.env` file |

---

## 📁 Project Structure

```
askcam/
├── data/              # optional video files
├── screenshots/       # event screenshots (created automatically)
├── detector.py        # camera + YOLOv8 + event rules + saves events
├── app.py             # Streamlit chat page
├── requirements.txt
├── .env               # API key (never upload to GitHub)
├── .gitignore
└── README.md
```

---

## 🚀 Quick Start

**1. Install**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**2. Add your API key** in the `.env` file
```
GEMINI_API_KEY=your-key-here
```

**3. Run the camera detector** (press `Esc` to stop)
```bash
python detector.py
```

**4. Start the chat page**
```bash
streamlit run app.py
```

> ⚠️ Run `detector.py` first. It creates the events. Do not run it again before asking questions, because it clears the old events.

---

## 💡 Try These Questions

- Who entered the zone?
- How many people entered?
- Who stayed for a long time?
- Was any bag left alone?
- Give a short summary of all events
- Did anyone enter after 99:00? *(expected: No event found)*

Times are video times in `mm:ss`, like `00:10`.

---

## 🎬 Demo

*Add your demo video link here.*

---

## 📊 Results

*Fill this table with your real numbers after testing. Do not add numbers you have not measured.*

| Test | Result |
|---|---|
| Questions tested | __ |
| Correct answers | __ |
| Accuracy | __ % |
| "No event found" cases handled correctly | __ / __ |

---

## ⚠️ Limitations

Being honest about limits is part of good engineering.

- Tracker IDs can switch, so one person may get a new ID (Person 3 can become Person 8)
- The free Gemini key has request limits (a `429` error means wait a minute)
- The zone is the full screen right now
- It uses a pretrained model, so it detects common objects only

---

## 🗺️ Roadmap

- [x] Live webcam detection with OpenCV and YOLOv8
- [x] Event rules: entered, stayed long, left, bag left alone
- [x] Events saved in SQLite with screenshots
- [x] Chatbot that answers only from saved events
- [ ] Smaller zone, like a door area
- [ ] Custom YOLOv8 model (helmet or bag)
- [ ] 20-question accuracy test
- [ ] Daily summary report and event timeline chart
- [ ] Phone alert when a bag is left alone

---

## 👩‍💻 Author

**Nivetha** · AI Developer

[GitHub](https://github.com/nivethalaxmi) · [LinkedIn](https://www.linkedin.com/in/nivethasuesh/)

---

<div align="center">

⭐ If you like this project, give it a star.

*CCTV only records. AskCam makes it understandable.*

</div>
