from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AtlasError, AllProvidersFailedError
from contextlib import asynccontextmanager
from app.ingestion.producer import producer
from app.api.routes import chat, health, ingestion

@asynccontextmanager
async def lifespan(app: FastAPI):
    await producer.start()
    yield
    await producer.stop()


app = FastAPI(
    title="Atlas",
    description="Enterprise AI copilot — LLM gateway, RAG, agents, workflows.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(ingestion.router)


@app.exception_handler(AllProvidersFailedError)
async def all_providers_failed_handler(request: Request, exc: AllProvidersFailedError):
    return JSONResponse(status_code=503, content={"error": "all_providers_failed", "detail": str(exc)})


@app.exception_handler(AtlasError)
async def atlas_error_handler(request: Request, exc: AtlasError):
    return JSONResponse(status_code=500, content={"error": "internal_error", "detail": str(exc)})