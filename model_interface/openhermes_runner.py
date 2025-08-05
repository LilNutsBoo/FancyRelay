import requests

# ✅ 全局变量用于设置当前模型（默认使用 mistral）
CURRENT_MODEL = "mistral"
print(f"✅ 当前使用模型为：{CURRENT_MODEL} （可在 main.py 启动时修改）")


def query_ollama_openhermes(prompt: str, model=None):
    url = "http://localhost:11434/api/generate"
    model_name = model or CURRENT_MODEL
    response = requests.post(url, json={
        "model": model_name,
        "prompt": prompt,
        "stream": False
    })
    return response.json()["response"]
