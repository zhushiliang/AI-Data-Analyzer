"""Multi-agent analysis workflow engine."""
from typing import AsyncGenerator


class AnalysisEngine:
    def __init__(self, agents: dict):
        self.agents = agents

    async def analyze(self, data_summary: str, preview: str, question: str) -> AsyncGenerator[dict, None]:
        yield {"type": "start", "data": {"question": question}}

        yield {"type": "step_start", "data": {"agent_id": "cleaner", "agent_name": "Data Cleaner"}}
        cleaner = self.agents.get("cleaner")
        if cleaner:
            full_clean = ""
            async for chunk in cleaner.run_stream(data_summary, {"preview": preview}):
                full_clean += chunk
                yield {"type": "step_chunk", "data": {"agent_id": "cleaner", "chunk": chunk}}
            yield {"type": "step_complete", "data": {"agent_id": "cleaner", "result": full_clean}}

        yield {"type": "step_start", "data": {"agent_id": "analyzer", "agent_name": "Analyzer"}}
        analyzer = self.agents.get("analyzer")
        full_analysis = ""
        if analyzer:
            async for chunk in analyzer.run_stream(question, {"data_summary": data_summary, "preview": preview, "clean_report": full_clean}):
                full_analysis += chunk
                yield {"type": "step_chunk", "data": {"agent_id": "analyzer", "chunk": chunk}}
            yield {"type": "step_complete", "data": {"agent_id": "analyzer", "result": full_analysis}}

        yield {"type": "step_start", "data": {"agent_id": "visualizer", "agent_name": "Visualizer"}}
        visualizer = self.agents.get("visualizer")
        full_viz = ""
        if visualizer:
            async for chunk in visualizer.run_stream(full_analysis, {"data_summary": data_summary}):
                full_viz += chunk
                yield {"type": "step_chunk", "data": {"agent_id": "visualizer", "chunk": chunk}}
            yield {"type": "step_complete", "data": {"agent_id": "visualizer", "result": full_viz}}

        yield {"type": "step_start", "data": {"agent_id": "reporter", "agent_name": "Reporter"}}
        reporter = self.agents.get("reporter")
        full_report = ""
        if reporter:
            async for chunk in reporter.run_stream(question, {"analysis": full_analysis, "visualizations": full_viz}):
                full_report += chunk
                yield {"type": "step_chunk", "data": {"agent_id": "reporter", "chunk": chunk}}
            yield {"type": "step_complete", "data": {"agent_id": "reporter", "result": full_report}}

        yield {"type": "done", "data": {"report": full_report, "analysis": full_analysis, "visualizations": full_viz}}
