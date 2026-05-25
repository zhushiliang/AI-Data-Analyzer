"""Data Analyzer Agent - performs statistical analysis."""
from .base import BaseAgent


class DataAnalyzer(BaseAgent):
    agent_id = "analyzer"
    name = "Analyzer"
    icon = "📊"

    def system_prompt(self) -> str:
        return """你是数据分析专家，对数据进行深度统计分析。

分析维度：
1. 描述性统计（均值、中位数、标准差）
2. 分布分析
3. 相关性分析
4. 趋势分析
5. 关键洞察提取

输出格式：
- 统计摘要
- 关键发现
- 数据洞察"""

    def _build_prompt(self, task: str, context: dict) -> str:
        return f"分析任务：{task}\n\n数据概览：\n{context.get('data_summary', '')}\n\n数据预览：\n{context.get('preview', '')}"
