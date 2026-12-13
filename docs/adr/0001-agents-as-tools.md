# ADR-0001: Use "agents as tools" rather than a swarm or graph

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

Strands supports several multi-agent patterns: **agents as tools** (hierarchical), **Swarm** (peers hand off to each other) and **Graph** (explicit nodes and edges). This workload has a clear lead role and a mostly fixed flow: design, then cost and compliance in parallel, then synthesis.

## Decision

Use **agents as tools**: each specialist is a `@tool` that runs a fresh agent, and the supervisor decides when to call each.

## Consequences

- The simplest mental model, and the easiest to explain in a demo or video.
- The supervisor can skip specialists that a request doesn't need (e.g. "just estimate cost").
- Specialists are unit-testable in isolation by swapping the `Agent` class.
- Routing depends on the supervisor's prompt following. If we need guaranteed ordering or audit-grade determinism, a **Graph** is the next step.
- Each specialist call is a separate model invocation, so latency and tokens add up; an extra agent costs an extra call.
