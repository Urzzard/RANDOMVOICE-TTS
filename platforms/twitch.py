import asyncio
from core.event_bus import bus, TTSEvent
from core.config import cfg
from platforms.base import BasePlatform

IRC_HOST = "irc.chat.twitch.tv"
IRC_PORT = 6667


class TwitchPlatform(BasePlatform):

    def __init__(self):
        self._running = False
        self._writer = None

    @property
    def channel(self):
        return cfg["channel"].lower().lstrip("#")

    @property
    def command(self):
        return cfg["command"].lower()

    async def connect(self):
        self._running = True
        print(f"[Twitch] Conectando a #{self.channel}...")

        reader, writer = await asyncio.open_connection(IRC_HOST, IRC_PORT)
        self._writer = writer

        writer.write(f"NICK justinfan{asyncio.get_event_loop().time():.0f}\r\n".encode())
        writer.write(f"JOIN #{self.channel}\r\n".encode())
        await writer.drain()

        print(f"[Twitch] Conectado a #{self.channel}")

        while self._running:
            try:
                line = await asyncio.wait_for(reader.readline(), timeout=300)
                if not line:
                    break
                await self._handle(line.decode("utf-8", errors="ignore").strip())
            except asyncio.TimeoutError:
                writer.write("PING :tmi.twitch.tv\r\n".encode())
                await writer.drain()
            except Exception as e:
                print(f"[Twitch] Error: {e}")
                break

        print("[Twitch] Desconectado.")

    async def disconnect(self):
        self._running = False
        if self._writer:
            self._writer.close()

    async def _handle(self, line: str):
        if line.startswith("PING"):
            self._writer.write("PONG :tmi.twitch.tv\r\n".encode())
            await self._writer.drain()
            return

        if "PRIVMSG" not in line:
            return

        if not cfg.get("enabled", True):
            return

        try:
            user = line.split("!")[0].lstrip(":")
            message = line.split("PRIVMSG", 1)[1].split(":", 1)[1].strip()

            if cfg.get("require_command", True):
                # Modo comando: solo mensajes que empiezan con !tts
                if not message.lower().startswith(self.command):
                    return
                text = message[len(self.command):].strip()
            else:
                # Modo libre: todos los mensajes
                # Ignorar si empieza con otro comando (!)
                if message.startswith("!"):
                    return
                text = message

            if text:
                print(f"[Twitch] {user}: {text}")
                await bus.publish(TTSEvent(
                    platform="twitch",
                    user=user,
                    text=text,
                ))
        except Exception:
            pass