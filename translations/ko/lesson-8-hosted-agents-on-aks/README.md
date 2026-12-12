# 강의 8: 자체 AKS 클러스터의 호스팅 에이전트 (미리 보기)

강의 [강의 4](../lesson-4-agentdeployment/README.md) 에서 호스팅 에이전트를 배포했고 Microsoft
강의 [강의 5](../lesson-5-hosted-agents-production/README.md) 에서는 에이전트를 관리하는 방법을
배웠습니다. 많은 팀은 여기서 멈추는 것이 적절합니다.

일부 조직에는 한 가지 요구 사항이 더 있습니다: **에이전트 워크로드가 이미 운영 중인
Kubernetes 경계 내에서 실행되어야 하며**, 자체 네트워킹, 정책, 모니터링 및
용량 계획을 갖춰야 합니다. Foundry의 **자체 AKS 클러스터에서 호스팅하는 에이전트** 기능은
**자체 AKS 사용 (BYO AKS)**, 이라고도 하며, 이러한 경우를 위해 만들어졌습니다. 에이전트는 사용자가 소유한 Azure
Kubernetes Service (AKS) 클러스터에서 실행되고, **Foundry Agent Service는 계속해서
에이전트를 배포하고, 버전을 관리하고, 호출하는 곳입니다**.

> **미리 보기.** 자체 AKS 클러스터에서 호스팅하는 에이전트는 **공개 미리 보기**. 입니다. 미리 보기에는
> [Microsoft Azure 미리 보기 보충 사용 약관](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 이 적용되고, 기능 구성이 변경될 수 있으며, Microsoft 자체 샘플도 <em>아닌</em> 것으로 설명합니다.
> 프로덕션에 바로 사용할 수 있는 템플릿이 아닙니다. 또한 미리 보기가 활성화된
> 구독과 지역이 필요합니다. AKS 노드, 모델 배포, 컨테이너 레지스트리, 스토리지 및 원격 분석에는 모두
> **Azure 요금이 발생합니다**.

> **이 저장소에서 검증한 항목.** 사전 검사 도구, 샘플 에이전트,
> 매니페스트 및 이 강의의 테스트는 Azure 계정 없이 오프라인 CI 검사로 확인합니다.
> 컨테이너 이미지는 로컬에서 빌드했습니다: `/readiness` 는 HTTP 200을 반환했고 Docker 상태 확인도
> 통과했습니다. GitHub 호스팅 워크플로는 아직 실행하지 않았습니다.
> 프로비저닝, 배포 및 클러스터 검증 단계는 Microsoft Learn과
> 공식 샘플을 따르지만, 이 과정에서는 **처음부터 끝까지 실행해 보지 않았습니다**: 이 단계에는 미리 보기가 활성화된
> 구독과 요금이 발생하는 AKS 노드가 필요합니다. 특히 `gpt-5.1` 를 사용한 배포는
> `FoundryChatClient` 이 과정에서 선택한 방식입니다. 공식 샘플에서는 `gpt-oss-120b`를 사용합니다. 기능을 전제로 계획을 세우기 전에
> [기능 가용성 문서](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> 에서 최신 상태를 확인하세요.

## 학습 목표

이 강의를 마치면 다음을 할 수 있습니다:

- 에이전트를 **자체 AKS 클러스터** 에 호스팅할지, Foundry 관리형 호스팅을 사용할지 결정합니다.
- 설명합니다: **누가 무엇을 운영하는지** (Foundry, 사용자 및 Azure의 역할) 와 어떤 **ID** 가 관련되는지 설명합니다.
- 미리 보기의 **제한 사항** 중 설계 및 구축 전에 고려해야 할 항목을 나열합니다.
- **AKS 클러스터가** 문서화된 요구 사항을 충족하는지 실행 가능한 사전 검사 도구로 확인합니다.
- Foundry 프로젝트를 클러스터에 연결하고 `azure.yaml` 에이전트를 배포하는 <strong>컨테이너</strong>
  기반 호스팅 에이전트에 연결하는 방법을 살펴봅니다.
- 에이전트를 배포하고, 호출하고, 모니터링하며, 직접 모니터링해야 하는 부분을 파악합니다.

---

## 사전 요구 사항

1. 완료한 [강의 4](../lesson-4-agentdeployment/README.md) (에서 호스팅 에이전트가 무엇인지 알고)
   강의 5 [도 읽었습니다.](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS 미리 보기가 활성화된 Azure 구독 및 지역 **이 필요합니다**. Foundry가
   지원 ID와 역할 할당을 만들 수 있도록 계정에 <strong>소유자</strong>, 또는
   <strong>기여자</strong> 와 함께 **역할 기반 액세스 제어 관리자**, 권한이 구독에 있어야 합니다.
   관리자가 이러한 항목을 미리 프로비저닝할 수도 있습니다. 자세한 내용은
   [리소스 수동 준비](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard 배포와 AKS 에이전트 노드 풀에 대한 `gpt-5.1` 할당량이 필요합니다.
4. 로컬 도구: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 이상,**, Python 3.13,
   `kubectl` 및 Azure `kubelogin`.
5. 미리 보기에서 사용하는 확장

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

이 강의의 오프라인 부분, 즉 (사전 검사 도구와 테스트를 실행하는 데는) 저장소 루트에서 과정의
종속성만 있으면 됩니다 (`python -m pip install -r requirements.txt`).

---

## 1. 자체 AKS 클러스터에서 에이전트를 호스팅하는 이유

이를 **컴퓨팅이 실행되는 위치를 선택하는 것**. 으로 생각하세요. 에이전트 코드, Responses 프로토콜 및
에이전트 호출 방식은 동일합니다. 내부에서 사용하는 머신의 소유자만 달라집니다.

| 선택 항목 | 상황 |
|---|---|
| **Foundry 관리형 호스팅** (강의 4 및 5) | 운영 작업을 최소화하려는 경우입니다. Microsoft가 호스팅 인프라를 운영합니다. 기본 옵션이며 기능이 가장 많습니다. |
| **자체 AKS 클러스터** (이 강의) | 정책상 워크로드가 자체 Kubernetes 경계 내에서 실행되어야 하거나, 이미 AKS 거버넌스, 네트워킹, 모니터링 및 용량 관리 체계를 갖추었거나, 에이전트 컴퓨팅에 고객 관리형 네트워킹, ID, 스토리지 및 레지스트리가 필요한 경우입니다. |

책임은 <strong>공유됩니다</strong>:

| Microsoft가 관리 | 사용자가 관리 |
|---|---|
| Foundry Agent Service 및 해당 API | AKS 클러스터, 노드 풀, Kubernetes 버전 및 노드 이미지 |
| 클러스터에 설치된 Foundry 구성 요소 배포 및 업데이트 | 가상 네트워크, DNS, 경로, 방화벽 및 프라이빗 엔드포인트 |
| 에이전트 오케스트레이션 및 인증된 호출 라우팅 | 관리 ID, 역할 할당, 스토리지 및 Azure Container Registry |
| Foundry 서비스 상태 | 에이전트 코드, 컨테이너 이미지, 클러스터 용량 및 자체 모니터링 |

> **핵심 사항:** BYO AKS를 사용하면 <strong>운영</strong> 책임이 사용자에게 넘어옵니다. 팀에서 노드
> 이미지를 패치하고 노드 풀 크기를 조정할 의사가 없다면 Foundry 관리형 호스팅을 사용하세요.

---

## 2. 작동 방식

Foundry는 계속해서 **서비스 진입점**. 입니다. 에이전트는 클러스터의
전용 샌드박스 노드 풀에서 Kubernetes 워크로드로 실행됩니다. Foundry가 설치하는 구성 요소( (AKS 확장)가)
에이전트 배포를 Kubernetes 리소스로 변환하고 요청을 라우팅합니다.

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

다섯 가지 ID가 책임을 분리합니다. 각각의 역할을 알면
디버깅 시간을 크게 줄일 수 있습니다:

| ID | 용도 |
|---|---|
| **사용자 (운영자)** | 호스팅 구성을 만들고 에이전트를 배포합니다. 실행 중인 에이전트에서는 사용되지 않습니다. |
| **호스팅 관리 ID** | Foundry가 이 ID를 사용해 클러스터의 Foundry 구성 요소를 설치하고 관리합니다. |
| **워크로드 관리 ID** | 에이전트 워크로드가 세션 스냅샷 스토리지에 액세스하는 데 사용됩니다. |
| **AKS kubelet ID** | 노드가 Azure Container Registry에서 에이전트 이미지를 가져올 때 인증합니다. 에이전트 컨테이너가 자체적으로 이미지를 가져오지는 않습니다. |
| **에이전트 인스턴스 ID** | 배포된 에이전트 자체의 ID입니다. 이 ID에는 <strong>모델</strong>. |

에이전트 세션은 각 세션의 홈 디렉터리를
스토리지 계정 **에 보관해 일시 중단하고 재개합니다. 이 계정은 사용자가 소유합니다.**. Microsoft가 해당 콘텐츠를 관리하며, 콘텐츠는 변경되거나 삭제될 수 있습니다
예고 없이. 사용자 데이터를 저장하는 곳이 아니라 플랫폼 상태로 취급하세요.

전체 [아키텍처 문서](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
에서 네트워크 흐름, 내부 TLS 및 인증서 처리를 확인하세요.

---

## 3. 구축 전에 제한 사항 확인

호스팅 옵션이 달라도 호스팅 에이전트 기능 대부분은 동일하게 작동하지만, 모두 그런 것은 아닙니다.
이러한 차이 (를 고려해 계획하세요. 상태 기준일은 2026년 12월의 미리 보기이며, 항상
[기능 가용성 문서](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**에서 다시 확인하세요. 미리 보기에서 지원되지 않는 항목:**

- **소스 코드에서 배포.** 강의 4의 `azure.yaml` 는 `codeConfiguration`를 사용합니다. AKS에서는
  대신 **컨테이너 이미지** 를 제공해야 하므로 이 강의에서는 별도의 이미지가 있습니다.
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot 및 Teams에 직접 게시.
- 세션 컴퓨팅 명령 및 노출된 세션 포트.
- 송신 트래픽, 시작 시 메모리 스냅샷 및 프라이빗 기술 카탈로그에 대한 Azure Policy 거버넌스.
- Microsoft Copilot 하네스 <strong>는</strong>. 프롬프트 에이전트용 런타임입니다 ((자세한 내용은
  [강의 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  참조). 따라서 여기에는 적용되지 않습니다.

**지원되지만 차이가 있음:**

- 동시 세션 수는 **노드 풀 용량**, 에 따라 달라지며, 플랫폼에서 고정된 한도를 제공하지 않습니다.
- 네트워크 송신 정책을 사용할 수 있지만, 비밀 값 기반 헤더는 제외됩니다.
- Terraform은 **독립 실행형** Terraform으로 사용할 수 있지만 `azd`.
- 을 통해서는 사용할 수 없습니다. (JFrog, Harbor와 같은 타사 레지스트리는) Kubernetes 자격 증명 공급자를 통해 사용할 수 있습니다. 이 공급자는
  노드에 설치해야 합니다.

**알려진 문제:** 일본 서부, 폴란드 중부, 스위스 서부, 영국 서부 및 미국 중서부에서는
Foundry에서 클러스터로 전송되는 트래픽이 <strong>공용</strong> 네트워크를 사용합니다. 사용자 지정 가상
네트워크를 사용하더라도 마찬가지입니다.

---

## 4. 1단계: 클러스터 확인

거의 맞는 클러스터는 뒤늦게 문제를 일으키며 해결도 오래 걸립니다. 미리 보기에는 특정 설정이 필요하므로
먼저 확인하세요. 이 강의에는 [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)가 포함되어 있습니다. 이 작은 도구는
의 출력을 읽고 `az aks show` 문서화된 각 요구 사항을 다음 중 하나로 보고합니다: <strong>통과</strong>, <strong>실패</strong>
또는 <strong>경고</strong>.

| 영역 | 요구 사항 |
|---|---|
| 클러스터 | AKS **Standard** (여야 하며 Automatic은 사용할 수 없습니다)이며, Kubernetes 버전은 **1.31 이상이어야 합니다**, 관리 ID를 사용해야 합니다 (서비스 주체는 사용할 수 없습니다) |
| 네트워킹 | **Azure CNI Overlay** 또는 **Azure CNI Pod Subnet**, 을 사용하고 **네트워크 정책을** 활성화해야 합니다 (kubenet 및 Azure CNI Node Subnet은 지원되지 않습니다) |
| ID | **OIDC 발급자** 및 **Workload Identity를** 활성화해야 합니다 |
| 에이전트 풀 | 전용 <strong>사용자</strong> 풀을 Azure Linux에서 사용하고 <strong>노드는</strong> 를 사용해야 합니다. 노드는 **`KataVmIsolation`**, 최소 한 개 필요하며 노드 이미지는 `AKSAzureLinux-V3katagen2-202608.14.0` 이상이어야 하고 레이블은 `agents.ai.azure.com/sandbox-node=true` |
| 상태 | 클러스터와 **에이전트 풀 모두** 상태를 보고해야 합니다 `Succeeded` |
| 지역 | 클러스터는 Foundry 계정과 **동일한 지역** 및 동일한 구독에 있어야 합니다 |

클러스터를 대상으로 실행하세요 (읽기 전용이며, 다음 항목만 호출합니다: `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

또는 Azure에 액세스하지 않고 저장된 출력에서 실행할 수도 있습니다:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

다음은 몇 가지 설정이 잘못된 클러스터의 예입니다 (이것은 합성 예제입니다):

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

실패한 항목이 없으면 종료 코드는 `0` 입니다. `1` 요구 사항이 실패하면 `2` 클러스터를
읽을 수 없으면 다른 코드를 반환하므로 파이프라인에서 사용할 수 있습니다. 구독 ID나 리소스 ID는 출력하지 않습니다.

> **검사를 통과해도 충분하지 않습니다.** 이 도구는 네트워킹 및
> 방화벽 규칙, 권한, 할당량 또는 미리 보기 활성화 여부를 확인하지 않습니다.

호환되는 클러스터가 없나요? 공식 샘플 저장소의
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
에는 클러스터를 만드는 `provision_aks` 스크립트가 포함되어 있습니다 (Azure CNI Overlay, OIDC, Workload Identity
및 Kata 샌드박스 풀을 구성합니다)를 지정하지 않고 한 번 실행해 `-Apply` 먼저 계획을 검토한 다음
결과에 대해 사전 검사를 실행하세요.

---

## 5. 2단계: 네트워킹 및 권한 계획

Foundry는 클러스터에 연결할 수 있어야 하고, 에이전트는 종속 항목에 연결할 수 있어야 합니다.
[네트워크 및 방화벽 규칙](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
<strong>을</strong> 프로비저닝 전에 검토하세요. 특히 다음 사항이 중요합니다:

- **인바운드.** Foundry가 클러스터의 `foundry-router` 서비스에 연결합니다. 프라이빗 네트워킹에서는
  Foundry 위임 서브넷에서 오는 TCP 443을 허용해야 합니다( (크기가 `/27` 이상인 서브넷을
  에 위임하고 `Microsoft.App/environments`) 내부 부하 분산 장치로 연결합니다. Foundry
  계정에서 프라이빗 가상 네트워크 삽입을 사용하지 않거나 (아래에 나열된 알려진 문제 지역에 있는 경우),
  Foundry는 대신 <strong>공용</strong> 부하 분산 장치를 사용합니다. 해당 IP로 향하는 TCP 443을
  `AzureMachineLearning` 서비스 태그에서 허용하세요 (`AzureCloud` 미국 동부 2 및 스웨덴 중부 지역에서는)). 또한 그 앞에
  TLS를 종료하는 프록시나 웹 애플리케이션 방화벽을 두지 마세요.
- **아웃바운드.** AKS 확장, Microsoft Container Registry, Microsoft Entra ID,
  사용자 레지스트리, 세션 스냅샷 스토리지, 원격 분석 및 Foundry 엔드포인트에 대한 연결을 허용하세요. 다음 항목에는
  TLS 검사를 적용하지 마세요: AKS 제어 평면, Microsoft Container Registry 또는 Entra 로그인.
- **이러한 엔드포인트를 차단하면 프로비저닝이나 확장 업데이트가 시간 초과될 수 있습니다**, 따라서
  중단된 `azd provision` 상태가 나타나면 방화벽 문제일 가능성이 높습니다.

---

## 6. 3단계: 에이전트 및 매니페스트 살펴보기

이 샘플은 의도적으로 간단하게 구성해 <strong>호스팅</strong> 이 강의의 핵심이 되도록 했습니다. 에이전트 자체가 핵심은 아닙니다.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** 는 일반적인 Microsoft Agent Framework 에이전트이며
`ResponsesHostServer`로 서비스됩니다. 강의 4와 동일합니다. 추가된 것은 도구 하나뿐입니다:
`describe_runtime`입니다. 이 도구는 (호스트 이름, Python 버전
및 Kubernetes 서비스 변수가 있는지 여부 등)응답하는 프로세스에 관한 정보를 보고하라고 모델에 지시합니다
도구가 반환하는 내용만 사용하므로 에이전트는 *실행된다고 주장하지* 않습니다.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** 이미지를 빌드합니다. 호스팅 에이전트 이미지는 다음 포트에서 수신 대기해야 합니다
포트 **8088** 응답해야 합니다 `/readiness`처럼. Lesson 4의 경우와 같습니다.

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

- `agentHosting.clusterResourceId` 는 `azd` Foundry 프로젝트를 연결할 클러스터를 지정합니다.
  이 없으면 `azd` 는 해당 연결을 만들지 않습니다. (에서
  을 선택하면 **연결된 AKS 클러스터**, 포털에서 연결을 만들므로
  이 블록을 제거합니다.)
- `docker` 와 `remoteBuild: true` 를 배포합니다 <strong>컨테이너</strong>. 은 없습니다 `codeConfiguration`,
  AKS에서는 소스 배포를 지원하지 않기 때문입니다.
- 모델 배포는 `gpt-5.1`입니다
  `gpt-oss-120b` 을 사용하며
  `FoundryChatClient` 을 유지합니다

> **참고.** Foundry 계정과 AKS 클러스터는 **같은 지역** 그리고 같은
> 구독에 있어야 합니다. 다음을 설정하세요 `AZURE_LOCATION` 클러스터의 지역으로.

---

## 7. 4단계: 프로비저닝 및 배포

다음 명령을 `lesson-8-hosted-agents-on-aks`에서 실행하세요. 유료 리소스가 생성됩니다. 다음을 바꾸세요
자리표시자를 자신의 값으로 바꾸고 **절대 커밋하지 마세요**; `azd` 환경 값을 저장하는 위치는
Git에서 무시되는 `.azure/` 폴더입니다.

**1. 셸에서 미리 보기 기능을 활성화합니다. 셸에서 `azd provision`:**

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

**3. Foundry를 프로비저닝합니다 (계정, 프로젝트, 모델 및 AKS 연결을)한 다음 에이전트를 배포합니다:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON에 다음이 포함되면 계속 진행합니다 `instance_identity.principal_id`입니다. 이것이 바로 **에이전트 인스턴스
ID이며** 2단계에서 가져온 것입니다.

**4. 에이전트에 모델 액세스 권한을 부여합니다.** 확장 프로그램이 이 역할을 대신 할당해 주지는 않습니다. 다음을 사용하세요
의 **에이전트 인스턴스** 주체를 사용하고, 호스팅 또는 워크로드 ID는 사용하지 마세요. 범위는 모델 배포를 호스팅하는
Foundry 계정으로 지정합니다:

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

두 번째 응답에는 다음이 포함되어야 합니다 `ORCHID`이 표시되면 Foundry 세션에서
대화가 유지되었음을 알 수 있습니다. `azd ai agent doctor` 은 모델 호출을 테스트하지 않으므로 호출이 실제 테스트입니다.
역할 할당이 전파되는 데 몇 분 정도 걸릴 수 있습니다. 첫 호출에서
권한 부여 오류가 발생하면 잠시 기다렸다가 다시 시도하세요.

---

## 8. 5단계: 확인 및 운영

다음을 사용하여 **읽기 전용** 명령으로 Foundry가 에이전트를 배치한 방식을 확인합니다. Foundry가 이러한
리소스를 관리하므로 확인만 하고 변경하지 마세요.

세 가지 Kubernetes 도구 (`az aks get-credentials`, `kubelogin` 및 `kubectl`) 모두 다음을 사용해야 합니다
동일한 **kubeconfig 파일**. 이 강의에서는 명령이 다른 클러스터 컨텍스트를 변경하지 못하도록 전용 파일을 사용하고, 다음을 설정합니다
따라서 모든 도구가 해당 파일을 찾을 수 있습니다. 환경 변수는 `KUBECONFIG` 모든 도구가 해당 파일을 찾도록 합니다.
현재 셸에서만 유지되므로 이 명령은 모두 한 세션에서 실행하세요.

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

네임스페이스 목록에서 다음을 찾으세요 `foundry-system` 그리고 프로젝트의 네임스페이스도 확인합니다. 해당
`foundry-router` 서비스에는 부하 분산 장치 IP가 있어야 합니다 (이 아니라 `<pending>`) 해당 파드는 다음 상태여야 합니다
이어야 합니다 `Ready`. `.azure/` 폴더는 Git에서 무시되므로 kubeconfig가 커밋에 포함되지 않습니다.

출력된 세션 ID를 사용해 Foundry를 통해 에이전트 자체 로그를 읽습니다 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS에서 관찰 가능성은 두 계층으로 구성됩니다. Foundry는 다음을 기록합니다 **서비스 측 호출 추적** 을
프로젝트에 연결된 Application Insights 리소스에 기록합니다. <strong>사용자는</strong> 노드,
Kubernetes, 네트워크, 레지스트리 및 스토리지 상태와 직접 운영하는 OpenTelemetry 수집기를 관리해야 합니다.

**문제 해결**

| 증상 | 확인 사항 |
|---|---|
| `azd provision` 또는 확장 프로그램 설치가 시간 초과됨 | AKS 확장 프로그램 및 Microsoft Container Registry 엔드포인트에 대한 아웃바운드 규칙 |
| `azd provision` 권한 오류와 함께 실패함 | Owner 또는 Contributor와 Role Based Access Control Administrator가 필요합니다. 그렇지 않으면 관리자에게 [리소스를 수동으로 준비해 달라고 요청하세요](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| 모델 권한 부여 오류로 호출에 실패함 | 역할이 다음에 할당되어 있는지 확인합니다 **에이전트 인스턴스** 주체이며 범위가 다음으로 지정되어 있는지 확인합니다 **모델 호스팅 계정**; 전파될 때까지 기다립니다 |
| 아직 없음 `instance_identity.principal_id` 아직 | 배포가 완료되지 않았습니다. 기다린 후 다시 실행합니다 `azd ai agent show --output json` 그리고 `azd ai agent doctor` |
| Foundry에서 클러스터에 연결할 수 없음 | `foundry-router` 에 부하 분산 장치 IP가 있고, 인바운드 규칙이 해당 IP와 일치하며, 지역이 알려진 문제 목록에 없는지 확인합니다 |
| 에서 AKS 설정을 인식하지 못함 `azd` | 을 설정했는지 확인합니다 `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` 이 **셸에서 설정되었는지, 그리고** 확장 프로그램이 BYO AKS를 지원하는지 확인합니다 `microsoft.foundry` 공식 샘플에는 표준 번들에 아직 미리 보기 기능이 포함되지 않았을 수 있다고 나와 있습니다 (공식 샘플에는 표준 번들에 아직 미리 보기 기능이 포함되지 않았을 수 있다고 나와 있습니다) |
| `kubectl` 잘못된 클러스터를 표시하거나 로그인하라는 메시지가 표시됨 | `KUBECONFIG` 이 강의의 파일을 가리키는지 확인합니다 **이 셸에서**. 을 실행한 다음 `kubectl config current-context`을 실행하고 `kubelogin convert-kubeconfig -l azurecli` 다시 실행합니다 |

자세한 진단은 공식
[문제 해결 가이드](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
를 참조하세요.

풀 리퀘스트 평가 게이트, 스모크 테스트 및 에이전트 버전의 단계적 승격에 대한 내용은 다음을 참조하세요
[강의 13: 에이전트용 CI/CD](../lesson-13-agent-cicd/README.md).

풀 리퀘스트 평가 게이트, 스모크 테스트 및 에이전트 버전의 단계적 승격에 대한 내용은 다음을 참조하세요
[강의 13: 에이전트용 CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. 정리

AKS 노드, 레지스트리, 스토리지 및 모델 배포는 삭제할 때까지 계속 비용이 발생합니다.
작업을 마치면 조직에서 승인한 절차를 따르세요. 예를 들어 Foundry 리소스를 포함하는
리소스 그룹을 삭제할 수 있습니다:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

이 강의를 위해 AKS 클러스터를 만들었다면 별도로 삭제하고 로컬
kubeconfig도 제거하여 클러스터 자격 증명이 남지 않게 하세요. 소유하지 않은 리소스는 삭제하지 마세요.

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

테스트는 모든 사전 확인 요구 사항을 검증합니다 (그리고 각각의 실패 여부를 확인합니다)Azure CLI와
ARM REST 속성 이름, 보고서에 리소스 ID가 출력되지 않는지, 매니페스트 불변 조건을 확인합니다
(AKS에 연결되고, 컨테이너를 배포하며, `codeConfiguration`)가 없고, 에이전트가 시작되어 응답하는지 확인합니다
`/readiness` 프로세스 내에서 실행됩니다. CI에서는 또한 `azd ai agent doctor --local-only` 매니페스트에 대해 실행합니다.

---

## 실습 과제

1. **실수 찾기.** 의 출력을 저장합니다 `az aks show` 테스트 클러스터에서 사전 확인을 실행합니다.
   실패한 각 검사를 해결하거나 기존 클러스터에서 변경할 수 없는 이유를 설명하세요.
2. **호스팅 방식 선택.** 다음 상황에서 (a) 해커톤 시연, (b) 모든 컴퓨팅이 자체 구독의 Kubernetes 내에 있어야 하는 정책을 가진 은행, 그리고
   자체 구독의 Kubernetes, 그리고 (c) Kubernetes 전문성이 없는 팀 중 어느 경우에
   Foundry 관리형 호스팅과 자체 AKS 클러스터 중 하나를 선택할지 결정하고 이유를 설명하세요.
3. **매니페스트 읽기.** 에서 `azure.yaml`에이전트가 실행될 위치를 결정하는 줄을 찾으세요. 해당 줄을
   동일한 `azure.yaml` 삭제하면 어떻게 되나요?
4. **ID 매핑.** 각 단계마다 (이미지 가져오기, 세션 스냅샷, 모델 호출,
   Foundry 확장 프로그램 설치)를 수행하는 ID를 적으세요.
5. **Lesson 4 에이전트 변환.** Lesson 4의 `azure.yaml` 를 변경하여 배포하려면 무엇을 바꿔야 하나요
   에이전트를 AKS에서 실행할 때 사용할 수 없게 되는 Lesson 4 기능은 무엇인가요?

---

## 리소스

- [자체 AKS 클러스터에서 호스팅 에이전트 실행 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [빠른 시작: 호스팅 에이전트를 AKS에 배포 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [필수 구성 요소 및 AKS 요구 사항 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [아키텍처 및 리소스 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [기능 제공 여부 및 제한 사항 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS용 네트워크 및 방화벽 규칙 구성 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [자체 AKS 클러스터에서 호스팅 에이전트용 리소스 수동 준비](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [자체 AKS 클러스터의 호스팅 에이전트 문제 해결](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [공식 샘플: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service의 호스팅 에이전트](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service 문서](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->