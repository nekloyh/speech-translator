from services.asr.openai_asr import OpenAIWhisperProvider
from services.mt.openai_mt import OpenAI_MTProvider
from services.tts.openai_tts import OpenAI_TTSProvider
from services.cloning.elevenlabs import ElevenLabsProvider
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response
from models.session import Session, SessionCreate
from core.db import create_session as db_create, get_session
import uuid
import time
import asyncio
import os

router = APIRouter()
asr_service = OpenAIWhisperProvider() # Dependency Injection MVP
mt_service = OpenAI_MTProvider()
tts_service = OpenAI_TTSProvider()
cloning_service = ElevenLabsProvider()

# Ensure temp directory exists
os.makedirs("/tmp/audio_out", exist_ok=True)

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
    
    # 3. MT (Real LLM)
    if session.transcript:
        try:
            translation = await mt_service.translate(
                text=session.transcript,
                source_lang=session.source_lang,
                target_lang=session.target_lang,
                tone=session.tone
            )
            session.translation = translation
        except Exception as e:
            print(f"MT Error: {e}")
            raise HTTPException(status_code=500, detail=f"MT Error: {str(e)}")
    
    # 4. TTS or Voice Cloning
    if session.translation:
        try:
            audio_bytes = None
            
            # Check if user wants Voice Cloning
            # For MVP, we use 'tone' field to trigger cloning if value is "cloned"
            # In real app, this should be a separate flag like 'use_my_voice'
            if session.tone == "cloned":
                print("Attempting Voice Cloning...")
                # We need to read the original file again for cloning sample
                await file.seek(0)
                audio_bytes = await cloning_service.clone_and_speak(
                    text=session.translation,
                    sample_file=file.file
                )
            else:
                # Standard TTS
                audio_bytes = await tts_service.synthesize(
                    text=session.translation,
                    voice_id="alloy"
                )
                
            # Save to temp file (MVP) -> In prod use S3
            out_filename = f"{session_id}_out.mp3"
            out_path = f"/tmp/audio_out/{out_filename}"
            with open(out_path, "wb") as f:
                f.write(audio_bytes)
            
            session.audio_output_ref = f"/api/v1/audio/{out_filename}"
        except Exception as e:
            print(f"TTS/Cloning Error: {e}")
            # Non-blocking, continue
            
    return {
        "status": "processed",
        "session": session
    }

@router.get("/audio/{filename}")
async def get_audio_file(filename: str):
    file_path = f"/tmp/audio_out/{filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    with open(file_path, "rb") as f:
        audio_content = f.read()
    
    return Response(content=audio_content, media_type="audio/mpeg")
