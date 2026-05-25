"""Visualizer Agent - suggests appropriate chart types."""
from .base import BaseAgent


class Visualizer(BaseAgent):
    agent_id = "visualizer"
    name = "Visualizer"
    icon = "📈"

    def system_prompt(self) -> str:
        return """你是数据可视化专家，根据分析结果推荐合适的图表类型。

输出格式：
对每个推荐的图表，返回 JSON：
{
  "charts": [
    {
      "type": "bar/line/pie/scatter/histogram",
      "title": "图表标题",
      "description": "图表说明",
      "x_label": "X轴标签",
      "y_label": "Y轴标签",
      "data_hint": "需要的数据描述"
    }
  ]
}"""

    def _build_prompt(self, task: str, context: dict) -> str:
        return f"分析结果：\n{task}\n\n数据概览：\n{context.get('data_summary', '')}"
