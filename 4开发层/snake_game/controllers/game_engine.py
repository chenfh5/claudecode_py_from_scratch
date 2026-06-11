"""游戏引擎 - 主循环、帧率控制、模块协调"""
import time
from dataclasses import dataclass
from typing import Optional, List, Tuple
from ..common import Result
from ..models.grid_map import GridMap
from ..models.snake_model import SnakeModel, Direction
from ..models.food_system import FoodSystem
from .game_state import GameStateMachine, GamePhase
from .input_controller import InputController
from .score_manager import ScoreManager
from ..storage.storage_adapter import StorageAdapter


@dataclass
class FrameData:
    """一帧的完整游戏数据，供渲染层消费"""
    snake_segments: List[Tuple[int, int]]
    food_position: Optional[Tuple[int, int]]
    score: int
    high_score: int
    phase: GamePhase
    speed_ms: int


class GameEngine:
    """游戏引擎

    协调所有模块，驱动游戏主循环。
    核心原则：原始数据不可篡改、所有操作可追溯、单条记录处理<10ms。
    """

    # 速度配置：初始间隔(ms)，加速步长，最小间隔
    INITIAL_SPEED_MS = 150
    SPEED_STEP_MS = 10
    MIN_SPEED_MS = 60
    SPEED_UP_EVERY = 5  # 每吃5个食物加速一次

    def __init__(self, grid_width: int = 20, grid_height: int = 20):
        # 模型层
        self.grid = GridMap(width=grid_width, height=grid_height)
        self.snake = SnakeModel(
            start_x=grid_width // 2,
            start_y=grid_height // 2,
        )
        self.food = FoodSystem(grid=self.grid)

        # 控制层
        self.state_machine = GameStateMachine()
        self.input_ctrl = InputController()
        self.score_mgr = ScoreManager()

        # 持久层
        self.storage = StorageAdapter()
        self._load_high_score()

        # 帧率控制
        self._speed_ms: int = self.INITIAL_SPEED_MS
        self._last_tick: float = 0.0
        self._foods_eaten: int = 0

        # 操作日志（可追溯）
        self._action_log: List[str] = []

    def start(self) -> Result:
        """开始游戏"""
        result = self.state_machine.transition(GamePhase.PLAYING)
        if result.ok:
            self._ensure_food()
            self._last_tick = time.monotonic()
            self._log("game_start")
        return result

    def pause(self) -> Result:
        """暂停游戏"""
        result = self.state_machine.transition(GamePhase.PAUSED)
        if result.ok:
            self._log("game_pause")
        return result

    def resume(self) -> Result:
        """继续游戏"""
        result = self.state_machine.transition(GamePhase.PLAYING)
        if result.ok:
            self._last_tick = time.monotonic()
            self._log("game_resume")
        return result

    def restart(self) -> Result:
        """重新开始"""
        self.snake.reset(
            start_x=self.grid.width // 2,
            start_y=self.grid.height // 2,
        )
        self.food.reset()
        self.score_mgr.reset()
        self.input_ctrl.reset()
        self._speed_ms = self.INITIAL_SPEED_MS
        self._foods_eaten = 0
        self._action_log.clear()
        self.state_machine.reset()
        self.state_machine.transition(GamePhase.PLAYING)
        self._ensure_food()
        self._last_tick = time.monotonic()
        self._log("game_restart")
        return Result.success(message="游戏已重新开始")

    def handle_input(self, key: str = None, swipe_dx: int = 0, swipe_dy: int = 0) -> Result:
        """处理输入

        Args:
            key: 键盘按键名
            swipe_dx/swipe_dy: 触屏滑动偏移
        """
        if not self.state_machine.is_playing:
            return Result.fail(code=5001, message="游戏未运行，忽略输入")
        if key:
            return self.input_ctrl.process_key(key, self.snake.direction)
        if swipe_dx != 0 or swipe_dy != 0:
            return self.input_ctrl.process_swipe(
                swipe_dx, swipe_dy, self.snake.direction,
            )
        return Result.success(data=None)

    def tick(self) -> Result:
        """游戏主循环一步

        应由外部定时器以固定频率调用。
        根据速度间隔决定是否推进游戏逻辑。

        Returns:
            Result.data = FrameData (如果推进了) 或 None (未到间隔)
        """
        if not self.state_machine.is_playing:
            return Result.success(data=None)

        now = time.monotonic()
        elapsed_ms = (now - self._last_tick) * 1000
        if elapsed_ms < self._speed_ms:
            return Result.success(data=None)

        self._last_tick = now
        return self._step()

    def _step(self) -> Result:
        """执行一步游戏逻辑"""
        # 1. 消费输入方向
        new_dir = self.input_ctrl.consume_direction()
        self.snake.set_direction(new_dir)

        # 2. 计算蛇头下一步位置
        nx, ny = self.snake.next_head_position()

        # 3. 碰撞检测
        body = self.snake.body_positions
        collision = self.grid.check_collision(nx, ny, body)
        if collision.data["collided"]:
            self._game_over()
            return Result.success(data=self.get_frame_data())

        # 4. 移动蛇
        self.snake.move()

        # 5. 检测是否吃到食物
        if self.food.is_eaten(nx, ny):
            self.snake.grow()
            score_result = self.score_mgr.update(delta=1)
            self._foods_eaten += 1
            self._check_speed_up()
            # 破纪录时保存
            if score_result.data.get("new_record"):
                self.storage.save_high_score(self.score_mgr.high_score)
            self._ensure_food()
            self._log(f"eat_food@({nx},{ny})")
        else:
            self._log(f"move@({nx},{ny})")

        return Result.success(data=self.get_frame_data())

    def _game_over(self):
        """游戏结束处理"""
        self.state_machine.transition(GamePhase.GAMEOVER)
        if self.score_mgr.score > self.score_mgr.high_score:
            self.score_mgr.high_score = self.score_mgr.score
            self.storage.save_high_score(self.score_mgr.high_score)
        self._log("game_over")

    def _ensure_food(self):
        """确保场上有食物"""
        if self.food.current is None:
            occupied = self.snake.occupied_positions
            self.food.spawn(occupied)

    def _check_speed_up(self):
        """检查是否需要加速"""
        if (self._foods_eaten % self.SPEED_UP_EVERY == 0
                and self._speed_ms > self.MIN_SPEED_MS):
            self._speed_ms = max(
                self._speed_ms - self.SPEED_STEP_MS,
                self.MIN_SPEED_MS,
            )

    def _load_high_score(self):
        """从持久层加载最高分"""
        result = self.storage.load_high_score()
        if result.ok and result.data is not None:
            self.score_mgr.set_high_score(result.data)

    def get_frame_data(self) -> FrameData:
        """获取当前帧数据，供渲染层使用"""
        return FrameData(
            snake_segments=self.snake.occupied_positions,
            food_position=self.food.position,
            score=self.score_mgr.score,
            high_score=self.score_mgr.high_score,
            phase=self.state_machine.current,
            speed_ms=self._speed_ms,
        )

    def _log(self, action: str):
        """操作日志（可追溯）"""
        timestamp = time.monotonic()
        self._action_log.append(f"{timestamp:.6f}|{action}")

    @property
    def action_log(self) -> List[str]:
        """获取操作日志（只读）"""
        return list(self._action_log)

    @property
    def speed_ms(self) -> int:
        return self._speed_ms

    @property
    def phase(self) -> GamePhase:
        return self.state_machine.current
