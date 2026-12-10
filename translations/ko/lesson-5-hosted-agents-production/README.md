# 강의 5: 프로덕션 호스팅 에이전트 — 스토리지, 메모리 및 거버넌스

강의 [강의 4](../lesson-4-agentdeployment/README.md) 에서 Developer Onboarding
에이전트를 **Microsoft Foundry 호스팅 에이전트** 로 배포하고 그 앞에 ChatKit 프런트엔드를 배치했습니다. 이
강의에서는 *"에이전트를 어떻게 배포할까?"*. 라는 질문에 답했습니다. 이번 강의에서는 그다음에 나오는 질문에 답합니다.
엔터프라이즈 환경에서 **에이전트 데이터는 어디에 저장되는가? 누가 제어하는가? 규정 준수,
네트워킹 및 거버넌스 요구 사항을 어떻게 충족하는가??**

이번 강의에서 가장 중요한 개념은 다음 두 가지의 차이입니다. **호스팅 에이전트** 와
**기능 호스트** — 혼동하기 쉽지만 완전히 다른
문제를 해결하는 두 가지 개념입니다.

## 학습 목표

이 강의를 마치면 다음을 할 수 있습니다.

- 무엇을 제공하는지 설명합니다: **호스팅 에이전트** 가 제공하는 것 (Microsoft 관리형 실행 환경) 과 제공하지 <strong>않는</strong>.
- 기능 호스트가 무엇인지 설명하고 **기능 호스트** 가 무엇이며 정확히 언제 필요한지 설명합니다.
- 다음 중 선택합니다. **기본 에이전트 설정** (Microsoft 관리형 스토리지) 과 **표준 에이전트 설정**
  (자체 Azure 리소스 사용).
- 다음이 어떻게 **대화 기록, 파일 업로드 및 벡터 저장소** 에 유지되는지, 그리고 이를 자체 Azure Cosmos DB, Azure Storage 및 Azure AI Search로
  전환하는 방법을 이해합니다.
- 데이터 주권, 프라이빗 네트워킹 및 **호스팅 MCP 도구 승인**.

---

## 사전 요구 사항

1. 완료한 [강의 4](../lesson-4-agentdeployment/README.md) — 호스팅 에이전트를 배포했습니다.
2. 다음이 필요합니다: **Microsoft Foundry** 프로젝트와 리소스를 만들 권한이 있는 Azure 계정
   (Cosmos DB, Storage, Azure AI Search) 및 구독 내 역할을 할당할 권한/이 있는 리소스 그룹.
3. **Azure CLI** 에 로그인된 상태: `az login` (그리고 `az account set --subscription <id>` 여러
   구독이 있는 경우).
4. **Azure Developer CLI** (`azd`) 가 설치되어 있어야 합니다. — 표준 설정 프로비저닝 흐름에서 사용합니다.
5. **Python 3.12+** 및 설치된 과정 종속성 (`pip install -r ../requirements.txt`).
6. 현재 사용 가능하며 사용 중단되지 않은 모델 배포 (예: `gpt-5.1`). 사용 중단된 GPT-4o / GPT-4.1을 피하세요.

> 이 강의는 대부분 개념 및 제어 평면에 초점을 둡니다. 아무것도
> 프로비저닝하지 않고 처음부터 끝까지 읽은 다음, 표준 설정을 구성할 준비가 되면
> 실습을 진행하면 됩니다.

---

## 1. 호스팅 에이전트: Foundry가 관리하는 항목

A **호스팅 에이전트** 는 다음과 같은 에이전트입니다. *실행 환경* 을 Microsoft가 완전히 관리합니다.
Foundry Agent Service입니다. 강의 4에서처럼 호스팅 에이전트를 배포하면 (강의 4에서)Foundry가 다음을 제공합니다.

- <strong>컴퓨팅</strong> — 에이전트 코드와 도구를 실행하는 런타임입니다.
- <strong>확장</strong> — 부하에 따라 복제본 수를 늘리거나 줄입니다. (참고: `agent.yaml` `scale` 강의 4).
- **ID** — 에이전트가 비밀 정보 없이 Azure에 인증하도록 관리 ID를 제공합니다.
- **관찰 가능성** — 추적 및 원격 분석 (강의 3의 관찰 가능성 섹션 참고).
- **세션 관리** — 스레드와/대화입니다. 따라서 여러 차례에 걸친 채팅에서 이전 대화를 "기억"합니다.

> **핵심 사항:** 기능 호스트를 구성할 <strong>필요가</strong> 없습니다. 단지 <em>실행하기</em> 위해
> 호스팅 에이전트를 실행하는 데 기능 호스트는 필요하지 않습니다. 호스팅 에이전트는 Microsoft 관리형 인프라에서 바로 작동합니다.

---

## 2. 호스팅 에이전트와 기능 호스트 비교

**호스팅 에이전트와 기능 호스트는 서로 다른 문제를 해결합니다..**

**호스팅 에이전트는** 컴퓨팅, 확장,
ID, 관찰 가능성 및 세션 관리를 포함한 Microsoft 관리형 실행 환경을 제공합니다. 따라서 **기능 호스트는** 호스팅 에이전트를 실행하는 데
필요하지 않습니다.

**기능 호스트는** Agent Service에서 **고객 소유
리소스를** Microsoft 관리형 스토리지 대신 사용하려는 경우에만 필요합니다. 기본
Microsoft 관리형 스토리지, 벡터 검색 및 대화 지속성이 만족스럽다면 **기능 호스트
구성은 필요하지 않습니다..**

조직에 다음이 필요한 경우: **데이터 주권, 프라이빗 네트워킹, 규정 준수 제어 또는
자체 Azure Cosmos DB, Azure Storage 계정 및 Azure AI Search 리소스에 스토리지 저장**, 그렇다면
기능 호스트를 구성하여 Agent Service를 해당 리소스에 연결합니다.

한 문장으로 요약하면:

> 호스팅 에이전트 <strong>는</strong> 에이전트가 실행되는 위치에 관한 것입니다. *에이전트가 실행되는 위치*. 기능 호스트 <strong>는</strong> 에이전트 데이터가 저장되는 위치에 관한 것입니다. *에이전트 데이터가
> 저장되는 위치*.

| 관심사 | 호스팅 에이전트 | 기능 호스트 |
|---------|--------------|-----------------|
| 컴퓨팅 / 확장 / ID | ✅ 제공 | — |
| 관찰 가능성 / 추적 | ✅ 제공 | — |
| 대화 및 스레드 세션 관리 | ✅ 제공 | 저장 위치 <em>전환</em> |
| 대화 기록의 저장 위치 | 기본적으로 Microsoft 관리형 | 자체 Azure Cosmos DB |
| 업로드된 파일의 저장 위치 | 기본적으로 Microsoft 관리형 | 자체 Azure Storage 계정 |
| 벡터 임베딩의 저장 위치 | 기본적으로 Microsoft 관리형 | 자체 Azure AI Search |
| 에이전트 실행에 필요한가? | ✅ 예 (이는 <em>에이전트</em> 호스트입니다.) | ❌ 아니요 — 선택 사항 |
| 데이터 주권에 필요한가? / 자체 스토리지 사용? | ❌ 이것만으로는 충분하지 않음 | ✅ 예 |

---

## 3. 기본 에이전트 설정과 표준 에이전트 설정

Foundry는 두 데이터 구성을 다음과 같이 설명합니다. <strong>기본</strong> 및 <strong>표준</strong> 에이전트 설정입니다.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### 기본 설정을 유지할 경우 (기능 호스트 없음)

- 개발, 프로토타이핑 및 테스트.
- Microsoft 관리형 스토리지가 데이터 처리 정책을 충족하는 내부 도구.
- 최소한의 인프라로 작동하는 에이전트를 가장 빠르게 만들고 싶은 경우.

### 표준 설정이 필요한 경우 (기능 호스트)

- **데이터 주권** — 모든 에이전트 데이터가 Azure 구독/지역 내에 있어야 함.
- **보안 제어** — 자체 스토리지 계정, 데이터베이스 및 검색 서비스를 사용해야 함.
- **규정 준수** — 데이터 저장 위치에 관한 규제 또는 조직 요구 사항이 있음.
- **프라이빗 네트워킹** — 트래픽이 가상 네트워크 내부에 머물러야 함 (자체 가상 네트워크 사용).

> **Microsoft 권장 사항::** 표준 설정과 *기본 설정에 각각 별도의* Foundry 계정과/프로젝트를
> 사용하세요. 하나의 Foundry 계정에서 설정 유형을 혼합하지 마세요.

---

## 4. 기능 호스트 작동 방식

기능 호스트 **는 다음 두 범위에서 구성하는 하위 리소스입니다.** 두 가지 범위 **즉, Foundry**: 계정 **및 Foundry**
프로젝트입니다. **이를 통해 Agent Service에 에이전트 데이터를 저장하고 처리할 위치를 지정합니다.**. 대화 기록, 파일 업로드 및 벡터 저장소입니다.
가장 중요한 규칙은 두 가지입니다.

다음 두 가지 규칙이 가장 중요합니다.

1. **계정이 프로젝트보다 먼저.** 계정 수준 기능 호스트가 이미 존재하지 않으면 프로젝트 기능 호스트를 만들 수 없습니다.
   계정 수준 기능 호스트가 먼저 있어야 합니다.
2. **구성 상속 없음.** Agent Service가 실제로 참조하여 어떤 스토리지, <strong>프로젝트</strong> 기능 호스트를 읽고
   대화 및/벡터 리소스를 사용할지 결정합니다. 계정 수준/연결은
   자동으로 사용되지 <em>않으므로</em> 프로젝트 기능 호스트에서 이를 명시적으로 참조해야 합니다.
   프로젝트 기능 호스트가 연결을 명시적으로 참조해야 합니다.

### 표준 설정에 필요한 연결

기능 호스트는 다음 연결을 참조합니다. <strong>연결</strong> (은 Foundry 계정 또는/프로젝트에서 만들고) 다음 Azure 리소스를 가리킵니다.
사용자 Azure 리소스:

| 기능 호스트 속성 | 저장 항목 | 사용자 Azure 리소스 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 에이전트 정의 및 대화 기록 | Azure Cosmos DB |
| `storageConnections` | 파일 업로드 / Blob 스토리지 | Azure Storage 계정 |
| `vectorStoreConnections` | 검색용 벡터 임베딩/검색 | Azure AI Search |
| `aiServicesConnections` *(선택 사항)* | 자체 모델 배포 | Azure OpenAI |

각 연결에는 다음이 있어야 합니다. `authType`, `category`, `target` (서비스 **엔드포인트 URL**, 가 아닌
리소스 ID)와 `metadata.ResourceId` (전체 Azure 리소스 ID가) 입력되어 있어야 합니다. 그렇지 않으면 Agent Service가 런타임에 리소스를
확인할 수 없습니다.

### 기능 호스트 구성 (제어 평면)

현재 기능 호스트는 다음을 통해 관리됩니다. **Azure Resource Manager REST API** (아직 기능 호스트 관리를 위한
SDK는 없습니다). 먼저 <strong>계정</strong> 기능 호스트를 만듭니다.

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

그런 다음 연결을 참조하는 <strong>프로젝트</strong> 기능 호스트를 만듭니다.

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **기억해야 할 제약 사항:**
> - **범위당 기능 호스트 하나.** 같은 범위에 두 번째 기능 호스트를 만들면 다음 오류가 반환됩니다. `409 Conflict`.
> - **업데이트 불가.** 구성을 변경하려면 기능 호스트를 **삭제하고 다시 만들어야** 합니다.
> - **삭제는 되돌릴 수 없습니다..** 기능 호스트를 삭제하면 해당 호스트가 지정한 파일,
>   대화 및 벡터 저장소에 대한 에이전트의 액세스가 제거됩니다.

### 작동 확인

구성한 후 테스트 대화를 실행하고 다음을 확인합니다.

- 대화가 다음에 표시됩니다. **자체 Azure Cosmos DB**.
- 업로드한 파일이 다음에 표시됩니다. **자체 Azure Storage 계정**.
- 벡터 데이터가 다음에 표시됩니다. **자체 Azure AI Search 인덱스**.

---

## 5. 메모리 및 컨텍스트 관리

"세션 관리"는 (호스팅 에이전트 기능이고) "스레드 저장 위치"는 (기능 호스트
관련 사항입니다. 두 가지가 결합되어 에이전트에) 메모리를 제공합니다. <strong>메모리</strong>:

- 스레드 <strong>대화는</strong> (채팅의 각 발화를 순서대로 담습니다. Responses API는 스레드 호출을) 다음을 통해 서로 연결합니다.
  강의 4의 스모크 테스트에서 확인했습니다. `previous_response_id` (강의 4 스모크 테스트에서 확인한 내용입니다.).
- 기본 <strong>설정에서는</strong>, 스레드/대화 상태가 Microsoft 관리형 스토리지에 저장됩니다.
- 표준 <strong>설정에서는</strong>, 같은 상태가 **자체 Azure Cosmos DB에** 저장되며
  `threadStorageConnections` 이를 통해 지속적이고 조회 가능하며 주권이 보장되는 대화 기록을 확보할 수 있습니다.

이것이 "세션 중에 기억하는" 에이전트와
모든 대화가 자체 규정 준수 경계 안에 보존되는 엔터프라이즈 시스템의 차이입니다.

---

## 6. 거버넌스 및 보안 체크리스트

호스팅 에이전트를 프로토타입에서 프로덕션으로 전환할 때 이 체크리스트를 사용하세요.

- [ ] **기본 설정과 표준 설정 중 선택** §3의 질문을 활용해 결정하고 문서화합니다.
- [ ] **데이터 주권:** 필요한 경우 기능 호스트를 구성하여 대화 기록이
      (Cosmos DB에,)파일이 (Storage에,)벡터가 (AI Search에 저장되고) 구독/지역 내에 유지되도록 합니다.
- [ ] **프라이빗 네트워킹:** 표준 설정에서는 자체 가상
      네트워크 사용으로 트래픽을 제한하여 데이터가 네트워크 밖으로 나가지 못하게 합니다. (데이터 유출 방지에 도움이 됩니다.).
- [ ] **RBAC:** 최소 권한을 부여합니다. 기능 호스트를 만들려면 <strong>기여자</strong> 역할이
      Foundry 계정에 필요하며, Azure 리소스에 대한 액세스를 할당하려면 **사용자 액세스 관리자**
      또는 <strong>소유자</strong>.
- [ ] **역할이 필요합니다.:** 호스팅 MCP 도구 거버넌스
      **승인 모드** (§7 참고)를 설정하고 에이전트가 호출할 수 있는 모든 MCP 서버를 검토합니다. 검토하지 않은 외부 도구를 프로덕션 에이전트에 절대 노출하지 마세요.
- [ ] **관찰 가능성:** 추적 및/원격 분석이 활성화되어 있는지 확인합니다. (강의 3) 을 참고해 도구 호출을 감사할 수 있도록 합니다.
- [ ] **비용:** 자체 리소스 (Cosmos DB, AI Search, Storage) 의 비용은 <em>자체</em> 구독에 청구됩니다. —
      적절한 용량을 설정하고 모니터링하세요. 기본 설정에서는 스토리지가 관리형 서비스에 포함됩니다.

---

## 7. 호스팅 MCP 도구 및 승인 워크플로

강의 4의 Developer Onboarding Agent는 이미 **호스팅 MCP 도구** 인 다음을 사용합니다.
[Microsoft Learn MCP 서버](https://learn.microsoft.com/api/mcp) — 다음과 같이 추가했습니다.

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **은 (MCP)** 이라는 개방형 표준으로, 에이전트가 통일된 인터페이스를 통해
외부 도구를 검색하고 호출할 수 있게 합니다. **호스팅 MCP 도구를 사용하면** Foundry가 에이전트를 대신해 MCP 서버를 호출할 수 있습니다.
프로덕션에서는 두 가지 거버넌스 제어 기능이 중요합니다.

- **`approval_mode`** — 사람이/각 도구 호출을 승인해야 하는지를 제어합니다.
  - `never_require` Microsoft Learn처럼 신뢰할 수 있고 읽기 전용인 서버에는 편리합니다.
  - 쓰기가 가능하거나 **민감한 시스템에** 접근할 수 있는 서버의 경우 승인을 요구하여 호출이 실행되기 전에
    검토되도록 합니다. 이것이 **승인 워크플로**.
- **서버 허용 목록** — 검토하고 신뢰하는 MCP 서버에만 연결합니다. MCP
  URL도 다른 프로덕션 종속 항목과 동일하게 취급하세요.

> **직접 해보기:** 강의 4 에이전트의 `approval_mode` 설정을 승인 필요로 변경하고 다시 배포한 다음
> 도구 호출이 실행 전에 확인을 위해 일시 중지되는지 살펴보세요.

---

## 실습

1. **시나리오 분류.** 각 사례에 대해 다음 중 하나를 선택하고 이유를 설명하세요. <em>기본</em> 또는 <em>표준</em> 설정:
   (a) 해커톤 데모, (b) 개인 식별 정보(PII)를 처리하는 의료 온보딩 도우미, (c) 내부
   FAQ 봇, (d) 모든 데이터를 해당 지역에 보관해야 하는 은행 에이전트.
2. **스토리지 매핑.** 강의 4 에이전트에서 어떤 기능 호스트 속성이 다음을 저장할지 나열하세요.
   해당 에이전트의 (a) 채팅 기록, (b) 업로드된 직원 파일, (c) 벡터 임베딩.
3. **승인 워크플로 설계.** 에이전트에 가상의 "Jira 티켓 만들기" MCP 도구를 추가하세요.
   어떤 `approval_mode` 것을 사용하겠으며, 그 이유는 무엇인가요?
4. **비용 절충.** 트래픽이 많은 에이전트를 기본 설정에서 표준 설정으로 전환할 때의 비용 영향을
   두세 문장으로 작성하세요.

---

## 리소스

- [기능 호스트 — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [표준 에이전트 설정 (기본 제공 엔터프라이즈 준비 기능)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [자체 리소스 사용](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [에이전트 환경 설정 (기본 vs 표준)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service용 프라이빗 네트워킹 설정](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [프로젝트에 연결 추가](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 서버](https://learn.microsoft.com/training/support/mcp)
- [모델 컨텍스트 프로토콜](https://modelcontextprotocol.io/)

---

**이전:** [강의 4 — 에이전트 배포](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **다음:** [강의 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->