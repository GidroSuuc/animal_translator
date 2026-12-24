
import random

SOUND_CLASSES = {
    "cat_meow":   ("cat", "cat_hungry"),
    "cat_hiss":   ("cat", "cat_angry"),
    "cat_purr":   ("cat", "cat_content"),
    "dog_bark":   ("dog", "dog_alert"),
    "dog_whine":  ("dog", "dog_playful"),
    "dog_growl":  ("dog", "dog_anxious"),
}

HINT_TO_CLASS = {
    "meow": "cat_meow",
    "hiss": "cat_hiss",
    "purr": "cat_purr",
    "bark": "dog_bark",
    "whine": "dog_whine",
    "growl": "dog_growl",
    "cat": "cat_meow",
    "dog": "dog_bark",
}


def classify(features: dict) -> dict:

    hint = features.get("hint")

    if hint and hint in HINT_TO_CLASS:
        sound_class = HINT_TO_CLASS[hint]
        confidence = round(0.75 + (features.get("rms_energy", 0.5) * 0.2), 2)
    else:
        seed = int(features.get("pitch_hz", 500) * 100 + features.get("rms_energy", 0.5) * 1000)
        rng = random.Random(seed)
        sound_class = rng.choice(list(SOUND_CLASSES.keys()))
        confidence = round(rng.uniform(0.45, 0.9), 2)

    species, intent_key = SOUND_CLASSES[sound_class]
    return {
        "sound_class": sound_class,
        "species": species,
        "intent_key": intent_key,
        "confidence": confidence,
    }