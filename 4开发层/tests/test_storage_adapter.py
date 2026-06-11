"""存储适配器测试"""
import sys
import os
import tempfile
import shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.storage.storage_adapter import StorageAdapter


class TestStorageAdapter:
    def setup_method(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.sa = StorageAdapter(data_dir=self.tmp_dir)

    def teardown_method(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_save_and_load_high_score(self):
        r = self.sa.save_high_score(100)
        assert r.ok is True
        r = self.sa.load_high_score()
        assert r.data == 100

    def test_load_high_score_default(self):
        r = self.sa.load_high_score()
        assert r.data == 0

    def test_save_and_load_setting(self):
        self.sa.save_setting("speed", 150)
        r = self.sa.load_setting("speed")
        assert r.data == 150

    def test_load_setting_default(self):
        r = self.sa.load_setting("color", "#000")
        assert r.data == "#000"

    def test_high_score_history_traceable(self):
        self.sa.save_high_score(10)
        self.sa.save_high_score(20)
        # 验证历史记录可追溯
        import json
        with open(os.path.join(self.tmp_dir, "game_data.json"), "r") as f:
            data = json.load(f)
        assert "high_score_history" in data
        assert len(data["high_score_history"]) >= 2

    def test_clear_cache(self):
        self.sa.save_high_score(50)
        self.sa.clear_cache()
        # 缓存清除后应能重新读取
        r = self.sa.load_high_score()
        assert r.data == 50

    def test_overwrite_high_score(self):
        self.sa.save_high_score(10)
        self.sa.save_high_score(99)
        r = self.sa.load_high_score()
        assert r.data == 99
