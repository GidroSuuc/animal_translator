
import json
import os
from datetime import datetime

STATE_PATH = os.path.join(os.path.dirname(__file__), "state.json")

DEFAULT_STATE = {
    "weights": {
        "cat_hungry": 1.0,
        "cat_angry": 1.0,
        "cat_content": 1.0,
        "dog_alert": 1.0,
        "dog_playful": 1.0,
        "dog_anxious": 1.0,
    },
    "corrections": [],
    "stats": {"total": 0, "correct": 0, "wrong": 0},
}

TEMPLATES = {
    "cat_hungry":  "Похоже, я голоден и прошу еды.",
    "cat_angry":   "Не подходи — мне некомфортно, я защищаюсь.",
    "cat_content": "Мне хорошо, я расслаблен и доволен.",
    "dog_alert":   "Кто-то идёт / что-то происходит — я настороже.",
    "dog_playful": "Поиграй со мной, мне скучно!",
    "dog_anxious": "Мне тревожно, я не уверен в ситуации.",
}


def load_state() -> dict:
    if not os.path.exists(STATE_PATH):
        save_state(DEFAULT_STATE)
        return json.loads(json.dumps(DEFAULT_STATE))
    with open(STATE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state: dict) -> None:
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def interpret(classification: dict, state: dict) -> dict:

    intent_key = classification["intent_key"]
    base_conf = classification["confidence"]
    weight = state["weights"].get(intent_key, 1.0)

    adjusted_conf = min(base_conf * weight, 1.0)

    text = TEMPLATES.get(intent_key, "Не могу интерпретировать.")
    evidence = (
        f"Класс звука: {classification['sound_class']} "
        f"(базовая уверенность {base_conf:.0%}), "
        f"вес адаптации: {weight:.2f} → итог {adjusted_conf:.0%}"
    )

    state["stats"]["total"] += 1
    save_state(state)

    return {
        "intent_key": intent_key,
        "text": text,
        "confidence": round(adjusted_conf, 2),
        "evidence": evidence,
        "weight_used": weight,
    }


def adapt(intent_key: str, feedback: str, state: dict) -> dict:

    delta = {"correct": +0.1, "wrong": -0.2}.get(feedback, 0.0)
    old = state["weights"].get(intent_key, 1.0)
    new = max(0.1, min(3.0, old + delta))
    state["weights"][intent_key] = round(new, 2)

    state["corrections"].append({
        "intent": intent_key,
        "feedback": feedback,
        "old_weight": round(old, 2),
        "new_weight": round(new, 2),
        "ts": datetime.now().isoformat(timespec="seconds"),
    })
    state["corrections"] = state["corrections"][-100:]

    if feedback == "correct":
        state["stats"]["correct"] += 1
    elif feedback == "wrong":
        state["stats"]["wrong"] += 1

    save_state(state)
    return state


def reset_state() -> dict:
    state = json.loads(json.dumps(DEFAULT_STATE))
    save_state(state)
    return state