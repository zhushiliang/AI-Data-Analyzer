"""Base agent class."""
from abc import ABC, abstractmethod
from typing import AsyncGenerator
from engine.llm import chat_completion, chat_completion_stream


class BaseAgent(ABC):
    agent_id: str = "base"
    name: str = "Base Agent"
    icon: str = "🤖"

    @abstractmethod
    def system_prompt(self) -> str:
        ...

    async def run(self, task: str, context: dict | None = None) -> str:
        context = context or {}
        messages = [{"role": "user", "content": self._build_prompt(task, context)}]
        return await chat_completion(self.system_prompt(), messages)

    async def run_stream(self, task: str, context: dict | None = None) -> AsyncGenerator[str, None]:
        context = context or {}
        messages = [{"role": "user", "content": self._build_prompt(task, context)}]
        async for chunk in chat_completion_stream(self.system_prompt(), messages):
            yield chunk

    def _build_prompt(self, task: str, context: dict) -> str:
        return task
