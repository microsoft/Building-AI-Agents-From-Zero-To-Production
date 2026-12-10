---
name: aks-hosted-agents
description: >-
  Help a learner run Microsoft Foundry hosted agents on their own Azure Kubernetes Service (AKS)
  cluster (bring your own AKS, preview) — check cluster requirements, understand the shared
  operating model and limitations, and deploy a container-based hosted agent. Use for Lesson 8
  tasks: BYO AKS hosting, AKS preflight checks, and azure.yaml agentHosting.
---

# Hosted agents on your own AKS cluster (preview)

Guidance for running a hosted agent on a customer-managed AKS cluster while Foundry Agent
Service stays the deployment and invocation plane (Lesson 8).

## Guardrails (always apply)
- **Preview.** Say so whenever you advise on it. It needs a preview-enabled subscription and
  region, incurs AKS, registry, storage, model and telemetry charges, and Microsoft's sample is not
  a production template. Link the preview terms; don't promise GA behaviour.
- Terminology: **hosted agent on your own AKS cluster** / **bring your own AKS (BYO AKS)** — not
  "Azure AI Foundry". The preview flag is `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true`, set in the shell
  that runs `azd provision`.
- **Container image required.** Deploy from source (`codeConfiguration`, Lesson 4) is not
  supported on AKS. Use `docker` with `remoteBuild: true`.
- The Foundry account, AKS cluster and storage account share a subscription; the cluster and
  Foundry account share a region.
- Use the **agent instance** identity (`instance_identity.principal_id`) for the
  `Cognitive Services OpenAI User` role on the model-hosting account — not the hosting or
  workload identity.
- Never put subscription, tenant or resource IDs, kubeconfig files or `.azure/` state in files,
  issues or pull requests. Use placeholders such as `<aks-resource-id>`.
- Models: `gpt-5.1` for chat. The official Microsoft sample uses `gpt-oss-120b`; don't copy that
  into course samples.

## Concepts a learner should grasp
1. **Where compute lives.** Agent code and the Responses protocol are unchanged; the compute moves
   into the learner's cluster, so they own node pools, networking, capacity and monitoring.
2. **Five identities.** Operator, hosting managed identity, workload managed identity (session
   snapshots), AKS kubelet identity (image pulls) and agent instance identity (model access).
3. **Feature differences.** No source-code deployment, direct Microsoft 365 Copilot/Teams
   publishing, session compute or ports, Azure Policy egress governance, startup memory snapshots,
   private skill catalog or Microsoft Copilot harness. Concurrency comes from node-pool capacity.
4. **Cluster requirements.** AKS Standard 1.31+, Azure CNI Overlay or Pod Subnet, network policy,
   managed identity, OIDC issuer, Workload Identity, and a dedicated User pool on Azure Linux with
   `KataVmIsolation` and the label `agents.ai.azure.com/sandbox-node=true`.

## Worked example in this repo
- `lesson-8-hosted-agents-on-aks/aks_preflight.py` — checks `az aks show` output (or calls it)
  against each documented requirement; exit code 0/1/2. Offline and read-only.
- `lesson-8-hosted-agents-on-aks/azure.yaml` and `agent/` — a small container hosted agent with
  `agentHosting.clusterResourceId: ${AKS_RESOURCE_ID}` and a `gpt-5.1` deployment.

## How to help
- Start with the decision: does the learner need their own AKS boundary, or is Foundry-managed
  hosting (Lessons 4–5) enough?
- Run the preflight before any provisioning, and fix failures before `azd provision`.
- For a stalled `azd provision`, check outbound firewall rules for the AKS extension and Microsoft
  Container Registry endpoints before anything else.
- For a model authorization error, check the role assignment principal and scope, then allow
  time for propagation.
- For cluster checks, use one dedicated kubeconfig: set `KUBECONFIG` first, then run
  `az aks get-credentials --file`, `kubelogin convert-kubeconfig` and `kubectl` in the same shell,
  so all three read the same file. Keep it under the git-ignored `.azure/` folder.
- Remind the learner to delete billable resources when finished.

## Validate
- Offline: `python -m unittest -v tests.test_aks_hosting` from the repository root. It covers every
  preflight requirement, the manifest invariants and an in-process `/readiness` probe.
- CI also runs `azd ai agent doctor --local-only` on the manifest.
- Live deployment requires a preview-enabled subscription; it is not exercised by CI.

## References
- `lesson-8-hosted-agents-on-aks/README.md`
- [Hosted agent on your own AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
