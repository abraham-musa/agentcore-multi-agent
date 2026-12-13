# Architecture

## Runtime

**Bedrock AgentCore Runtime** runs `app.py` in a container behind the `/invocations` and `/ping` contract that `BedrockAgentCoreApp` implements. Each session gets an isolated microVM, so one user's conversation state can't leak into another's. Scaling, health checks and request routing are managed by the service.

## Agents

| Agent | Prompt focus | Tools | Output |
|---|---|---|---|
| Supervisor | Orchestrate, never answer from own knowledge | 3 specialist tools | Final structured answer |
| Architect | Components, data flow, risks | none | Markdown design |
| Cost analyst | Assumptions + estimate + savings levers | `monthly_cost` | Cost table |
| Compliance reviewer | Map design to controls | `control_checklist` | Met / Partial / Gap table |

Each specialist call creates a **fresh agent**, so specialists don't accumulate unrelated conversation history. The supervisor keeps conversation history for follow-ups within a session.

## Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant S as Supervisor
    participant A as Architect
    participant C as Cost analyst
    participant K as Compliance
    U->>S: requirements
    S->>A: ask_architect(requirements)
    A-->>S: design
    par
        S->>C: ask_cost_analyst(design)
        C->>C: monthly_cost(...)
        C-->>S: estimate
    and
        S->>K: ask_compliance_reviewer(design)
        K->>K: control_checklist("nist-800-53")
        K-->>S: review
    end
    S-->>U: Summary · Architecture · Cost · Compliance · Next steps
```

(Strands may run the cost and compliance calls concurrently when the model emits both tool calls in one turn.)

## IAM

The execution role created by `agentcore configure` needs, beyond ECR/CloudWatch/X-Ray:

```json
{ "Effect": "Allow",
  "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
  "Resource": ["arn:aws:bedrock:*::foundation-model/*", "arn:aws:bedrock:*:<account>:inference-profile/*"] }
```

## Observability

AgentCore emits OpenTelemetry traces. Enable CloudWatch Transaction Search once per account to see each agent and tool span in the GenAI Observability dashboard.

## Extending

- **Add a specialist:** append a `Specialist(...)` to `SPECIALISTS` and mention it in `SUPERVISOR_PROMPT`.
- **Live prices:** give the cost analyst the [aws-pricing MCP server](https://github.com/abraham-musa/aws-pricing-mcp-server) through Strands' `MCPClient`, or host it behind **AgentCore Gateway**.
- **Memory:** add AgentCore Memory for long-term user preferences across sessions.
