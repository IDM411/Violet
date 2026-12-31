"""Replaceable inference, delegation, and tool interfaces."""
from dataclasses import dataclass, fields
from typing import Protocol, Callable, TypeVar, Generic
from .policy import PolicyDenied

@dataclass(frozen=True)
class DevelopmentRequest:
    description: str
    scenario: str = "success"

@dataclass(frozen=True)
class AgentResult:
    outcome: str
    evidence: str

@dataclass(frozen=True)
class SummaryRequest:
    outcome: str
    evidence: str

@dataclass(frozen=True)
class SummaryResult:
    summary: str

class AIProvider(Protocol):
    def summarize(self, request: SummaryRequest) -> SummaryResult: ...

class CodingAgent(Protocol):
    def execute(self, request: DevelopmentRequest, checkpoint: Callable[[str], None]) -> AgentResult: ...

class MockAI:
    def summarize(self, request: SummaryRequest) -> SummaryResult:
        return SummaryResult(f"Simulated task: {request.outcome}. Evidence: {request.evidence}"[:4096])

class SimulatedAgent:
    def execute(self, request: DevelopmentRequest, checkpoint: Callable[[str], None]) -> AgentResult:
        import time
        checkpoint("accepted")
        checkpoint("planning")
        if request.scenario == "failure":
            raise RuntimeError("simulated failure")
        if request.scenario == "slow":
            for _ in range(200):
                checkpoint("working")
                time.sleep(0.01)
        checkpoint("validating simulated result")
        return AgentResult("completed", "Simulation only: plan and validation checkpoints recorded; no files changed.")

T = TypeVar("T")
U = TypeVar("U")

def validate(schema, payload):
    if type(payload) is not dict:
        raise ValueError("Expected an object")
    expected = {f.name for f in fields(schema)}
    if set(payload) != expected:
        raise ValueError("Unexpected or missing fields")
    for name, value in payload.items():
        if type(value) is not str or not value or len(value) > 4096:
            raise ValueError(f"Invalid string field: {name}")
    if schema is DevelopmentRequest and payload["scenario"] not in {"success", "failure", "slow"}:
        raise ValueError("Unknown simulation scenario")
    return schema(**payload)

@dataclass(frozen=True)
class Tool(Generic[T, U]):
    name: str
    input_schema: type[T]
    output_schema: type[U]
    handler: Callable[[T, Callable[[str], None]], U]

class Registry:
    def __init__(self, tools: list[Tool]):
        self._tools = {tool.name: tool for tool in tools}
        if len(self._tools) != len(tools):
            raise ValueError("Duplicate tool name")

    def invoke(self, name, payload, authorize, checkpoint):
        from dataclasses import asdict
        authorize(name)
        if name not in self._tools:
            raise PolicyDenied("Unknown tool")
        tool = self._tools[name]
        request = validate(tool.input_schema, payload)
        checkpoint("tool:" + name)
        output = tool.handler(request, checkpoint)
        if type(output) is not tool.output_schema:
            raise ValueError("Wrong output type")
        result = asdict(output)
        validate(tool.output_schema, result)
        checkpoint("completed:" + name)
        return result
