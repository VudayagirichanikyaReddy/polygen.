# PolyGen — Multimodal AI Hub

A unified, modular Streamlit platform for running and comparing AI models side-by-side across **Text, Image, Audio, and Video** modalities. Built to win the hackathon.

## Why PolyGen?
Instead of juggling separate tabs and dashboards for different AI tools, **PolyGen** brings every modality into one workspace with a clean adapter architecture, side-by-side benchmarking, and persistent run history.

## Key Features
- **Compare Mode (3+ Models):** Benchmark multiple providers in parallel against the same prompt to compare output quality, latency, and estimated cost side-by-side.
- **Image Generation & Understanding:** Zero-key **Pollinations (Free)** FLUX image generation paired with **Gemini Vision** (`gemini-2.5-flash`) for image analysis.
- **Audio Pipeline:** Free neural **Text-to-Speech** via Edge TTS and fast **Speech-to-Text** transcription via Groq Whisper (`whisper-large-v3-turbo`).
- **Video Generation:** Automated scene/caption/voiceover video generation via **JSON2Video**.
- **Persistent Run History:** Automatically logs prompts, providers, models, latency, cost, and outputs (including playable video links) to a local SQLite database (`polygen_history.db`).
- **Modular Provider Layer:** Add new models or APIs by dropping a single file into `providers/` and registering it in `providers/registry.py`.

## Supported Modalities & Providers
| Modality | Task | Provider | Model(s) | API Key Required |
| :--- | :--- | :--- | :--- | :--- |
| **Text** | Chat | **Groq** | `openai/gpt-oss-120b` | `GROQ_API_KEY` |
| **Text** | Chat | **Google Gemini** | Gemini family | `GEMINI_API_KEY` |
| **Image** | Image Generation | **Pollinations (Free)** | `flux` | None |
| **Image** | Image Understanding | **Gemini Vision** | `gemini-2.5-flash` | `GEMINI_API_KEY` |
| **Video** | Video Generation | **JSON2Video** | `movie-v2 (text+voice)` | `JSON2VIDEO_API_KEY` |
| **Audio** | Text to Speech | **Edge TTS** | `en-US-AriaNeural`, `en-US-GuyNeural`, `en-IN-NeerjaNeural`, `en-IN-PrabhatNeural` | None |
| **Audio** | Speech to Text | **Groq Whisper** | `whisper-large-v3-turbo`, `whisper-large-v3` | `GROQ_API_KEY` |

## Project Structure
```text
polygen/
├── app.py                        # Streamlit UI (Single Run, Compare Mode, History)
├── history_store.py              # SQLite persistence layer (polygen_history.db)
├── requirements.txt
└── providers/
    ├── base.py                   # BaseProvider & PolyGenResponse interfaces
    ├── registry.py               # Central provider registration
    ├── json2video_provider.py    # AI video generation
    ├── tts_provider.py           # Free Edge TTS audio synthesis
    ├── whisper_provider.py       # Groq Whisper audio transcription
    ├── pollinations_provider.py  # Free no-key FLUX image generation
    └── gemini_vision_provider.py # Gemini 2.5 Flash image understanding

