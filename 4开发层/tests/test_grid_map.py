"""网格地图模块测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.models.grid_map import GridMap


class TestGridMap:
    def setup_method(self):
        self.grid = GridMap(width=20, height=20)

    def test_is_in_bounds(self):
        assert self.grid.is_in_bounds(0, 0) is True
        assert self.grid.is_in_bounds(19, 19) is True
        assert self.grid.is_in_bounds(-1, 0) is False
        assert self.grid.is_in_bounds(20, 0) is False
        assert self.grid.is_in_bounds(0, 20) is False

    def test_check_collision_no_collision(self):
        r = self.grid.check_collision(5, 5)
        assert r.ok is True
        assert r.data["collided"] is False
        assert r.data["wall_hit"] is False
        assert r.data["body_hit"] is False

    def test_check_collision_wall(self):
        r = self.grid.check_collision(-1, 5)
        assert r.data["wall_hit"] is True
        assert r.data["collided"] is True

    def test_check_collision_body(self):
        occupied = [(5, 5), (6, 5)]
        r = self.grid.check_collision(5, 5, occupied)
        assert r.data["body_hit"] is True
        assert r.data["collided"] is True

    def test_check_collision_wall_and_body(self):
        occupied = [(-1, 0)]
        r = self.grid.check_collision(-1, 0, occupied)
        assert r.data["wall_hit"] is True
        assert r.data["body_hit"] is True

    def test_random_position(self):
        pos = self.grid.random_position()
        assert pos is not None
        assert 0 <= pos[0] < 20
        assert 0 <= pos[1] < 20

    def test_random_position_avoids_occupied(self):
        occupied = [(i, j) for i in range(20) for j in range(20) if not (i == 5 and j == 5)]
        pos = self.grid.random_position(occupied)
        assert pos == (5, 5)

    def test_random_position_full(self):
        occupied = [(i, j) for i in range(20) for j in range(20)]
        pos = self.grid.random_position(occupied)
        assert pos is None
