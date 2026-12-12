# Lesson 8: Hosted Agents on Your Own AKS Cluster (Preview)

In [Lesson 4](../lesson-4-agentdeployment/README.md) you deployed a hosted agent and Microsoft
Foundry ran it for you. In [Lesson 5](../lesson-5-hosted-agents-production/README.md) you
learned how to govern it. For many teams that is the right place to stop.

Some organisations have one more requirement: **agent workloads must run inside the
Kubernetes boundary they already operate**, with their own networking, policies, monitoring and
capacity planning. Foundry's **hosted agent on your own AKS cluster** feature, also called
**bring your own AKS (BYO AKS)**, is built for that case. Your agent runs on an Azure
Kubernetes Service (AKS) cluster that you own, and **Foundry Agent Service stays the place where
you deploy, version and invoke it**.

> **Preview.** Hosted agent on your own AKS cluster is in **public preview**. The
> [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> apply, the feature set can change, and Microsoft's own sample is described as *not* a
> production-ready template. It also needs a subscription and region that are enabled for the
> preview. AKS nodes, the model deployment, the container registry, storage and telemetry all
> **incur Azure charges**.

> **What is validated in this repository.** The preflight tool, the sample agent, the
> manifest and the tests in this lesson are covered by offline CI checks with no Azure account.
> The container image was built locally: `/readiness` returned HTTP 200 and the Docker health
> check passed. The GitHub-hosted workflow has not run yet. The
> provisioning, deployment and cluster-verification steps follow Microsoft Learn and the
> official sample, but this course has **not run them end to end**: they need a preview-enabled
> subscription and billable AKS nodes. In particular, the `gpt-5.1` deployment with
> `FoundryChatClient` is this course's choice; the official sample uses `gpt-oss-120b`. Check the
> [feature availability article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> for the current status before you plan around a feature.

## Learning Objectives

By the end of this lesson you will be able to:

- Decide when to host an agent on **your own AKS cluster** rather than on Foundry-managed hosting.
- Explain **who operates what** (Foundry, you and Azure) and which **identities** are involved.
- List the preview **limitations** that affect your design before you build.
- **Check an AKS cluster** against the documented requirements with a runnable preflight tool.
- Read an `azure.yaml` that connects a Foundry project to a cluster and deploys a **container**
  hosted agent.
- Deploy, invoke and monitor the agent, and know which parts you must monitor yourself.

---

## Prerequisites

1. Completed [Lesson 4](../lesson-4-agentdeployment/README.md) (you know what a hosted agent is)
   and read [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. An Azure subscription and region **enabled for the BYO AKS preview**. To let Foundry create
   its supporting identities and role assignments, your account needs **Owner**, or
   **Contributor** plus **Role Based Access Control Administrator**, on the subscription.
   An administrator can pre-provision these instead; see
   [manually preparing resources](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota for a `gpt-5.1` Global Standard deployment and for the AKS agent node pool.
4. Local tools: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 or later**, Python 3.13,
   `kubectl` and Azure `kubelogin`.
5. The extensions the preview uses:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

For the offline parts of this lesson (the preflight tool and the tests) you only need the course
dependencies from the repository root (`python -m pip install -r requirements.txt`).

---

## 1. Why host agents on your own AKS cluster?

Think of it as choosing **where the compute lives**. The agent code, the Responses protocol and
the way you call the agent stay the same. Only the machines underneath change owner.

| Choose... | When |
|---|---|
| **Foundry-managed hosting** (Lessons 4 and 5) | You want the least operational work. Microsoft runs the hosting infrastructure. This is the default and has the most features. |
| **Your own AKS cluster** (this lesson) | Policy requires workloads to run in your Kubernetes boundary; you already have AKS governance, networking, monitoring and capacity practices; or you need customer-managed networking, identities, storage and registry for the agent compute. |

The responsibility is **shared**:

| Microsoft manages | You manage |
|---|---|
| Foundry Agent Service and its APIs | The AKS cluster, node pools, Kubernetes versions and node images |
| Deploying and updating the Foundry components installed in your cluster | Virtual networks, DNS, routes, firewalls and private endpoints |
| Agent orchestration and authenticated invocation routing | Managed identities, role assignments, storage and Azure Container Registry |
| Foundry service health | Agent code, container images, cluster capacity and your own monitoring |

> **Key point:** BYO AKS moves **operations** to you. If nobody on your team wants to patch node
> images and size node pools, stay with Foundry-managed hosting.

---

## 2. How it works

Foundry stays the **service entry point**. The agent runs as a Kubernetes workload in a
dedicated, sandboxed node pool in your cluster. Foundry-installed components (an AKS extension)
translate agent deployments into Kubernetes resources and route requests to them.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Five identities keep responsibilities separate. Knowing which is which saves hours of
debugging:

| Identity | Purpose |
|---|---|
| **You (the operator)** | Creates the hosting configuration and deploys agents. Not used by the running agent. |
| **Hosting managed identity** | Foundry uses it to install and manage the Foundry components in your cluster. |
| **Workload managed identity** | Used by agent workloads to reach the session snapshot storage. |
| **AKS kubelet identity** | Authenticates the node when it pulls your agent image from Azure Container Registry. The agent container doesn't pull its own image. |
| **Agent instance identity** | The identity of the deployed agent itself. It needs access to your **model**. |

Agent sessions are suspended and resumed by archiving each session's home directory to a
storage account **that you own**. Microsoft manages its contents, which can change or be deleted
without notice. Treat it as platform state, not as a place for your own data.

Read the full [architecture article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
for network flows, internal TLS and certificate handling.

---

## 3. Check the limits before you build

Many hosted-agent features work the same way on both hosting options, but not all of them. Plan
around these differences (status as of the December 2026 preview; always re-check the
[feature availability article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Not supported in the preview:**

- **Deploy from source code.** Lesson 4's `azure.yaml` uses `codeConfiguration`. On AKS you
  must supply a **container image** instead, which is why this lesson has its own
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direct publishing to Microsoft 365 Copilot and Teams.
- Session compute commands and exposed session ports.
- Azure Policy governance for egress, startup memory snapshots and the private skill catalog.
- The **Microsoft Copilot harness**. It is a runtime for prompt agents (see
  [Lesson 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  so it doesn't apply here.

**Available, with differences:**

- Concurrent sessions depend on **your node-pool capacity**, not a fixed platform limit.
- Network egress policy is available, except secret-backed headers.
- Terraform works as **standalone** Terraform, but not through `azd`.
- Third-party registries (JFrog, Harbor) work through a Kubernetes credential provider you
  install on the nodes.

**Known issue:** in Japan West, Poland Central, Switzerland West, UK West and West Central US,
traffic from Foundry to your cluster uses the **public** network, even with a custom virtual
network.

---

## 4. Step 1: Check your cluster

A cluster that is almost right fails late and slowly. The preview requires specific settings, so
check them first. This lesson includes [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), a small tool that
reads the output of `az aks show` and reports each documented requirement as **PASS**, **FAIL**
or **WARN**.

| Area | Requirement |
|---|---|
| Cluster | AKS **Standard** (not Automatic), Kubernetes **1.31 or later**, managed identity (not a service principal) |
| Networking | **Azure CNI Overlay** or **Azure CNI Pod Subnet**, with **network policy** enabled (kubenet and Azure CNI Node Subnet fail) |
| Identity | **OIDC issuer** and **Workload Identity** enabled |
| Agent pool | A dedicated **User** pool on **Azure Linux** with **`KataVmIsolation`**, at least one node, node image `AKSAzureLinux-V3katagen2-202608.14.0` or later, and the label `agents.ai.azure.com/sandbox-node=true` |
| State | The cluster **and** the agent pool both report `Succeeded` |
| Region | The cluster is in the **same region** as the Foundry account, in the same subscription |

Run it against your cluster (read-only, it only calls `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Or run it on saved output, with no Azure access at all:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Here is what a cluster with a few mistakes looks like (this is a synthetic example):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

The exit code is `0` when nothing fails, `1` when a requirement fails and `2` when the cluster
can't be read, so you can use it in a pipeline. It never prints subscription or resource IDs.

> **A passing result is necessary, not sufficient.** The tool doesn't check networking and
> firewall rules, permissions, quota or preview enablement.

Don't have a compatible cluster? The official sample repository,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
includes a `provision_aks` script that creates one (Azure CNI Overlay, OIDC, Workload Identity
and a Kata sandbox pool). Run it once without `-Apply` to review the plan first, and then run
the preflight on the result.

---

## 5. Step 2: Plan networking and permissions

Foundry must reach your cluster and your agents must reach their dependencies. Work through the
[network and firewall rules](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**before** you provision. The points that most often matter:

- **Inbound.** Foundry reaches the `foundry-router` service in the cluster. With private
  networking, allow TCP 443 from the Foundry delegated subnet (a `/27` or larger subnet
  delegated to `Microsoft.App/environments`) to its internal load balancer. If your Foundry
  account doesn't use private virtual network injection (and in the known-issue regions below),
  Foundry uses a **public** load balancer instead: allow TCP 443 to its IP from the
  `AzureMachineLearning` service tag (`AzureCloud` in East US 2 and Sweden Central), and don't
  put a proxy or web application firewall that terminates TLS in front of it.
- **Outbound.** Allow the AKS extension, Microsoft Container Registry, Microsoft Entra ID,
  your registry, the session snapshot storage, telemetry and your Foundry endpoints. Don't apply
  TLS inspection to the AKS control plane, Microsoft Container Registry or Entra sign-in.
- **Blocking these endpoints can cause provisioning or extension updates to time out**, so a
  stalled `azd provision` is often a firewall problem.

---

## 6. Step 3: Read the agent and manifest

The sample is deliberately small so that the **hosting** is the lesson, not the agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** is a normal Microsoft Agent Framework agent served by
`ResponsesHostServer`, exactly like Lesson 4. The only addition is one tool,
`describe_runtime`, that reports facts about the process answering (host name, Python version
and whether Kubernetes service variables are present).
only what the tool returns, so the agent never *claims* to run on AKS without evidence.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** builds the image. A hosted-agent image must listen
on port **8088** and answer `/readiness`, as Lesson 4's does.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** is where BYO AKS appears. Three parts matter:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` tells `azd` which cluster to connect the Foundry project to.
  Without it, `azd` doesn't create that connection. (If you create the Foundry resource in the
  Azure portal and choose **Connected AKS cluster**, the portal makes the connection and you
  remove this block.)
- `docker` with `remoteBuild: true` deploys a **container**. There's no `codeConfiguration`,
  because source deployment isn't supported on AKS.
- The model deployment is `gpt-5.1`, the course standard. The official Microsoft sample uses
  `gpt-oss-120b` and switches client libraries for it; this sample keeps the same
  `FoundryChatClient` as the rest of the course.

> **Note.** The Foundry account and the AKS cluster must be in the **same region** and the same
> subscription. Set `AZURE_LOCATION` to the cluster's region.

---

## 7. Step 4: Provision and deploy

Run these from `lesson-8-hosted-agents-on-aks`. They create billable resources. Replace the
placeholders with your own values and **never commit them**; `azd` stores environment values in
a git-ignored `.azure/` folder.

**1. Enable the preview in the shell that runs `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Create an environment and point it at your cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Provision Foundry (account, project, model and AKS connection), then deploy the agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continue when the JSON contains `instance_identity.principal_id`. That is the **agent instance
identity** from Step 2.

**4. Give the agent access to the model.** The extension doesn't assign this role for you. Use
the **agent instance** principal, not the hosting or workload identity, and scope it to the
Foundry account that hosts the model deployment:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Check readiness and talk to the agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

The second answer should include `ORCHID`, which shows that the Foundry session kept the
conversation. `azd ai agent doctor` doesn't test model calls, so the invoke is the real test.
Role assignments can take a few minutes to propagate; if the first call fails with an
authorization error, wait and retry.

---

## 8. Step 5: Verify and operate

Use **read-only** commands to see how Foundry placed your agent. Foundry manages these
resources, so look but don't change them.

The three Kubernetes tools (`az aks get-credentials`, `kubelogin` and `kubectl`) must all use
the **same kubeconfig file**. This lesson uses a dedicated file so the commands can't change your
other cluster contexts, and sets `KUBECONFIG` so every tool finds it. An environment variable
lasts only for the current shell, so run all of these commands in one session.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

In the namespace list, look for `foundry-system` and your project's namespace. The
`foundry-router` service should have a load balancer IP (not `<pending>`) and its pod should
be `Ready`. The `.azure/` folder is git-ignored, so the kubeconfig never ends up in a commit.

Read the agent's own logs through Foundry, using the session ID printed by `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

On AKS, observability has two layers. Foundry records **service-side invocation traces** to the
Application Insights resource connected to your project. **You** are responsible for node,
Kubernetes, network, registry and storage health, and for any OpenTelemetry collector you run.

**Troubleshooting**

| Symptom | Check |
|---|---|
| `azd provision` or extension install times out | Outbound rules for the AKS extension and Microsoft Container Registry endpoints |
| `azd provision` fails with a permission error | You need Owner, or Contributor plus Role Based Access Control Administrator. Otherwise have an administrator [prepare the resources manually](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke fails with a model authorization error | The role is on the **agent instance** principal and scoped to the **model-hosting account**; wait for propagation |
| No `instance_identity.principal_id` yet | Deployment hasn't finished. Wait, then re-run `azd ai agent show --output json` and `azd ai agent doctor` |
| Foundry can't reach the cluster | `foundry-router` has a load balancer IP, the inbound rule matches it, and the region isn't on the known-issue list |
| The AKS setting isn't recognised by `azd` | You set `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` in **that** shell, and your `microsoft.foundry` extension supports BYO AKS (the official sample notes that the standard bundle may not yet include a preview capability) |
| `kubectl` shows the wrong cluster or asks you to sign in | `KUBECONFIG` points at the lesson's file **in this shell**. Run `kubectl config current-context`, then run `kubelogin convert-kubeconfig -l azurecli` again |

See the official
[troubleshooting guide](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
for deeper diagnostics.

For pull-request evaluation gates, smoke tests and staged promotion of agent versions, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

For pull-request evaluation gates, smoke tests and staged promotion of agent versions, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Clean up

AKS nodes, the registry, storage and the model deployment keep costing money until you delete
them. When you finish, follow your organisation's approved process, for example by deleting the
resource group that holds the Foundry resources:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Delete the AKS cluster separately if you created it for this lesson, and remove the local
kubeconfig so no cluster credentials are left behind. Don't delete resources you don't own.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Test the offline parts

From the repository root:

```bash
python -m unittest -v tests.test_aks_hosting
```

The tests check every preflight requirement (and that each one can fail), both the Azure CLI and
ARM REST property spellings, that the report never prints resource IDs, the manifest invariants
(connects AKS, deploys a container, no `codeConfiguration`), and that the agent starts and answers
`/readiness` in-process. CI also runs `azd ai agent doctor --local-only` on the manifest.

---

## Hands-on exercises

1. **Spot the mistake.** Save the output of `az aks show` for a test cluster and run the preflight.
   Fix each failing check, or explain why you can't change it on an existing cluster.
2. **Choose a host.** For (a) a hackathon demo, (b) a bank whose policy requires all compute inside
   its own subscription's Kubernetes, and (c) a team without Kubernetes expertise, decide between
   Foundry-managed hosting and your own AKS cluster, and justify it.
3. **Read the manifest.** In `azure.yaml`, find the line that decides where the agent runs. What
   happens to the same `azure.yaml` if you delete it?
4. **Map the identities.** For each step (image pull, session snapshot, model call, installing the
   Foundry extension), name the identity that performs it.
5. **Convert a Lesson 4 agent.** What do you have to change in Lesson 4's `azure.yaml` to deploy
   its agent on AKS, and which Lesson 4 features would you lose?

---

## Resources

- [Hosted agent on your own AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Quickstart: Deploy a hosted agent to AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prerequisites and AKS requirements (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architecture and resources (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Feature availability and limitations (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configure network and firewall rules for BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Manually prepare resources for hosted agents on your AKS cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Troubleshoot hosted agents on your own AKS cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Official sample: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosted agents in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service documentation](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->