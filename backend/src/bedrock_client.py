"""
Thin wrapper around Amazon Bedrock's Converse API for calling Claude.

Keeping this in its own module means every other part of the pipeline
(repurposing, style-matching, calendar generation) can call `invoke_claude()`
without knowing anything about Bedrock's request/response shape. If we ever
swap to the direct Anthropic API, this is the only file that changes.
"""

import os
import boto3
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-sonnet-4-5-20250929-v1:0")

_client = None


def get_client():
    """Lazily create a single boto3 bedrock-runtime client (reused across calls)."""
    global _client
    if _client is None:
        _client = boto3.client("bedrock-runtime", region_name=AWS_REGION)
    return _client


def invoke_claude(
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 2000,
    temperature: float = 0.7,
) -> str:
    """
    Send a single-turn prompt to Claude via Bedrock's Converse API and
    return the plain text response.

    Raises whatever boto3 raises on failure (e.g. AccessDeniedException if
    you haven't enabled model access for this model in the Bedrock console).
    """
    client = get_client()

    response = client.converse(
        modelId=MODEL_ID,
        system=[{"text": system_prompt}],
        messages=[
            {
                "role": "user",
                "content": [{"text": user_prompt}],
            }
        ],
        inferenceConfig={
            "maxTokens": max_tokens,
            "temperature": temperature,
        },
    )

    # Converse API returns output in a consistent shape regardless of model
    return response["output"]["message"]["content"][0]["text"]
