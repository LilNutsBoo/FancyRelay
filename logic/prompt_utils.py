# logic/prompt_utils.py

# OpenAI 完美适配
def build_narrative_messages(context: dict, history: list, user_input: str) -> list:
    """
    Build message list for ChatCompletion API.
    - context: dict with keys like time, location, main_character, etc.
    - history: list of {"user": str, "assistant": str} pairs (prior exchanges)
    - user_input: current user action/input
    Returns a list of messages in OpenAI Chat format.
    """

    messages = []

    # System prompt to set style and behavior
    messages.append({
        "role": "system",
        "content": (
            "You are an immersive narrative AI. Generate second-person scenes based on user input. "
            "Avoid summarizing, avoid declarative slogans, focus on subtle emotional realism and natural pacing."
        )
    })

    # Insert structured context as initial user message
    context_lines = []
    if context.get("time"):
        context_lines.append(f"Time: {context['time']}")
    if context.get("location"):
        context_lines.append(f"Location: {context['location']}")
    if context.get("main_character"):
        context_lines.append(f"Main Character: {context['main_character']}")
    if context.get("character_state"):
        context_lines.append(f"State: {context['character_state']}")
    if context.get("scene_intro"):
        context_lines.append(f"Background: {context['scene_intro']}")

    if context_lines:
        messages.append({
            "role": "user",
            "content": "\n".join(context_lines)
        })

    # Append prior dialogue history (if any)
    for turn in history:
        messages.append({"role": "user", "content": turn["user"]})
        messages.append({"role": "assistant", "content": turn["assistant"]})

    # Append the current user input
    messages.append({"role": "user", "content": user_input.strip()})

    return messages
