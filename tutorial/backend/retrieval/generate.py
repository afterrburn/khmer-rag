"""LLM generation — multi-provider support (Gemini, Anthropic, OpenAI).

Educational note: This module calls the LLM API directly using the official
SDKs, with no framework abstraction. You can see exactly how the prompt is
sent and how the response is extracted.
"""

from config import settings

from retrieval.prompts import build_qa_prompt


def generate_answer(context: str, question: str) -> str:
    """Build the QA prompt and call the configured LLM provider."""
    prompt = build_qa_prompt(context, question)
    provider = settings.LLM_PROVIDER.lower()

    if provider == "gemini":
        return _call_gemini(prompt)
    elif provider == "anthropic":
        return _call_anthropic(prompt)
    elif provider == "openai":
        return _call_openai(prompt)
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")


def _call_gemini(prompt: str) -> str:
    from google import genai

    client = genai.Client(api_key=settings.GOOGLE_API_KEY)
    response = client.models.generate_content(
        model=settings.LLM_MODEL,
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            temperature=settings.LLM_TEMPERATURE,
        ),
    )
    return response.text


def _call_anthropic(prompt: str) -> str:
    import anthropic

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    response = client.messages.create(
        model=settings.LLM_MODEL,
        max_tokens=2048,
        temperature=settings.LLM_TEMPERATURE,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def _call_openai(prompt: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content
