# main.py fancyRelay 控制台版主入口 
from router import process_user_input
from model_interface import openhermes_runner
from pathlib import Path

def multiline_input(prompt="\U0001F4E5 输入（多行，END 结束）:"):
    print(prompt)
    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines)

if __name__ == "__main__":
    # 启动时选择模型
    chosen_model = input("📦 请输入要使用的模型名（默认 mistral）: ").strip()
    if chosen_model:
        openhermes_runner.CURRENT_MODEL = chosen_model
        print(f"✅ 当前使用模型已设置为：{chosen_model}")
    else:
        print(f"✅ 使用默认模型：{openhermes_runner.CURRENT_MODEL}")

    print("\U0001F9E0 FancyRelay 已启动")
    print("输入任意自然语言段落，按回车换行，输入 END 提交；输入 exit 退出；输入 clean 清空上下文缓存。\n")

    while True:
        raw_input = input("📥 单行或多行输入（输入 END 开始多行）: ")
        if raw_input.strip().upper() == "END":
            user_input = multiline_input()
        else:
            user_input = raw_input
        lines = user_input.strip().splitlines()
        if len(lines) == 1:
            command = lines[0].strip().lower()
            if command in ["exit", "quit"]:
                print("🛑 退出 FancyRelay")
                break
            if command == "clean":
                try:
                    Path("data/context_cache.json").unlink(missing_ok=True)
                    print("🧹 缓存已清空 ✅")
                except Exception as e:
                    print("❌ 缓存清理失败：", e)
                continue
        process_user_input(user_input)
