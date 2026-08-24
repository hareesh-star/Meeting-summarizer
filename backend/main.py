import os
import shutil
import tempfile
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from .database import engine, Base, get_db
from .models import Meeting
from .services.transcriber import transcribe_audio_file
from .services.summarizer import summarize_meeting_transcript

# Load environment variables
load_dotenv()

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Meeting Summarizer API")

# Enable CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))

@app.post("/api/upload")
async def upload_audio(
    file: UploadFile = File(...), 
    db: Session = Depends(get_db),
    x_groq_api_key: str = Header(default=None)
):
    api_key = x_groq_api_key or os.getenv("GROQ_API_KEY")
    if not api_key or api_key.strip() == "" or api_key == "YOUR_GROQ_API_KEY_HERE":
        raise HTTPException(
            status_code=400,
            detail="GROQ_API_KEY is not set or invalid. Click 'API Key Settings' in the top right to paste a valid Groq API key."
        )


    # Save uploaded file to temporary location
    file_ext = os.path.splitext(file.filename)[1]
    if not file_ext:
        file_ext = ".mp3"

    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        # Step 1: Transcribe using Groq Whisper API
        transcript = transcribe_audio_file(tmp_path, api_key)

        # Step 2: Summarize using Groq Llama 3.3 70B
        summary_result = summarize_meeting_transcript(transcript, api_key)

        # Step 3: Save meeting record to DB
        meeting = Meeting(
            filename=file.filename,
            file_size=file.size or 0,
            transcript=transcript,
            summary=summary_result["summary"],
            key_decisions=summary_result["key_decisions"],
            action_items=summary_result["action_items"]
        )
        db.add(meeting)
        db.commit()
        db.refresh(meeting)

        return meeting
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@app.get("/api/meetings")
def get_meetings(db: Session = Depends(get_db)):
    return db.query(Meeting).order_by(Meeting.created_at.desc()).all()


@app.get("/api/meetings/{meeting_id}")
def get_meeting(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


@app.delete("/api/meetings/{meeting_id}")
def delete_meeting(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    db.delete(meeting)
    db.commit()
    return {"message": "Deleted successfully"}


# Serve static frontend files at root
if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

