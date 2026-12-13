# Troubleshooting

| Symptom | Fix |
|---|---|
| `AccessDeniedException` calling the model | Enable model access; add the `InvokeModel` statement to the execution role |
| `ValidationException: model identifier is invalid` | That `MODEL_ID` isn't offered in your region; pick another, or the matching `us.`/`eu.` profile |
| First call is slow | Cold start of a new session microVM; later calls in the session are faster |
| Response cut off or timeout | Long requests make 4+ model calls; raise client timeouts, or stream the response |
| `ModuleNotFoundError: agents` in the runtime | Run `agentcore configure` from the repo root so `agents/` is packaged |
