import json
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

CONFIG_PATH = Path("config.json")

DEFAULTS = {
    "channel":          os.getenv("TWITCH_CHANNEL", "tucanalaqui"),
    "command":          "!tts",
    "require_command":  True,
    "enabled":          True,
    "volume":           0.8,
}

def load() -> dict:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k, v in DEFAULTS.items():
            data.setdefault(k, v)
        return data
    return DEFAULTS.copy()

def save(cfg: dict):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

cfg = load()