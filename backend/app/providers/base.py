"""Abstract AI Provider interfaces with resilience and fallback support."""

from __future__ import annotations

import asyncio
import logging
import time
from abc import ABC, abstractmethod
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel

logger = logging.getLogger(__name__)

T_Input = TypeVar("T_Input", bound=BaseModel)
T_Output = TypeVar("T_Output", bound=BaseModel)


class ProviderInput(BaseModel):
    data: Any
    config: Optional[dict[str, Any]] = None


class ProviderOutput(BaseModel):
    result: Any
    confidence: float = 1.0
    provider: str
    model: str
    latency_ms: float = 0.0
    tokens_used: Optional[int] = None
    cost_usd: Optional[float] = None
    fallback_used: bool = False


class BaseProvider(ABC, Generic[T_Input, T_Output]):
    """Abstract Base Class for all AI providers."""

    def __init__(
        self,
        provider_name: str,
        model_name: str,
        timeout_s: float = 120.0,
        max_retries: int = 3,
        backoff_base: float = 2.0,
        fallback_provider: Optional[BaseProvider[T_Input, T_Output]] = None,
    ):
        self.provider_name = provider_name
        self.model_name = model_name
        self.timeout_s = timeout_s
        self.max_retries = max_retries
        self.backoff_base = backoff_base
        self.fallback_provider = fallback_provider

    @abstractmethod
    async def invoke(self, input_data: T_Input) -> T_Output:
        """Run primary operation."""
        pass

    @abstractmethod
    def validate(self, output: Any) -> T_Output:
        """Validate raw output against schema."""
        pass

    async def invoke_with_resilience(self, input_data: T_Input) -> ProviderOutput:
        """Executes operation with timeout, retries, exponential backoff, and fallback."""
        start_time = time.time()
        last_exception: Optional[Exception] = None

        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(
                    f"[{self.provider_name}:{self.model_name}] Invoking (Attempt {attempt}/{self.max_retries})"
                )
                output = await asyncio.wait_for(
                    self.invoke(input_data), timeout=self.timeout_s
                )
                latency = (time.time() - start_time) * 1000

                return ProviderOutput(
                    result=output,
                    confidence=getattr(output, "confidence", 1.0),
                    provider=self.provider_name,
                    model=self.model_name,
                    latency_ms=latency,
                    fallback_used=False,
                )

            except (asyncio.TimeoutError, Exception) as exc:
                last_exception = exc
                logger.warning(
                    f"[{self.provider_name}:{self.model_name}] Attempt {attempt} failed: {exc}"
                )
                if attempt < self.max_retries:
                    sleep_time = self.backoff_base ** (attempt - 1)
                    await asyncio.sleep(sleep_time)

        # Fallback handling
        if self.fallback_provider:
            logger.warning(
                f"[{self.provider_name}] Primary failed after {self.max_retries} attempts. Triggering fallback provider: {self.fallback_provider.provider_name}"
            )
            fallback_res = await self.fallback_provider.invoke_with_resilience(input_data)
            fallback_res.fallback_used = True
            return fallback_res

        logger.error(f"[{self.provider_name}] All attempts failed and no fallback available.")
        raise RuntimeError(f"Provider {self.provider_name} failed: {last_exception}") from last_exception


class TranscriptionProvider(BaseProvider[ProviderInput, ProviderOutput]):
    """Audio -> Transcript Provider."""
    pass


class VisionProvider(BaseProvider[ProviderInput, ProviderOutput]):
    """Image -> Vision Entities Provider."""
    pass


class ExtractionProvider(BaseProvider[ProviderInput, ProviderOutput]):
    """Raw Evidence -> Structured Claims Provider."""
    pass


class ReasoningProvider(BaseProvider[ProviderInput, ProviderOutput]):
    """Retrieved Evidence -> Reality & Belief Graphs Provider."""
    pass


class VerificationProvider(BaseProvider[ProviderInput, ProviderOutput]):
    """Mismatch & Evidence -> Independent Verification Verdict Provider."""
    pass


class EmbeddingProvider(BaseProvider[ProviderInput, ProviderOutput]):
    """Text -> Vector Embedding Provider."""
    pass
