from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import sessions, jobs

app = FastAPI(
    title="V2V Translator API",
    description="Backend for Voice-to-Voice Translator",
    version="0.1.0"
)

# CORS Configuration
origins = [
    "http://localhost:5173",  # Vite default port
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sessions.router, prefix="/api/v1", tags=["sessions"])
app.include_router(jobs.router, prefix="/api/v1", tags=["jobs"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "v2v-translator-api"}

@app.get("/")
async def root():
    return {"message": "Welcome to V2V Translator API"}
