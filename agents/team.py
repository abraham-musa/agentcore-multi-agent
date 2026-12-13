"""Supervisor + specialists, using the "agents as tools" pattern.

The supervisor never answers technical questions from its own knowledge. It delegates
to specialists exposed as tools, then merges their outputs into one response.
"""
from __future__ import annotations

import os
from collections.abc import Callable
from dataclasses import dataclass, field

from strands import Agent, tool
from strands.models import BedrockModel

from .tools import control_checklist, monthly_cost

DEFAULT_MODEL_ID = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
ModelFactory = Callable[[], object]


def bedrock_model_factory() -> ModelFactory:
    model_id = os.environ.get("MODEL_ID", DEFAULT_MODEL_ID)
    region = os.environ.get("AWS_REGION", os.environ.get("AWS_DEFAULT_REGION", "us-east-1"))
    return lambda: BedrockModel(model_id=model_id, region_name=region, temperature=0.2)


@dataclass(frozen=True)
class Specialist:
    tool_name: str
    description: str
    system_prompt: str
    tools: list = field(default_factory=list)


SPECIALISTS: tuple[Specialist, ...] = (
    Specialist(
        tool_name="ask_architect",
        description="Ask the AWS solutions architect to design or critique an architecture. "
        "Send the full requirements as the request.",
        system_prompt=(
            "You are a senior AWS solutions architect. Produce a concise design: components, "
            "data flow, key AWS services with one-line justifications, and the top 3 risks. "
            "Prefer managed and serverless services. Use Markdown with a component table."
        ),
    ),
    Specialist(
        tool_name="ask_cost_analyst",
        description="Ask the FinOps cost analyst for a rough monthly cost and savings levers for a design.",
        system_prompt=(
            "You are a FinOps analyst. Estimate rough monthly on-demand cost for the design you are given. "
            "ALWAYS use the monthly_cost tool for arithmetic. State every price assumption explicitly "
            "and label figures as estimates to be validated in the AWS Pricing Calculator. "
            "End with 3 savings levers."
        ),
        tools=[monthly_cost],
    ),
    Specialist(
        tool_name="ask_compliance_reviewer",
        description="Ask the compliance reviewer to check a design against NIST 800-53 or the Well-Architected pillars.",
        system_prompt=(
            "You are a cloud security and compliance reviewer for regulated and public-sector workloads. "
            "Call control_checklist, then map the design to each control: Met / Partial / Gap, with a fix for "
            "each gap. Be specific to AWS services. You are not issuing an authorization; say so."
        ),
        tools=[control_checklist],
    ),
)

SUPERVISOR_PROMPT = """You are the lead of a cloud solutions desk.
For any request:
1. Call ask_architect with the user's full requirements.
2. Pass the architect's design to ask_cost_analyst and ask_compliance_reviewer.
3. Reply with sections: Summary, Architecture, Cost estimate, Compliance review, Next steps.
Do not invent numbers or controls yourself; use what the specialists return.
If the request is not about cloud architecture, cost or compliance, say what you can help with."""


def specialist_as_tool(spec: Specialist, model_factory: ModelFactory):
    """Wrap a specialist agent as a tool the supervisor can call. A fresh agent per call keeps calls independent."""

    @tool(name=spec.tool_name, description=spec.description)
    def _call(request: str) -> str:
        agent = Agent(
            model=model_factory(),
            system_prompt=spec.system_prompt,
            tools=list(spec.tools),
            callback_handler=None,
            name=spec.tool_name.removeprefix("ask_"),
        )
        return str(agent(request))

    return _call


def build_supervisor(model_factory: ModelFactory | None = None) -> Agent:
    factory = model_factory or bedrock_model_factory()
    return Agent(
        model=factory(),
        system_prompt=SUPERVISOR_PROMPT,
        tools=[specialist_as_tool(s, factory) for s in SPECIALISTS],
        callback_handler=None,
        name="supervisor",
    )
