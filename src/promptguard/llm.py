"""Provider-agnostic chat client: OpenAI, Azure OpenAI, Anthropic, AWS Bedrock, and a deterministic mock.

Select with env vars:
  PROMPTGUARD_PROVIDER = mock | openai | azure | anthropic | bedrock   (default: mock)
  PROMPTGUARD_MODEL    = optional model/deployment override (else the prompt's declared model)
Provider credentials use each SDK's standard env vars (OPENAI_API_KEY, AZURE_OPENAI_API_KEY +
AZURE_OPENAI_ENDPOINT, ANTHROPIC_API_KEY, AWS credentials + AWS_REGION).
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Protocol

Messages = list[dict[str, str]]

DEFAULT_MODELS = {
    "openai": "gpt-4o-mini",
    "azure": "gpt-4o-mini",
    "anthropic": "claude-haiku-5-5",
    "bedrock": "anthropic.claude-haiku-5-5-v1:0",
    "mock": "mock-1",
}


@dataclass
class LLMResponse:
    text: str
    input_tokens: int
    output_tokens: int
    latency_s: float
    model: str
    provider: str


class Provider(Protocol):
    name: str

    def chat(self, messages: Messages, model: str, temperature: float, task: str | None) -> tuple[str, int, int]: ...


def approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class OpenAIProvider:
    name = "openai"

    def __init__(self, azure: bool = False) -> None:
        import openai  # lazy import: optional dependency

        if azure:
            self.name = "azure"
            self.client = openai.AzureOpenAI(
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"),
                azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            )
        else:
            self.client = openai.OpenAI()

    def chat(self, messages: Messages, model: str, temperature: float, task: str | None) -> tuple[str, int, int]:
        r = self.client.chat.completions.create(model=model, messages=messages, temperature=temperature)
        u = r.usage
        return r.choices[0].message.content or "", u.prompt_tokens, u.completion_tokens


class AnthropicProvider:
    name = "anthropic"

    def __init__(self) -> None:
        import anthropic

        self.client = anthropic.Anthropic()

    def chat(self, messages: Messages, model: str, temperature: float, task: str | None) -> tuple[str, int, int]:
        system = "\n".join(m["content"] for m in messages if m["role"] == "system")
        convo = [m for m in messages if m["role"] != "system"]
        r = self.client.messages.create(
            model=model, system=system, messages=convo, max_tokens=1024, temperature=temperature
        )
        text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        return text, r.usage.input_tokens, r.usage.output_tokens


class BedrockProvider:
    name = "bedrock"

    def __init__(self) -> None:
        import boto3

        self.client = boto3.client("bedrock-runtime", region_name=os.getenv("AWS_REGION", "us-east-1"))

    def chat(self, messages: Messages, model: str, temperature: float, task: str | None) -> tuple[str, int, int]:
        system = [{"text": m["content"]} for m in messages if m["role"] == "system"]
        convo = [{"role": m["role"], "content": [{"text": m["content"]}]} for m in messages if m["role"] != "system"]
        r = self.client.converse(
            modelId=model,
            system=system,
            messages=convo,
            inferenceConfig={"temperature": temperature, "maxTokens": 1024},
        )
        text = "".join(c.get("text", "") for c in r["output"]["message"]["content"])
        return text, r["usage"]["inputTokens"], r["usage"]["outputTokens"]


class LLMClient:
    def __init__(self, provider: Provider, model_override: str | None = None) -> None:
        self.provider = provider
        self.model_override = model_override

    @classmethod
    def from_env(cls, provider: str | None = None) -> LLMClient:
        name = (provider or os.getenv("PROMPTGUARD_PROVIDER", "mock")).lower()
        if name == "mock":
            from promptguard.mock import MockProvider

            p: Provider = MockProvider()
        elif name == "openai":
            p = OpenAIProvider()
        elif name == "azure":
            p = OpenAIProvider(azure=True)
        elif name == "anthropic":
            p = AnthropicProvider()
        elif name == "bedrock":
            p = BedrockProvider()
        else:
            raise ValueError(f"unknown provider {name!r}")
        override = os.getenv("PROMPTGUARD_MODEL") or (None if name in ("openai", "azure") else DEFAULT_MODELS[name])
        return cls(p, override)

    @property
    def provider_name(self) -> str:
        return self.provider.name

    def complete(
        self, messages: Messages, model: str = "", temperature: float = 0.0, task: str | None = None
    ) -> LLMResponse:
        """``task`` is a hint used only by the mock provider to pick its simulated behaviour."""
        model = self.model_override or model or DEFAULT_MODELS[self.provider.name]
        t0 = time.perf_counter()
        text, tin, tout = self.provider.chat(messages, model, temperature, task)
        return LLMResponse(text, tin, tout, time.perf_counter() - t0, model, self.provider.name)
