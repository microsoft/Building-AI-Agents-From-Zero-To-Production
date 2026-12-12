# 강의 5&#58; 프로덕션 호스팅 에이전트 — 스토리지, 메모리 및 거버넌스

에서 [강의 4](../lesson-4-agentdeployment/README.md) Developer Onboarding
에이전트를 **Microsoft Foundry 호스팅 에이전트** 로 배포하고 ChatKit 프런트엔드를 연결했습니다&#46; 이
강의에서는 *"에이전트를 어떻게 배포할까?"*. 라는 질문에 답했습니다&#46; 이번 강의에서는 그다음에 이어지는 질문에 답합니다&#46;
엔터프라이즈 환경에서 **에이전트의 데이터는 어디에 저장되나요? 누가 제어하나요? 규정 준수,
네트워킹 및 거버넌스 요구 사항은 어떻게 충족하나요?**

이번 강의에서 가장 중요한 핵심은 다음 두 가지의 차이입니다&#46; **호스팅 에이전트** 와
**기능 호스트** — 혼동하기 쉽지만 완전히 다른 문제를 해결하는 두 가지 개념입니다&#46;
입니다&#46;

## 학습 목표

이 강의를 마치면 다음을 수행할 수 있습니다&#46;

- 다음을 설명합니다&#46; **호스팅 에이전트** 가 제공하는 것 (Microsoft에서 관리하는 실행 환경) 과 제공하지 않는 것을 <strong>않는지</strong>.
- 오케스트레이션을 소유하는 주체를 선택합니다&#46; 프롬프트 에이전트, Microsoft Copilot 하네스 **(미리 보기)** 의
  Foundry, 또는 호스팅 에이전트 코드 중에서 선택합니다&#46;
- 다음을 설명합니다&#46; **기능 호스트** 란 무엇이며 언제 필요한지 정확히 파악합니다&#46;
- 다음 중에서 선택합니다&#46; **기본 에이전트 설정** (Microsoft 관리 스토리지) 과 **표준 에이전트 설정**
  (자체 Azure 리소스 사용).
- 다음이 어떻게 저장되는지 이해합니다&#46; **대화 기록, 파일 업로드 및 벡터 저장소** 및 이를 어떻게
  자체 Azure Cosmos DB, Azure Storage 및 Azure AI Search로 리디렉션하는지 이해합니다&#46;
- 데이터 주권, 프라이빗 네트워킹 및 **호스팅 MCP 도구 승인**.

---

## 필수 조건

1. 완료한 [강의 4](../lesson-4-agentdeployment/README.md) — 호스팅 에이전트를 배포했습니다&#46;
2. 다음 항목이 필요합니다&#46; **Microsoft Foundry** 프로젝트와 리소스를 만들 수 있는 권한이 있는 Azure 계정
   (Cosmos DB, Storage, Azure AI Search) 및 구독에서 역할을 할당할 권한/리소스 그룹&#46;
3. **Azure CLI** 인증 완료&#58; `az login` (및 `az account set --subscription <id>` 다음과 같은 경우
   구독이 두 개 이상).
4. 선택적 프로비저닝 절차를 따르려면 다음이 필요합니다&#46; **Bicep을 사용하는 Azure CLI** 및 다음 항목의 할당량
   선택한 모델, SKU 및 지역&#46; 이 강의에서는 Python 패키지를 설치할 필요가 없습니다&#46;

> 이 강의는 주로 개념과 제어 평면에 중점을 둡니다&#46; 아무것도
> 프로비저닝하지 않고 처음부터 끝까지 읽은 다음, 준비가 되면 실습을 진행해
> 표준 설정을 구성할 수 있습니다&#46;

---

## 1&#46; 호스팅 에이전트&#58; Foundry가 관리하는 항목

다음과 같은 **호스팅 에이전트** 란 실행 <em>환경</em> 을 Microsoft가 전적으로 관리하는 에이전트입니다&#46;
Foundry Agent Service입니다&#46; 강의 4에서처럼 호스팅 에이전트를 배포하면 Foundry가 다음을 제공합니다&#46; (강의 4에서처럼)Foundry가 다음을 제공합니다&#46;

- <strong>컴퓨팅</strong> — 에이전트 코드와 도구를 실행하는 런타임입니다&#46;
- **컴퓨팅 크기 조정** — Foundry가 샌드박스 할당을 관리합니다&#46; 강의 4의 `azure.yaml` 요청
  은 각 샌드박스에 필요한 CPU와 메모리를 지정합니다&#46;
- **ID** — 에이전트에 관리 ID를 제공하므로 비밀 없이 Azure에 인증할 수 있습니다&#46;
- **관찰 가능성** — 추적 및 원격 분석 (강의 3의 관찰 가능성 섹션을 참조하세요).
- **세션 관리** — 플랫폼이 호스팅 세션을 관리합니다&#46; 호출자는 여전히
  대화를 식별하고, 응답을 연결하거나 다음 차례에 필요한 기록을 전송해야 합니다&#46;

> **핵심 사항:** 다음 작업을 <strong>하지</strong> 않아도 *실행할 수 있도록* 합니다&#46;
> 호스팅 에이전트는 Microsoft 관리 인프라에서 기본적으로 작동합니다&#46;

> **호스팅 옵션 (미리 보기).** 기본적으로 Foundry가 컴퓨팅도 운영합니다&#46; 조직에서 에이전트 워크로드를 자체 Kubernetes 경계 안에서 실행해야 한다면 Foundry는
> 동일한 컨테이너 에이전트를 조직이 소유한
> AKS 클러스터에서 호스팅할 수 있습니다&#46; **조직이 소유한 AKS 클러스터**. 이렇게 하면 클러스터 운영 책임이 사용자에게 이전됩니다&#46;
> 또한 기능에 차이가 있습니다&#46; 자세한 내용은 [강의 8](../lesson-8-hosted-agents-on-aks/README.md).

### 배포된 호스팅 에이전트 운영

강의 4의 **초기화된 배포 디렉터리** 에서 버전과 호출 가능한 엔드포인트를 확인합니다&#46;
엔드포인트&#46; `show` 는 해당 버전이 활성 상태인지 보고합니다&#46; `endpoint show` 는 클라이언트가 어떻게
에 접근할 수 있는지 보고합니다&#46; 두 명령 모두 모델 요청을 전송하지 않습니다&#46;

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

다음 명령에서 반환된 `agent_session_id` 값을 사용합니다&#46; `create` 에서 `SESSION_ID` 아래 (Bash)&#46; 이 세션은
VM으로 격리된 샌드박스이지 **대화 기록이** 아닙니다&#46; 일반적으로 첫 번째 호출 시 세션이 생성되지만, 첫 요청 전에 파일을 준비해야 하는 경우에는
세션을 명시적으로 생성하세요&#46;

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` 는 실행 중인 컴퓨팅 리소스를 해제하고 일반 세션의 파일을 보존합니다&#46; `delete` 영구적으로
세션과 해당 파일을 삭제합니다&#46; 어느 명령도 Responses 대화를 삭제하는 대안은 아닙니다&#46;
Foundry는 <strong>세션별로</strong>, 확장하며 복제본별로 확장하지 않습니다&#46; 강의 4의 CPU 및 RAM 할당은
유휴 상태에서 일시 중단될 때까지의 시간도 포함하여 활성 샌드박스마다 요금이 청구됩니다&#46; 배포 지역을 선택하기 전에 [호스팅 에이전트의 지역별
가용성 및 가격](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
을 확인하세요&#46; 이 실습에는 미리 보기 전환 설정이 필요하지 않습니다&#46;
타이머나 이벤트를 기준으로 에이전트를 자동 호출하려면 다음을 참조하세요&#46; [강의 10&#58; 루틴](../lesson-10-routines/README.md) (미리 보기).
풀 요청 평가 게이트, 스모크 테스트, 단계적 배포 및 승격은 다음을 참조하세요&#46;
[강의 13&#58; 에이전트용/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 2&#46; 호스팅 에이전트, 프롬프트 에이전트 또는 Copilot 하네스?

강의 [1](../lesson-1-agent-design/README.md#choosing-an-agent-type)에서 배포 세부 정보를 선택하기 전에 에이전트 유형을 선택했습니다&#46; 다음은
호스팅 에이전트 **입니다&#46;** 이는 *에이전트가 실행되는 위치*, 에 관한 것이지만
유형과 런타임 선택에 따라 **오케스트레이션을 담당하는 주체**. 도 결정됩니다&#46;
Foundry에서 호스팅한다고 해서 Foundry가 제어 흐름을 정의하는 것은 아닙니다&#46;

| Foundry에서의 선택 | 오케스트레이션을 담당하는 주체 | 유지 관리할 항목 | 다음과 같은 경우 선택 |
|---|---|---|---|
| **프롬프트 에이전트** | Foundry가 구성된 모델과 지원되는 도구를 조정합니다&#46; | 버전이 지정된 정의&#58; 모델, 지침 및 도구 | 작업을 구성만으로 처리할 수 있음 |
| **Microsoft Copilot 하네스를 사용하는 프롬프트 에이전트 (미리 보기)** | Microsoft가 관리형 루프, 도구, 스킬, 샌드박스 작업 공간 및 기본 제공 하위 에이전트 위임을 운영합니다&#46; | 프롬프트 에이전트 정의 및 검토된 도구와 스킬 | 런타임을 직접 운영하지 않고도 여러 단계의 도구, 스킬, 파일 또는 명령 작업이 필요함 |
| **호스팅 에이전트** | 사용자가 프레임워크와 애플리케이션 제어 흐름을 소유하며 Foundry가 호스팅을 관리합니다&#46; | 코드, 컨테이너, 종속성, 미들웨어 및 복구 동작 | 사용자 지정 상태, 분기, 사람의 승인, 핸드오프 또는 다중 에이전트 오케스트레이션이 필요함 |

하네스는 **프롬프트 에이전트의 런타임 선택**, 이지, 별도의 에이전트 유형이 아닙니다&#46; 하네스 사용 여부와 관계없이 프롬프트 에이전트는
Responses API를 통해 호출됩니다&#46; 구성 대신 프레임워크, 종속성 또는 프로세스 모델을
변경해야 한다면 관리형 루프 대신 호스팅 에이전트를 선택하세요&#46; 호스팅 에이전트의 장기 실행 복원력은
2026년 10월 28일에 정식 출시되었습니다&#46;
**2026년 10월 28일**; 애플리케이션에는 여전히 체크포인트와 중복 작업 방지 기능이 필요합니다&#46;
대화를 유지하는 것만으로 이 기능이 활성화되지는 않습니다&#46;

> **핵심 사항:** Foundry의 Microsoft Copilot 하네스는 **(미리 보기)**. 에이전트 생성 시에만 선택하세요&#46;
> 기존 에이전트로 전환하는 기능은 지원되지 않습니다&#46; 자체 모델 사용은
> 지원되지 않으며, Microsoft는 이 미리 보기 런타임을 프로덕션 워크로드에 사용하는 것을 권장하지 않습니다&#46;

데이터 관련 결정은 별도로 내리세요&#46; **기능 호스트** 는 선택한 에이전트 유형과 관계없이 지원되는 Agent Service
데이터의 저장 위치를 결정하지만, 오케스트레이션 엔진을 선택하지는 않습니다&#46;
하네스의 대화 작업 공간은 영구적인 출력 저장소를 대신하지 않으며,
기능 호스트는 모든 샌드박스 파일이나 외부 도구 데이터를 리디렉션하는 스위치가 아닙니다&#46;
연결된 각 서비스의 스토리지 및 승인 경계를 검토하세요&#46;

Copilot Studio는 표준 하네스와 함께 Microsoft Copilot 하네스도 제공합니다&#46;
자연어 작성 기능의 **(미리 보기)**, 스킬, 후크, 기본 제공 Code Interpreter 및 메모리
**(미리 보기)** 에는 별도의 지원 정책과 사용량 기반 Copilot 크레딧 요금이 적용됩니다&#46;
Studio의 업그레이드 **(미리 보기)** 는 표준 에이전트에서 새 하네스 에이전트를 생성하며,
기존 에이전트를 그대로 전환하지 않습니다&#46;
Foundry의 미리 보기 제약 사항이나 요금 관련 전제를 다른 플랫폼에 그대로 적용하지 마세요&#46;

---

## 3&#46; 호스팅 에이전트와 기능 호스트 비교

**호스팅 에이전트와 기능 호스트는 서로 다른 문제를 해결합니다&#46;.**

**호스팅 에이전트는** 컴퓨팅, 확장,
ID, 관찰 가능성 및 세션 관리를 포함한 Microsoft 관리 실행 환경을 제공합니다&#46; 호스팅 에이전트를 실행하는 데 **기능 호스트가** 필요하지는
않습니다&#46;

**기능 호스트는** Agent Service에서 Microsoft 관리 스토리지 대신 **고객 소유
리소스를** 사용하려는 경우에만 필요합니다&#46; 기본
Microsoft 관리 스토리지, 벡터 검색 및 대화 지속성으로 충분하다면 **기능 호스트
구성은 필요하지 않습니다&#46;.**

조직에 **데이터 주권, 규정 준수 제어 또는 자체
Azure Cosmos DB, Azure Storage 계정 및 Azure AI Search 리소스에 저장해야 하는 요구 사항이**, 있다면
기능 호스트를 구성해 Agent Service를 해당 리소스에 연결합니다&#46;
네트워킹은 별도로 선택하세요&#46; 기본 설정과 표준 설정 모두 프라이빗 네트워킹을 지원하지만,
다음 [네트워킹 요구 사항](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

을 충족해야 합니다&#46;

> 한 문장으로 요약하면&#58; **호스팅 에이전트** 는 *에이전트가 실행되는 위치*. 에 관한 것입니다&#46; 반면 **기능 호스트** 는 *에이전트
> 데이터가 저장되는 위치에 관한 것입니다&#46;*.

| 고려 사항 | 호스팅 에이전트 | 기능 호스트 |
|---------|--------------|-----------------|
| 컴퓨팅 / 확장 / ID | ✅ 제공 | — |
| 관찰 가능성 / 추적 | ✅ 제공 | — |
| 대화 및 스레드 세션 관리 | ✅ 제공 | 저장 위치 <em>리디렉션</em> |
| 대화 기록의 저장 위치 | 기본적으로 Microsoft 관리 | 사용자 Azure Cosmos DB |
| 업로드된 파일의 저장 위치 | 기본적으로 Microsoft 관리 | 사용자 Azure Storage 계정 |
| 벡터 임베딩의 저장 위치 | 기본적으로 Microsoft 관리 | 사용자 Azure AI Search |
| 에이전트를 실행하는 데 필요한가요? | 호스팅 에이전트 유형을 선택한 경우에만 | ❌ 아니요 — 선택 사항 |
| 데이터 주권에 필요한가요? / 자체 스토리지를 사용하나요? | ❌ 이것만으로는 충분하지 않음 | ✅ 예 |

---

## 4&#46; 기본 에이전트 설정과 표준 에이전트 설정

Foundry는 두 가지 데이터 구성을 다음과 같이 부릅니다&#46; <strong>기본</strong> 및 <strong>표준</strong> 에이전트 설정&#46;

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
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

### 기본 설정을 유지해야 하는 경우 (기능 호스트 없음)

- 개발, 프로토타이핑 및 테스트&#46;
- Microsoft 관리 스토리지가 데이터 처리 정책을 충족하는 내부 도구&#46;
- 최소한의 인프라로 가장 빠르게 작동하는 에이전트를 만들고 싶은 경우&#46;

### 표준 설정이 필요한 경우 (기능 호스트)

- **데이터 주권** — 지원되는 Agent Service 데이터가 Azure 구독의/지역 내에 유지되어야 함&#46;
- **보안 제어** — 자체 스토리지 계정, 데이터베이스 및 검색 서비스를 사용해야 함&#46;
- **규정 준수** — 데이터 저장 위치에 관한 규제 또는 조직 요구 사항이 있음&#46;

프라이빗 네트워킹만으로 표준 설정이 필요한 것은 아닙니다&#46; 기본 및 표준 설정 모두
자체 가상 네트워크를 지원하며, 표준 설정은 지원되는 에이전트 데이터를 사용자 리소스에 추가로 저장합니다&#46;

> **Microsoft의 권장 사항:** 다음과 같이 <em>별도의</em> Foundry 계정/및 프로젝트를 사용하세요&#46; 표준 설정과
> 기본 설정은 별도로 구성해야 합니다&#46; 기존 에이전트 정의, 파일, 대화 및 벡터 저장소는 **전송
> 되지** 않습니다

---

## 스토리지를 전환할 때&#46; 사용 중인 강의 4 프로젝트에서 실험하지 마세요&#46;

5&#46; 기능 호스트의 작동 방식 **기능 호스트** 란 다음 두 범위에서 구성하는 하위 리소스입니다&#46; **두 가지**: Foundry <strong>계정</strong>
및 Foundry <strong>프로젝트</strong>. 이 리소스는 Agent Service에 에이전트 데이터를 저장하고 처리할 위치를 알려 줍니다&#46;
대화 기록, 파일 업로드 및 벡터 저장소가 여기에 포함됩니다&#46;

두 가지 규칙이 특히 중요합니다&#46;

1. **계정을 먼저, 프로젝트를 다음에.** 계정 수준 기능 호스트가 이미 존재하지 않으면
   프로젝트 기능 호스트를 만들 수 없습니다&#46;
2. **구성은 상속되지 않음.** Agent Service가 실제로 읽어 **사용하는 것은** 프로젝트
   기능 호스트이며, 이를 통해 어떤 스토리지와/대화/벡터 리소스를 사용할지 결정합니다&#46; 계정 수준
   연결은 <em>자동으로</em> 프로젝트에서 사용되지 않습니다&#46; 프로젝트 기능 호스트에서 해당 연결을
   명시적으로 참조해야 합니다&#46;

### 표준 설정에 필요한 연결

기능 호스트는 다음을 참조합니다&#46; <strong>연결</strong> (은 Foundry 계정/또는 프로젝트에서 생성되며) 사용자 Azure 리소스를 가리킵니다&#46;
사용자 Azure 리소스&#58;

| 기능 호스트 속성 | 저장 항목 | 사용자 Azure 리소스 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 에이전트 정의 및 대화 기록 | Azure Cosmos DB |
| `storageConnections` | 파일 업로드 / Blob 스토리지 | Azure Storage 계정 |
| `vectorStoreConnections` | 검색을 위한 벡터 임베딩/검색 | Azure AI Search |
| `aiServicesConnections` *(선택 사항)* | 사용자 모델 배포 | Azure OpenAI |

각 연결에는 다음이 포함되어야 합니다&#46; `authType`, `category`, `target` (서비스의 **엔드포인트 URL**, 이며
리소스 ID가 아닙니다&#46;)그리고 `metadata.ResourceId` (전체 Azure 리소스 ID) 가 입력되어야 합니다&#46; 그렇지 않으면 Agent Service가
런타임에 리소스를 확인할 수 없습니다&#46;

### 기능 호스트 구성 (제어 평면)

새 테스트 환경에는 Microsoft의 [표준 설정 Bicep 템플릿](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
을 사용하세요&#46; 이 템플릿은 스토리지 서비스를 프로비저닝하거나 연결하고, 연결 및 역할 할당을 구성하며,
필요한 순서대로 기능 호스트를 생성합니다&#46; 배포하기 <strong>전에</strong>
템플릿 매개 변수를 검토하세요&#46; 지역에서 지원되는 `gpt-5.1` 모델 버전과 용량을 선택하고,
기본 모델을 그대로 사용하지 마세요&#46; 선택적 원격 분석 리소스도 검토하세요&#46; 에이전트를 아무도 호출하지 않아도 요금이 발생할 수 있습니다&#46; 필요한 경우
공용 네트워크 템플릿 대신 [프라이빗 네트워크 설정](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
을 사용하세요&#46;

다음 **Azure Resource Manager** 요청은 두 capability host만 보여 줍니다
리소스이며, 이들은 <strong>생성하지</strong> 기반 서비스, 권한 또는 연결을 만듭니다. 먼저
다음을 생성하고 <strong>계정</strong> capability host를 생성한 뒤 프로비저닝이 성공할 때까지 기다립니다:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

그런 다음 다음을 생성합니다 <strong>프로젝트</strong> 연결을 참조하는 capability host:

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
> - **범위당 capability host 하나.** 같은 범위에 두 번째 항목을 만들면 다음 오류가 반환됩니다 `409 Conflict`.
> - **업데이트 없음.** 구성을 변경하려면 capability host를 **삭제한 다음 다시 만들어야** 합니다.
> - **삭제는 되돌릴 수 없습니다.** capability host를 삭제하면 에이전트가 해당 파일,
>   대화 및 연결된 벡터 저장소에 접근할 수 없게 됩니다.

### 작동 여부 확인

구성한 후 테스트 대화를 실행하고 다음을 확인합니다:

- 대화가 다음에 표시됩니다 **Azure Cosmos DB**.
- 업로드한 파일이 다음에 표시됩니다 **Azure Storage 계정**.
- 벡터 데이터가 다음에 표시됩니다 **Azure AI Search 인덱스**.

---

## 6. 메모리 및 컨텍스트 관리

"세션 관리" (은 Hosted Agent 기능이며) "스레드가 저장되는 위치" (는 Capability Host의
관할 사항으로,) 에이전트에 <strong>메모리</strong>:

- Foundry <strong>대화에는</strong> 순서가 지정된 채팅 항목이 저장됩니다. 또는 Responses API를 사용해
  호출을 연결할 수도 있습니다( `previous_response_id`). 이는 Lesson 4 스모크 테스트에서 사용한 방식입니다. 이는 임의의 프로세스 상태를 저장하거나 과거의 모든 채팅을 기억하는 것과
  같지 않습니다.
- 기본 <strong>설정에서는</strong>, 스레드/대화 상태가 Microsoft 관리형 저장소에 있습니다.
- 표준 <strong>설정에서는</strong>, 같은 상태가 다음에 저장됩니다 **Azure Cosmos DB** 를 통해
  `threadStorageConnections` — 지속성이 있고 쿼리할 수 있으며 데이터 주권을 보장하는 대화 기록을 제공합니다.

Lesson 4의 **ChatKit 스레드** 는 백엔드 SQLite 데이터베이스의 별도 레코드입니다. 해당
최근 항목은 다음 요청에서 다시 재생됩니다. Capability Host는 <strong>이</strong> 데이터베이스, 추적 정보, MCP 트래픽 또는 외부 도구 데이터를 Cosmos DB로
옮기지 않습니다. 보존, 접근 및 삭제 정책을 설계할 때 이러한 복사본을
별도로 고려하세요.

**장기 메모리 (미리 보기).** 대화는 하나의 채팅을 기억합니다. 여러 대화에 걸쳐 사용자의 정보를
기억하려면 Lesson 14에서 다루는 Foundry 메모리 저장소를 사용하세요.
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. 거버넌스 및 보안 체크리스트

호스팅 에이전트를 프로토타입에서 프로덕션으로 전환할 때 다음 체크리스트를 사용하세요:

- [ ] **에이전트 유형 및 런타임 선택을 문서화;** Microsoft Copilot 하네스와 같은 미리 보기 런타임을
      Microsoft Copilot 하네스 **(미리 보기)** 등 Foundry의 기능을 프로덕션에 사용하지 마세요.
- [ ] **기본 설정과 표준 설정 중 선택** §4의 질문을 참고해 선택하고 그 결정을 문서화하세요.
- [ ] **데이터 주권:** 필요한 경우 대화 기록을 저장하도록 Capability Host를 구성하세요
      (Cosmos DB)에 파일은 (Storage)에, 벡터는 (AI Search) 에 저장하여 구독의/지역을 벗어나지 않도록 합니다.
- [ ] **프라이빗 네트워킹:** 기본 또는 표준 설정에서 지원되는 BYO 가상 네트워크 구성을 선택하고
      모든 도구 트래픽이 네트워크 내부에 머문다고 가정하지 말고 아웃바운드 종속성을 검토하세요.
      네트워크 내부에 머무는지 확인하세요.
- [ ] **RBAC:** 최소 권한을 부여하세요. capability host를 만들려면 **Contributor** 역할이
      Foundry 계정에 필요하며, Azure 리소스에 대한 액세스 권한을 할당하려면 **User Access Administrator**
      또는 **Owner**.
- [ ] **Hosted MCP 도구 거버넌스:** 에이전트가 호출할 수 있는 모든 MCP 서버를 검토하고 다음을 설정하세요
      **승인 모드** (§8 참조). 검토하지 않은 외부 도구를 프로덕션 에이전트에 절대 노출하지 마세요.
- [ ] **관찰 가능성:** 추적을/원격 분석과 함께 사용하도록 설정했는지 (Lesson 3) 에서 확인하여 도구 호출을 감사할 수 있도록 하세요.
- [ ] **비용:** BYO 리소스인 (Cosmos DB, AI Search, Storage) 의 비용은 <em>사용자의</em> 구독에 청구되므로
      용량을 적절히 설정하고 모니터링하세요. 기본 설정에서는 저장소가 관리형 서비스에 포함됩니다.

---

## 8. Hosted MCP 도구 및 승인 워크플로

Lesson 4의 Developer Onboarding Agent는 이미 다음을 사용합니다 **Hosted MCP 도구** — 즉,
[Microsoft Learn MCP 서버](https://learn.microsoft.com/en-us/training/support/mcp) — 를 다음과 같이 추가했습니다:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol( **Model Context Protocol (MCP)** )은 에이전트가 통일된 인터페이스를 통해
외부 도구를 검색하고 호출할 수 있게 해 주는 개방형 표준입니다. **Hosted MCP 도구를 사용하면** Foundry가 에이전트를 대신해 MCP 서버를 호출합니다. 프로덕션에서는 두 가지 거버넌스 수단이 중요합니다:
다음 두 가지 거버넌스 수단이 중요합니다:

- **`approval_mode`** — 사람/호출자가 각 도구 호출을 승인해야 하는지를 제어합니다.
  - `never_require` 은 Microsoft Learn과 같이 신뢰할 수 있는 읽기 전용 서버에 편리합니다.
  - 서버가 <strong>쓰기</strong> 작업을 수행하거나 민감한 시스템에 접근할 수 있다면, 호출 전에
    검토하도록 승인을 요구하세요. 이것이 **승인 워크플로**.
- **서버 허용 목록** — 검토하고 신뢰하는 MCP 서버만 연결하세요. MCP
  URL도 다른 프로덕션 종속성과 마찬가지로 취급하세요.

> **설계 연습:** 정책을 문서상으로 다음과 같이 `always_require`변경해 보세요. 도구 이름과 인수를 어디에 표시하고, 검토자를 인증하며, 검토자의 승인 또는 거부를
> 에이전트에 다시 전달하시겠습니까? Lesson 4의 텍스트 전용 ChatKit 어댑터는
> 해당 **왕복 절차를 구현하지 않습니다.** 플래그만 변경한다고 확인 UI가 생기지는 않습니다.
> 플래그만 변경한다고 확인 UI가 생기지는 않습니다.

---

## 검증한 내용

2026년 12월 10일에 다음을 사용해 확인했습니다: `azd` 1.40.2 및 `azure.ai.agents` 1.3.1을 임시
Microsoft Foundry 프로젝트에서 Lesson 4 에이전트와 함께 사용했습니다.

- **실행 완료:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` 및 `delete --force`.
- **CLI가 아닌 SDK를 통해 세션을 생성, 나열 및 표시했습니다. 테스트 컴퓨터의:** 로그인 지연 때문에 이에 해당하는
  호출은 간헐적으로 실패했습니다. 따라서 `azd ai agent sessions create`, `list` 및 `show` 아래의
  Operate a deployed hosted agent [에 있는 정확한 명령은 이 세 가지 하위 명령에 대해](#operate-a-deployed-hosted-agent) 실행 검증되지 않았습니다.
  이 세 가지 하위 명령에 대해 실행 검증되지 않았습니다 (CLI 도움말에는 해당 명령이 있습니다).
- **실행하지 않음:** Capability Host를 사용하는 표준 설정 (섹션 3~5)및 자체 저장소를 사용한 표준 설정
  과 거버넌스 체크리스트는 설계 지침으로 참고하고, 실행하기 전에 연결된
  Learn 페이지에서 각 명령을 확인하세요.

---

## 실습 과제

1. **시나리오 분류.** 다음 각 사례에 대해 <em>기본</em> 설정 또는 <em>표준</em> 설정 중 무엇인지 판단하고 근거를 설명하세요:
   (a) 해커톤 데모, (b) 개인 식별 정보를 처리하는 의료 온보딩 도우미, (c) 내부
   FAQ 봇, (d) 모든 데이터를 해당 지역 내에 보관해야 하는 은행 에이전트.
2. **저장소 매핑.** Lesson 4 에이전트에서 어떤 capability host 속성이 다음 데이터를 저장하는지 나열하세요:
   에이전트의 (a) 채팅 기록, (b) 업로드한 직원 파일, (c) 벡터 임베딩.
3. **승인 워크플로 설계.** 에이전트에 가상의 "Jira 티켓 만들기" MCP 도구를 추가하세요.
   무엇을 `approval_mode` 사용하시겠습니까? 이유도 설명하세요.
4. **비용 절충.** 트래픽이 많은 에이전트를 기본 설정에서
   표준 설정으로 전환할 때의 비용 영향을 두세 문장으로 작성하세요.
5. **시나리오 분류: 프롬프트 에이전트, 프롬프트 에이전트 + Copilot 하네스, 또는 호스팅 에이전트.**
   다음 항목에 적합한 방식을 선택하세요: (a) 지원되는 검색 도구를 사용하는 FAQ, (b) 기술과 셸 명령을 사용해 파일을 조사하는 미리 보기 전용 실험,
   및 (c) 사용자 지정 미들웨어, 승인 및 전문 담당자에게 전달하는 기능을 갖춘 프로덕션 온보딩 워크플로. 오케스트레이션을 누가 담당하는지, 그리고
   그 이유를 설명하세요.
   Microsoft Copilot 하네스 **(미리 보기)** 는 Foundry의 프로덕션 용도로 적합하지 않습니다.

---

## 리소스

- [표준 설정 Bicep 템플릿 및 사전 요구 사항](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [표준 에이전트 설정 (기본 제공 엔터프라이즈 준비 기능)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [자체 리소스 사용](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [에이전트 환경 설정 (기본 설정과 표준 설정 비교)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service용 프라이빗 네트워킹 설정](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [프로젝트에 연결 추가](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 서버](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트에서 Microsoft Copilot 하네스 사용 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio에서 Microsoft Copilot 하네스로 구동되는 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot용 선언형 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service와 Microsoft Agent Framework 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [장시간 실행되는 호스팅 에이전트의 복원력](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service의 네트워킹 옵션](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [자체 AKS 클러스터의 호스팅 에이전트 (미리 보기)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — 자세한 내용은 [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio의 하네스](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Copilot Studio에서 Microsoft Copilot 하네스로 업그레이드 (미리 보기)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**정리:** 전용 실습 환경을 프로비저닝했다면 리소스를 검토하고 실습이 끝난 후
리소스 그룹을 삭제하세요. 에이전트만 삭제해도 BYO
검색, 데이터베이스, 저장소 또는 모니터링 리소스의 요금은 중단되지 않습니다. 공유 리소스는 삭제하지 마세요.

**이전:** [Lesson 4 — 에이전트 배포](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **다음:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->