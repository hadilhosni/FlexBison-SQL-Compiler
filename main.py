from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.encoders import jsonable_encoder

from app.assistant import build_assistant_reply
from app.compiler_c import analyze_sql
from app.nl2sql import translate_natural_language


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="SQL Compass", version="2.0.0", description="Compilateur SQL avec Flex/Bison")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/analyze")
def api_analyze(payload: dict):
    query = str(payload.get("query", "")).strip()
    return analyze_sql(query)


@app.post("/api/nl2sql")
def api_nl2sql(payload: dict) -> dict:
    text = str(payload.get("text", "")).strip()
    return translate_natural_language(text)


@app.post("/api/assistant")
def api_assistant(payload: dict) -> dict:
    message = str(payload.get("message", "")).strip()
    return build_assistant_reply(message)
