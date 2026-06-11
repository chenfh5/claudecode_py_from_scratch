"""Canvas渲染器测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.views.canvas_renderer import CanvasRenderer
from snake_game.controllers.game_state import GamePhase
from snake_game.controllers.game_engine import FrameData


class TestCanvasRenderer:
    def setup_method(self):
        self.renderer = CanvasRenderer(grid_width=20, grid_height=20, cell_size=20)

    def _make_frame(self, phase=GamePhase.PLAYING):
        return FrameData(
            snake_segments=[(10, 10), (9, 10), (8, 10)],
            food_position=(15, 5),
            score=3,
            high_score=10,
            phase=phase,
            speed_ms=150,
        )

    def test_render_playing(self):
        fd = self._make_frame(GamePhase.PLAYING)
        r = self.renderer.render(fd)
        assert r.ok is True
        cmds = r.data
        # 应包含clear、grid、food、蛇3节
        assert cmds[0]["action"] == "clear"
        assert cmds[1]["action"] == "draw_grid"
        food_cmds = [c for c in cmds if c.get("action") == "fill_cell" and c["color"] == "#ff6b6b"]
        assert len(food_cmds) == 1

    def test_render_idle_shows_overlay(self):
        fd = self._make_frame(GamePhase.IDLE)
        r = self.renderer.render(fd)
        overlay = [c for c in r.data if c["action"] == "overlay"]
        assert len(overlay) == 1
        assert "开始" in overlay[0]["text"]

    def test_render_gameover_shows_score(self):
        fd = self._make_frame(GamePhase.GAMEOVER)
        r = self.renderer.render(fd)
        overlay = [c for c in r.data if c["action"] == "overlay"]
        assert "3" in overlay[0]["text"]

    def test_generate_html(self):
        html = self.renderer.generate_html()
        assert "<!DOCTYPE html>" in html
        assert "canvas" in html.lower()
