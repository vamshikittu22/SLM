"""Pydantic models for the Local SLM API."""

from pydantic import BaseModel, Field
from typing import Optional


class GenerateRequest(BaseModel):
    """Request body for text generation."""
    prompt: str = Field(..., description="The prompt to send to the model")
    model: str = Field(default="qwen2.5-coder:3b", description="The model to use")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(default=None, description="Maximum tokens to generate")
    stream: bool = Field(default=False, description="Whether to stream the response")


class GenerateResponse(BaseModel):
    """Response body for text generation."""
    model: str
    prompt: str
    response: str
    total_duration_ms: float
    tokens_generated: int
    tokens_per_second: float


class StructuredRequest(BaseModel):
    """Request body for structured (JSON) generation."""
    prompt: str = Field(..., description="The prompt to send to the model")
    model: str = Field(default="qwen2.5-coder:3b", description="The model to use")
    format: str = Field(default="json", description="Output format (json)")


class StructuredResponse(BaseModel):
    """Response body for structured generation."""
    model: str
    prompt: str
    response: dict | str
    total_duration_ms: float


class HealthResponse(BaseModel):
    """Response body for health check."""
    status: str
    ollama_connected: bool
    ollama_url: str
    models_available: list[str]


class ModelInfo(BaseModel):
    """Information about an available model."""
    name: str
    size: Optional[int | str] = None
    modified_at: Optional[str] = None


class ModelsResponse(BaseModel):
    """Response body for listing models."""
    models: list[ModelInfo]
