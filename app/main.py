from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.routes import health, analyze, assign, accuracy

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database tables
    try:
        await init_db()
        print("[+] Database tables checked/created successfully.")
    except Exception as e:
        print(f"[!] Warning: Database initialization failed on startup: {e}")
    yield
    # Shutdown logic if needed

app = FastAPI(
    title="AsistCell AI Service",
    description="Turkcell CodeNight 2026 AI Microservice for Category Classification, Sentiment Analysis & Agent Assignment",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(health.router)
app.include_router(analyze.router)
app.include_router(assign.router)
app.include_router(accuracy.router)

@app.get("/", tags=["Root"])
async def root():
    return {
        "service": "AsistCell AI Service",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.PORT, reload=True)
