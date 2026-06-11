"""食物系统测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.models.grid_map import GridMap
from snake_game.models.food_system import FoodSystem


class TestFoodSystem:
    def setup_method(self):
        self.grid = GridMap(width=20, height=20)
        self.food = FoodSystem(grid=self.grid)

    def test_spawn(self):
        r = self.food.spawn(occupied=[])
        assert r.ok is True
        assert r.data is not None
        assert 0 <= r.data.x < 20
        assert 0 <= r.data.y < 20

    def test_spawn_avoids_occupied(self):
        occupied = [(x, 0) for x in range(20)] + [(x, 1) for x in range(20)]
        # 添加更多行填满大部分
        for y in range(2, 19):
            occupied.extend([(x, y) for x in range(20)])
        # 只留(5,19)空位
        r = self.food.spawn(occupied=occupied)
        assert r.ok is True
        assert r.data.x == 5
        assert r.data.y == 19

    def test_spawn_full_returns_fail(self):
        occupied = [(x, y) for x in range(20) for y in range(20)]
        r = self.food.spawn(occupied=occupied)
        assert r.ok is False

    def test_is_eaten(self):
        self.food.spawn(occupied=[])
        fx, fy = self.food.current.x, self.food.current.y
        assert self.food.is_eaten(fx, fy) is True
        assert self.food.is_eaten(fx + 1, fy) is False

    def test_position(self):
        assert self.food.position is None
        self.food.spawn(occupied=[])
        assert self.food.position is not None

    def test_reset(self):
        self.food.spawn(occupied=[])
        self.food.reset()
        assert self.food.current is None
