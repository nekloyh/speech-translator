# Speech Translator

A Voice-to-Voice translation application.

## Project Structure
- `web`: React + Vite frontend
- `api`: FastAPI backend
- `libs`: Shared libraries (if any)
- `infra`: Infrastructure configurations
- `docs`: Documentation

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Node.js > 20
- Python 3.11 (Conda environment `v2v-env` recommended)

### Running with Docker (Recommended)
```bash
docker compose up --build
```
- Web: http://localhost:5173
- API: http://localhost:8000/docs

### Local Development

#### Backend
```bash
# Activate your conda env
# Note: You may need to run 'conda-init' first if conda is not active
conda-init
conda activate v2v-env

cd services/api
pip install -r requirements.txt
uvicorn main:app --reload
```

#### Frontend
```bash
cd apps/web
npm install
npm run dev
```
