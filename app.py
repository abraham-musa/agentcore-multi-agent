"""Amazon Bedrock AgentCore Runtime entry point.

Local:   python app.py   -> POST http://localhost:8080/invocations  {"prompt": "..."}
Deploy:  agentcore configure --entrypoint app.py && agentcore launch
"""
from __future__ import annotations

import logging

from bedrock_agentcore.runtime import BedrockAgentCoreApp

from agents.team import build_supervisor

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("solutions-desk")

MAX_PROMPT_CHARS = 8000
app = BedrockAgentCoreApp()
_supervisor = None


def get_supervisor():
    global _supervisor
    if _supervisor is None:
        _supervisor = build_supervisor()
    return _supervisor


def parse_prompt(payload: dict) -> str:
    prompt = (payload or {}).get("prompt", "")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("payload must include a non-empty 'prompt' string")
    if len(prompt) > MAX_PROMPT_CHARS:
        raise ValueError(f"'prompt' must be at most {MAX_PROMPT_CHARS} characters")
    return prompt.strip()


@app.entrypoint
def invoke(payload: dict) -> dict:
    try:
        prompt = parse_prompt(payload)
    except ValueError as exc:
        return {"error": str(exc)}
    log.info("request received (%d chars)", len(prompt))
    result = get_supervisor()(prompt)
    return {"result": str(result)}


if __name__ == "__main__":
    app.run()
