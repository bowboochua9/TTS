from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
FRONTEND_DIR = BASE_DIR.parent / "frontend"

def create_app():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    app = FastAPI(title="Vietnamese TTS Backend", version="1.0.0")
    
    # Enable CORS for frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Mount frontend static files (only if exists - for old frontend)
    static_dir = FRONTEND_DIR / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    
    # Mount frontend dist files (for React build - new frontend)
    dist_dir = FRONTEND_DIR / "dist"
    if dist_dir.exists():
        app.mount("/dist", StaticFiles(directory=str(dist_dir)), name="dist")
    
    # Mount output directory for generated audio files
    app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")
    
    # Import and include API routes
    from .api.routes import router
    app.include_router(router, prefix="/api")
    
    # Serve frontend index page
    @app.get("/", response_class=HTMLResponse)
    async def index():
        index_path = FRONTEND_DIR / "index.html"
        if index_path.exists():
            return HTMLResponse(content=index_path.read_text(encoding="utf-8"))
        return HTMLResponse(content="<h1>Vietnamese TTS Backend</h1><p>Frontend not found.</p>")
    
    return app