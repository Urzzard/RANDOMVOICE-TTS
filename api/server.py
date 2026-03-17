import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

from core.audio_queue import audio_queue
from core.event_bus import bus, TTSEvent
from core.config import cfg, save
from platforms.twitch import TwitchPlatform


# ── Clientes WebSocket conectados ─────────────────────────────────────────
connected_clients: list[WebSocket] = []


async def emit_to_clients(payload: dict):
    dead = []
    for ws in connected_clients:
        try:
            await ws.send_json(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        connected_clients.remove(ws)


audio_queue.set_emit(emit_to_clients)


# ── Lifespan ───────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    asyncio.create_task(audio_queue.run())
    twitch = TwitchPlatform()
    asyncio.create_task(twitch.connect())
    print("[Server] Listo en http://localhost:8000")
    yield
    await twitch.disconnect()
    print("[Server] Apagado.")


# ── App — debe definirse ANTES que las rutas ──────────────────────────────
app = FastAPI(title="TTS Stream", lifespan=lifespan)


# ── Rutas ──────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def frontend():
    path = Path(__file__).parent.parent / "frontend" / "index.html"
    return HTMLResponse(path.read_text(encoding="utf-8"))


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    connected_clients.append(ws)
    print(f"[WS] Cliente conectado. Total: {len(connected_clients)}")
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        connected_clients.remove(ws)
        print(f"[WS] Cliente desconectado. Total: {len(connected_clients)}")


@app.post("/tts")
async def manual_tts(payload: dict):
    text = payload.get("text", "").strip()
    if not text:
        return {"error": "texto vacío"}
    await bus.publish(TTSEvent(platform="manual", user="panel", text=text))
    return {"status": "queued"}


@app.get("/config")
async def get_config():
    return cfg


@app.patch("/config")
async def update_config(payload: dict):
    cfg.update(payload)
    save(cfg)
    return {"status": "ok", "config": cfg}


@app.get("/status")
async def status():
    return {"clients": len(connected_clients), "status": "ok"}


if __name__ == "__main__":
    uvicorn.run("api.server:app", host="0.0.0.0", port=8000, reload=False)