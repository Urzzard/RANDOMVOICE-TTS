import asyncio
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TTSEvent:
    platform: str        # "twitch", "tiktok", "kick", "manual"
    user:     str        # nombre del usuario
    text:     str        # texto a leer
    metadata: dict = field(default_factory=dict)  # datos extra (roles, etc)


class EventBus:
    def __init__(self):
        self._queue: asyncio.Queue = asyncio.Queue()

    async def publish(self, event: TTSEvent):
        await self._queue.put(event)

    async def consume(self) -> TTSEvent:
        return await self._queue.get()

    def done(self):
        self._queue.task_done()


# Instancia global — todos los módulos importan esta
bus = EventBus()