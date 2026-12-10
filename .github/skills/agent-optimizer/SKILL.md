---
name: agent-optimizer
description: >-
  Help a learner improve a Microsoft Foundry hosted agent with the Agent Optimizer (preview) —
  make an agent optimizer-ready, write a tiny dataset, run `azd ai agent optimize`, read the
  results, then apply or deploy the winner. Use for Lesson 9 tasks: optimizer runs, baseline
  .agent_configs, datasets and evaluators, candidates, apply/deploy/cancel.
---

# Agent Optimizer (preview)

Guidance for the evaluation-driven optimization loop on a hosted agent (Lesson 9).

## Guardrails (always apply)
- **Preview.** Say so. Flags and output can change; the subscription may need to be allowed
  (HTTP 400 on `optimize`). Re-read `azd ai agent optimize --help` before advising on a flag.
- **Runs call the agent's tools for real** with its permissions and bill model usage. Only
  optimize agents whose tools are read-only or point at isolated test resources.
- azd agents 1.3.1 **rejects the legacy agent `eval.yaml`**. Use flags (`--dataset`, `--evaluator`),
  `--eval` after `azd ai eval init`, or an optimization request file with `--config`.
- Course policy: `gpt-5.1` for `--eval-model` and `--optimize-model`. The optimization model must
  be a model your project has deployed. Check the model retirement schedule.
- Keep runs tiny while learning: <= 8 tasks, `--max-candidates 2`. Never loop runs.
- Never put project endpoints, resource IDs or `.azure/` state in files or issues. Use
  `<project-endpoint>`, `<agent-name>`, `<operation-id>`, `<candidate-id>`.
- Delete test agents with `azd ai agent delete --force` and remove datasets and runs you created.

## Concepts a learner should grasp
1. **What changes:** instructions, function-tool descriptions, skills (hosted) and the serving
   model (only with `--target-model`). **What does not:** code, tool logic, parameter types.
2. **Optimizer-ready:** `azure-ai-agentserver-optimization`, `load_config()`, and
   `.agent_configs/baseline/` with `metadata.yaml` + `instructions.md` (+ optional `tools.json`).
3. **The loop:** baseline -> dataset -> evaluator(s) -> goal -> candidates -> status -> apply or
   deploy -> list/cancel. A star marks the best candidate; gains under 0.03 are noise.
4. **apply vs deploy:** `apply` writes `.agent_configs/<candidate-id>/` for review, then
   `azd deploy`. `optimize deploy` creates a version directly; prefer `apply` for real changes.

## How to help
- Start with the decision: edit instructions by hand, run a Lesson 3 evaluation, or optimize?
- Check the dataset: unique `name`, a `query`, specific testable `criteria[].instruction`.
- Prefer `--no-wait --no-prompt`, then `status --watch`, for scripted runs.
- If every candidate scores below the baseline, do not deploy; the baseline stays active.

## Validate
- Offline: `python -m unittest -v tests.test_agent_optimizer` from the repository root. It checks the
  README commands and flags, the `.agent_configs` and JSONL schema, tool-description parity and
  the secret/ID scan.
- Live runs need a preview-enabled project and are not exercised by CI.

## References
- `lesson-9-agent-optimizer/README.md`
- [What is the agent optimizer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Optimize agent instructions, skills, tools, and models](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
