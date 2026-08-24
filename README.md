# AI Meeting Summarizer (Groq Ultra-Fast)

An intelligent, full-stack **Meeting Summarizer** application powered by **Groq Cloud API** (`whisper-large-v3` for speech-to-text and `llama-3.3-70b-versatile` for summarization).

---

## Features

- 🎙️ **Multi-format Audio/Video Support**: Upload MP3, WAV, M4A, MP4, WEBM files up to 25MB.
- ⚡ **Ultra-Fast Transcription**: Uses Groq's Hosted Whisper API (`whisper-large-v3`).
- 🧠 **Smart AI Summarization**: Generates Executive Summary, Key Decisions, and Action Items using Groq's Llama-3.3-70B model.
- 🎨 **Modern Dark Mode UI**: Built with HTML5, CSS3, and JavaScript featuring glassmorphism, responsive tabs, and live progress indicators.
- 🗄️ **History Management**: SQLite backend automatically saves past meeting transcripts and summaries.

---

## Project Structure

```
meeting summarizer/
├── backend/
│   ├── main.py              # FastAPI server & endpoints
│   ├── database.py          # SQLite database connection
│   ├── models.py            # SQLAlchemy Meeting table
│   ├── services/
│   │   ├── transcriber.py   # Groq Whisper API integration
│   │   └── summarizer.py    # Groq Llama 3.3 70B integration
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── index.html           # Main user interface
│   ├── style.css            # Dark mode styling & animations
│   └── app.js               # Frontend application logic
├── .env                     # Local environment file (API keys)
├── .env.example             # Example environment file
└── README.md
```

---

## Quick Setup & How to Run

### 1. Install Dependencies
Open your terminal inside the project directory and run:
```bash
pip install -r backend/requirements.txt
```

### 2. Configure Your Groq API Key
Open the `.env` file in the project folder and paste your Groq API key:
```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
```
*(If you don't have one yet, get it for free without a credit card at [console.groq.com/keys](https://console.groq.com/keys)).*

### 3. Start the Application
Run the FastAPI development server:
```bash
python -m uvicorn backend.main:app --reload
```

### 4. Open in Browser
Visit **[http://localhost:8000](http://localhost:8000)** in your browser!
