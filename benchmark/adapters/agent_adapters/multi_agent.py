"""
RAGBench-X: Track B Agent Adapter Wrapper
Exposes BaseAdapter interface for multi-step agent research workflows.
"""

from __future__ import annotations
from benchmark.adapters.base import BaseAdapter
from benchmark.agentic.tools.shared_tools import SharedAgentTools
from benchmark.agentic.workflows.langgraph_agent import LangGraphResearchAgent
from benchmark.core.contracts.request import BenchmarkRequest
from benchmark.core.contracts.response import BenchmarkResponse
from benchmark.core.retrieval.retriever import SharedRetriever
from benchmark.serving.clients.base import BaseInferenceClient


class AgenticRAGAdapter(BaseAdapter):
    """Track B adapter evaluating multi-step agentic workflows."""

    def __init__(self, retriever: SharedRetriever, inference_client: BaseInferenceClient, framework_type: str = "langgraph_agent"):
        super().__init__(retriever=retriever, inference_client=inference_client)
        self._framework_type = framework_type
        self.tools = SharedAgentTools(retriever=retriever)
        self.agent = LangGraphResearchAgent(tools=self.tools, inference_client=inference_client)

    @property
    def framework_name(self) -> str:
        return self._framework_type

    async def run(self, request: BenchmarkRequest) -> BenchmarkResponse:
        return await self.agent.execute(request)
