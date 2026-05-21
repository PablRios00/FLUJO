import asyncio

import socketio

from config.settings import get_settings

settings = get_settings()
manager = socketio.AsyncRedisManager(settings.redis_url)
sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=settings.cors_origin_list or "*",
    client_manager=manager,
)


@sio.event
async def connect(sid, environ):
    await sio.emit("connected", {"status": "connected"}, to=sid)


@sio.event
async def disconnect(sid):
    return None


async def emit_event(event: str, payload: dict) -> None:
    await sio.emit(event, payload, namespace="/")


def emit_event_sync(event: str, payload: dict) -> None:
    try:
        asyncio.run(emit_event(event, payload))
    except RuntimeError:
        try:
            loop = asyncio.new_event_loop()
            loop.run_until_complete(emit_event(event, payload))
            loop.close()
        except Exception:
            return
    except Exception:
        return
