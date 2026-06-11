"""蛇模型模块测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.models.snake_model import SnakeModel, Direction, Segment


class TestDirection:
    def test_dx_dy(self):
        assert Direction.UP.dx == 0
        assert Direction.UP.dy == -1
        assert Direction.RIGHT.dx == 1
        assert Direction.RIGHT.dy == 0

    def test_is_opposite(self):
        assert Direction.UP.is_opposite(Direction.DOWN) is True
        assert Direction.LEFT.is_opposite(Direction.RIGHT) is True
        assert Direction.UP.is_opposite(Direction.LEFT) is False
        assert Direction.UP.is_opposite(Direction.UP) is False


class TestSegment:
    def test_as_tuple(self):
        s = Segment(x=3, y=7)
        assert s.as_tuple() == (3, 7)


class TestSnakeModel:
    def setup_method(self):
        self.snake = SnakeModel(start_x=10, start_y=10, length=3)

    def test_initial_state(self):
        assert self.snake.length == 3
        assert self.snake.direction == Direction.RIGHT
        assert self.snake.head.x == 10
        assert self.snake.head.y == 10

    def test_move_right(self):
        self.snake.move()
        assert self.snake.head.x == 11
        assert self.snake.head.y == 10
        assert self.snake.length == 3

    def test_move_tail_shrinks(self):
        self.snake.move()
        # 尾部原最后一节应消失
        assert (7, 10) not in self.snake.occupied_positions

    def test_set_direction_valid(self):
        r = self.snake.set_direction(Direction.UP)
        assert r.ok is True
        assert self.snake.direction == Direction.UP

    def test_set_direction_opposite_rejected(self):
        # 当前向右，设置向左应被拒绝
        r = self.snake.set_direction(Direction.LEFT)
        assert r.ok is False
        assert self.snake.direction == Direction.RIGHT

    def test_grow(self):
        self.snake.grow(1)
        self.snake.move()
        assert self.snake.length == 4

    def test_grow_multiple(self):
        self.snake.grow(3)
        for _ in range(3):
            self.snake.move()
        assert self.snake.length == 6

    def test_occupied_positions(self):
        positions = self.snake.occupied_positions
        assert (10, 10) in positions
        assert (9, 10) in positions
        assert (8, 10) in positions

    def test_body_positions_excludes_head(self):
        body = self.snake.body_positions
        assert (10, 10) not in body
        assert (9, 10) in body

    def test_is_valid_direction(self):
        assert self.snake.is_valid_direction(Direction.UP) is True
        assert self.snake.is_valid_direction(Direction.LEFT) is False

    def test_next_head_position(self):
        nx, ny = self.snake.next_head_position()
        assert nx == 11
        assert ny == 10

    def test_reset(self):
        self.snake.set_direction(Direction.UP)
        self.snake.move()
        self.snake.reset(start_x=5, start_y=5)
        assert self.snake.direction == Direction.RIGHT
        assert self.snake.head.x == 5
        assert self.snake.length == 3
