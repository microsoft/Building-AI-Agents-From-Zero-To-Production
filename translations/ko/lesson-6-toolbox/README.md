# 6과: Microsoft Toolbox — 에이전트를 위한 관리형 도구

작성자 [5과](../lesson-5-hosted-agents-production/README.md) 에서 호스팅된 에이전트는 실행됩니다
프로덕션 환경에서 조직에 필요한 스토리지 및 거버넌스 체계를 갖추고 있습니다. 하지만
4과의 에이전트를 돌아보면 모든 도구가 <strong>하드코딩되어</strong> 있었습니다 `main.py` — Microsoft Learn MCP URL,
파일 검색 벡터 저장소 등이었습니다. 에이전트 하나에는 적합하지만, <strong>그렇지는</strong> 않습니다
수십 개의 에이전트와 팀을 둔 조직으로 확장하기에는 말입니다.

이 과에서는 **Microsoft Toolbox를 소개합니다.**: Foundry에서 선별된 도구 집합을 정의하는
도구를 **한 번만**, 중앙에서 <strong>관리하고</strong>, 단일 **관리형 엔드포인트를 통해 모든 에이전트에 제공할 수 있도록 합니다
관리되는 엔드포인트**. 이 [Toolbox 서비스는 정식 출시되었습니다](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
개별 도구와 클라이언트 통합의 릴리스 상태는 다를 수 있습니다.

## 학습 목표

이 과정을 마치면 다음을 할 수 있습니다.

- Toolbox가 해결하는 도구 난립 문제를 설명합니다.
- Toolbox 도구를 빌드하고, 검색하고, 사용하고, 관리하는 방법을 설명합니다.
- <strong>빌드</strong> Foundry SDK로 Toolbox 버전을 만듭니다.
- <strong>사용</strong> 단일 MCP 엔드포인트를 통해 로컬 Microsoft Agent Framework 에이전트에서 Toolbox를 사용합니다.
- 활용 **버전 관리** 에이전트 코드 변경이나 재배포 없이 도구 변경 사항을 배포합니다.
- 적용 <strong>거버넌스</strong>: RBAC, 자격 증명 주입, 보호 장치 (RAI) 정책을 적용합니다.

---

## 필수 조건

1. 완료한 [4과](../lesson-4-agentdeployment/README.md) 및 가능하면
   [5과](../lesson-5-hosted-agents-production/README.md).
2. 권한이 있는 **Microsoft Foundry** Toolbox 리소스를 만들고 관리할 수 있는 프로젝트.
3. **인증된 Azure CLI** 인증 완료: `az login`. 샘플은 다음에 대한 토큰을 요청합니다.
   `https://ai.azure.com/.default` 개발자 ID를 사용합니다.
4. **Python 3.12+** 과정 종속 항목이 설치된 상태 (`python -m pip install -r requirements.txt`
   저장소 루트에서).
5. 모델 배포 (예: `gpt-5.1`). 루트의 `.env`에서 다음을 설정합니다. `FOUNDRY_PROJECT_ENDPOINT`
   프로젝트 엔드포인트로 `FOUNDRY_MODEL` 를 **배포 이름으로**.

---

## 1. 문제: 도구 난립

단일 에이전트도 REST API, MCP 서버, 커넥터, 흐름 등 여러 도구에 의존할 수 있으며, 각 도구는
고유한 인증 모델과 담당 팀을 갖습니다. 조직 전체로 확장하면 다음과 같은 문제가 생깁니다.

- 팀마다 **같은 도구를 다시 구현하고** 독립적으로 유지합니다.
- **자격 증명이** 에이전트와 저장소에 중복됩니다.
- **거버넌스가 일관되지 않아집니다** — 모든 에이전트가 자체적으로 정책을 (적용하거나 잊어버립니다) .
- 또한 **가시성이 부족해** 어떤 도구가 있는지, 누가 사용하는지 파악하기 어렵습니다.

개발자는 지연을 겪습니다. 모델의 역량이 부족해서가 아니라 **도구 통합이
병목이 되기 때문입니다**.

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

대기업에는 이미 게이트웨이, 자격 증명 보관소, 정책, 관찰 가능성 같은 인프라가 있습니다.
부족했던 것은 이를 다음과 같은 형태로 묶어 제공하는 개발자 경험이었습니다. **재사용 가능하고,
검색 가능하며 기본적으로 관리되는**. 그것이 바로 Toolbox입니다.

---

## 2. Toolbox란 무엇인가

A **Toolbox** 는 **관리형 Foundry 리소스입니다**. 선별된 도구 집합을 한 번 정의하고,
Foundry에서 중앙 관리한 다음 **단일 MCP 호환 엔드포인트를 통해 제공합니다** 이 엔드포인트는 모든
에이전트가 사용할 수 있습니다. 런타임에 플랫폼은 **자격 증명 주입, 토큰 새로 고침 및
엔터프라이즈 정책 적용을 처리합니다**.

Toolbox는 관리형 리소스이므로 도구를 추가, 제거 또는 재구성해도 **에이전트의
코드를 변경할 필요가 없습니다** — 에이전트는 항상 동일한 엔드포인트에 연결됩니다.

의 [Toolbox 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
에서는 도구를 사용하는 네 가지 방법을 설명합니다.

| 기능 | 제공하는 기능 |
|--------|-----------------|
| <strong>빌드</strong> | 도구를 선택하고 연결을 구성한 뒤 버전을 게시합니다. |
| <strong>검색</strong> | 각 모델 요청에 모든 정의를 나열하지 않고도 도구 검색을 사용해 관련 도구를 찾습니다. |
| <strong>사용</strong> | 에이전트를 단일 MCP 호환 엔드포인트에 연결해 도구를 검색하고 호출합니다. |
| <strong>관리</strong> | 액세스, 정책 및 버전 승격을 중앙에서 관리합니다. |

사용 인터페이스는 <strong>개방형입니다</strong>: 모든 MCP 호환 런타임이나 클라이언트에서 Toolbox를 사용할 수 있습니다. 예를 들면
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio 또는
사용자 지정 코드가 있습니다.

Toolbox는 호스팅 에이전트 전용이 아니라 여러 유형의 에이전트가 공유할 수 있습니다.
Microsoft Copilot 하네스를 사용하는 프롬프트 에이전트는 **(프리뷰)** 에서도 Toolbox를 호출할 수 있지만, 해당 에이전트의 자체
인스턴스 ID에는 프로젝트에서 **Foundry 사용자** 역할이 필요하며, 이는 사용자 역할과 별개입니다.
이 역할은 에이전트가 생성된 후에만 할당하세요. 자세한 내용은
[하네스 ID 필수 조건을](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### 참조하세요.

Toolbox에 포함할 수 있는 도구 유형 **에이전트 간
(A2A)** · Fabric IQ · 도구 검색 · Work IQ · 브라우저 자동화 · 스킬 참조 (프리뷰)및
**보호 장치 (RAI) 정책** 을 Toolbox 계층에 적용할 수 있습니다.

> **팁:** 모델이 비슷한 도구를 구분할 수 있도록 서로 다른 이름과 명확한 설명을 사용하세요.
> 지원되는 도구, 지역, 모델, 클라이언트에 대한 내용은 [Toolbox 가이드에서](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 확인하세요.

---

## 3. Toolbox 빌드

과정의 `azure-ai-projects` 패키지를 사용하고, `project.toolboxes.create_version` 다음과 같은
Toolbox 전용 도구 클래스를 사용하세요. 다음 예제에서는 읽기 전용
Microsoft Learn 문서 검색을 포함하는 버전을 게시합니다. **이 스크립트를 실행하면 Foundry 프로젝트에 리소스가 생성됩니다.**. 이미
Toolbox가 있다면 이 단계를 건너뛰고 해당 소비자 엔드포인트를 사용하세요.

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

공개 Learn MCP 서버에는 다운스트림 자격 증명이 필요하지 않습니다. 보호된 서버의 경우
Foundry <strong>연결을</strong> 구성하고 해당 연결을 참조하세요 `project_connection_id`에 API
키를 에이전트에 넣지 마세요. REST API를 사용하거나 `azd`Foundry Toolkit으로 Toolbox를 관리할 수도 있습니다.

---

## 4. 에이전트에서 Toolbox 사용

Toolbox는 **MCP 엔드포인트를**. 제공합니다. 두 가지 패턴이 있습니다.

| 역할 | 엔드포인트 | 사용 시점 |
|------|----------|-------------|
| **Toolbox 소비자** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 에이전트를 연결합니다. 항상 **기본 버전을 제공합니다**. |
| **Toolbox 개발자** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 승격하기 전에 특정 버전을 테스트합니다. |

> **에이전트를 <em>소비자</em> 엔드포인트에 연결하세요.** 항상 기본 버전을 제공하므로
> 새 버전을 승격해도 **에이전트 코드를 변경하거나 재배포할 필요가 없습니다**.

### 로컬 에이전트 연결

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 에서는 `FoundryToolbox`을 사용하며, 이는
시험판 `agent-framework-foundry-hosting` 패키지에서 제공됩니다. 모델 서비스가 호출하는 호스팅 MCP 도구와 달리
이 어댑터는 에이전트 프로세스에서 실행됩니다. 어댑터는 인증을 처리해 <strong>도구</strong> 검색과 도구 호출을 모두 수행하고,
Toolbox의 도구별 승인 설정을 Agent Framework 승인 요청에 매핑합니다.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

루트에서 다음 변수를 설정합니다 `.env`. 직접 만든 Toolbox의 신뢰할 수 있는 HTTPS 엔드포인트를 사용하세요.
어댑터는 Foundry 전달자 토큰을 해당 URL로 보냅니다.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **먼저 확인.** 인증된 MCP 클라이언트를 사용해 <strong>버전별</strong> 엔드포인트에 연결하고
> `tools/list` 도구 이름을 검사합니다. 목록 표시는 검색이 된다는 증거일 뿐, 다운스트림 액세스까지 확인하는 것은 아닙니다. 버전을 승격하기 전에
> 읽기 전용 도구 호출을 테스트하세요.

### 사용 샘플 실행

저장소 루트에서 실행합니다.

```bash
python lesson-6-toolbox/toolbox_agent.py
```

포트 **8096**. 에 출력된 로컬 DevUI URL을 엽니다.
메시지가 표시되면
터미널에 출력된 DevUI 토큰을 사용하세요. 이 토큰은 현재 로컬 세션에서만 사용할 수 있습니다. 위 예제에서는 “Microsoft
Learn에서 Foundry Toolbox의 필수 조건을 검색해 줘”라고 요청하세요. 검색을 승인하기 전에 도구 이름과 인수를 검토하세요. 검색이나 호출에서 다음 오류가 반환되면 `401` 또는 `403`Toolbox에 액세스하는 ID와 다운스트림 서비스에 액세스하는 연결을 각각 확인하세요.
를 점검하세요.

샘플 연결을 확인하려면 **Azure 없이**, 다음을 실행합니다. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Foundry 프로젝트가 아니라 루프백 MCP 서버와 합성 토큰을 사용합니다.

---

## 5. 버전 관리: 도구 변경 사항을 안전하게 배포

Toolbox 버전 관리를 사용하면 변경 사항이 적용되는 시점을 명시적으로 제어할 수 있습니다.

1. <strong>만들기</strong> 업데이트된 도구 집합으로 새 Toolbox 버전을 만듭니다.
2. <strong>테스트하기</strong> 새 버전을 버전별 (개발자) 엔드포인트에서 테스트합니다.
3. <strong>승격하기</strong> 준비가 되면 `default_version` 기본 버전으로 설정합니다.

모든 에이전트는 <strong>소비자</strong> 엔드포인트를 가리키므로 승격된 버전을 자동으로 사용합니다. 즉, **코드
변경이나 재배포가 필요 없습니다**. (처음 만든 버전은 자동으로 기본 버전으로 승격됩니다.)

이는 도구 거버넌스에서 블루/그린 배포에 해당합니다. 변경 사항을 격리된 환경에서 검증한 다음,
모든 소비자의 기본 버전을 한 번에 전환합니다.

---

## 6. 거버넌스: Toolbox가 제어력을 높이는 방법

Toolbox는 **기본적으로 거버넌스가 적용됩니다**. 알아 두어야 할 거버넌스 제어 기능은 다음과 같습니다.

- **RBAC.** Toolbox 프로젝트에서 **Foundry 사용자** 역할을 버전을 관리하는 <strong>개발자</strong> 에게 부여하고, OAuth 흐름에서는 프록시되는 ID의
  각 최종 사용자에게도 **부여합니다.** 해당 사용자의 ID가 프록시됩니다.
  프롬프트 에이전트의 자체 인스턴스 ID에도 역할 할당이 필요합니다. 호스팅 에이전트의 경우
  개발자 권한이 런타임에도 적용된다고 가정하지 말고 호출 ID와 연결의 인증 요구 사항을
  확인하세요.
- **자격 증명 중앙 관리.** 도구 자격 증명은 Foundry **연결에 저장되며**, 에이전트 코드에는 저장되지 않습니다
  또는 `.env` 파일에도 저장되지 않습니다. 플랫폼이 런타임에 자격 증명을 주입하고 토큰을 새로 고칩니다.
- **보호 장치 (RAI 정책을).** 통해 이름이 지정된 책임 있는 AI 정책을 Toolbox 버전에 연결합니다
  `policies.rai_config.rai_policy_name`를 사용합니다. 이 정책은 **Toolbox 계층에서**, 모든
  모델 수준 콘텐츠 필터와 별개로 실행되어 도구 입력과 출력을 검사합니다.
- **MCP 승인.** `tools/list` 은 도구별 정책을 보고합니다. Toolbox 엔드포인트는 **도구 호출을**
  차단하지 `tools/call` 않습니다 `require_approval="always"`정책에 따라 **에이전트 런타임이** 각 호출 전에 일시 중지하고
  사용자의 결정을 기다려야 합니다. 어댑터의 메타데이터 정책을 “승인 필요 없음”으로 일괄 재정의하지 마세요. 자세한 내용은
  다음을 참조하세요. [도구 승인 적용](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **프라이빗 네트워킹.** Toolbox는 기업이 트래픽을
  자체 네트워크 안에 유지할 수 있도록 가상 네트워크 구성을 지원합니다.
- **가시성.** 도구를 중앙에서 카탈로그로 관리하므로 이제 어떤 도구가
  존재하고 누가 사용하는지 전체 목록을 확인할 수 있습니다.

---

## 실습

1. **4과 리팩터링.** 4과의 에이전트에는 Microsoft Learn MCP 도구가 하드코딩되어 있습니다. 해당 도구를
   Toolbox로 옮기고 `agent-tools` 를 Toolbox 소비자 `main.py` 엔드포인트로 다시 지정하는 방법을 구상해 보세요. 무엇이
   에서 변경되나요? `main.py`더는 무엇을 그곳에 둘 필요가 없나요?
2. **버전 업그레이드 설계.** 실행 중인 Toolbox에 Web Search 도구를 추가해야 하며, 이 Toolbox는 에이전트 다섯 개에서 사용 중입니다.
   생성 → 테스트 → 승격 순서를 설명하고, 에이전트 다섯 개를 모두
   재배포할 필요가 없는 이유를 설명하세요.
3. **인증 ID 선택.** OAuth 기반 MCP 도구를 호출하는 호스팅 에이전트가
   Toolbox를 사용하는 경우, 어떤 ID에 **Foundry 사용자** 역할이 필요한지와 그 이유를 나열하세요.
4. **보호 장치 배치.** 모델 수준 콘텐츠 필터와
   Toolbox 보호 장치의 차이를 설명하고, Toolbox 보호 장치가 특히 필요한 상황의 예를 하나 들어 보세요.

---

## 관련 항목: 스킬

Toolbox는 다음을 공유합니다. <strong>도구</strong> (에이전트가 호출할 수 있는 항목). 반면 <strong>스킬은</strong> 다음을 공유합니다. <strong>지침</strong> (에이전트가 따르는 지식의 버전 관리 패키지입니다). [14과](../lesson-14-memory-and-skills/README.md) (프리뷰) 에서는 두 가지를 비교하고 스킬을 만들고 버전 관리하는 방법을 보여 줍니다.

---

## 리소스

- [Foundry에서 Toolbox 만들기, 테스트 및 배포](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [도구 카탈로그 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 공급자 (도구)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [보호 장치 개요](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code에서 Foundry 시작하기 (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트에서 Microsoft Copilot 하네스 사용 (프리뷰)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio의 Microsoft Copilot 하네스 기반 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot의 선언적 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework와 Foundry Agent Service 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**이전:** [강의 5 — 프로덕션 호스팅 에이전트](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **다음:** [강의 7 — 다중 에이전트 및 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->