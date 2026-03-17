import requests
import random
import base64
import os
from dotenv import load_dotenv

load_dotenv()


API_KEY = os.getenv("GOOGLE_API_KEY")
LANG    = "es-ES"

SPEED_MIN = 0.35
SPEED_MAX = 0.75
PITCH_MIN = 0.20
PITCH_MAX = 0.80
GENDERS   = ["male", "female", ""]  # "" = neutral


def _random_voice() -> dict:
    return {
        "speed":  round(random.uniform(SPEED_MIN, SPEED_MAX), 2),
        "pitch":  round(random.uniform(PITCH_MIN, PITCH_MAX), 2),
        "gender": random.choice(GENDERS),
    }


def generate_audio(text: str) -> str:
    """
    Genera audio TTS con voz aleatoria dentro de los rangos calibrados.
    Devuelve el audio en base64 o None si falla.
    """
    voice = _random_voice()

    params = {
        "key":   API_KEY,
        "enc":   "mpeg",
        "lang":  LANG,
        "text":  text[:200],
        "speed": voice["speed"],
        "pitch": voice["pitch"],
        "rate":  48000,
    }
    if voice["gender"]:
        params["gender"] = voice["gender"]

    print(f"[TTS] speed={voice['speed']} pitch={voice['pitch']} gender='{voice['gender'] or 'neutral'}'")

    try:
        response = requests.get(
            "https://www.google.com/speech-api/v2/synthesize",
            params=params,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10
        )
        response.raise_for_status()
        return base64.b64encode(response.content).decode("utf-8")

    except Exception as e:
        print(f"[TTS] Error: {e}")
        return None


if __name__ == "__main__":
    import os
    os.makedirs("calibration", exist_ok=True)

    print("Generando 10 voces aleatorias para verificar rangos...\n")
    for i in range(1, 11):
        result = generate_audio("Hola, esto es una prueba del sistema de voz")
        if result:
            path = f"calibration/random_{i:02d}.mp3"
            with open(path, "wb") as f:
                f.write(base64.b64decode(result))
            print(f"  -> {path}")
        else:
            print(f"  -> ERROR en muestra {i}")