"""计分管理器 - 当前分数与最高分"""
from ..common import Result


class ScoreManager:
    """计分管理器

    Attributes:
        score: 当前分数
        high_score: 历史最高分
    """

    def __init__(self, high_score: int = 0):
        self.score: int = 0
        self.high_score: int = high_score

    def update(self, delta: int = 1) -> Result:
        """更新分数

        Args:
            delta: 增量

        Returns:
            Result.data = {"score": int, "high_score": int, "new_record": bool}
        """
        self.score += delta
        new_record = False
        if self.score > self.high_score:
            self.high_score = self.score
            new_record = True
        return Result.success(data={
            "score": self.score,
            "high_score": self.high_score,
            "new_record": new_record,
        })

    def reset(self) -> Result:
        """重置当前分数（保留最高分）"""
        self.score = 0
        return Result.success(message="分数已重置")

    def set_high_score(self, value: int) -> Result:
        """设置最高分（从持久层恢复时使用）"""
        self.high_score = value
        return Result.success(data=self.high_score)
