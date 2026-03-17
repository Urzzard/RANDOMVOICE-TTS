import asyncio
from core.event_bus import bus, TTSEvent
from core.tts_engine import generate_audio


class AudioQueue:
    def __init__(self):
        self._emit_callback = None  # función que envía al WebSocket

    def set_emit(self, callback):
        """El servidor registra aquí su función de emit."""
        self._emit_callback = callback

    async def run(self):
        """Loop principal — consume eventos y genera audio."""
        print("[AudioQueue] Iniciado, esperando eventos...")
        while True:
            event: TTSEvent = await bus.consume()
            print(f"[AudioQueue] {event.platform} | {event.user}: {event.text}")

            audio_b64 = await asyncio.to_thread(generate_audio, event.text)

            if audio_b64 and self._emit_callback:
                await self._emit_callback({
                    "user":     event.user,
                    "text":     event.text,
                    "platform": event.platform,
                    "audio":    audio_b64,
                })
            else:
                print("[AudioQueue] Sin audio o sin cliente conectado.")

            bus.done()


# Instancia global
audio_queue = AudioQueue()