"""食物系统 - 随机生成与位置管理"""
from dataclasses import dataclass
from typing import Tuple, List, Optional
from ..common import Result
from .grid_map import GridMap


@dataclass
class FoodItem:
    """食物项"""
    x: int
    y: int
    value: int = 1  # 分值

    def as_tuple(self) -> Tuple[int, int]:
        return (self.x, self.y)


class FoodSystem:
    """食物管理器

    Attributes:
        grid: 关联的网格地图
        current: 当前食物
    """

    def __init__(self, grid: GridMap):
        self.grid = grid
        self.current: Optional[FoodItem] = None

    def spawn(self, occupied: List[Tuple[int, int]]) -> Result:
        """在空位生成食物

        Args:
            occupied: 已占据的坐标列表

        Returns:
            Result.data = FoodItem
        """
        pos = self.grid.random_position(occupied)
        if pos is None:
            return Result.fail(code=2001, message="无空位生成食物")
        self.current = FoodItem(x=pos[0], y=pos[1])
        return Result.success(data=self.current)

    def is_eaten(self, head_x: int, head_y: int) -> bool:
        """检测蛇头是否吃到食物"""
        if self.current is None:
            return False
        return self.current.x == head_x and self.current.y == head_y

    @property
    def position(self) -> Optional[Tuple[int, int]]:
        """当前食物位置"""
        if self.current is None:
            return None
        return self.current.as_tuple()

    def reset(self) -> Result:
        """重置食物"""
        self.current = None
        return Result.success(message="食物已重置")
