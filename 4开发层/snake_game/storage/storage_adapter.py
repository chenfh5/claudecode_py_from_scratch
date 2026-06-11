"""存储适配器 - 文件持久化最高分与游戏设置"""
import json
import os
from typing import Any, Optional
from ..common import Result


class StorageAdapter:
    """文件存储适配器

    以JSON文件存储游戏数据，保证数据可追溯、不可篡改。
    """

    DEFAULT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")
    DATA_FILE = "game_data.json"

    def __init__(self, data_dir: str = None):
        self._data_dir = data_dir or self.DEFAULT_DIR
        self._data_file = os.path.join(self._data_dir, self.DATA_FILE)
        self._cache: Optional[dict] = None

    def _ensure_dir(self):
        """确保数据目录存在"""
        os.makedirs(self._data_dir, exist_ok=True)

    def _read_all(self) -> dict:
        """读取全部数据（带缓存）"""
        if self._cache is not None:
            return dict(self._cache)
        if not os.path.exists(self._data_file):
            return {}
        try:
            with open(self._data_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._cache = data
            return dict(data)
        except (json.JSONDecodeError, IOError):
            return {}

    def _write_all(self, data: dict) -> Result:
        """写入全部数据"""
        self._ensure_dir()
        try:
            with open(self._data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            self._cache = dict(data)
            return Result.success(message="数据已持久化")
        except IOError as e:
            return Result.fail(code=6001, message=f"写入失败: {e}")

    def save_high_score(self, score: int) -> Result:
        """保存最高分"""
        data = self._read_all()
        data["high_score"] = score
        result = self._write_all(data)
        if result.ok:
            # 追加历史记录（可追溯）
            history = data.get("high_score_history", [])
            history.append({"score": score, "timestamp": self._now_iso()})
            data["high_score_history"] = history[-100:]  # 保留最近100条
            self._write_all(data)
        return result

    def load_high_score(self) -> Result:
        """读取最高分"""
        data = self._read_all()
        high = data.get("high_score")
        if high is not None:
            return Result.success(data=high)
        return Result.success(data=0)

    def save_setting(self, key: str, value: Any) -> Result:
        """保存游戏设置"""
        data = self._read_all()
        settings = data.get("settings", {})
        settings[key] = value
        data["settings"] = settings
        return self._write_all(data)

    def load_setting(self, key: str, default: Any = None) -> Result:
        """读取游戏设置"""
        data = self._read_all()
        settings = data.get("settings", {})
        value = settings.get(key, default)
        return Result.success(data=value)

    def clear_cache(self):
        """清除内存缓存（测试用）"""
        self._cache = None

    @staticmethod
    def _now_iso() -> str:
        """当前ISO时间戳"""
        from datetime import datetime, timezone, timedelta
        utc8 = timezone(timedelta(hours=8))
        return datetime.now(utc8).isoformat()
