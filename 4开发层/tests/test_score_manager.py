"""计分管理器测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.controllers.score_manager import ScoreManager


class TestScoreManager:
    def setup_method(self):
        self.sm = ScoreManager(high_score=50)

    def test_initial_state(self):
        assert self.sm.score == 0
        assert self.sm.high_score == 50

    def test_update(self):
        r = self.sm.update(delta=1)
        assert r.data["score"] == 1
        assert self.sm.score == 1

    def test_update_high_score(self):
        sm = ScoreManager(high_score=0)
        sm.update(delta=10)
        assert sm.high_score == 10
        r = sm.update(delta=1)
        assert r.data["new_record"] is True

    def test_update_not_high_score(self):
        r = self.sm.update(delta=1)
        assert r.data["new_record"] is False

    def test_reset_keeps_high_score(self):
        self.sm.update(delta=5)
        self.sm.reset()
        assert self.sm.score == 0
        assert self.sm.high_score == 50

    def test_set_high_score(self):
        self.sm.set_high_score(99)
        assert self.sm.high_score == 99
