"""
Pydantic models for request and response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    session_id: str = Field(
        description="Session identifier for maintaining conversation context",
        example="session-123"
    )
    message: str = Field(
        description="User's message/question",
        example="How many assets do I have?"
    )
    context: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional context information"
    )


class TokenUsage(BaseModel):
    """Token usage information from LLM"""
    prompt_tokens: int = Field(
        description="Number of tokens in the prompt",
        example=150
    )
    completion_tokens: int = Field(
        description="Number of tokens in the completion",
        example=50
    )
    total_tokens: int = Field(
        description="Total tokens used",
        example=200
    )


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    natural_language_answer: str = Field(
        description="Natural language answer to the user's question",
        example="You have 25 active assets."
    )
    sql_query: Optional[str] = Field(
        default=None,
        description="SQL query that was executed",
        example="SELECT COUNT(*) AS AssetCount FROM Assets WHERE Status <> 'Disposed';"
    )
    token_usage: TokenUsage = Field(
        description="Token usage information"
    )
    latency_ms: float = Field(
        description="Request latency in milliseconds",
        example=1250.5
    )
    provider: str = Field(
        description="LLM provider used (openai or azure)",
        example="openai"
    )
    model: str = Field(
        description="Model name used",
        example="gpt-4"
    )
    status: str = Field(
        description="Response status (ok or error)",
        example="ok"
    )
