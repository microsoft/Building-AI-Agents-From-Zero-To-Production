# 강의 6: Microsoft Toolbox — 에이전트를 위한 거버넌스 기반 도구

작성자: [강의 5](../lesson-5-hosted-agents-production/README.md) 에서 호스팅되는 에이전트는
조직에 필요한 스토리지 및 거버넌스 태세를 갖춘 상태로 프로덕션에서 실행됩니다. 하지만
강의 4의 에이전트를 돌아보면 모든 도구가 <strong>하드코딩되어</strong> 있었습니다. 예를 들어 `main.py` Microsoft Learn MCP URL,
파일 검색 벡터 저장소 등이 있습니다. 에이전트 하나라면 괜찮습니다. 하지만 <strong>확장되지</strong> 않습니다. 에이전트와 팀이 수십 개에 이르는
조직에서는 말입니다.

이번 강의에서는 Foundry에서 도구 집합을 선별해 정의하는 방법인 **Microsoft Toolbox를**: 소개합니다. 이 도구들을 한 번
정의하고 <strong>중앙에서</strong>, 관리한 다음 <strong>단일</strong>, 거버넌스 기반 엔드포인트를 통해 어떤 에이전트에든 **노출할
수 있습니다.**. Toolbox 서비스는 [정식 출시되었습니다](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
개별 도구 및 클라이언트 통합은 릴리스 상태가 다를 수 있습니다.

## 학습 목표

이 강의를 마치면 다음을 할 수 있습니다.

- Toolbox가 해결하는 도구 난립 문제를 설명합니다.
- Toolbox 도구를 구축하고, 검색하고, 사용하고, 거버넌스를 적용하는 방법을 설명합니다.
- **Foundry SDK를 사용해** Toolbox 버전을 구축합니다.
- **로컬 Microsoft Agent Framework 에이전트에서 단일 MCP 엔드포인트를 통해** Toolbox를 사용합니다.
- 버전 관리를 <strong>사용해</strong> 에이전트 코드 변경이나 재배포 없이 도구 업데이트를 배포합니다.
- 거버넌스를 **적용합니다.**: RBAC, 자격 증명 주입, 가드레일 (RAI) 정책을 다룹니다.

---

## 필수 조건

1. 강의 4를 [완료했으며](../lesson-4-agentdeployment/README.md) 가능하면
   [강의 5도 완료해야 합니다](../lesson-5-hosted-agents-production/README.md).
2. Microsoft Foundry **프로젝트가 있어야 하며** Toolbox 리소스를 만들고 관리할 권한이 있어야 합니다.
3. **Azure CLI에** 인증되어 있어야 합니다. `az login`예제에서는 다음에 대한 토큰을 요청합니다.
   `https://ai.azure.com/.default` 개발자 ID를 사용합니다.
4. **Python 3.12가+** 설치되어 있고 과정 종속성이 설치되어 있어야 합니다. (`python -m pip install -r requirements.txt`
   저장소 루트에서).
5. 모델 배포가 있어야 합니다. (예를 들어 `gpt-5.1`)루트의 `.env`를 프로젝트 엔드포인트로 설정하고 `FOUNDRY_PROJECT_ENDPOINT`
   를 `FOUNDRY_MODEL` 로 설정합니다. **배포 이름**.

---

## 1. 문제: 도구 난립

단일 에이전트도 REST API, MCP 서버, 커넥터, 플로우 등 많은 도구에 의존할 수 있으며, 각 도구는
자체 인증 모델과 담당 팀을 갖습니다. 조직 전체로 확장하면 다음과 같은 문제가 발생합니다.

- 팀마다 **동일한 도구를 다시 구현하며** 각자 따로 운영합니다.
- **자격 증명이** 에이전트와 리포지토리 간에 중복됩니다.
- **거버넌스가 일관되지 않게 됩니다.** 각 에이전트가 (정책을 직접 적용하거나 잊어버립니다.) 각자 알아서 처리하기 때문입니다.
- 도구의 존재 여부나 사용자를 **파악하기 어렵습니다.** 가시성이 부족합니다.

개발자는 모델의 역량이 부족해서가 아니라 **도구 통합이
병목이 되어 작업을 지연합니다.**.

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

기업에는 이미 게이트웨이, 자격 증명 보관소, 정책, 관찰 가능성 등 필요한 인프라가 있습니다.
부족했던 것은 이 인프라를 개발자가 사용할 수 있도록 **재사용 가능하고,
검색 가능하며, 기본적으로 거버넌스가 적용되는 형태로 패키징하는 경험입니다.**. 그것이 바로 Toolbox입니다.

---

## 2. Toolbox란 무엇인가

Toolbox는 **관리형 Foundry 리소스입니다.** 선별된 도구 집합을 한 번 정의하고 Foundry에서 중앙 관리한 뒤 **단일 MCP 호환 엔드포인트를 통해 노출합니다.**. 어떤
에이전트든 이를 사용할 수 있습니다. 런타임에는 플랫폼이 **자격 증명 주입, 토큰 새로 고침 및** 엔터프라이즈 정책 적용을 처리합니다.
Toolbox는 관리형 리소스이므로 도구를 추가, 제거 또는 재구성할 수 있으며 **에이전트의 코드를
변경할 필요가 없습니다.**.

에이전트는 항상 동일한 엔드포인트에 연결됩니다. **도구를 사용하는 네 가지 방법은 다음과 같습니다.
Toolbox 개요에서는** 이를 설명합니다.

도구 작업 방식 네 가지를 설명하는 [Toolbox 개요를](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
참조하세요.

| 기능 | 제공하는 기능 |
|--------|-----------------|
| <strong>구축</strong> | 도구를 선택하고 연결을 구성한 후 버전을 게시합니다. |
| <strong>검색</strong> | 모든 모델 요청에 각 도구 정의를 나열하지 않고도 도구 검색을 사용해 관련 도구를 찾습니다. |
| <strong>사용</strong> | 에이전트를 단일 MCP 호환 엔드포인트에 연결해 도구를 검색하고 호출합니다. |
| <strong>거버넌스</strong> | 액세스, 정책 및 버전 승격을 중앙에서 관리합니다. |

사용 인터페이스는 **개방형입니다.**: 어떤 MCP 호환 런타임이나 클라이언트에서도 Toolbox를 사용할 수 있습니다. 예를 들면
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio 또는
사용자 지정 코드가 있습니다.

Toolbox는 호스팅 에이전트 전용이 아니라 다양한 에이전트 유형에서 공유할 수 있습니다.
Microsoft Copilot 하네스를 사용하는 프롬프트 에이전트도 **(미리 보기 기능을 통해)** Toolbox를 호출할 수 있지만, 자체
인스턴스 ID에는 프로젝트에 대한 **Foundry User** 역할이 필요하며, 이는 사용자의 역할과 별도로 부여해야 합니다.
이 역할은 에이전트가 생성된 후에만 할당하세요. 자세한 내용은
[하네스 ID 필수 조건을 참조하세요](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox에 포함할 수 있는 도구 유형

웹 검색 · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **에이전트 간 통신
(A2A)** · Fabric IQ · 도구 검색 · Work IQ · 브라우저 자동화 · 스킬 참조 (미리 보기)와 Toolbox 계층에 적용되는
**가드레일 (RAI) 정책** 도 포함됩니다.

> **팁:** 비슷한 도구를 모델이 구분할 수 있도록 이름을 서로 다르게 지정하고 설명을 명확하게 작성하세요.
> 지원되는 도구, 지역, 모델 및 클라이언트는 [Toolbox 가이드에서](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 확인하세요.

---

## 3. Toolbox 구축

과정의 `azure-ai-projects` 패키지를 사용하고 `project.toolboxes.create_version` Toolbox 전용 도구 클래스를 사용합니다. 다음 예제에서는 읽기 전용
Microsoft Learn 문서 검색을 포함하는 버전을 게시합니다.
이 스크립트를 실행하면 Foundry 프로젝트에 기록됩니다. **실행하면 Foundry 프로젝트에 기록됩니다.**. 이미 Toolbox가
있다면 이 단계를 건너뛰고 소비자 엔드포인트를 사용하세요.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

공용 Learn MCP 서버에는 다운스트림 자격 증명이 필요하지 않습니다. 보호된 서버를 사용하는 경우
Foundry 연결을 <strong>구성하고</strong> 해당 연결을 참조하세요. `project_connection_id`에 API
키를 에이전트에 넣지 마세요. REST API, `azd`또는 Foundry Toolkit을 사용해 Toolbox를 관리할 수도 있습니다.

---

## 4. 에이전트에서 Toolbox 사용

Toolbox는 **MCP 엔드포인트를**. 노출합니다. 두 가지 패턴이 있습니다.

| 역할 | 엔드포인트 | 사용 시점 |
|------|----------|-------------|
| **Toolbox 소비자** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 에이전트를 연결합니다. 항상 **기본 버전을 제공합니다.**. |
| **Toolbox 개발자** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 승격하기 전에 특정 버전을 테스트합니다. |

> **에이전트를 <em>소비자</em> 엔드포인트에 연결합니다..** 기본 버전을 항상 제공하므로
> 새 버전을 승격해도 **에이전트 코드를 변경하거나 재배포할 필요가 없습니다.**.

### 로컬 에이전트 연결

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 에서는 `FoundryToolbox`프리릴리스
패키지에서 제공하는 `agent-framework-foundry-hosting` 를 사용합니다. 모델 서비스가 호출하는 호스팅 MCP 도구와 달리
이 어댑터는 에이전트 프로세스에서 실행됩니다. 어댑터는 **도구 검색과** 도구 호출 모두를 인증하고
Toolbox의 도구별 승인 설정을 Agent Framework 승인 요청에 매핑합니다.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

루트에서 다음 변수를 설정하세요. `.env`자신의 Toolbox에서 제공하는 신뢰할 수 있는 HTTPS 엔드포인트를 사용하세요.
어댑터가 해당 URL로 Foundry 전달자 토큰을 전송합니다.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **먼저 확인하세요.** 인증된 MCP 클라이언트를 사용해 <strong>버전별</strong> 엔드포인트에 연결하고
> `tools/list` 도구 이름을 확인하세요. 목록을 확인하면 검색은 입증되지만 다운스트림 액세스까지 확인되는 것은 아닙니다. 버전을 승격하기 전에
> 읽기 전용 도구 호출을 테스트하세요.

### 사용 예제를 실행하세요

저장소 루트에서 다음을 실행합니다.

```bash
python lesson-6-toolbox/toolbox_agent.py
```

포트에 대해 출력된 로컬 DevUI URL을 엽니다. **8096**. 요청이 표시되면
터미널에 출력된 DevUI 토큰을 사용하세요. 이 토큰은 현재 로컬 세션에서만 사용할 수 있습니다. 위 예제에서는 “Search Microsoft
Learn for the prerequisites for a Foundry toolbox.”라고 요청하세요. 검색을 승인하기 전에 도구 이름과 인수를 검토하세요. 도구 검색 또는 호출에서
또는 `401` 오류가 반환되면 `403`어떤 ID가 Toolbox에 액세스하는지, 그리고 별도로 어떤 연결이 다운스트림 서비스에 액세스하는지
확인하세요.

샘플 구성이 **Azure 없이**, 실행되는지 확인하려면 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Foundry 프로젝트가 아닌 루프백 MCP 서버와 가상 토큰을 사용합니다.

---

## 5. 버전 관리: 도구 업데이트를 안전하게 배포

Toolbox 버전 관리를 사용하면 변경 사항의 적용 시점을 명시적으로 제어할 수 있습니다.

1. **업데이트된 도구 집합으로** 새 Toolbox 버전을 만듭니다.
2. **새 버전을** 버전별 (개발자) 엔드포인트에서 테스트합니다.
3. **준비가 되면** 해당 버전을 `default_version` 승격합니다.

모든 에이전트는 <strong>소비자</strong> 엔드포인트를 가리키므로 승격된 버전을 자동으로 사용합니다. **코드
변경이나 재배포는 필요하지 않습니다.**. (처음 만드는 버전은 기본 버전으로 자동 승격됩니다.)

이는 도구 거버넌스에서 블루/그린 배포에 해당합니다. 변경 사항을 격리된 환경에서 검증한 뒤
모든 소비자에 대해 기본 버전을 한 번에 전환합니다.

---

## 6. 거버넌스: Toolbox가 제어를 개선하는 방법

Toolbox에는 기본적으로 **거버넌스가 적용됩니다.**. 알아두어야 할 거버넌스 제어 기능은 다음과 같습니다.

- **RBAC.** Toolbox 프로젝트에서 **Foundry User** 역할을 버전을 관리하는 <strong>개발자에게</strong> 부여합니다. OAuth 흐름의 경우 프록시되는 ID의
  최종 사용자에게도 **해당 역할을 부여해야 합니다.** 프록시되는 ID의 최종 사용자에게도 부여합니다.
  프롬프트 에이전트에는 자체 인스턴스 ID에 대한 역할 할당도 필요합니다. 호스팅 에이전트의 경우
  개발자 권한이 런타임에도 이어진다고 가정하지 말고 호출 ID와 연결의 인증 요구 사항을
  확인하세요.
- **중앙 집중식 자격 증명.** 도구 자격 증명은 Foundry **연결에 저장되며**, 에이전트 코드나
  파일에 저장되지 않습니다. `.env` 플랫폼이 런타임에 자격 증명을 주입하고 토큰을 새로 고칩니다.
- **가드레일 (RAI 정책은).** Toolbox 버전에 이름이 지정된 책임 있는 AI 정책을 연결합니다.
  `policies.rai_config.rai_policy_name`를 통해 설정합니다. 이 정책은 **Toolbox 계층에서**, 모델 수준 콘텐츠 필터와 별개로 실행되며
  도구 입력과 출력을 검사합니다.
- **MCP 승인은.** `tools/list` 도구별 정책을 보고합니다. Toolbox 엔드포인트는 <strong>호출을</strong>
  차단하지 `tools/call` 않습니다. `require_approval="always"`따라서 **에이전트 런타임은** 각 호출 전에 사용자의 결정을 기다려야 합니다.
  어댑터의 메타데이터 정책을 일괄적으로 ‘요청하지 않음’으로 덮어쓰지 마세요.
  자세한 내용은 [도구 승인 적용을 참조하세요](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **프라이빗 네트워킹.** Toolbox는 트래픽을 네트워크 내부에
  유지해야 하는 기업을 위한 가상 네트워크 구성을 지원합니다.
- **가시성.** 도구가 중앙에서 카탈로그화되므로 어떤 도구가
  존재하고 누가 사용하는지 목록으로 확인할 수 있습니다.

---

## 실습 과제

1. **강의 4 리팩터링.** 강의 4의 에이전트는 Microsoft Learn MCP 도구를 하드코딩합니다. 해당 도구를
   Toolbox로 옮기고 `agent-tools` 를 Toolbox 소비자 `main.py` 엔드포인트를 가리키도록 변경하는 방법을 구상해 보세요.
   에서 무엇이 바뀌나요? `main.py`그곳에서 더 이상 관리하지 않게 되는 것은 무엇인가요?
2. **버전 업데이트 설계.** 에이전트 다섯 개가 사용하는 라이브 Toolbox에 웹 검색 도구를 추가해야 합니다.
   생성 → 테스트 → 승격 순서를 설명하고, 다섯 에이전트 중 어느 것도
   재배포할 필요가 없는 이유를 설명하세요.
3. **인증 ID 선택.** OAuth 기반 MCP 도구를
   호출하는 호스팅 에이전트의 경우 어떤 ID에 **Foundry User** 역할이 필요한지, 그 이유와 함께 나열하세요.
4. **가드레일 적용 위치.** 모델 수준 콘텐츠 필터와
   Toolbox 가드레일의 차이를 설명하고, 특히 Toolbox 가드레일이 필요한 상황의 예를 하나 제시하세요.

---

## 관련 항목: 스킬

Toolbox는 **도구를 공유합니다.** (도구는 에이전트가 호출할 수 있는 대상입니다.)반면 <strong>스킬은</strong> 지침을 공유합니다. <strong>지침은</strong> (에이전트가 따르는 노하우의 버전 관리 패키지입니다.). [강의 14에서는](../lesson-14-memory-and-skills/README.md) (미리 보기) 기능을 통해 두 항목을 비교하고 스킬을 만들고 버전 관리하는 방법을 보여줍니다.

---

## 리소스

- [Foundry에서 Toolbox 만들기, 테스트 및 배포](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [도구 카탈로그 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 공급자 (도구)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [가드레일 개요](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code에서 Foundry 시작하기 (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트에서 Microsoft Copilot 하네스 사용 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio의 Microsoft Copilot 하네스 기반 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot용 선언적 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework와 Foundry Agent Service 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**이전:** [레슨 5 — 프로덕션 호스팅 에이전트](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **다음:** [레슨 7 — 멀티 에이전트 및 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->