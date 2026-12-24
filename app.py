import gradio as gr

from audio_processor import extract_features
from classifier import classify
from interpreter import interpret, adapt, load_state, reset_state


def translate(audio_file):
    if not audio_file:
        return "Загрузите аудиофайл.", "", "", "", ""

    state = load_state()

    try:
        features = extract_features(audio_file)
        classification = classify(features)
        result = interpret(classification, state)
    except Exception as e:
        return f"Ошибка: {e}", "", "", "", ""

    return (
        result["text"],
        f"{result['confidence']:.0%}",
        result["evidence"],
        result["intent_key"],
        format_weights(state),
    )


def format_weights(state):
    lines = ["Текущие веса адаптации:"]
    for k, v in state["weights"].items():
        lines.append(f"  {k}: {v:.2f}")
    lines.append("")
    lines.append(f"Всего запросов: {state['stats']['total']}, "
                 f"верно: {state['stats']['correct']}, "
                 f"неверно: {state['stats']['wrong']}")
    if state["corrections"]:
        lines.append("")
        lines.append("Последние исправления:")
        for c in state["corrections"][-5:]:
            lines.append(f"  {c['ts']} {c['intent']}: {c['feedback']} "
                         f"({c['old_weight']} → {c['new_weight']})")
    return "\n".join(lines)


def feedback_correct(intent_key):
    if not intent_key:
        return "Сначала получите перевод."
    state = load_state()
    adapt(intent_key, "correct", state)
    return format_weights(state)


def feedback_wrong(intent_key):
    if not intent_key:
        return "Сначала получите перевод."
    state = load_state()
    adapt(intent_key, "wrong", state)
    return format_weights(state)


def do_reset():
    state = reset_state()
    return format_weights(state)


with gr.Blocks(title="Переводчик животных (прототип)") as demo:
    gr.Markdown("#  Переводчик животных — прототип\n"
                "Загрузите звук животного. Имя файла может содержать подсказку "
                "(meow, bark, hiss, whine, purr, growl) — в mock-режиме это помогает классификации.")

    intent_hidden = gr.State("")

    with gr.Row():
        with gr.Column():
            audio_input = gr.Audio(type="filepath", label="Аудиофайл")
            btn = gr.Button("Перевести", variant="primary")

        with gr.Column():
            translation = gr.Textbox(label="Интерпретация", lines=2)
            confidence = gr.Textbox(label="Уверенность")
            evidence = gr.Textbox(label="Доказательства", lines=2)

    with gr.Row():
        btn_correct = gr.Button("✅ Верно")
        btn_wrong = gr.Button("❌ Неверно")
        btn_reset = gr.Button("🔄 Сбросить адаптацию")

    weights_view = gr.Textbox(label="Состояние адаптации", lines=12)

    btn.click(
        fn=translate,
        inputs=[audio_input],
        outputs=[translation, confidence, evidence, intent_hidden, weights_view],
    )
    btn_correct.click(fn=feedback_correct, inputs=[intent_hidden], outputs=[weights_view])
    btn_wrong.click(fn=feedback_wrong, inputs=[intent_hidden], outputs=[weights_view])
    btn_reset.click(fn=do_reset, outputs=[weights_view])

    demo.load(fn=lambda: format_weights(load_state()), outputs=[weights_view])


if __name__ == "__main__":
    demo.launch()