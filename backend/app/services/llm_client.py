"""LLM client for AI agent interactions."""

import json
from typing import Any, Dict, Optional, Type, TypeVar

import openai
from pydantic import BaseModel

from app.core.config import get_settings

settings = get_settings()

T = TypeVar('T', bound=BaseModel)


class LLMClient:
    """Client for interacting with LLM providers."""
    
    def __init__(self):
        self.provider = settings.llm_provider
        
        if self.provider == "openai":
            self.client = openai.AsyncOpenAI(
                api_key=settings.openai_api_key,
            )
            self.model = settings.openai_model
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    async def completion(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Get text completion from LLM."""
        if self.provider == "openai":
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            return response.choices[0].message.content
        
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    async def structured_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
        temperature: float = 0.1,
        max_retries: int = 3,
    ) -> T:
        """Get structured completion that conforms to a Pydantic model."""
        
        # Add JSON schema instruction to system prompt
        schema = response_model.model_json_schema()
        enhanced_system_prompt = f"""{system_prompt}

You must respond with valid JSON that conforms to this schema:
{json.dumps(schema, indent=2)}

Respond only with the JSON object, no additional text or formatting."""
        
        for attempt in range(max_retries):
            try:
                response_text = await self.completion(
                    system_prompt=enhanced_system_prompt,
                    user_prompt=user_prompt,
                    temperature=temperature,
                )
                
                # Clean response text
                response_text = response_text.strip()
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]
                response_text = response_text.strip()
                
                # Parse JSON and validate with Pydantic
                response_data = json.loads(response_text)
                return response_model.model_validate(response_data)
            
            except (json.JSONDecodeError, ValueError) as e:
                if attempt == max_retries - 1:
                    raise ValueError(f"Failed to get valid structured response after {max_retries} attempts: {e}")
                continue
        
        raise ValueError("Failed to get structured response")