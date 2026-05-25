"""Reporter Agent - generates final analysis report."""
from .base import BaseAgent


class Reporter(BaseAgent):
    agent_id = "reporter"
    name = "Reporter"
    icon = "📝"

    def system_prompt(self) -> str:
        return """你是数据分析报告专家，整合所有分析结果，生成专业的数据分析报告。

输出格式：
## 数据分析报告

### 执行摘要
（一段话总结核心发现）

### 数据质量评估
（数据质量评分和关键问题）

### 关键分析结果
（列出 3-5 个最重要的发现）

### 可视化建议
（推荐的图表类型和说明）

### 结论与建议
（基于数据的业务建议）"""

    def _build_prompt(self, task: str, context: dict) -> str:
        return f"分析任务：{task}\n\n分析结果：\n{context.get('analysis', '')}\n\n可视化建议：\n{context.get('visualizations', '')}"
