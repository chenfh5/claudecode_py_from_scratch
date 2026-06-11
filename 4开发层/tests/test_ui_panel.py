"""UI面板测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.views.ui_panel import UIPanel


class TestUIPanel:
    def setup_method(self):
        self.panel = UIPanel()

    def test_build_idle(self):
        r = self.panel.build(score=0, high_score=10, phase_name="idle")
        assert r.ok is True
        d = r.data
        assert "开始" in d.phase_text
        assert d.show_start is True

    def test_build_playing(self):
        r = self.panel.build(score=5, high_score=10, phase_name="playing")
        assert r.data.phase_text == ""
        assert r.data.show_start is False

    def test_build_paused(self):
        r = self.panel.build(score=5, high_score=10, phase_name="paused")
        assert "暂停" in r.data.phase_text

    def test_build_gameover(self):
        r = self.panel.build(score=8, high_score=10, phase_name="gameover")
        assert "8" in r.data.phase_text
        assert r.data.show_restart is True
