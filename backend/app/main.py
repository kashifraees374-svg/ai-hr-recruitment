from contextlib import asynccontextmanager
import shutil
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import upload, screening, candidate, export
from app.config import UPLOAD_DIR
from app.database.database import engine, Base # NEW

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create SQLite tables on startup
    Base.metadata.create_all(bind=engine)
    
    if UPLOAD_DIR.exists():
        shutil.rmtree(UPLOAD_DIR)
    UPLOAD_DIR.mkdir(exist_ok=True)
    yield

app = FastAPI(
    title="AI Resume Screening API",
    description="AI Resume Screening & HR Recruitment System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(screening.router)
app.include_router(candidate.router)
app.include_router(export.router)

@app.get("/")
def root():
    return {"status": "running"}