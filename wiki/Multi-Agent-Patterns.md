# Multi-Agent Patterns

| Pattern | Shape | Use when | Watch out for |
|---|---|---|---|
| **Agents as tools** (this repo) | Supervisor → specialists | There's a clear lead and the flow is mostly fixed | Routing depends on the supervisor's prompt |
| **Swarm** | Peers hand off to each other | Open-ended collaboration and brainstorming | Harder to predict, needs handoff limits |
| **Graph** | Explicit nodes and edges | Regulated or auditable workflows that need guaranteed order | More code; less flexible |
| **Workflow** | Code calls agents in a fixed order | Deterministic pipelines | Not really "agentic", and that's fine |

Rule of thumb: start with a **single agent with good tools**. Split into specialists when one prompt is doing jobs that need different expertise, different tools or separate evaluation.
