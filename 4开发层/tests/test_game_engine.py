"""游戏引擎集成测试"""
import sys
import os
import tempfile
import shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.controllers.game_engine import GameEngine, FrameData
from snake_game.controllers.game_state import GamePhase
from snake_game.models.snake_model import Direction


class TestGameEngine:
    def setup_method(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.engine = GameEngine(grid_width=20, grid_height=20)
        # 用临时目录替换存储
        from snake_game.storage.storage_adapter import StorageAdapter
        self.engine.storage = StorageAdapter(data_dir=self.tmp_dir)

    def teardown_method(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_start(self):
        r = self.engine.start()
        assert r.ok is True
        assert self.engine.phase == GamePhase.PLAYING

    def test_restart(self):
        self.engine.start()
        self.engine.restart()
        assert self.engine.phase == GamePhase.PLAYING
        assert self.engine.score_mgr.score == 0

    def test_pause_resume(self):
        self.engine.start()
        r = self.engine.pause()
        assert r.ok is True
        assert self.engine.phase == GamePhase.PAUSED
        r = self.engine.resume()
        assert r.ok is True
        assert self.engine.phase == GamePhase.PLAYING

    def test_handle_input_direction(self):
        self.engine.start()
        r = self.engine.handle_input(key="ArrowUp")
        assert r.ok is True

    def test_handle_input_not_playing(self):
        r = self.engine.handle_input(key="ArrowUp")
        assert r.ok is False

    def test_get_frame_data(self):
        self.engine.start()
        fd = self.engine.get_frame_data()
        assert isinstance(fd, FrameData)
        assert len(fd.snake_segments) == 3
        assert fd.food_position is not None

    def test_speed_increases(self):
        self.engine.start()
        initial_speed = self.engine.speed_ms
        # 模拟吃5个食物
        for _ in range(5):
            self.engine.snake.grow()
            self.engine.score_mgr.update(delta=1)
            self.engine._foods_eaten += 1
            self.engine._check_speed_up()
        assert self.engine.speed_ms < initial_speed

    def test_action_log_traceable(self):
        self.engine.start()
        assert len(self.engine.action_log) > 0

    def test_collision_wall_gameover(self):
        self.engine.start()
        # 手动将蛇移到边界
        self.engine.snake.segments[0].x = 19
        self.engine.snake.direction = Direction.RIGHT
        self.engine._step()
        assert self.engine.phase == GamePhase.GAMEOVER

    def test_high_score_persistence(self):
        self.engine.start()
        self.engine.score_mgr.update(delta=100)
        self.engine._game_over()
        # 新引擎加载
        engine2 = GameEngine(grid_width=20, grid_height=20)
        engine2.storage = self.engine.storage
        engine2._load_high_score()
        assert engine2.score_mgr.high_score >= 100
