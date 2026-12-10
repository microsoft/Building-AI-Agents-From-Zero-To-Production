# Builds the evidence artifact from `azd ai eval run output export --format json`.
# This is an allowlist: agent answers, judge inputs, report URLs and user names are never copied.
# Usage: jq --arg threshold 0.8 --arg gate_exit 0 --arg agent <name> -f evidence.jq export.json
{
  gate: {
    pass_rate_threshold: ($threshold | tonumber),
    exit_code: ($gate_exit | tonumber)
  },
  agent: $agent,
  run: {
    status: .run.status,
    duration: .run.duration,
    result_counts: .run.result_counts,
    model_usage: [.run.per_model_usage[]? | {model_name, invocation_count, total_tokens}]
  },
  rows: [
    .items[] | {
      query: .datasource_item.query,
      agent_version: .datasource_item.agent_version,
      status: .status,
      results: [
        .results[] | {
          evaluator: .name,
          score: .score,
          threshold: .threshold,
          label: .label,
          passed: .passed,
          status: .status,
          reason: ((.reason // "") | .[0:300]),
          error: (.sample.error // null)
        }
      ]
    }
  ]
}
