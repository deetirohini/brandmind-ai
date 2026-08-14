"""
Embeddings wrapper — converts text into vectors using Amazon Titan Text
Embeddings via Bedrock. Kept separate from bedrock_client.py because
embedding calls use Bedrock's `invoke_model` API (not `converse`), and have
a different request/response shape.
"""

import json
import os

from bedrock_client import get_client

EMBEDDING_MODEL_ID = os.getenv("BEDROCK_EMBEDDING_MODEL_ID", "amazon.titan-embed-text-v2:0")


def embed_text(text: str) -> list[float]:
    """Return a Titan embedding vector (list of floats) for the given text."""
    client = get_client()

    response = client.invoke_model(
        modelId=EMBEDDING_MODEL_ID,
        body=json.dumps({"inputText": text}),
        contentType="application/json",
        accept="application/json",
    )

    payload = json.loads(response["body"].read())
    return payload["embedding"]
