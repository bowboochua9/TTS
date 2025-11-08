# Backend - Vietnamese TTS API

FastAPI-based backend for Vietnamese Text-to-Speech system.

## Running the Backend

### Method 1: Using run.py (from backend directory)

```bash
cd backend
python run.py
```

### Method 2: Using python -m (from project root)

```bash
python -m backend.app
```

### Method 3: Using uvicorn directly

```bash
cd backend
uvicorn app:create_app --host 127.0.0.1 --port 8000 --reload --factory
```

Or from project root:

```bash
uvicorn backend.app:create_app --host 127.0.0.1 --port 8000 --reload --factory
```

## Access the Application

Once running, open your browser and navigate to:
- **Frontend**: http://127.0.0.1:8000
- **API Documentation**: http://127.0.0.1:8000/docs
- **API Endpoints**:
  - POST `/api/synthesize` - Generate speech from text
  - POST `/api/inspect` - Generate speech with detailed analysis and mel-spectrogram

## API Structure

```
backend/
├── app/
│   ├── __init__.py       # FastAPI app creation and configuration
│   ├── __main__.py       # Entry point for python -m backend.app
│   ├── api/
│   │   └── routes.py     # API endpoints
│   └── core/
│       ├── analysis.py           # Mel-spectrogram generation
│       ├── synthesizer.py        # TTS synthesizers (Piper, MMS, XTTS)
│       ├── text_processing.py    # Text normalization and segmentation
│       ├── utils.py              # Helper functions
│       └── voices.py             # Voice configuration
├── outputs/              # Generated audio files
└── run.py               # Simple run script
```

## Dependencies

The backend uses the same dependencies as the main app:
- FastAPI
- uvicorn
- piper-tts
- transformers
- TTS (for XTTS)
- librosa
- soundfile
- matplotlib
- num2words

Make sure to install all dependencies from the project root:

```bash
pip install -r requirements.txt
```
