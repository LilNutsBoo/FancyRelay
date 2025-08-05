# logic/context_writer.py
import json
from pathlib import Path
from typing import Dict

def write_context_to_cache(scene_data: Dict, cache_path="data/context_cache.json") -> bool:
    """
    将新的 scene 数据写入 context 缓存。
    仅当为 scene_init 或 scene_update 类型时生效。
    """
    if scene_data.get("intent") not in ("scene_init", "scene_update"):
        return False

    cache_fields = {
        "time": scene_data.get("time"),
        "location": scene_data.get("location"),
        "main_character": scene_data.get("main_character"),
        "character_state": scene_data.get("character_state"),
        "scene_intro": scene_data.get("scene_intro")
    }

    # 读取现有缓存
    cache_path = Path(cache_path)
    if cache_path.exists():
        with cache_path.open("r", encoding="utf-8") as f:
            try:
                old_cache = json.load(f)
            except json.JSONDecodeError:
                old_cache = {}
    else:
        old_cache = {}

    # 判断是否有变动
    changed = False
    for key, value in cache_fields.items():
        if value and value != old_cache.get(key):
            changed = True
            break

    if not changed:
        return False

    # 执行更新
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with cache_path.open("w", encoding="utf-8") as f:
        json.dump({k: v for k, v in cache_fields.items() if v}, f, ensure_ascii=False, indent=2)

    return True


def read_context_from_cache(cache_path="data/context_cache.json") -> Dict:
    """
    安全读取缓存上下文信息。
    """
    cache_path = Path(cache_path)
    if cache_path.exists():
        with cache_path.open("r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}
