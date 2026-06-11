"""UI面板 - 分数与操作按钮的数据模型"""
from dataclasses import dataclass
from typing import Optional
from ..common import Result


@dataclass
class UIPanelData:
    """UI面板数据"""
    score: int = 0
    high_score: int = 0
    phase_text: str = ""
    show_start: bool = True
    show_pause: bool = True
    show_restart: bool = False


class UIPanel:
    """UI面板控制器"""

    def build(self, score: int, high_score: int, phase_name: str) -> Result:
        """构建UI面板数据

        Args:
            score: 当前分数
            high_score: 最高分
            phase_name: 游戏阶段名称

        Returns:
            Result.data = UIPanelData
        """
        phase_text = {
            "idle": "按 空格键 开始游戏",
            "playing": "",
            "paused": "已暂停 - 空格继续",
            "gameover": f"游戏结束! 得分: {score}",
        }.get(phase_name, "")

        data = UIPanelData(
            score=score,
            high_score=high_score,
            phase_text=phase_text,
            show_start=phase_name in ("idle", "gameover"),
            show_pause=phase_name in ("playing", "paused"),
            show_restart=phase_name in ("gameover", "paused"),
        )
        return Result.success(data=data)
