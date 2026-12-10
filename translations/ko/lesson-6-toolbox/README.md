# 6과: Microsoft Toolbox — 에이전트를 위한 관리형 도구

이제 [5과](../lesson-5-hosted-agents-production/README.md) 에서 여러분의 호스팅 에이전트는
프로덕션에서 조직에 필요한 스토리지 및 거버넌스 방식을 갖추고 실행됩니다. 하지만
4과의 에이전트를 <strong>하드코딩</strong> 해 두었던 `main.py` Microsoft Learn MCP URL,
파일 검색 벡터 저장소 등을 떠올려 보세요. 에이전트 하나에는 괜찮지만, 조직 내 <strong>확장되지</strong> 않습니다. 에이전트와 팀이 수십 개라면 더욱 그렇습니다.
이 과에서는

Microsoft Toolbox **를 소개합니다. Foundry에서 엄선한**: 도구
를 한 번만 <strong>정의하고</strong>, 중앙에서 **관리한 다음**, 단일 **관리형 엔드포인트를 통해 모든 에이전트에 제공할 수 있습니다.
학습 목표**.

## 이 과를 마치면 다음을 할 수 있습니다.

Toolbox가 해결하는 도구 난립 문제를 설명합니다.

- Toolbox의
- 구축 <strong>및</strong> 사용 **구성 요소와 포함할 수 있는 도구 유형을 설명합니다.** Foundry SDK로 Toolbox 버전을
- **구축합니다.** Microsoft Agent Framework 호스팅 에이전트에서 단일 MCP 엔드포인트를 통해 Toolbox를
- **사용합니다.** 버전 관리를 활용해 에이전트 코드 변경이나 재배포 없이 도구를 업데이트합니다.
- 버전 관리 **를 사용합니다.** RBAC, 자격 증명 주입, 가드레일
- RAI **정책을 적용합니다.**: 선수 조건 (4과를) 완료했고, 가능하면

---

## 5과도 완료했습니다.

1. Microsoft Foundry [프로젝트와 Toolbox 리소스를 만들고 관리할 권한이 있습니다.](../lesson-4-agentdeployment/README.md) Azure CLI에
   [인증되어 있어야 합니다.](../lesson-5-hosted-agents-production/README.md).
2. Foundry Toolbox API에는 아래 코드에 표시된 **토큰 범위가** 필요합니다.
3. **Python 3.12** 와 과정 종속성이 설치되어 있어야 합니다. `az login`현재 사용 가능하며 지원 종료되지 않은 모델 배포가 필요합니다.
   `https://ai.azure.com/.default` 예를 들어 (GPT-4.1을 사용하세요. 지원 종료된 GPT-4o는 피하세요.).
4. **1. 문제: 도구 난립+** 단일 에이전트도 여러 도구(REST API, MCP 서버, 커넥터, 플로 등)에 의존할 수 있으며, 각 도구는 (`pip install -r ../requirements.txt`).
5. 자체 인증 모델과 담당 팀을 보유합니다. 조직 전체로 확장하면 다음과 같은 문제가 생깁니다. (팀마다 `gpt-5.1`)동일한 도구를 / 각자 다시 구현합니다.

---

## 에이전트와 저장소 전반에서

자격 증명이 중복됩니다.
거버넌스가 일관되지 않습니다.

- 에이전트마다 정책을 직접 <strong>적용하거나</strong> 잊어버립니다.
- **도구가 무엇이고 누가 사용하는지** 거의 파악할 수 없습니다.
- **개발이 지연됩니다. 모델의 성능이 부족해서가 아니라** 도구 통합이 (병목이 되기 때문입니다.) 기업에는 이미 게이트웨이, 자격 증명 보관소, 정책, 관측 가능성 등의 인프라가 있습니다.
- 부족했던 것은 이러한 인프라를 **재사용 가능하고** 검색할 수 있으며 기본적으로 관리되는 형태로 패키징하는 개발자 경험입니다.

바로 Toolbox가 그 역할을 합니다. **2. Toolbox란 무엇인가
Toolbox는**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

관리형 Foundry 리소스입니다.
엄선된 도구 집합을 한 번 정의하고 Foundry에서 중앙 관리한 뒤, **단일 MCP 호환 엔드포인트를 통해
모든 에이전트가 사용할 수 있게 제공합니다. 런타임에는 플랫폼이**. 자격 증명 주입, 토큰 갱신 및

---

## 기업 정책 적용을 처리합니다.

Toolbox는 관리형 리소스이므로 도구를 추가, 제거하거나 재구성해도 **에이전트 코드를** 변경할 필요가 없습니다. 에이전트는 항상 동일한 엔드포인트에 연결됩니다. **Toolbox는 도구 수명 주기를 네 가지 구성 요소로 지원하며,**. 구축
및 <strong>사용</strong> 은 현재
사용할 수 있습니다. **구성 요소
상태**.

지원 기능 **구축
현재 사용 가능** 도구를 선택하고, 인증을 중앙에서 구성하고, 모든 팀이 사용할 수 있는 재사용 가능한 Toolbox를 게시합니다.

사용 **현재 사용 가능** 모든 에이전트를 하나의 MCP 호환 엔드포인트에 연결해 Toolbox의 모든 도구를 동적으로 검색하고 호출합니다. **사용 방식은** 개방적입니다.
MCP 호환 런타임 또는 클라이언트라면 무엇이든 Toolbox를 사용할 수 있습니다. 예를 들어

| Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio 또는 | 사용자 지정 코드가 있습니다. | Toolbox에 포함할 수 있는 도구 유형 |
|--------|--------|-----------------|
| **웹 검색 · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI ·** | 에이전트 간 | A2A |
| **· Fabric IQ · 도구 검색 · Work IQ · 브라우저 자동화 · 스킬 참조 및 Toolbox 계층에서 적용하는** | 가드레일 | RAI |

정책 <strong>팁</strong>: 각 도구에
설명을
추가하면 모델이 적절한 도구를 선택할 수 있습니다. Toolbox에서는

### 도구 유형별로 이름이 지정되지 않은 도구를

최대 하나만 **허용합니다. 같은 유형의 도구 인스턴스를 추가할 때는 각각
(고유한 이름을 지정하세요.)** 그렇지 않으면 오류가 발생합니다.
**3. Toolbox 구축 (Toolbox는 Foundry SDK() Python** , .NET

> **, JavaScript:** ), REST API, `description` 그리고 **VS Code용 Microsoft Foundry Toolkit으로 관리합니다.** 다음은 Python
> 패턴입니다. <strong>여기서</strong> 하지 않는
> 작업에 주목하세요. 에이전트에 비밀을 넣지 않습니다. 자격 증명은 Foundry `name`연결에 `invalid_payload` 보관되며 호출 시 플랫폼에서 주입합니다.

---

## 프리뷰 참고 사항

Toolbox (관리(/버전 만들기/및 업데이트)는 프리뷰 기능입니다.)위에 나온 `azd`작업은 프리뷰 SDK 빌드와 REST API,
<strong>그리고</strong>. VS Code용 Foundry Toolkit에서 제공됩니다. 이러한 작업은 이 과정의 다른 부분에서 사용하는 고정 버전 SDK에는 (`azure-ai-projects`) 포함되어

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

있지 않습니다. 위 코드 조각은 구축 단계의 형태를 보여 주는 것으로 보세요. 클릭을 통해 진행하려면 **Foundry 포털** 또는
**Foundry Toolkit에서** (`project_connection_id`) Toolbox를 만드세요. 아래의

> **사용.** 단계는 현재 과정에서 고정한 SDK로 작동합니다. **4. 에이전트에서 Toolbox 사용** (Toolbox는/MCP 엔드포인트를) 제공합니다. 두 가지 패턴이 있습니다.
> 역할 `project.toolboxes.*` 엔드포인트 `azd`,
> 사용 시기 **Toolbox 사용자** 에이전트를 연결합니다. 항상 **기본 버전을** 제공합니다. `azure-ai-projects` Toolbox 개발자
> 승격하기 전에 특정 버전을 테스트합니다.
> 에이전트를 **사용자 엔드포인트에** 연결합니다. **항상 기본 버전을 제공하므로**. 새 버전을 승격해도
> **에이전트 코드를 변경하거나 재배포할 필요가 없습니다.** Microsoft Agent Framework 호스팅 에이전트와 통합

---

## 4과의 에이전트는 MCP 도구 하나를

하드코딩하여 **추가했던 것을 기억하세요.**. Toolbox에서는 대신

| 하나의 | 도구를 Toolbox 엔드포인트로 지정합니다. 그러면 에이전트는 | 중앙에서 관리되는 Toolbox의 |
|------|----------|-------------|
| <strong>모든</strong> | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 도구를 가져옵니다. <strong>해당하는</strong>. |
| **참고 사항:** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 현재 |

> **모델을 사용하세요. 예를 들면 *을 사용하고, 지원 종료된* 은 사용하지 마세요..** 먼저 확인하세요
> 전체 에이전트를 연결하기 전에 MCP 클라이언트 SDK를 <strong>버전별</strong>.

### 엔드포인트에 연결하고 도구 목록을 조회해 예상대로 로드되는지 확인하세요.

사용 샘플 실행 `client.get_mcp_tool(...)`이 과에는 실행 가능한 사용 측 샘플이 포함되어 있습니다.
이 샘플은 <strong>동일한</strong> `MCPStreamableHTTPTool` 2과에서 배운 패턴을 사용하지만, 하나의
MCP 도구가 **Toolbox** 엔드포인트를 가리키도록 합니다. 따라서 에이전트는 Toolbox의 모든 관리형 도구를 가져옵니다.

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

출력된 `.env` (URL을 열고 Toolbox 도구 중 하나를 사용하는 질문을 해 보세요. Toolbox에서 도구를 추가하거나 업그레이드한 뒤 다시 질문해 보세요. 이 <strong>코드를</strong> 변경하지 않고도 `gpt-5.1`, **중앙 관리와 버전 관리가 작동하는 것을 확인할 수 있습니다.** 5. 버전 관리: 도구 변경 사항을 안전하게 배포
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Toolbox 버전 관리를 통해 변경 사항을 적용할 시점을 명시적으로 제어할 수 있습니다..** 업데이트된 도구 집합으로 새 Toolbox 버전을 (`pip install mcp`) 만듭니다.
> 버전별 <strong>개발자</strong> 엔드포인트에서 테스트합니다.

### 준비되면 해당 버전을

기본 버전으로 [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)승격합니다.
소비자 `FoundryChatClient.get_mcp_tool(...)` 엔드포인트를 가리키는 모든 에이전트는 승격된 버전을 자동으로 사용합니다.
코드 변경이나 재배포가 **필요하지 않습니다.** 처음 만드는 버전은 자동으로 기본 버전으로 승격됩니다.

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

이는 도구 거버넌스에서 블루 `http://localhost:8096` 그린 배포에 해당합니다. 변경 사항을 분리된 환경에서 검증한 다음,
모든 사용자가 한 번에 사용할 수 있도록 기본 버전을 전환합니다. **6. 거버넌스: Toolbox가 제어를 개선하는 방법
Toolbox는 기본적으로** 관리됩니다.

---

## 알아 두어야 할 거버넌스 제어 항목은 다음과 같습니다.

RBAC

1. **각 ID에 프로젝트의** Foundry 사용자
2. **역할을 부여합니다. 여기에는 Toolbox 버전을** 관리하는 (개발자, 런타임에 도구를 호출하는 호스팅 에이전트의) 관리 ID
3. **와 OAuth 흐름에서 ID가 프록시되는** 최종 사용자 `default_version` 가 포함됩니다.

자격 증명 중앙 관리 **도구 자격 증명은 Foundry** 연결에 저장하며 **에이전트 코드
나**. (파일에는 저장하지 않습니다. 플랫폼이 런타임에 자격 증명을 주입하고 토큰을 갱신합니다.)

가드레일/RAI 정책
를 사용해 Toolbox 버전에 이름이 지정된 책임 있는 AI 정책을 연결합니다.

---

## 이 정책은

Toolbox 계층에서 실행되며 **모델 수준 콘텐츠 필터와 별개로 도구 입력과 출력을 검사합니다.**. MCP 승인

- **도구별.** 설정은 MCP 도구 호출에 승인이 필요한지 제어합니다. <strong>이는</strong> 5과 7절에서 **살펴본 것과 동일한 승인 워크플로 개념입니다.** 프라이빗 네트워킹
  Toolbox는 **네트워크 내부에 트래픽을 유지해야 하는 기업을 위해 가상 네트워크 구성을 지원합니다.** (가시성
  도구가 중앙에서 카탈로그화되므로 어떤 도구가)있는지, 누가 사용하는지 마침내 파악할 수 있습니다. **실습 과제** 4과 리팩터링
- **4과의 에이전트는 Microsoft Learn MCP 도구를 하드코딩합니다. 해당 도구를.** Toolbox로 **옮기고 에이전트가 Toolbox 사용자**, 엔드포인트를 가리키도록
  변경하는 방법을 구상해 보세요. 무엇을 `.env` 변경해야
- **할까요? 무엇이 더는 에이전트에 남지 않나요? (버전 올리기 설계).** 에이전트 다섯 개가 사용하는 라이브 Toolbox에 웹 검색 도구를 추가해야 합니다.
  `policies.rai_config.rai_policy_name`만들기 → 테스트 → 승격 순서를 설명하고, 다섯 에이전트 중 어느 것도 **재배포할 필요가 없는**, 이유를 설명하세요.
  인증 ID 선택
- **호스팅 에이전트가.** Toolbox를 통해 OAuth 기반 MCP 도구를 호출하는 경우, 어떤 ID에 `require_approval` Foundry 사용자
  역할이 필요한지와 그 이유를 나열하세요. [가드레일 배치](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **모델 수준 콘텐츠 필터와.** Toolbox 가드레일의
  차이를 설명하고, Toolbox 가드레일이 특별히 필요한 상황을 하나 제시하세요.
- **리소스.** Foundry에서 Toolbox 만들기, 테스트 및 배포
  도구 카탈로그 — Foundry Agent Service

---

## Microsoft Agent Framework — Microsoft Foundry 공급자

1. **도구.** 가드레일 개요
   VS Code에서 Foundry 시작하기 `agent-tools` Foundry Toolkit `main.py` Model Context Protocol
   이전 `main.py`5과 — 프로덕션 호스팅 에이전트
2. **다음.** 7과 — 멀티 에이전트 및 A2A
   Microsoft Foundry에서 Toolbox 만들기, 테스트 및 배포
   Foundry 도구 카탈로그 — Foundry Agent Service
3. **Microsoft Agent Framework — Microsoft Foundry 공급자.** 도구
   가드레일 개요 **VS Code에서 Foundry 시작하기** Foundry Toolkit
4. **Model Context Protocol.** 이전
   5과 — 프로덕션 호스팅 에이전트

---

## 다음

- [7과 — 멀티 에이전트 및 A2A](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [이전](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [5과 — 프로덕션 호스팅 에이전트 (다음)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [7과 — 멀티 에이전트 및 A2A](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [리소스 (Foundry에서 Toolbox 만들기)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [에이전트를 위한 관리형 도구](https://modelcontextprotocol.io/)

---

**찾기:** [5과 — 프로덕션 호스팅 에이전트](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **다음:** [7과 — 멀티 에이전트 및 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->