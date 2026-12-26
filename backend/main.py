from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import get_settings
from database import Base, engine
from routes import auth_routes, form_routes, analysis_routes, document_routes, voice_routes
import models

Base.metadata.create_all(bind=engine)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Agentic AI assistant for understanding government application forms.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(form_routes.router)
app.include_router(analysis_routes.router)
app.include_router(document_routes.router)
app.include_router(voice_routes.router)


@app.get("/")
def home():
    return {"message": "FormBridge AI backend is running"}


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.app_name}
