---
name: production-monitoring
description: >-
  Help a learner monitor a Microsoft Foundry agent in production — Application Insights tracing,
  KQL over gen_ai telemetry, continuous evaluation rules and live logs. Use for Lesson 12 tasks:
  connecting App Insights, querying latency/tokens/errors, and scoring live traffic.
---

# Monitor agents in production

Guidance for Lesson 12, which builds on Lesson 3's evaluations and observability.

## Guardrails (always apply)
- **Preview.** Client-side tracing, continuous/scheduled evaluation and Evaluation Alerts are preview; say so.
  Server-side tracing is GA.
- Never put subscription, tenant, resource group, endpoint or resource IDs in files; use placeholders such as `<app-insights>`.
- Prompts and answers are not recorded by default; `--record-content` is for development only.
- Models: `gpt-5.1`. Terminology: *Microsoft Foundry*, not "Azure AI Foundry".
- The Evals API prints a deprecation warning in the OpenAI SDK while Learn still documents it; don't invent a replacement, point to Learn.

## Concepts a learner should grasp
1. **Two trace sources.** The service emits spans once App Insights is connected; client-side tracing adds yours. Both share a trace ID, so a run looks doubled unless you filter on `gen_ai.agent.version`.
2. **Where data lives.** Spans are in the `dependencies` table; fields are in `customDimensions` (`gen_ai.operation.name`, `gen_ai.agent.name`, `gen_ai.usage.*`, `gen_ai.request.model`).
3. **Continuous evaluation.** A rule on `responseCompleted` samples live responses; `max_hourly_runs` caps cost. Calls must use the project Responses endpoint with an `agent_reference`.
4. **Roles.** Log Analytics Reader to query; Foundry User for the project identity.
5. **Hosted vs prompt agents.** `azd ai agent monitor` streams hosted-agent logs only.

## How to help
- Walk through `lesson-12-production-monitoring/README.md` in order; wait once for ingestion.
- If queries are empty, check the time window, agent name and ingestion delay before anything else.
- Always finish with the Clean up section, including the auto-created Failure Anomalies alert rule.

## Validate
```bash
python -m unittest discover -v -s tests -p test_production_monitoring.py
python -m py_compile lesson-12-production-monitoring/*.py
```

## References
- https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup
- https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation
