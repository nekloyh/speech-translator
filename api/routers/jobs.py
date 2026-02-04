from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException
from models.job import Job, JobCreate, JobStatus
from services.asr.openai_asr import OpenAIWhisperProvider
from services.mt.openai_mt import OpenAI_MTProvider
from services.tts.openai_tts import OpenAI_TTSProvider
import uuid
import os

router = APIRouter()

# In-memory storage for MVP
jobs_db: dict[str, Job] = {}

asr_service = OpenAIWhisperProvider()
mt_service = OpenAI_MTProvider()
tts_service = OpenAI_TTSProvider()

async def process_pipeline(job_id: str, file_path: str, filename: str):
    job = jobs_db.get(job_id)
    if not job:
        return
    
    try:
        job.status = JobStatus.PROCESSING
        
        # 1. ASR
        with open(file_path, "rb") as f:
            transcript = await asr_service.transcribe(f, filename)
        job.transcript = transcript
        
        # 2. MT
        translation = await mt_service.translate(
            text=transcript,
            source_lang=job.source_lang,
            target_lang=job.target_lang
        )
        job.translation = translation
        
        # 3. TTS
        audio_bytes = await tts_service.synthesize(translation)
        out_filename = f"job_{job_id}.mp3"
        out_path = f"/tmp/audio_out/{out_filename}"
        with open(out_path, "wb") as f:
            f.write(audio_bytes)
            
        job.audio_output_ref = f"/api/v1/audio/{out_filename}"
        job.status = JobStatus.COMPLETED
        
    except Exception as e:
        print(f"Job {job_id} failed: {e}")
        job.status = JobStatus.FAILED
        job.error = str(e)
    finally:
        # Cleanup input file
        if os.path.exists(file_path):
            os.remove(file_path)

@router.post("/jobs", response_model=Job)
async def create_job(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    source_lang: str = "en", 
    target_lang: str = "es"
):
    job_id = str(uuid.uuid4())
    job = Job(
        id=job_id,
        status=JobStatus.PENDING,
        source_lang=source_lang,
        target_lang=target_lang
    )
    jobs_db[job_id] = job
    
    # Save uploaded file temporarily for background processing
    temp_input = f"/tmp/{job_id}_{file.filename}"
    with open(temp_input, "wb") as f:
        content = await file.read()
        f.write(content)
        
    background_tasks.add_task(process_pipeline, job_id, temp_input, file.filename)
    
    return job

@router.get("/jobs/{job_id}", response_model=Job)
async def get_job(job_id: str):
    job = jobs_db.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
