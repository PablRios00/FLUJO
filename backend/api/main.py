from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import socketio

from api.routers import dashboard, feedback, messages, rules
from api.websocket import sio
from config.settings import get_settings
from models.database import init_db

settings = get_settings()

fastapi_app = FastAPI(title="FLUJO API", version="1.0.0")
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@fastapi_app.on_event("startup")
def on_startup():
    init_db()


@fastapi_app.get("/health")
def health():
    return {"status": "ok", "service": "flujo-api"}


fastapi_app.include_router(messages.router)
fastapi_app.include_router(dashboard.router)
fastapi_app.include_router(rules.router)
fastapi_app.include_router(feedback.router)

app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app, socketio_path="socket.io")
