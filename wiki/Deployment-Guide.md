# Deployment Guide

## Prerequisites
- An AWS account with Bedrock model access for your `MODEL_ID`
- Python 3.11+, AWS CLI v2, credentials for an admin or deployer role

## 1. Test locally
```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q
python app.py
curl -s localhost:8080/ping
```

## 2. Configure
```bash
pip install bedrock-agentcore-starter-toolkit
agentcore configure --entrypoint app.py
```
Accept the defaults to auto-create the execution role and ECR repository. Add the Bedrock `InvokeModel` statement from `docs/architecture.md` if your model isn't covered.

## 3. Launch
```bash
agentcore launch
```
This builds an arm64 image in CodeBuild (no local Docker needed) and creates the runtime and an endpoint.

## 4. Invoke
```bash
agentcore invoke '{"prompt": "Design a disaster-recovery plan for a 3-tier app with RPO 15m / RTO 1h"}'
```
From code, use `bedrock-agentcore` → `invoke_agent_runtime` with the runtime ARN and a `runtimeSessionId` (33+ chars) to continue a conversation.

## 5. Observe
CloudWatch → GenAI Observability → Bedrock AgentCore. Enable Transaction Search once per account.

## 6. Tear down
Delete the runtime in the AgentCore console (or `agentcore destroy`, if your toolkit version has it), then the ECR repo and CodeBuild project.
