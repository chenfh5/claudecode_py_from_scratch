"""网格地图模块 - 坐标系统与碰撞检测"""
from dataclasses import dataclass
from ..common import Result


@dataclass
class GridMap:
    """网格地图

    Attributes:
        width: 列数
        height: 行数
        cell_size: 单元格像素尺寸
    """
    width: int = 20
    height: int = 20
    cell_size: int = 20

    def is_in_bounds(self, x: int, y: int) -> bool:
        """检测坐标是否在网格范围内"""
        return 0 <= x < self.width and 0 <= y < self.height

    def check_collision(self, x: int, y: int, occupied: list = None) -> Result:
        """碰撞检测：撞墙或撞身

        Args:
            x: 目标x坐标
            y: 目标y坐标
            occupied: 已占据的坐标列表 [(x,y), ...]

        Returns:
            Result.data = {"wall_hit": bool, "body_hit": bool, "collided": bool}
        """
        wall_hit = not self.is_in_bounds(x, y)
        body_hit = False
        if occupied:
            body_hit = (x, y) in occupied
        collided = wall_hit or body_hit
        return Result.success(data={
            "wall_hit": wall_hit,
            "body_hit": body_hit,
            "collided": collided,
        })

    def random_position(self, occupied: list = None) -> tuple:
        """在空位中随机选一个坐标

        Args:
            occupied: 已占据的坐标集合

        Returns:
            (x, y) 空位坐标
        """
        import random
        occupied_set = set(occupied) if occupied else set()
        candidates = [
            (x, y)
            for x in range(self.width)
            for y in range(self.height)
            if (x, y) not in occupied_set
        ]
        if not candidates:
            return None
        return random.choice(candidates)
