# Cloud Solutions Desk: Multi-Agent on Amazon Bedrock AgentCore

![CI](https://github.com/abraham-musa/agentcore-multi-agent/actions/workflows/ci.yml/badge.svg)
![Strands Agents](https://img.shields.io/badge/framework-Strands%20Agents-232f3e)
![AgentCore](https://img.shields.io/badge/runtime-Bedrock%20AgentCore-ff9900)
![License](https://img.shields.io/badge/license-MIT-blue)

A **supervisor agent** delegates to three specialists (an **architect**, a **FinOps cost analyst** and a **compliance reviewer**) and merges their work into one response. It's built with [Strands Agents](https://strandsagents.com) and deployed to **Amazon Bedrock AgentCore Runtime**, which handles session isolation, scaling, identity and observability.

```mermaid
flowchart TB
    U[Client / CLI / app] -->|InvokeAgentRuntime| R[AgentCore Runtime<br/>session-isolated microVM]
    R --> S[Supervisor agent]
    S -->|ask_architect| A[Architect agent]
    S -->|ask_cost_analyst| C[Cost analyst agent]
    S -->|ask_compliance_reviewer| K[Compliance reviewer agent]
    C --> T1[[monthly_cost tool]]
    K --> T2[[control_checklist tool<br/>NIST 800-53 / Well-Architected]]
    A & C & K & S -.->|Converse| B[(Claude on Bedrock)]
    R -.-> O[CloudWatch / X-Ray<br/>AgentCore Observability]
```

**Try asking:** *"We need a HIPAA-aligned patient intake web app for ~5k users a month. Design it, estimate the cost, and review it against NIST 800-53."*

## Why multi-agent

| Single agent | This project |
|---|---|
| One huge prompt that has to be an architect, accountant and auditor at once | Focused prompts per role, so each is easier to evaluate and improve |
| The model does arithmetic in its head | The cost agent must use a deterministic `monthly_cost` tool |
| Controls recalled from memory | The compliance agent works from a versioned checklist tool |

The pattern is **agents as tools**: each specialist is wrapped as a tool the supervisor can call. See [ADR-0001](docs/adr/0001-agents-as-tools.md) for why this was chosen over a swarm or graph.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest -q                                   # no AWS calls
export AWS_PROFILE=sandbox AWS_REGION=us-east-1
python app.py                               # serves :8080
curl -s localhost:8080/invocations -H 'content-type: application/json' \
  -d '{"prompt":"Design a serverless data lake for 2 TB/month of IoT data"}' | jq -r .result
```

You need Bedrock model access to the model in `MODEL_ID`. The default is the Claude Sonnet `us.` cross-region inference profile.

## Deploy to AgentCore Runtime

```bash
pip install bedrock-agentcore-starter-toolkit
agentcore configure --entrypoint app.py      # creates execution role + ECR repo, writes .bedrock_agentcore.yaml
agentcore launch                             # builds (CodeBuild, arm64) and deploys
agentcore invoke '{"prompt": "Design a multi-account landing zone for a 40-person startup"}'
agentcore status
```

The full walkthrough, including IAM, observability and teardown, is in the [wiki deployment guide](../../wiki/Deployment-Guide).

## Project layout

```
app.py              AgentCore entry point (@app.entrypoint), input validation
agents/team.py      Supervisor, specialist definitions, agents-as-tools wrapper
agents/tools.py     Deterministic tools: monthly_cost, control_checklist
tests/              pytest with a fake Agent, no model calls
docs/               Architecture, ADRs
wiki/               GitHub wiki source
```

## Configuration

| Env var | Default | Purpose |
|---|---|---|
| `MODEL_ID` | `us.anthropic.claude-sonnet-4-5-20250929-v1:0` | Model or inference profile for all agents |
| `AWS_REGION` | `us-east-1` | Bedrock region |

## Limitations

The cost figures are estimates from the model's price assumptions; validate them with the [AWS Pricing MCP server](https://github.com/abraham-musa/aws-pricing-mcp-server) or the AWS Pricing Calculator. The compliance review is educational and is **not** an assessment or authorization.

## License

MIT
