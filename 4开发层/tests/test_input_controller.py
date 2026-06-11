"""输入控制器测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.controllers.input_controller import InputController
from snake_game.models.snake_model import Direction


class TestInputController:
    def setup_method(self):
        self.ic = InputController()

    def test_process_key_arrow_up(self):
        r = self.ic.process_key("ArrowUp", Direction.RIGHT)
        assert r.ok is True
        assert r.data == Direction.UP

    def test_process_key_wasd(self):
        r = self.ic.process_key("w", Direction.RIGHT)
        assert r.ok is True
        assert r.data == Direction.UP

    def test_process_key_invalid(self):
        r = self.ic.process_key("Enter", Direction.RIGHT)
        assert r.data is None

    def test_process_key_opposite_rejected(self):
        # 向右时按左应被拒绝
        r = self.ic.process_key("ArrowLeft", Direction.RIGHT)
        assert r.ok is False

    def test_process_swipe_right(self):
        r = self.ic.process_swipe(30, 5, Direction.RIGHT)
        assert r.ok is True
        assert r.data == Direction.RIGHT

    def test_process_swipe_up(self):
        r = self.ic.process_swipe(5, -30, Direction.RIGHT)
        assert r.ok is True
        assert r.data == Direction.UP

    def test_process_swipe_below_threshold(self):
        r = self.ic.process_swipe(5, 3, Direction.RIGHT)
        assert r.data is None

    def test_process_swipe_opposite_rejected(self):
        # 向右时向左滑
        r = self.ic.process_swipe(-30, 0, Direction.RIGHT)
        assert r.ok is False

    def test_consume_direction(self):
        self.ic.process_key("ArrowUp", Direction.RIGHT)
        d = self.ic.consume_direction()
        assert d == Direction.UP

    def test_direction_queue(self):
        self.ic.process_key("ArrowUp", Direction.RIGHT)
        self.ic.process_key("ArrowLeft", Direction.UP)
        assert self.ic.consume_direction() == Direction.UP
        assert self.ic.consume_direction() == Direction.LEFT

    def test_reset(self):
        self.ic.process_key("ArrowUp", Direction.RIGHT)
        self.ic.reset()
        # 重置后方向队列应清空
        d = self.ic.consume_direction()
        assert d == Direction.RIGHT  # 重置后默认
