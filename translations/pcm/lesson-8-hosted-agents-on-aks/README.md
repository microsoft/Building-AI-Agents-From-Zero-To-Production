# Lesson 8: Hosted Agents for Your Own AKS Cluster (Preview)

For [Lesson 4](../lesson-4-agentdeployment/README.md) you deploy one hosted agent and Microsoft
Foundry run am for you. For [Lesson 5](../lesson-5-hosted-agents-production/README.md) you
learn how to govern am. For plenty teams, na correct place to stop.

Some organisations get one more requirement: **agent workloads must run inside the
Kubernetes boundary wey dem don dey manage**, with their own networking, policies, monitoring and
capacity planning. Foundry **hosted agent for your own AKS cluster** feature, wey dem dey call
**bring your own AKS (BYO AKS)**, na for this kind case. Your agent go run for Azure
Kubernetes Service (AKS) cluster wey you own, and **Foundry Agent Service go remain the place wey
you deploy, version and invoke am**.

> **Preview.** Hosted agent for your own AKS cluster dey for **public preview**. The
> [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> dey apply, the feature fit change, and Microsoft own sample describe am as *no be* one
> production-ready template. E also need subscription and region wey dem don enable for the
> preview. AKS nodes, model deployment, container registry, storage and telemetry all
> **go cost Azure money**.

> **Wetin this repository don validate.** The preflight tool, sample agent,
> manifest and tests for this lesson dey covered by offline CI checks wey no need Azure account.
> We build the container image locally: `/readiness` return HTTP 200 and Docker health
> check pass. The GitHub-hosted workflow never run yet. The
> provisioning, deployment and cluster-verification steps follow Microsoft Learn and the
> official sample, but this course never **run dem from beginning reach end**: dem need preview-enabled
> subscription and AKS nodes wey dey cost money. Specially, the `gpt-5.1` deployment with
> `FoundryChatClient` na the option wey this course choose; the official sample use `gpt-oss-120b`. Check the
> [feature availability article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> make you know the current status before you plan based on any feature.

## Learning Objectives

By the time you finish this lesson, you go fit:

- Decide when to host agent for **your own AKS cluster** instead of hosting wey Foundry manage.
- Explain **who dey manage wetin** (Foundry, you and Azure) and which **identities** dey involved.
- List the preview **limitations** wey fit affect your design before you build.
- **Check AKS cluster** against the documented requirements with one preflight tool wey you fit run.
- Read one `azure.yaml` wey connect Foundry project to cluster and deploy **container**
  hosted agent.
- Deploy, invoke and monitor the agent, and sabi which parts na you must monitor yourself.

---

## Prerequisites

1. Finish [Lesson 4](../lesson-4-agentdeployment/README.md) (you sabi wetin hosted agent be)
   and read [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. One Azure subscription and region **wey dem enable for BYO AKS preview**. To allow Foundry create
   the identities and role assignments wey support am, your account need **Owner**, or
   **Contributor** plus **Role Based Access Control Administrator**, for the subscription.
   Administrator fit prepare these ones before; see
   [manually preparing resources](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota for `gpt-5.1` Global Standard deployment and AKS agent node pool.
4. Local tools: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 or later**, Python 3.13,
   `kubectl` and Azure `kubelogin`.
5. The extensions wey the preview dey use:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

For the offline parts of this lesson (the preflight tool and tests) you only need the course
dependencies from repository root (`python -m pip install -r requirements.txt`).

---

## 1. Why host agents for your own AKS cluster?

Think of am as choosing **where the compute dey**. The agent code, Responses protocol and
the way wey you call the agent go remain the same. Na only the machines underneath wey go change owner.

| Choose... | When |
|---|---|
| **Foundry-managed hosting** (Lessons 4 and 5) | You want make operational work small. Microsoft dey run the hosting infrastructure. Na the default option and e get the most features. |
| **Your own AKS cluster** (this lesson) | Policy require workloads to run inside your Kubernetes boundary; you already get AKS governance, networking, monitoring and capacity practices; or you need customer-managed networking, identities, storage and registry for the agent compute. |

The responsibility dey **shared**:

| Microsoft dey manage | You dey manage |
|---|---|
| Foundry Agent Service and im APIs | The AKS cluster, node pools, Kubernetes versions and node images |
| Deploying and updating the Foundry components wey dem install for your cluster | Virtual networks, DNS, routes, firewalls and private endpoints |
| Agent orchestration and authenticated invocation routing | Managed identities, role assignments, storage and Azure Container Registry |
| Foundry service health | Agent code, container images, cluster capacity and your own monitoring |

> **Important point:** BYO AKS move **operations** go meet you. If nobody for your team wan patch node
> images and size node pools, continue with Foundry-managed hosting.

---

## 2. How e dey work

Foundry remain the **service entry point**. The agent go run as Kubernetes workload inside
dedicated, sandboxed node pool for your cluster. Components wey Foundry install (an AKS extension)
turn agent deployments into Kubernetes resources and route requests go dem.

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

Five identities dey keep responsibilities separate. If you know which one be which, e go save hours of
debugging:

| Identity | Purpose |
|---|---|
| **You (the operator)** | E create the hosting configuration and deploy agents. The running agent no dey use am. |
| **Hosting managed identity** | Foundry dey use am to install and manage Foundry components for your cluster. |
| **Workload managed identity** | Agent workloads dey use am to reach session snapshot storage. |
| **AKS kubelet identity** | E authenticate the node when e pull your agent image from Azure Container Registry. The agent container no dey pull im own image. |
| **Agent instance identity** | The identity of the agent wey dem deploy. E need access to your **model**. |

Dem dey suspend and resume agent sessions by archiving each session home directory to
storage account **wey you own**. Microsoft dey manage the contents, and dem fit change or delete am
without notice. Treat am as platform state, no be place to keep your own data.

Read the full [architecture article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
for network flows, internal TLS and certificate handling.

---

## 3. Check the limits before you build

Plenty hosted-agent features dey work the same way for both hosting options, but no be all. Plan
based on these differences (status as of the December 2026 preview; always check the
[feature availability article](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Wetin preview no support:**

- **Deploy from source code.** Lesson 4 own `azure.yaml` dey use `codeConfiguration`. For AKS, you
  must provide **container image** instead, na why this lesson get im own
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publish straight to Microsoft 365 Copilot and Teams.
- Session compute commands and exposed session ports.
- Azure Policy governance for egress, startup memory snapshots and private skill catalog.
- The **Microsoft Copilot harness**. Na runtime for prompt agents (see
  [Lesson 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  so e no apply for here.

**Available, but get differences:**

- Concurrent sessions depend on **your node-pool capacity**, no be fixed platform limit.
- Network egress policy dey available, except headers wey use secret.
- Terraform work as **standalone** Terraform, but no work through `azd`.
- Third-party registries (JFrog, Harbor) work through Kubernetes credential provider wey you
  install for the nodes.

**Known issue:** for Japan West, Poland Central, Switzerland West, UK West and West Central US,
traffic from Foundry go your cluster dey use **public** network, even if you get custom virtual
network.

---

## 4. Step 1: Check your cluster

Cluster wey almost correct fit fail late and slowly. The preview need specific settings, so
check dem first. This lesson include [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), one small tool wey
read the output from `az aks show` and report each documented requirement as **PASS**, **FAIL**
or **WARN**.

| Area | Requirement |
|---|---|
| Cluster | AKS **Standard** (no be Automatic), Kubernetes **1.31 or later**, managed identity (no be service principal) |
| Networking | **Azure CNI Overlay** or **Azure CNI Pod Subnet**, with **network policy** enabled (kubenet and Azure CNI Node Subnet go fail) |
| Identity | **OIDC issuer** and **Workload Identity** enabled |
| Agent pool | One dedicated **User** pool on **Azure Linux** with **`KataVmIsolation`**, at least one node, node image `AKSAzureLinux-V3katagen2-202608.14.0` or later, and the label `agents.ai.azure.com/sandbox-node=true` |
| State | The cluster **and** the agent pool both report `Succeeded` |
| Region | The cluster dey for the **same region** as Foundry account, for the same subscription |

Run am against your cluster (read-only, e only call `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Or run am on saved output, wey no need Azure access at all:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Na so cluster wey get small mistakes go look (this na example wey dem create for show):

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

The exit code na `0` when nothing fail, `1` when requirement fail and `2` when cluster
no fit read, so you fit use am for pipeline. E no dey print subscription or resource IDs.

> **Result wey pass na necessary, but e no sufficient.** The tool no dey check networking and
> firewall rules, permissions, quota or whether dem enable the preview.

You no get compatible cluster? The official sample repository,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
get `provision_aks` script wey go create one (Azure CNI Overlay, OIDC, Workload Identity
and Kata sandbox pool). Run am once without `-Apply` make you first review the plan, then run
preflight for the result.

---

## 5. Step 2: Plan networking and permissions

Foundry must reach your cluster and your agents must reach the things wey dem depend on. Go through the
[network and firewall rules](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**before** you provision. Na these points dey matter pass:

- **Inbound.** Foundry dey reach the `foundry-router` service wey dey inside the cluster. If you use private
  networking, allow TCP 443 from Foundry delegated subnet (one `/27` subnet or bigger
  wey dem delegate `Microsoft.App/environments`) go im internal load balancer. If your Foundry
  account no dey use private virtual network injection (and for the known-issue regions wey dey below),
  Foundry dey use **public** load balancer instead: allow TCP 443 to im IP from the
  `AzureMachineLearning` service tag (`AzureCloud` for East US 2 and Sweden Central), and no
  put proxy or web application firewall wey terminate TLS in front of am.
- **Outbound.** Allow the AKS extension, Microsoft Container Registry, Microsoft Entra ID,
  your registry, the session snapshot storage, telemetry and your Foundry endpoints. No apply
  TLS inspection to the AKS control plane, Microsoft Container Registry or Entra sign-in.
- **If you block these endpoints, provisioning or extension updates fit time out**, so if
  stalled `azd provision` often mean say na firewall problem.

---

## 6. Step 3: Read the agent and manifest

The sample small on purpose so **hosting** na the lesson, no be the agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** na normal Microsoft Agent Framework agent wey
`ResponsesHostServer`serve am, exactly like Lesson 4. The only extra na one tool,
`describe_runtime`wey report facts about the process wey dey answer (host name, Python version
and whether Kubernetes service variables dey present). The instructions tell the model to report
na wetin di tool return only, so di agent no go ever *claim* say e dey run for AKS without proof.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** dey build di image. Image wey hosted agent dey use must listen
for port **8088** and answer `/readiness`, just as di one for Lesson 4 dey do.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** na where BYO AKS dey show. Three parts matter:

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

- `agentHosting.clusterResourceId` dey tell `azd` which cluster to connect di Foundry project to.
  If e no dey, `azd` no go create dat connection. (If you create di Foundry resource for di
  Azure portal and choose **Connected AKS cluster**, di portal go make di connection and you go
  remove dis block.)
- `docker` wey get `remoteBuild: true` dey deploy one **container**. No `codeConfiguration`,
  because source deployment no dey supported for AKS.
- Di model deployment na `gpt-5.1`, di standard wey di course use. Di official Microsoft sample dey use
  `gpt-oss-120b` and e dey change client libraries for am; dis sample dey keep di same
  `FoundryChatClient` as di rest of di course.

> **Note.** Di Foundry account and di AKS cluster must dey for di **same region** and di same
> subscription. Set `AZURE_LOCATION` to di cluster region.

---

## 7. Step 4: Set up and deploy

Run dese from `lesson-8-hosted-agents-on-aks`. Dem dey create resources wey cost money. Replace di
placeholders with your own values and **no ever commit dem**; `azd` dey keep environment values inside
one folder wey git ignore `.azure/` .

**1. Enable di preview for di shell wey dey run `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Create environment and point am to your cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Set up Foundry (account, project, model and AKS connection), then deploy di agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continue when di JSON get `instance_identity.principal_id`. Na dat be di **agent instance
identity** from Step 2.

**4. Give di agent access to di model.** Di extension no dey assign dis role for you. Use
di **agent instance** principal, no be di hosting or workload identity, and set di scope to di
Foundry account wey dey host di model deployment:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Check whether e ready and talk to di agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Di second answer suppose include `ORCHID`, wey show say di Foundry session keep di
conversation. `azd ai agent doctor` no dey test model calls, so di invoke na di real test.
Role assignments fit take some minutes to spread; if di first call fail with
authorization error, wait and try again.

---

## 8. Step 5: Check and operate

Use **read-only** commands to see how Foundry set up your agent. Foundry dey manage dese
resources, so look but no change dem.

Di three Kubernetes tools (`az aks get-credentials`, `kubelogin` and `kubectl`) must all use
di **same kubeconfig file**. Dis lesson dey use one file just for dis, so di commands no fit change your
other cluster contexts, and e set `KUBECONFIG` so every tool fit find am. Environment variable
dey last only for di current shell, so run all dese commands for one session.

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

For di namespace list, look for `foundry-system` and your project namespace. Di
`foundry-router` service suppose get load balancer IP (no be `<pending>`) and its pod suppose
dey `Ready`. Di `.azure/` folder dey git-ignored, so di kubeconfig no go ever enter any commit.

Read di agent own logs through Foundry, using di session ID wey `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

For AKS, observability get two layers. Foundry dey record **service-side invocation traces** to di
Application Insights resource wey connect to your project. **You** na you responsible for node,
Kubernetes, network, registry and storage health, and for any OpenTelemetry collector wey you run.

**Troubleshooting**

| Problem | Wetin to check |
|---|---|
| `azd provision` or extension installation dey time out | Outbound rules for di AKS extension and Microsoft Container Registry endpoints |
| `azd provision` dey fail with permission error | You need Owner, or Contributor plus Role Based Access Control Administrator. If not, make administrator [prepare di resources by hand](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke dey fail with model authorization error | Di role dey on di **agent instance** principal and di scope na di **account wey dey host di model**; wait make e take effect |
| No `instance_identity.principal_id` yet | Deployment never finish. Wait, then run again `azd ai agent show --output json` and `azd ai agent doctor` |
| Foundry no fit reach di cluster | `foundry-router` get load balancer IP, di inbound rule match am, and di region no dey for di known-issue list |
| Di AKS setting no dey recognized by `azd` | You set `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` inside **dat** shell, and your `microsoft.foundry` extension support BYO AKS (di official sample note say di standard bundle fit never include preview capability yet) |
| `kubectl` dey show di wrong cluster or dey ask you to sign in | `KUBECONFIG` dey point to di file for dis lesson **inside dis shell**. Run `kubectl config current-context`, then run `kubelogin convert-kubeconfig -l azurecli` again |

See di official
[troubleshooting guide](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
for more detailed diagnostics.

For pull-request evaluation gates, smoke tests and staged promotion of agent versions, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

For pull-request evaluation gates, smoke tests and staged promotion of agent versions, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Clean up

AKS nodes, di registry, storage and di model deployment go continue to cost money until you delete
dem. When you finish, follow di process wey your organization approve, for example, delete di
resource group wey hold di Foundry resources:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Delete di AKS cluster separately if you create am for dis lesson, and remove di local
kubeconfig so no cluster credentials remain. No delete resources wey no be your own.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Test di offline parts

From di repository root:

```bash
python -m unittest -v tests.test_aks_hosting
```

Di tests dey check every preflight requirement (and make sure say each one fit fail), both di Azure CLI and
ARM REST property spellings, say di report no ever print resource IDs, di manifest requirements
(connect AKS, deploy container, no `codeConfiguration`), and say di agent start and answer
`/readiness` inside di process. CI dey also run `azd ai agent doctor --local-only` on di manifest.

---

## Practical exercises

1. **Spot di mistake.** Save di output of `az aks show` for one test cluster and run di preflight.
   Fix every check wey fail, or explain why you no fit change am for cluster wey already dey.
2. **Choose where to host am.** For (one) hackathon demo, (one) bank wey policy require all compute to dey inside
   im own subscription Kubernetes, and (one) team wey no get Kubernetes experience, decide between
   hosting wey Foundry manage and your own AKS cluster, and explain your choice.
3. **Read di manifest.** Inside `azure.yaml`, find di line wey decide where di agent dey run. Wetin
   go happen to di same `azure.yaml` if you delete am?
4. **Map di identities.** For each step (image pull, session snapshot, model call, installing di
   Foundry extension), name di identity wey dey do am.
5. **Change one Lesson 4 agent.** Wetin you need to change for Lesson 4 `azure.yaml` to deploy
   im agent on AKS, and which Lesson 4 features you go lose?

---

## Resources

- [Hosted agent for your own AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Quickstart: Deploy hosted agent to AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Requirements before you start and AKS requirements (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architecture and resources (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Available features and limitations (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Set up network and firewall rules for BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Prepare resources by hand for hosted agents on your AKS cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Troubleshoot hosted agents for your own AKS cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Official sample: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosted agents for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service documentation](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->