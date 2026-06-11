"""游戏状态机测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.controllers.game_state import GameStateMachine, GamePhase


class TestGameStateMachine:
    def setup_method(self):
        self.sm = GameStateMachine()

    def test_initial_state(self):
        assert self.sm.current == GamePhase.IDLE

    def test_idle_to_playing(self):
        r = self.sm.transition(GamePhase.PLAYING)
        assert r.ok is True
        assert self.sm.current == GamePhase.PLAYING

    def test_idle_to_paused_rejected(self):
        r = self.sm.transition(GamePhase.PAUSED)
        assert r.ok is False
        assert self.sm.current == GamePhase.IDLE

    def test_playing_to_paused(self):
        self.sm.transition(GamePhase.PLAYING)
        r = self.sm.transition(GamePhase.PAUSED)
        assert r.ok is True

    def test_playing_to_gameover(self):
        self.sm.transition(GamePhase.PLAYING)
        r = self.sm.transition(GamePhase.GAMEOVER)
        assert r.ok is True

    def test_paused_to_playing(self):
        self.sm.transition(GamePhase.PLAYING)
        self.sm.transition(GamePhase.PAUSED)
        r = self.sm.transition(GamePhase.PLAYING)
        assert r.ok is True

    def test_gameover_to_idle(self):
        self.sm.transition(GamePhase.PLAYING)
        self.sm.transition(GamePhase.GAMEOVER)
        r = self.sm.transition(GamePhase.IDLE)
        assert r.ok is True

    def test_can_transition(self):
        assert self.sm.can_transition(GamePhase.PLAYING) is True
        assert self.sm.can_transition(GamePhase.PAUSED) is False

    def test_is_playing(self):
        assert self.sm.is_playing is False
        self.sm.transition(GamePhase.PLAYING)
        assert self.sm.is_playing is True

    def test_is_gameover(self):
        assert self.sm.is_gameover is False
        self.sm.transition(GamePhase.PLAYING)
        self.sm.transition(GamePhase.GAMEOVER)
        assert self.sm.is_gameover is True

    def test_reset(self):
        self.sm.transition(GamePhase.PLAYING)
        self.sm.reset()
        assert self.sm.current == GamePhase.IDLE
