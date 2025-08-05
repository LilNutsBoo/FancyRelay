# logic/handlers.py
from model_interface.openhermes_runner import query_ollama_openhermes
from logic.context_writer import write_context_to_cache
import json
from pathlib import Path

def handle_scene_init(user_input: str):
    prompt_path = Path("prompt_templates/scene_init.txt")
    template = prompt_path.read_text(encoding="utf-8")
    full_prompt = template.replace("{{input}}", user_input.strip())

    response = query_ollama_openhermes(full_prompt)
    try:
        parsed = json.loads(response)
    except json.JSONDecodeError:
        print("❌ 模型输出无法解析为 JSON")
        print(response)
        return

    if not parsed.get("is_scene_init"):
        print("⚠️ 模型未识别为 scene_init 类型")
        print(response)
        return

    scene_data = {
        "intent": "scene_init",
        "time": parsed.get("time"),
        "location": parsed.get("location"),
        "main_character": parsed.get("main_character"),
        "character_state": parsed.get("character_state"),
        "scene_intro": parsed.get("scene_intro") or user_input
    }

    print("🧩 Scene Init 字段提取成功：")
    for k, v in scene_data.items():
        if k != "intent" and v:
            print(f"- {k}: {v}")

    success = write_context_to_cache(scene_data)
    print("📦 上下文缓存已更新 ✅" if success else "🟡 缓存无变动")

