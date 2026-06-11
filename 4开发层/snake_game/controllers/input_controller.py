"""输入控制器 - 键盘/触屏方向解析"""
from ..models.snake_model import Direction
from ..common import Result


# 触屏滑动最小距离阈值(px)
SWIPE_THRESHOLD = 15

# 键盘按键映射
KEY_MAP = {
    "ArrowUp": Direction.UP,
    "ArrowDown": Direction.DOWN,
    "ArrowLeft": Direction.LEFT,
    "ArrowRight": Direction.RIGHT,
    "w": Direction.UP,
    "s": Direction.DOWN,
    "a": Direction.LEFT,
    "d": Direction.RIGHT,
    "W": Direction.UP,
    "S": Direction.DOWN,
    "A": Direction.LEFT,
    "D": Direction.RIGHT,
}


class InputController:
    """输入控制器

    将键盘按键或触屏滑动转换为方向指令。
    支持反向移动阻断（评审M01）。
    """

    def __init__(self):
        self._current_direction: Direction = Direction.RIGHT
        self._direction_queue: list = []  # 方向队列，防止同帧多次转向丢失

    def process_key(self, key: str, current_dir: Direction) -> Result:
        """处理键盘输入

        Args:
            key: 按键名称 (如 "ArrowUp")
            current_dir: 蛇当前方向

        Returns:
            Result.data = Direction 或 None
        """
        direction = KEY_MAP.get(key)
        if direction is None:
            return Result.success(data=None, message="非方向键忽略")
        return self._apply_direction(direction, current_dir)

    def process_swipe(self, dx: int, dy: int, current_dir: Direction) -> Result:
        """处理触屏滑动

        Args:
            dx: 水平滑动距离(正=右, 负=左)
            dy: 垂直滑动距离(正=下, 负=上)
            current_dir: 蛇当前方向

        Returns:
            Result.data = Direction 或 None
        """
        abs_dx = abs(dx)
        abs_dy = abs(dy)
        # 滑动距离不足阈值，忽略
        if abs_dx < SWIPE_THRESHOLD and abs_dy < SWIPE_THRESHOLD:
            return Result.success(data=None, message="滑动距离不足")
        # 确定主方向
        if abs_dx >= abs_dy:
            direction = Direction.RIGHT if dx > 0 else Direction.LEFT
        else:
            direction = Direction.DOWN if dy > 0 else Direction.UP
        return self._apply_direction(direction, current_dir)

    def _apply_direction(self, new_dir: Direction, current_dir: Direction) -> Result:
        """应用方向指令，阻断反向移动"""
        if current_dir.is_opposite(new_dir):
            return Result.fail(code=4001, message="反向移动被阻断")
        self._current_direction = new_dir
        self._direction_queue.append(new_dir)
        return Result.success(data=new_dir)

    def consume_direction(self) -> Direction:
        """消费方向队列中的下一个方向"""
        if self._direction_queue:
            return self._direction_queue.pop(0)
        return self._current_direction

    def reset(self) -> Result:
        """重置输入状态"""
        self._current_direction = Direction.RIGHT
        self._direction_queue.clear()
        return Result.success(message="输入控制器已重置")
