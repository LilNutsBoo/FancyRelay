# router.py 主控分发器
# 🚦 分发执行路径：根据意图调用不同模块或生成 prompt
# 输入：intent + parsed_data
# 输出：

import json
import re
import time
from pathlib import Path
from model_interface.openhermes_runner import query_ollama_openhermes
from logic.context_writer import write_context_to_cache, read_context_from_cache
from logic.prompt_utils import build_narrative_prompt
from logic.handlers import handle_scene_init, handle_scene_update

# === 粗略估算 token 数量 ===
def estimate_tokens(text: str) -> int:
    chinese = len(re.findall(r"[\u4e00-\u9fff]", text))
    english = len(re.findall(r"[a-zA-Z0-9]", text))
    punct = len(re.findall(r"[.,!?;:\(\)\[\]\{\}'\"`]+", text))
    return int(chinese + english / 4 + punct)

# === 快速意图前缀识别 ===
def detect_prefix_intent(user_input: str) -> str:
    if user_input.startswith("="):
        return "scene_init"
    if user_input.startswith("/"):
        return "query_info"
    return None


# === 加载 intent_router prompt 模板 ===
def load_intent_router_prompt(user_input: str) -> str:
    path = Path("prompt_templates/intent_router.txt")
    template = path.read_text(encoding="utf-8")
    return template.replace("{{input}}", user_input.strip())

# === 容错 JSON 解析（自动清除注释行 + 提取 JSON 块） ===
def parse_model_output(output: str) -> dict:
    try:
        cleaned = re.sub(r"^\s*//.*$", "", output, flags=re.MULTILINE)
        match = re.search(r"{.*}", cleaned, flags=re.DOTALL)
        if not match:
            raise ValueError("No JSON block found")
        return json.loads(match.group(0))
    except Exception as e:
        print(f"⚠️ 模型输出无法解析为 JSON:\n{output}")
        return {"intent": "unknown", "fields": {}}

# === 执行意图对应操作 ===
def dispatch_intent(intent: str, fields: dict, raw_input: str) -> None:
    if intent == "scene_init":
        handle_scene_init(raw_input)
    elif intent == "query_info":
        ctx = read_context_from_cache()
        print("\n🔍 当前结构化上下文信息：")
        for k, v in ctx.items():
            print(f"- {k}: {v}")
    elif intent == "narrative_interact":
        from logic.prompt_utils import build_narrative_messages
        from logic.relay_llm import call_openai_chat

        ctx = read_context_from_cache()
        history = []  # 目前历史记录未实现，可传空列表；未来可接入 narrative_log
        messages = build_narrative_messages(ctx, history, raw_input)

        reply = call_openai_chat("gpt-4", messages)

        print("\n🎬 Narrative Output（来自 GPT 回复）：\n")
        print(reply)

    else:
        print(f"❓ 未识别意图类型：{intent}")

# === FancyRelay 主流程入口 ===
def process_user_input(user_input: str):
    stripped_input = user_input.strip()
    prefix_intent = detect_prefix_intent(stripped_input)

    if prefix_intent:
        if prefix_intent == "scene_init":
            print(f"\n✅ 快捷前缀识别意图类型：scene_init")
            print("⏱️ 模型未调用（直接分类）")
            print(f"🔢 本轮估算 Token 数：{estimate_tokens(user_input)}")
            dispatch_intent("scene_init", {}, user_input)
            return
        if prefix_intent == "query_info":
            print(f"\n✅ 快捷前缀识别意图类型：query_info")
            print("⏱️ 模型未调用（直接分类）")
            print(f"🔢 本轮估算 Token 数：{estimate_tokens(user_input)}")
            dispatch_intent("query_info", {}, user_input)
            return

    # 否则调用模型进行意图识别
    prompt = load_intent_router_prompt(user_input)
    token_count = estimate_tokens(prompt)
    start_time = time.time()
    response = query_ollama_openhermes(prompt)
    duration = time.time() - start_time
    parsed = parse_model_output(response)

    print(f"\n✅ 模型判定意图类型：{parsed['intent']}")
    print(f"⏱️ 模型响应耗时：{duration:.2f} 秒")
    print(f"🔢 本轮估算 Token 数：{token_count}")

    dispatch_intent(parsed["intent"], parsed.get("fields", {}), user_input)
