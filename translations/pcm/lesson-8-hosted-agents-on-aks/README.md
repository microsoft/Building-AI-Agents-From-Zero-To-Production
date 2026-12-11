# Lesson 8: Hosted Agents for Your Own AKS Cluster (Preview)

For [Lesson 4](../lesson-4-agentdeployment/README.md) you deploy one hosted agent and Microsoft
Foundry run am for you. For [Lesson 5](../lesson-5-hosted-agents-production/README.md) you
learn how to govern am. For plenty teams, na correct place to stop.

Some organisations get one more requirement: **agent workloads must run inside the
Kubernetes boundary wey dem already dey operate**, with their own networking, policies, monitoring and
capacity planning. Foundry **hosted agent for your own AKS cluster** feature, wey dem also call
**bring your own AKS (BYO AKS)**, na for this kind case. Your agent dey run for Azure
Kubernetes Service (AKS) cluster wey you own, and **Foundry Agent Service still be the place wey
you deploy, version and call am from**.

> **Preview.** Hosted agent for your own AKS cluster dey for **public preview**. The
> [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> apply, the feature fit change, and Microsoft own sample describe am as *no* one
> production-ready template. E still need subscription and region wey dem don enable for the
> preview. AKS nodes, the model deployment, container registry, storage and telemetry all
> **get Azure charges**.

> **Wetin this repository don validate.** The preflight tool, sample agent,
> manifest and tests for this lesson dey covered by offline CI checks wey no need Azure account.
> We build the container image locally: `/readiness` return HTTP 200 and the Docker health
> check pass. The GitHub-hosted workflow never run yet. The
> provisioning, deployment and cluster-verification steps follow Microsoft Learn and the
> official sample, but this course never **run dem from start to finish**: dem need preview-enabled
> subscription and AKS nodes wey get charge. Especially, the `gpt-5.1` deployment wey use
> `FoundryChatClient` na this course choice; the official sample use `gpt-oss-120b`. Check the
> [feature availability article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> for the current status before you plan with the feature.

## Learning Objectives

By the time you finish this lesson, you go fit:

- Decide when to host agent for **your own AKS cluster** instead of hosting wey Foundry manage.
- Explain **who dey operate wetin** (Foundry, you and Azure) and which **identities** dey involved.
- List the preview **limitations** wey fit affect your design before you build am.
- **Check AKS cluster** against the requirements wey dem document, with one runnable preflight tool.
- Read one `azure.yaml` wey connect Foundry project to cluster and deploy **container**
  hosted agent.
- Deploy, call and monitor the agent, and know which parts you must monitor by yourself.

---

## Prerequisites

1. You don complete [Lesson 4](../lesson-4-agentdeployment/README.md) (so you know wetin hosted agent be)
   and read [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. One Azure subscription and region **wey dem enable for BYO AKS preview**. So Foundry fit create
   the identities wey support am and role assignments, your account need **Owner**, or
   **Contributor** plus **Role Based Access Control Administrator**, for the subscription.
   One administrator fit set these up beforehand; see
   [manually preparing resources](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota for one `gpt-5.1` Global Standard deployment and AKS agent node pool.
4. Local tools: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 or newer**, Python 3.13,
   `kubectl` and Azure `kubelogin`.
5. The extensions wey the preview dey use:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

For the offline parts of this lesson (the preflight tool and the tests) you only need the course
dependencies from the repository root (`python -m pip install -r requirements.txt`).

---

## 1. Why host agents for your own AKS cluster?

Think am as choosing **where the compute dey**. The agent code, Responses protocol and
the way you call the agent no change. Na only the machines underneath change owner.

| Choose... | When |
|---|---|
| **Foundry-managed hosting** (Lessons 4 and 5) | You want make operational work small. Microsoft dey run the hosting infrastructure. Na the default option and e get the most features. |
| **Your own AKS cluster** (this lesson) | Policy require workloads to run inside your Kubernetes boundary; you already get AKS governance, networking, monitoring and capacity practices; or you need customer-managed networking, identities, storage and registry for the agent compute. |

The responsibility dey **shared**:

| Microsoft dey manage | You dey manage |
|---|---|
| Foundry Agent Service and its APIs | The AKS cluster, node pools, Kubernetes versions and node images |
| Deploying and updating the Foundry components wey dem install for your cluster | Virtual networks, DNS, routes, firewalls and private endpoints |
| Agent orchestration and authenticated invocation routing | Managed identities, role assignments, storage and Azure Container Registry |
| Foundry service health | Agent code, container images, cluster capacity and your own monitoring |

> **Important point:** BYO AKS move **operations** go give you. If nobody for your team wan patch node
> images and size node pools, continue with Foundry-managed hosting.

---

## 2. How e dey work

Foundry still be the **service entry point**. The agent dey run as Kubernetes workload for one
dedicated, sandboxed node pool inside your cluster. Components wey Foundry install (an AKS extension)
turn agent deployments into Kubernetes resources and route requests go meet dem.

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

Five identities keep responsibilities separate. Knowing which one be which fit save you hours of
debugging:

| Identity | Purpose |
|---|---|
| **You (the operator)** | E create the hosting configuration and deploy agents. The running agent no dey use am. |
| **Hosting managed identity** | Foundry dey use am to install and manage the Foundry components inside your cluster. |
| **Workload managed identity** | Agent workloads dey use am to reach session snapshot storage. |
| **AKS kubelet identity** | E authenticate the node when e pull your agent image from Azure Container Registry. The agent container no dey pull its own image. |
| **Agent instance identity** | The identity of the agent wey dem deploy. E need access to your **model**. |

Agent sessions dey suspend and resume by archiving each session home directory to
storage account **wey you own**. Microsoft dey manage wetin dey inside am, and dem fit change or delete am
without notice. Treat am as platform state, no be place for your own data.

Read the full [architecture article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
for network flows, internal TLS and certificate handling.

---

## 3. Check the limits before you build

Plenty hosted-agent features dey work the same way for both hosting options, but no be all. Plan
around these differences (status for December 2026 preview; always check the
[feature availability article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Wetin the preview no support:**

- **Deploy from source code.** Lesson 4 own `azure.yaml` dey use `codeConfiguration`. For AKS, you
  must provide one **container image** instead, na why this lesson get its own
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direct publishing to Microsoft 365 Copilot and Teams.
- Session compute commands and exposed session ports.
- Azure Policy governance for egress, startup memory snapshots and private skill catalog.
- The **Microsoft Copilot harness**. Na runtime for prompt agents (see
  [Lesson 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  so e no apply here.

**Available, but with differences:**

- Concurrent sessions depend on **your node-pool capacity**, no be fixed platform limit.
- Network egress policy dey available, apart from headers wey use secrets.
- Terraform dey work as **standalone** Terraform, but no be through `azd`.
- Third-party registries (JFrog, Harbor) dey work through Kubernetes credential provider wey you
  install on the nodes.

**Known issue:** for Japan West, Poland Central, Switzerland West, UK West and West Central US,
traffic from Foundry go your cluster dey use the **public** network, even if you get custom virtual
network.

---

## 4. Step 1: Check your cluster

Cluster wey almost meet requirements fit fail late and slowly. The preview need specific settings, so
check dem first. This lesson include [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), one small tool wey
read the output of `az aks show` and report each documented requirement as **PASS**, **FAIL**
or **WARN**.

| Area | Requirement |
|---|---|
| Cluster | AKS **Standard** (no be Automatic), Kubernetes **1.31 or newer**, managed identity (no be service principal) |
| Networking | **Azure CNI Overlay** or **Azure CNI Pod Subnet**, with **network policy** enabled (kubenet and Azure CNI Node Subnet no go work) |
| Identity | **OIDC issuer** and **Workload Identity** enabled |
| Agent pool | One dedicated **User** pool for **Azure Linux** with **`KataVmIsolation`**, at least one node, node image `AKSAzureLinux-V3katagen2-202608.14.0` or newer, and label `agents.ai.azure.com/sandbox-node=true` |
| State | The cluster **and** the agent pool both report `Succeeded` |
| Region | The cluster dey for the **same region** as the Foundry account, inside the same subscription |

Run am against your cluster (read-only, e only call `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Or run am on saved output, without any Azure access at all:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

See how cluster wey get few mistakes go look (na synthetic example):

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

The exit code na `0` when nothing fail, `1` when one requirement fail and `2` when the cluster
no fit read, so you fit use am for pipeline. E no dey print subscription or resource IDs.

> **Passing result na necessary, but e no guarantee say everything correct.** The tool no dey check networking and
> firewall rules, permissions, quota or preview enablement.

You no get compatible cluster? The official sample repository,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
get one `provision_aks` script wey go create one (Azure CNI Overlay, OIDC, Workload Identity
and one Kata sandbox pool). Run am once without `-Apply` to review the plan first, then run
the preflight on the result.

---

## 5. Step 2: Plan networking and permissions

Foundry must reach your cluster and your agents must reach their dependencies. Go through the
[network and firewall rules](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**before** you provision. Na these points dey matter pass most times:

- **Inbound.** Foundry dey reach the `foundry-router` service inside the cluster. With private
  networking, allow TCP 443 from the Foundry delegated subnet (of `/27` or bigger subnet
  wey dem delegate `Microsoft.App/environments`) to its internal load balancer. If your Foundry
  account no dey use private virtual network injection (and for the known-issue regions below),
  Foundry dey use one **public** load balancer instead: allow TCP 443 go its IP from the
  `AzureMachineLearning` service tag (`AzureCloud` for East US 2 and Sweden Central), and no
  put proxy or web application firewall wey terminate TLS in front of am.
- **Outbound.** Allow the AKS extension, Microsoft Container Registry, Microsoft Entra ID,
  your registry, session snapshot storage, telemetry and your Foundry endpoints. No apply
  TLS inspection to the AKS control plane, Microsoft Container Registry or Entra sign-in.
- **If you block these endpoints, provisioning or extension updates fit time out**, so one
  stuck `azd provision` often mean say na firewall problem.

---

## 6. Step 3: Read the agent and manifest

The sample small on purpose so **hosting** na the lesson, no be the agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** na normal Microsoft Agent Framework agent wey
`ResponsesHostServer`serve, just like Lesson 4. The only extra thing na one tool,
`describe_runtime`, wey report facts about the process wey dey answer (host name, Python version
and whether Kubernetes service variables dey present). The instructions tell the model make e report
na only wetin tool return, so agent no ever *claim* say e dey run for AKS without evidence.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** dey build image. Image wey hosted agent use must dey listen
for port **8088** and answer `/readiness`as Lesson 4 own dey do.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** na where BYO AKS show. Three parts matter:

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

- `agentHosting.clusterResourceId` dey tell `azd` which cluster make e connect Foundry project to.
  If no be so, `azd` no dey create that connection. (If you create Foundry resource for the
  Azure portal and choose **Connected AKS cluster**, the portal go make the connection and you go
  remove this block.)
- `docker` wey `remoteBuild: true` dey deploy one **container**. No `codeConfiguration`,
  because source deployment no dey supported for AKS.
- The model deployment na `gpt-5.1`, na the course standard. The official Microsoft sample use
  `gpt-oss-120b` and change client libraries for am; this sample keep the same
  `FoundryChatClient` as the rest of the course.

> **Note.** The Foundry account and AKS cluster must dey for the **same region** and the same
> subscription. Set `AZURE_LOCATION` to the cluster region.

---

## 7. Step 4: Set up and deploy

Run these commands from `lesson-8-hosted-agents-on-aks`. Dem dey create resources wey you go pay for. Replace the
placeholders with your own values and **no ever commit dem**; `azd` dey store environment values inside
one folder wey git ignore. `.azure/` folder.

**1. Enable the preview for the shell wey dey run `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Create environment and connect am to your cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Set up Foundry (account, project, model and AKS connection), then deploy the agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continue when the JSON get `instance_identity.principal_id`. Na the **agent instance
identity** from Step 2.

**4. Give the agent access to the model.** The extension no dey assign this role for you. Use
the **agent instance** principal, no be the hosting or workload identity, and set the scope to the
Foundry account wey dey host the model deployment:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Check say e ready and talk to the agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

The second answer suppose get `ORCHID`, wey show say Foundry session keep the
conversation. `azd ai agent doctor` no dey test model calls, so the invoke na the real test.
Role assignments fit take some minutes before dem go work; if the first call fail with
authorization error, wait and try again.

---

## 8. Step 5: Verify and manage am

Use **read-only** commands to see how Foundry set up your agent. Foundry dey manage these
resources, so look but no change anything.

The three Kubernetes tools (`az aks get-credentials`, `kubelogin` and `kubectl`) must all use
the **same kubeconfig file**. This lesson use one separate file so the commands no fit change your
other cluster contexts, and set `KUBECONFIG` so every tool fit find am. One environment variable
dey last only for the current shell, so run all these commands for one session.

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

For the namespace list, look for `foundry-system` and your project namespace. The
`foundry-router` service suppose get load balancer IP (no be `<pending>`) and the pod suppose
dey `Ready`. The `.azure/` folder git dey ignore, so kubeconfig no go ever enter commit.

Read the agent own logs through Foundry, using the session ID wey e print `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

For AKS, observability get two layers. Foundry dey record **service-side invocation traces** go to the
Application Insights resource wey connect to your project. **You** dey responsible for node,
Kubernetes, network, registry and storage health, and any OpenTelemetry collector wey you dey run.

**Troubleshooting**

| Problem | Check |
|---|---|
| `azd provision` or extension install dey time out | Outbound rules for the AKS extension and Microsoft Container Registry endpoints |
| `azd provision` dey fail with permission error | You need Owner, or Contributor plus Role Based Access Control Administrator. If not, ask administrator to [prepare the resources manually](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke dey fail with model authorization error | The role dey on the **agent instance** principal and the scope na the **model-hosting account**; wait make e take effect |
| No `instance_identity.principal_id` yet | Deployment never finish. Wait, then run `azd ai agent show --output json` and `azd ai agent doctor` |
| Foundry no fit reach the cluster | `foundry-router` get load balancer IP, the inbound rule match am, and the region no dey on the known-issue list |
| The AKS setting no dey recognised by `azd` | You set `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` inside **that** shell, and your `microsoft.foundry` extension support BYO AKS (the official sample note say the standard bundle fit no include preview capability yet) |
| `kubectl` dey show wrong cluster or dey ask you to sign in | `KUBECONFIG` point to the file for this lesson **for this shell**. Run `kubectl config current-context`, then run `kubelogin convert-kubeconfig -l azurecli` again |

See the official
[troubleshooting guide](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
for deeper diagnostics.

For pull-request evaluation gates, smoke tests and staged promotion of agent versions, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

For pull-request evaluation gates, smoke tests and staged promotion of agent versions, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Clean up

AKS nodes, registry, storage and model deployment go continue to cost money until you delete
dem. When you finish, follow the process wey your organisation approve, for example delete the
resource group wey hold the Foundry resources:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Delete the AKS cluster separately if you create am for this lesson, and remove the local
kubeconfig so no cluster credentials remain. No delete resources wey no belong to you.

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

The tests check every preflight requirement (and check say each one fit fail), both Azure CLI and
ARM REST property spellings, say the report no ever print resource IDs, the manifest invariants
(connect AKS, deploy container, no `codeConfiguration`), and say the agent start and answer
`/readiness` inside the process. CI too dey run `azd ai agent doctor --local-only` on the manifest.

---

## Hands-on exercises

1. **Find the mistake.** Save the output of `az aks show` for one test cluster and run the preflight.
   Fix every check wey fail, or explain why you no fit change am on an existing cluster.
2. **Choose one host.** For (a) hackathon demo, (b) bank wey policy require all compute dey inside
   its own subscription Kubernetes, and (c) team wey no get Kubernetes expertise, decide between
   Foundry-managed hosting and your own AKS cluster, and explain your choice.
3. **Read the manifest.** Inside `azure.yaml`, find the line wey decide where the agent dey run. Wetin
   go happen to the same `azure.yaml` if you delete am?
4. **Map the identities.** For every step (image pull, session snapshot, model call, installing the
   Foundry extension), name the identity wey dey do am.
5. **Convert one Lesson 4 agent.** Wetin you need change for Lesson 4 `azure.yaml` to deploy
   the agent on AKS, and which Lesson 4 features you go lose?

---

## Resources

- [Hosted agent for your own AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Quickstart: Deploy hosted agent to AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prerequisites and AKS requirements (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architecture and resources (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Feature availability and limitations (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configure network and firewall rules for BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Manually prepare resources for hosted agents on your AKS cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Troubleshoot hosted agents for your own AKS cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Official sample: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosted agents for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service documentation](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->