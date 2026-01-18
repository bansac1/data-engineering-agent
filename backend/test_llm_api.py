#!/usr/bin/env python3
"""Simple script to test OpenAI LLM calls from the terminal."""

import asyncio
import os

from dotenv import load_dotenv
import openai


async def main() -> None:
    """Prompt for user input and display LLM response details."""
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError("OPENAI_API_KEY is not set in the environment")

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    client = openai.AsyncOpenAI(api_key=api_key)

    user_prompt = input("Enter a prompt: ")
    print("\nSending request...\n")

    response = await client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": user_prompt}],
    )

    message = response.choices[0].message.content
    print("=== Response ===")
    print(message)

    print("\n=== Metadata ===")
    print(f"Model: {response.model}")
    if response.usage:
        print(
            f"Tokens - prompt: {response.usage.prompt_tokens}, "
            f"completion: {response.usage.completion_tokens}, "
            f"total: {response.usage.total_tokens}"
        )
    else:
        print("No usage information available")

    print("\nFull response:\n")
    print(response.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
