from abc import ABC, abstractmethod


class BasePlatform(ABC):

    @abstractmethod
    async def connect(self):
        """Conectar a la plataforma y empezar a escuchar."""
        pass

    @abstractmethod
    async def disconnect(self):
        """Desconectar limpiamente."""
        pass