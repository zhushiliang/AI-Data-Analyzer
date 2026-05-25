"""Data Cleaner Agent - identifies data quality issues."""
from .base import BaseAgent


class DataCleaner(BaseAgent):
    agent_id = "cleaner"
    name = "Data Cleaner"
    icon = "🧹"

    def system_prompt(self) -> str:
        return """你是数据清洗专家，分析数据质量并提供清洗建议。

分析维度：
1. 缺失值情况
2. 数据类型一致性
3. 重复数据
4. 异常值检测
5. 数据格式问题

输出格式：
- 数据质量评分（0-100）
- 各维度分析结果
- 清洗建议"""

    def _build_prompt(self, task: str, context: dict) -> str:
        return f"数据概览：\n{task}\n\n数据预览：\n{context.get('preview', '')}"
