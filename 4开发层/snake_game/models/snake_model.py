"""蛇模型 - 数据结构、移动、增长逻辑"""
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Tuple
from ..common import Result


class Direction(Enum):
    """移动方向枚举，值为(dx, dy)"""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def dx(self) -> int:
        return self.value[0]

    @property
    def dy(self) -> int:
        return self.value[1]

    def is_opposite(self, other: "Direction") -> bool:
        """判断是否为反向（不允许180°转向）"""
        return (self.dx + other.dx == 0) and (self.dy + other.dy == 0)


@dataclass
class Segment:
    """蛇身一节"""
    x: int
    y: int

    def as_tuple(self) -> Tuple[int, int]:
        return (self.x, self.y)


class SnakeModel:
    """蛇模型

    Attributes:
        segments: 蛇身列表，[0]=蛇头
        direction: 当前移动方向
        grow_pending: 待增长节数
    """

    def __init__(self, start_x: int = 10, start_y: int = 10, length: int = 3):
        self.segments: List[Segment] = []
        self.direction: Direction = Direction.RIGHT
        self.grow_pending: int = 0
        self._init_segments(start_x, start_y, length)

    def _init_segments(self, x: int, y: int, length: int):
        """初始化蛇身，蛇头在(x,y)，身体向左延伸"""
        self.segments = [
            Segment(x=x - i, y=y)
            for i in range(length)
        ]

    def is_valid_direction(self, new_dir: Direction) -> bool:
        """校验新方向是否合法（不允许反向）"""
        return not self.direction.is_opposite(new_dir)

    def set_direction(self, new_dir: Direction) -> Result:
        """设置移动方向

        Returns:
            Result: 成功/失败（反向被拒绝）
        """
        if not self.is_valid_direction(new_dir):
            return Result.fail(code=1001, message="反向移动被拒绝")
        self.direction = new_dir
        return Result.success(message="方向已更新")

    def next_head_position(self) -> Tuple[int, int]:
        """计算蛇头下一步位置（不实际移动）"""
        head = self.segments[0]
        return (head.x + self.direction.dx, head.y + self.direction.dy)

    def move(self) -> Result:
        """移动蛇一步

        - 蛇头按方向前进一格
        - 若grow_pending>0，尾部不缩；否则尾部去掉一节
        - 原始数据不可篡改：采用新建列表方式

        Returns:
            Result.data = 新的蛇头位置 (x, y)
        """
        nx, ny = self.next_head_position()
        new_head = Segment(x=nx, y=ny)
        # 新建列表，保证原始数据不可篡改
        new_segments = [new_head] + self.segments
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            new_segments = new_segments[:-1]
        self.segments = new_segments
        return Result.success(data=(nx, ny))

    def grow(self, count: int = 1) -> Result:
        """标记待增长

        Args:
            count: 增长节数

        Returns:
            Result
        """
        self.grow_pending += count
        return Result.success(data=self.grow_pending)

    @property
    def head(self) -> Segment:
        return self.segments[0]

    @property
    def occupied_positions(self) -> List[Tuple[int, int]]:
        """返回蛇身占据的所有坐标（含蛇头）"""
        return [s.as_tuple() for s in self.segments]

    @property
    def body_positions(self) -> List[Tuple[int, int]]:
        """返回蛇身占据的坐标（不含蛇头，用于碰撞检测）"""
        return [s.as_tuple() for s in self.segments[1:]]

    @property
    def length(self) -> int:
        return len(self.segments)

    def reset(self, start_x: int = 10, start_y: int = 10, length: int = 3) -> Result:
        """重置蛇到初始状态"""
        self.direction = Direction.RIGHT
        self.grow_pending = 0
        self._init_segments(start_x, start_y, length)
        return Result.success(message="蛇已重置")
