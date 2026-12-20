# 레슨 8: 자체 AKS 클러스터에서 호스팅 에이전트 실행 (미리 보기)

레슨 [레슨 4](../lesson-4-agentdeployment/README.md) 에서는 호스팅 에이전트를 배포했고 Microsoft
에서 Foundry가 에이전트를 실행했습니다. [레슨 5](../lesson-5-hosted-agents-production/README.md) 에서는
에이전트를 관리하는 방법을 배웠습니다. 많은 팀은 여기서 멈추는 것이 적절합니다.

일부 조직에는 한 가지 요구 사항이 더 있습니다: **에이전트 워크로드는 이미 운영 중인
Kubernetes 경계 내에서 실행되어야 하며**, 자체 네트워킹, 정책, 모니터링 및
용량 계획을 적용해야 합니다. Foundry의 **자체 AKS 클러스터에서 호스팅 에이전트 실행** 이라고도 하는 이 기능은
**자체 AKS 사용 (BYO AKS)**, 이러한 경우를 위한 기능입니다. 에이전트는 사용자가 소유한 Azure
Kubernetes Service (AKS) 클러스터에서 실행되고, **Foundry Agent Service는 에이전트를 배포하고
버전을 관리하고 호출하는 곳으로 계속 사용됩니다**.

> **미리 보기.** 자체 AKS 클러스터에서 호스팅 에이전트 실행 기능은 **공개 미리 보기**. 상태입니다.
> [Microsoft Azure 미리 보기용 추가 사용 약관](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 이 적용되며 기능 집합은 변경될 수 있습니다. Microsoft의 자체 샘플도 *프로덕션용이 아닌* 샘플
> 템플릿으로 설명되어 있습니다. 또한 미리 보기가 활성화된 구독과 지역이 필요합니다.
> AKS 노드, 모델 배포, 컨테이너 레지스트리, 스토리지 및 원격 분석에는 모두
> **Azure 요금이 부과됩니다**.

> **이 리포지토리에서 검증한 내용.** 사전 검사 도구, 샘플 에이전트,
> 매니페스트 및 이 레슨의 테스트는 Azure 계정 없이 오프라인 CI 검사로 확인했습니다.
> 컨테이너 이미지는 로컬에서 빌드했습니다: `/readiness` 는 HTTP 200을 반환했고 Docker 상태
> 검사도 통과했습니다. GitHub 호스팅 워크플로는 아직 실행되지 않았습니다.
> 프로비저닝, 배포 및 클러스터 확인 단계는 Microsoft Learn과
> 공식 샘플을 따르지만, 이 과정에서는 **처음부터 끝까지 실행해 보지 않았습니다**: 미리 보기가 활성화된
> 구독과 요금이 청구되는 AKS 노드가 필요하기 때문입니다. 특히 `gpt-5.1` 를 사용한 배포는
> `FoundryChatClient` 이 과정에서 선택한 방법입니다. 공식 샘플은 `gpt-oss-120b`을 사용합니다. 기능을 기반으로 계획하기 전에
> [기능 가용성 문서](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> 에서 최신 상태를 확인하세요.

## 학습 목표

이 레슨을 마치면 다음을 할 수 있습니다:

- 에이전트를 **자체 AKS 클러스터에서 호스팅할지** Foundry 관리형 호스팅에서 실행할지 결정합니다.
- 누가 무엇을 운영하는지 <strong>설명합니다</strong> (Foundry, 사용자 및 Azure) 와 어떤 **ID** 가 관련되는지 설명합니다.
- 설계를 시작하기 전에 영향을 미치는 미리 보기 **제한 사항을** 나열합니다.
- **실행 가능한 사전 검사 도구를 사용해 AKS 클러스터가** 문서화된 요구 사항을 충족하는지 확인합니다.
- Foundry 프로젝트를 클러스터에 연결하고 `azure.yaml` 배포하는 <strong>컨테이너를</strong>
  호스팅 에이전트에 연결하는 을 읽습니다.
- 에이전트를 배포하고 호출하고 모니터링하며, 직접 모니터링해야 하는 부분을 파악합니다.

---

## 필수 조건

1. 완료한 [레슨 4를](../lesson-4-agentdeployment/README.md) (통해 호스팅 에이전트가 무엇인지 알게 되었고)
   레슨 5도 [읽었습니다.](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS 미리 보기가 활성화된 Azure 구독 및 지역 **이 필요합니다**. Foundry가
   지원 ID와 역할 할당을 만들 수 있도록 계정에 <strong>소유자</strong>, 또는
   <strong>기여자</strong> 및 **역할 기반 액세스 제어 관리자**, 권한이 구독에 있어야 합니다.
   관리자가 이를 미리 프로비저닝할 수도 있습니다. 자세한 내용은
   [리소스 수동 준비를](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. 참조하세요. `gpt-5.1` Global Standard 배포 및 AKS 에이전트 노드 풀에 대한 할당량도 필요합니다.
4. 로컬 도구: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 이상,**, Python 3.13,
   `kubectl` 그리고 Azure `kubelogin`.
5. 미리 보기에서 사용하는 확장도 필요합니다:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

이 레슨의 오프라인 부분에서는 (사전 검사 도구와 테스트를 실행할 때) 리포지토리 루트의 과정
종속성만 있으면 됩니다 (`python -m pip install -r requirements.txt`).

---

## 1. 자체 AKS 클러스터에서 에이전트를 호스팅하는 이유

이를 컴퓨팅이 **어디에서 실행되는지 선택하는 일로**. 생각해 보세요. 에이전트 코드, Responses 프로토콜 및
에이전트 호출 방식은 그대로입니다. 내부에서 실행되는 머신의 소유자만 달라집니다.

| 선택... | 상황 |
|---|---|
| **Foundry 관리형 호스팅** (레슨 4 및 5) | 을 사용할 때는 운영 작업을 최소화하고 싶습니다. Microsoft가 호스팅 인프라를 운영합니다. 이것이 기본 옵션이며 기능이 가장 많습니다. |
| **자체 AKS 클러스터** (이 레슨) | 을 사용하는 경우는 정책상 Kubernetes 경계 내에서 워크로드를 실행해야 하거나, 이미 AKS 거버넌스, 네트워킹, 모니터링 및 용량 관리 방식을 갖추었거나, 에이전트 컴퓨팅에 고객 관리형 네트워킹, ID, 스토리지 및 레지스트리가 필요한 경우입니다. |

책임은 <strong>공유됩니다</strong>:

| Microsoft가 관리 | 사용자가 관리 |
|---|---|
| Foundry Agent Service 및 해당 API | AKS 클러스터, 노드 풀, Kubernetes 버전 및 노드 이미지 |
| 클러스터에 설치된 Foundry 구성 요소의 배포 및 업데이트 | 가상 네트워크, DNS, 경로, 방화벽 및 프라이빗 엔드포인트 |
| 에이전트 오케스트레이션 및 인증된 호출 라우팅 | 관리 ID, 역할 할당, 스토리지 및 Azure Container Registry |
| Foundry 서비스 상태 | 에이전트 코드, 컨테이너 이미지, 클러스터 용량 및 자체 모니터링 |

> **핵심 사항::** BYO AKS를 사용하면 <strong>운영</strong> 책임이 사용자에게 넘어갑니다. 팀에서 노드
> 이미지를 패치하고 노드 풀 크기를 조정할 사람이 없다면 Foundry 관리형 호스팅을 계속 사용하세요.

---

## 2. 작동 방식

Foundry는 계속해서 **서비스 진입점 역할을 합니다**. 에이전트는 클러스터의
전용 샌드박스 노드 풀에서 Kubernetes 워크로드로 실행됩니다. Foundry가 설치하는 구성 요소는 (AKS 확장으로서)
에이전트 배포를 Kubernetes 리소스로 변환하고 요청을 해당 리소스로 라우팅합니다.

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

다섯 가지 ID가 각자의 책임을 분리합니다. 각 ID를 구별할 수 있으면
디버깅 시간을 크게 줄일 수 있습니다:

| ID | 용도 |
|---|---|
| **사용자 (운영자)** | 호스팅 구성을 만들고 에이전트를 배포합니다. 실행 중인 에이전트에서는 사용되지 않습니다. |
| **호스팅 관리 ID** | Foundry가 클러스터에 Foundry 구성 요소를 설치하고 관리하는 데 사용합니다. |
| **워크로드 관리 ID** | 에이전트 워크로드에서 세션 스냅샷 스토리지에 액세스하는 데 사용합니다. |
| **AKS kubelet ID** | 노드가 Azure Container Registry에서 에이전트 이미지를 가져올 때 인증합니다. 에이전트 컨테이너가 직접 이미지를 가져오는 것은 아닙니다. |
| **에이전트 인스턴스 ID** | 배포된 에이전트 자체의 ID입니다. 에이전트가 액세스해야 하는 <strong>모델</strong>. |

에이전트 세션은 각 세션의 홈 디렉터리를
스토리지 계정에 **보관하여 일시 중지하고 다시 시작합니다. 이 계정은 사용자가 소유하며,**. Microsoft가 해당 콘텐츠를 관리합니다. 콘텐츠는 변경되거나 삭제될 수 있으며
사전 통지 없이 이루어질 수 있습니다. 자체 데이터를 저장하는 장소가 아니라 플랫폼 상태로 취급하세요.

전체 내용을 보려면 [아키텍처 문서를](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
참조하세요. 네트워크 흐름, 내부 TLS 및 인증서 처리에 관한 내용이 있습니다.

---

## 3. 빌드 전에 제한 사항 확인

호스팅 에이전트 기능 중 상당수는 두 호스팅 옵션에서 동일하게 작동하지만, 모두 그렇지는 않습니다. 다음
차이점을 고려해 (계획하세요. 2026년 12월 미리 보기 기준 상태이며, 항상
[기능 가용성 문서](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**에서 다시 확인하세요.:**

- **미리 보기에서 지원되지 않음.** 레슨 4의 `azure.yaml` 는 `codeConfiguration`를 사용합니다. AKS에서는
  대신 **컨테이너 이미지** 를 제공해야 하므로 이 레슨에는 별도의 이미지가 있습니다.
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot 및 Teams에 직접 게시하기.
- 세션 컴퓨팅 명령 및 노출된 세션 포트.
- Azure Policy를 통한 송신 거버넌스, 시작 메모리 스냅샷 및 프라이빗 스킬 카탈로그.
- Microsoft Copilot <strong>하네스는</strong>. 프롬프트 에이전트용 런타임입니다 (자세한 내용은
  [레슨 5를](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  참조하세요. 따라서 여기에는 적용되지 않습니다.

**사용 가능하지만 차이가 있음:**

- 동시 세션 수는 **노드 풀 용량에**, 따라 달라지며 플랫폼에서 고정된 제한을 적용하지 않습니다.
- 네트워크 송신 정책을 사용할 수 있지만, 비밀 값으로 관리되는 헤더는 제외됩니다.
- Terraform은 **독립 실행형** Terraform으로 사용할 수 있지만, `azd`.
- 을 통해서는 사용할 수 없습니다. (JFrog, Harbor) 는 Kubernetes 자격 증명 공급자를 통해 사용할 수 있으며, 해당 공급자를
  노드에 설치해야 합니다.

**알려진 문제::** Japan West, Poland Central, Switzerland West, UK West 및 West Central US에서는
Foundry에서 클러스터로 향하는 트래픽이 <strong>공용</strong> 네트워크를 사용합니다. 사용자 지정 가상
네트워크를 사용하더라도 마찬가지입니다.

---

## 4. 1단계: 클러스터 확인

거의 적합한 클러스터는 늦게, 그리고 서서히 실패합니다. 미리 보기에는 특정 설정이 필요하므로
먼저 확인하세요. 이 레슨에는 [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)이라는 작은 도구가 포함되어 있습니다. 이 도구는
의 출력을 읽고 `az aks show` 문서화된 각 요구 사항을 <strong>통과</strong>, <strong>실패</strong>
또는 <strong>경고</strong>.

| 영역 | 요구 사항 |
|---|---|
| 클러스터 | AKS **Standard** (여야 하며 Automatic은 사용할 수 없습니다. Kubernetes 버전은)1.31 이상이어야 하고 **관리 ID를 사용해야 합니다**, 서비스 주체는 사용할 수 없습니다. 네트워킹은 (필수입니다) |
| Azure CNI Overlay | <strong>또는</strong> Azure CNI Pod Subnet **이어야 하며**, 네트워크 정책을 **활성화해야 합니다** kubenet 및 Azure CNI Node Subnet은 지원되지 않습니다. (ID) |
| OIDC 발급자 | <strong>및</strong> Workload Identity가 **활성화되어 있어야 합니다** 에이전트 풀 |
| 전용 | 사용자 <strong>풀을</strong> Azure Linux에서 **사용해야 합니다. 노드가 하나 이상 있어야 하고 노드 이미지는** 이상이어야 하며 레이블도 필요합니다 **`KataVmIsolation`**, 상태 `AKSAzureLinux-V3katagen2-202608.14.0` 클러스터와 `agents.ai.azure.com/sandbox-node=true` |
| 에이전트 풀 모두 | 를 보고해야 합니다 <strong>지역</strong> 클러스터는 Foundry 계정과 `Succeeded` |
| 같은 구독의 | 같은 지역에 있어야 합니다 **클러스터에서 실행하려면** 읽기 전용입니다. 이 도구는 |

만 호출합니다: (또는 Azure에 전혀 액세스하지 않고 저장된 출력에서 실행할 수도 있습니다: `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

다음은 몇 가지 설정 오류가 있는 클러스터의 예입니다:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

가상 예시입니다 (종료 코드는):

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

실패가 없을 때 `0` 요구 사항이 실패했을 때 `1` 클러스터를 읽을 수 없을 때 각각 `2` 이며 파이프라인에서 사용할 수 있습니다. 구독 ID나 리소스 ID는 출력하지 않습니다.
통과 결과는 필요조건이지 충분조건은 아닙니다.

> **이 도구는 네트워킹이나.** 방화벽 규칙, 권한, 할당량 또는 미리 보기 활성화 여부를 확인하지 않습니다.
> 호환되는 클러스터가 없나요? 공식 샘플 리포지토리에는

클러스터를 만드는
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
스크립트가 포함되어 있습니다 `provision_aks` (Azure CNI Overlay, OIDC, Workload Identity (및 Kata 샌드박스 풀).
먼저)를 사용하지 않고 한 번 실행해 계획을 검토한 다음 `-Apply` 실행하고
결과에 대해 사전 검사를 실행하세요.

---

## 5. 2단계: 네트워킹 및 권한 계획

Foundry가 클러스터에 연결할 수 있어야 하고 에이전트는 종속 항목에 연결할 수 있어야 합니다.
[네트워크 및 방화벽 규칙을](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
<strong>프로비저닝</strong> 하기 전에 검토하세요. 가장 중요한 항목은 다음과 같습니다:

- **인바운드.** Foundry에서 클러스터 내 `foundry-router` 서비스에 연결합니다. 프라이빗
  네트워킹을 사용하는 경우 Foundry 위임 서브넷에서 TCP 443을 허용하세요. (또는 `/27` 그 이상의 크기인 서브넷을
  에 위임하여 `Microsoft.App/environments`) 내부 부하 분산 장치로 연결해야 합니다. Foundry
  계정에서 프라이빗 가상 네트워크 삽입을 사용하지 않고 (아래의 알려진 문제 지역에 해당하는 경우에는),
  Foundry에서 <strong>공용</strong> 부하 분산 장치를 사용합니다. 다음의
  `AzureMachineLearning` 서비스 태그에서 해당 IP로 향하는 TCP 443을 허용하세요 (`AzureCloud` (East US 2 및 Sweden Central))그리고 그 앞에 TLS를 종료하는
  프록시나 웹 애플리케이션 방화벽을 두지 마세요.
- **아웃바운드.** AKS 확장, Microsoft Container Registry, Microsoft Entra ID,
  사용자 레지스트리, 세션 스냅샷 스토리지, 원격 분석 및 Foundry 엔드포인트에 대한 연결을 허용하세요. 다음에는
  TLS 검사를 적용하지 마세요: AKS 컨트롤 플레인, Microsoft Container Registry 또는 Entra 로그인.
- **이 엔드포인트를 차단하면 프로비저닝 또는 확장 업데이트 시간이 초과될 수 있습니다.**, 따라서
  중단된 `azd provision` 상태가 발생하면 방화벽 문제인 경우가 많습니다.

---

## 6. 3단계: 에이전트 및 매니페스트 읽기

샘플은 의도적으로 단순하게 구성하여 <strong>호스팅이</strong> 에이전트가 아니라 레슨의 핵심이 되도록 했습니다.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** 는 일반적인 Microsoft Agent Framework 에이전트이며
`ResponsesHostServer`로 제공됩니다. 레슨 4와 동일합니다. 추가된 것은 도구 하나뿐입니다.
`describe_runtime`이 도구는 (호스트 이름과 Python 버전,
그리고 Kubernetes 서비스 변수가 있는지 여부 등 요청에 응답하는 프로세스의 정보를 보고합니다). 지침은 모델에 다음을 보고하도록 합니다
도구가 반환한 내용만 사용하므로 에이전트는 절대 *주장하지 않습니다* 근거 없이 AKS에서 실행된다고.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** 이미지를 빌드합니다. 호스팅 에이전트 이미지는 다음 포트에서 수신 대기해야 합니다
포트 **8088** 응답해야 합니다 `/readiness`. Lesson 4의 이미지도 마찬가지입니다.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** BYO AKS가 등장하는 부분입니다. 중요한 요소는 세 가지입니다:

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

- `agentHosting.clusterResourceId` 알립니다 `azd` Foundry 프로젝트를 연결할 클러스터를.
  이 항목이 없으면 `azd` 해당 연결을 만들지 않습니다. (Foundry 리소스를
  Azure Portal에서 만들고 **Connected AKS cluster**, 을 선택하면 포털이 연결을 만들므로 이 블록을
  제거합니다.)
- `docker` 을 사용해 `remoteBuild: true` 를 배포합니다 <strong>컨테이너</strong>. 항목은 없습니다 `codeConfiguration`,
  AKS에서는 소스 배포가 지원되지 않기 때문입니다.
- 모델 배포는 `gpt-5.1`이며 과정의 표준입니다. 공식 Microsoft 샘플은
  `gpt-oss-120b` 을 사용하고 클라이언트 라이브러리도 이에 맞게 변경하지만, 이 샘플은 과정의 나머지 부분과 동일한
  `FoundryChatClient` 을 유지합니다.

> **참고.** Foundry 계정과 AKS 클러스터는 **동일한 지역** 및 동일한
> 구독에 있어야 합니다. 설정 `AZURE_LOCATION` 을 클러스터의 지역으로 지정합니다.

---

## 7. 4단계: 프로비저닝 및 배포

다음 명령은 `lesson-8-hosted-agents-on-aks`에서 실행합니다. 요금이 발생하는 리소스가 만들어집니다. 다음 항목을 자신의 값으로 바꾸고
자리 표시자를 대체하고 **절대 커밋하지 마세요**; `azd` 환경 변수는
git에서 제외되는 `.azure/` 폴더에 저장합니다.

**1. 다음 명령을 실행하는 셸에서 미리 보기 기능을 활성화합니다 `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. 환경을 만들고 클러스터를 지정합니다:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry (계정, 프로젝트, 모델 및 AKS 연결을)프로비저닝한 다음 에이전트를 배포합니다:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON에 `instance_identity.principal_id`이 포함되면 계속 진행합니다. 이것이 2단계에서 만든 **에이전트 인스턴스
ID입니다** .

**4. 에이전트에 모델 액세스 권한을 부여합니다.** 확장 프로그램은 이 역할을 대신 할당하지 않습니다. 다음을 사용하세요
에서 **에이전트 인스턴스** 주체를 지정합니다. 호스팅 또는 워크로드 ID가 아니며, 모델 배포를 호스팅하는
Foundry 계정을 범위로 지정합니다:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. 준비 상태를 확인하고 에이전트와 대화합니다:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

두 번째 응답에는 `ORCHID`가 포함되어야 합니다. 이는 Foundry 세션에서
대화가 유지되었음을 보여줍니다. `azd ai agent doctor` 은 모델 호출을 테스트하지 않으므로 실제 테스트는 invoke입니다.
역할 할당이 적용되기까지 몇 분 정도 걸릴 수 있습니다. 첫 호출에서
권한 부여 오류가 발생하면 기다렸다가 다시 시도하세요.

---

## 8. 5단계: 확인 및 운영

를 사용해 **읽기 전용** 명령으로 Foundry가 에이전트를 배치한 방식을 확인합니다. Foundry가 이러한
리소스를 관리하므로 확인만 하고 변경하지 마세요.

세 가지 Kubernetes 도구는 (`az aks get-credentials`, `kubelogin` 및 `kubectl`) 모두 다음을 사용해야 합니다
동일한 **kubeconfig 파일**. . 이 단계에서는 전용 파일을 사용해 명령이
다른 클러스터 컨텍스트를 변경하지 않도록 하고, 다음을 설정합니다 `KUBECONFIG` 모든 도구가 파일을 찾을 수 있도록 합니다. 환경 변수는
현재 셸에서만 유효하므로 모든 명령을 한 세션에서 실행하세요.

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

네임스페이스 목록에서 `foundry-system` 및 프로젝트의 네임스페이스를 찾습니다.
`foundry-router` 서비스에는 로드 밸런서 IP가 있어야 하며 (가 아니어야 합니다 `<pending>`) 그리고 해당 파드는
상태여야 합니다 `Ready`. `.azure/` 폴더는 git에서 제외되므로 kubeconfig가 커밋에 포함되지 않습니다.

출력된 세션 ID를 사용해 Foundry를 통해 에이전트 자체 로그를 확인합니다 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS에서 관찰 가능성은 두 계층으로 이루어집니다. Foundry는 다음을 기록합니다 **서비스 측 호출 추적 데이터** 를
프로젝트에 연결된 Application Insights 리소스에 기록합니다. **다음 상태는** 노드,
Kubernetes, 네트워크, 레지스트리 및 스토리지의 상태와 직접 실행하는 OpenTelemetry 수집기를 책임져야 합니다.

**문제 해결**

| 증상 | 확인할 항목 |
|---|---|
| `azd provision` 또는 확장 프로그램 설치가 시간 초과됨 | AKS 확장 프로그램 및 Microsoft Container Registry 엔드포인트에 대한 아웃바운드 규칙 |
| `azd provision` 권한 오류와 함께 실패함 | Owner 또는 Contributor와 Role Based Access Control Administrator가 필요합니다. 그렇지 않으면 관리자에게 [리소스를 수동으로 준비해 달라고 요청하세요](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| 모델 권한 부여 오류로 invoke가 실패함 | 역할이 다음 항목에 할당되어 있습니다 **에이전트 인스턴스** 주체이며 다음 범위로 지정되어 있습니다 **모델을 호스팅하는 계정**; 적용될 때까지 기다립니다 |
| 아직 `instance_identity.principal_id` 이 없습니다 | 배포가 완료되지 않았습니다. 기다린 다음 다시 실행합니다 `azd ai agent show --output json` 및 `azd ai agent doctor` |
| Foundry가 클러스터에 연결할 수 없음 | `foundry-router` 에 로드 밸런서 IP가 있는지, 인바운드 규칙이 해당 IP와 일치하는지, 지역이 알려진 문제 목록에 없는지 확인합니다 |
| AKS 설정이 다음에서 인식되지 않음 `azd` | 을 설정했는지 확인합니다 `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` 에서 <strong>해당</strong> 셸을 사용하고 `microsoft.foundry` 확장 프로그램이 BYO AKS를 지원하는지 확인합니다 (공식 샘플에는 표준 번들에 아직 미리 보기 기능이 포함되지 않았을 수 있다고 나와 있습니다) |
| `kubectl` 잘못된 클러스터를 표시하거나 로그인하라는 메시지가 표시됨 | `KUBECONFIG` 이 단계의 파일을 가리키는지 확인합니다 **이 셸에서**. 을 실행한 다음 `kubectl config current-context`을 실행하고 `kubelogin convert-kubeconfig -l azurecli` 을 다시 실행합니다 |

자세한 진단은 공식
[문제 해결 가이드](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
를 참조하세요.

풀 요청 평가 게이트, 스모크 테스트 및 에이전트 버전의 단계적 승격은 다음을 참조하세요
[13과: 에이전트용 CI/CD](../lesson-13-agent-cicd/README.md).

풀 요청 평가 게이트, 스모크 테스트 및 에이전트 버전의 단계적 승격은 다음을 참조하세요
[13과: 에이전트용 CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. 정리

AKS 노드, 레지스트리, 스토리지 및 모델 배포는 삭제할 때까지 계속 비용이 발생합니다.
작업을 마치면 조직에서 승인한 절차를 따르세요. 예를 들어 Foundry 리소스를 보유한
리소스 그룹을 삭제할 수 있습니다:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

이 단계를 위해 AKS 클러스터를 만들었다면 별도로 삭제하고 로컬
kubeconfig도 제거해 클러스터 자격 증명이 남지 않도록 하세요. 소유하지 않은 리소스는 삭제하지 마세요.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## 오프라인 부분 테스트

리포지토리 루트에서 다음을 실행합니다:

```bash
python -m unittest -v tests.test_aks_hosting
```

테스트는 모든 사전 확인 요구 사항을 검사하며 (각 항목이 실패할 수 있는지도 확인합니다), Azure CLI와
ARM REST 속성 표기, 보고서에 리소스 ID가 출력되지 않는지, 매니페스트 불변 조건을 확인합니다
(AKS에 연결되고 컨테이너를 배포하며, `codeConfiguration`)가 없고 에이전트가 시작되어 응답하는지도 확인합니다
`/readiness` 프로세스 내에서. CI는 또한 매니페스트에 대해 `azd ai agent doctor --local-only` 를 실행합니다.

---

## 실습 과제

1. **실수 찾기.** 의 출력을 테스트 클러스터용으로 저장하고 사전 확인을 실행합니다. `az aks show` 실패한 항목을 각각 수정하거나 기존 클러스터에서 변경할 수 없는 이유를 설명하세요.
   호스팅 환경 선택
2. **다음 상황에 대해.** a (해커톤 데모,) b (모든 컴퓨팅을) 자체 구독의 Kubernetes 내부에서 수행해야 하는 정책이 있는 은행, 그리고
   c (Kubernetes 전문 지식이 없는 팀 중에서) Foundry 관리형 호스팅과 자체 AKS 클러스터 중 하나를 선택하고 이유를 설명하세요.
   매니페스트 읽기
3. **에서.** 에이전트가 실행될 위치를 결정하는 줄을 찾으세요. 해당 줄을 삭제하면 동일한 `azure.yaml`은 어떻게
   되나요? `azure.yaml` ID 매핑
4. **각 단계에 대해.** 이미지 가져오기, 세션 스냅샷, 모델 호출, (Foundry 확장 프로그램 설치
   을 수행하는 ID를 지정하세요.)Lesson 4 에이전트 변환
5. **Lesson 4의.** 를 AKS에 배포하려면 무엇을 변경해야 하며 `azure.yaml` 어떤 Lesson 4 기능을
   사용할 수 없게 되나요?

---

## 리소스

- [자체 AKS 클러스터에서 호스팅 에이전트 실행 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [빠른 시작: 호스팅 에이전트를 AKS에 배포 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [사전 요구 사항 및 AKS 요구 사항 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [아키텍처 및 리소스 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [기능 가용성 및 제한 사항 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS의 네트워크 및 방화벽 규칙 구성 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [AKS 클러스터에서 호스팅 에이전트용 리소스 수동 준비](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [자체 AKS 클러스터의 호스팅 에이전트 문제 해결](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [공식 샘플: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service의 호스팅 에이전트](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service 설명서](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->