
import os
import hashlib
import random


def extract_features(audio_path: str) -> dict:
    if not audio_path or not os.path.exists(audio_path):
        raise FileNotFoundError(f"Файл не найден: {audio_path}")

    name = os.path.basename(audio_path).lower()
    size = os.path.getsize(audio_path)

    seed = int(hashlib.md5(f"{name}:{size}".encode()).hexdigest(), 16) % (2**32)
    rng = random.Random(seed)

    hint = None
    for key in ["cat", "dog", "meow", "bark", "hiss", "whine", "purr"]:
        if key in name:
            hint = key
            break

    return {
        "duration_sec": round(rng.uniform(0.5, 4.0), 2),
        "rms_energy": round(rng.uniform(0.1, 0.9), 3),
        "pitch_hz": round(rng.uniform(200, 1200), 1),
        "spectral_centroid": round(rng.uniform(500, 3000), 1),
        "hint": hint,
        "mock": True,
    }