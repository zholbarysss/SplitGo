from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field
)


class ChatMessage(BaseModel):

    role: Literal["user", "assistant"]

    content: str = Field(
        min_length=1,
        max_length=4000
    )


class AIChatRequest(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(
        min_length=1,
        max_length=4000
    )

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=20
    )

    language: Literal["en", "ru", "kk"] = "en"

    include_financial_context: bool = False


class AIChatResponse(BaseModel):

    answer: str

    suggestions: list[str] = Field(
        default_factory=list
    )

    used_financial_context: bool

    provider: str

    model: str


class FinancialInsight(BaseModel):

    type: Literal[
        "warning", "success", "info", "suggestion"
    ]

    title: str

    description: str

    priority: Literal[
        "low", "medium", "high"
    ]


class AIInsightsResponse(BaseModel):

    summary: str

    insights: list[FinancialInsight]

    recommendations: list[str]

    provider: str