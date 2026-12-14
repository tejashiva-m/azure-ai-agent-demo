"""Pydantic schemas for the API."""
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Question to answer")
    top_k: int = Field(3, ge=1, le=10, description="Passages to retrieve")


class Passage(BaseModel):
    id: int
    text: str
    score: float


class AskResponse(BaseModel):
    question: str
    answer: str
    passages: list[Passage]


class AgentRunRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Question for the agent")


class AgentStep(BaseModel):
    step: str
    tool: str | None = None
    input: object
    output: object


class AgentRunResponse(BaseModel):
    question: str
    steps: list[AgentStep]
    answer: str
    sources: list[int]


class ToolInfo(BaseModel):
    name: str
    description: str
    parameters: dict[str, str]


class HealthResponse(BaseModel):
    status: str
    documents: int
    tools: int
    retrieval: str
