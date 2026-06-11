"""游戏状态机 - 管理游戏生命周期"""
from enum import Enum
from typing import Optional
from ..common import Result


class GamePhase(Enum):
    """游戏阶段枚举"""
    IDLE = "idle"
    PLAYING = "playing"
    PAUSED = "paused"
    GAMEOVER = "gameover"


# 合法状态转换表
VALID_TRANSITIONS = {
    GamePhase.IDLE: {GamePhase.PLAYING},
    GamePhase.PLAYING: {GamePhase.PAUSED, GamePhase.GAMEOVER},
    GamePhase.PAUSED: {GamePhase.PLAYING, GamePhase.GAMEOVER},
    GamePhase.GAMEOVER: {GamePhase.IDLE},
}


class GameStateMachine:
    """游戏状态机

    Attributes:
        current: 当前游戏阶段
    """

    def __init__(self):
        self.current: GamePhase = GamePhase.IDLE

    def transition(self, target: GamePhase) -> Result:
        """尝试状态转换

        Args:
            target: 目标状态

        Returns:
            Result: 成功/失败
        """
        allowed = VALID_TRANSITIONS.get(self.current, set())
        if target not in allowed:
            return Result.fail(
                code=3001,
                message=f"不允许从 {self.current.value} 转换到 {target.value}",
            )
        self.current = target
        return Result.success(data=self.current)

    def can_transition(self, target: GamePhase) -> bool:
        """检测是否可转换到目标状态"""
        return target in VALID_TRANSITIONS.get(self.current, set())

    @property
    def is_playing(self) -> bool:
        return self.current == GamePhase.PLAYING

    @property
    def is_gameover(self) -> bool:
        return self.current == GamePhase.GAMEOVER

    def reset(self) -> Result:
        """重置到初始状态"""
        self.current = GamePhase.IDLE
        return Result.success(message="状态机已重置")
