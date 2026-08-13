"""
Lambda entrypoint for the repurposing engine.

Expects an event shaped like:
{
  "source_text": "...",
  "platforms": ["twitter", "linkedin"]
}

Returns a JSON body with the list of repurposed posts. Kept separate from
repurpose.py so the core logic stays testable/runnable outside of Lambda.
"""

import json
from dataclasses import asdict

from repurpose import repurpose


def handler(event, context):
    try:
        body = event.get("body")
        payload = json.loads(body) if isinstance(body, str) else (body or event)

        source_text = payload["source_text"]
        platforms = payload.get("platforms", ["twitter", "linkedin"])

        posts = repurpose(source_text, platforms)

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"posts": [asdict(p) for p in posts]}),
        }

    except KeyError as e:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": f"Missing required field: {e}"}),
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }
