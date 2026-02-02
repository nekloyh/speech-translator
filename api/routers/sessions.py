from fastapi import APIRouter, UploadFile, File, HTTPException
from models.session import Session, SessionCreate
from core.db import create_session as db_create, get_session
from services.asr.openai_asr import OpenAIWhisperProvider
import uuid
import time
import asyncio

router = APIRouter()
asr_service = OpenAIWhisperProvider() # Dependency Injection MVP

@router.post("/sessions", response_model=Session)
async def create_session_endpoint(session_in: SessionCreate):
    session_id = str(uuid.uuid4())
    new_session = Session(
        id=session_id,
        **session_in.model_dump()
    )
    db_create(new_session)
    return new_session

@router.get("/sessions/{session_id}", response_model=Session)
async def get_session_endpoint(session_id: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.post("/sessions/{session_id}/input:audio")
async def upload_audio(session_id: str, file: UploadFile = File(...)):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # 1. Upload/Storage (Mock S3)
    print(f"Received file: {file.filename} for session {session_id}")
    session.audio_ref = f"s3://bucket/{session_id}/{file.filename}"
    
    # 2. ASR (Real Whisper)
    try:
        transcript = await asr_service.transcribe(file.file, file.filename)
        session.transcript = transcript
    except Exception as e:
        print(f"ASR Error: {e}")
        # Build robustness: fall back or re-raise
        raise HTTPException(status_code=500, detail=f"ASR Error: {str(e)}")
    
    # 3. Simulate MT (Mock)
    await asyncio.sleep(0.5)
    mock_translation = f"[Translated to {session.target_lang}]: Hola mundo, esto es una transcripción simulada."
    session.translation = mock_translation
    
    return {
        "status": "processed",
        "session": session
    }
