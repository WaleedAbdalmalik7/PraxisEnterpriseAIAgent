from __future__ import annotations
from openai import OpenAI
from praxis.core.config import get_settings
from praxis.llm.base import LLMProvider, Message, LLMResponse


class OpenAICompatibleProvider(LLMProvider):
    def __init__(self)->None:
        settings =get_settings()
        self.client =OpenAI(
            api_key=settings.llm_api_key.get_secret_value(),
            base_url=settings.llm_base_url,
            timeout=settings.llm_request_timeout,
            )
        self.default_model =settings.llm_model
        self.default_temperature =settings.llm_temperature
        self.default_max_tokens =settings.llm_max_tokens


    def chat(
            self,
            messages:list[Message],
            temperature: float | None = None,
            model:str | None = None,

    )-> LLMResponse:
        response = self.client.chat.completions.create(
            model=model or self.default_model,
            messages=[
                {
                    "role":m.role,
                    "content":m.content,

                }for m in messages
            ],
            temperature=temperature if temperature is not None else self.default_temperature,
            max_tokens=self.default_max_tokens,

        )
        choice = response.choices[0]
        return LLMResponse(
            content=choice.message.content or "",
            model=response.model,
            usage={
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            },
            raw_response=response.model_dump(),
        )