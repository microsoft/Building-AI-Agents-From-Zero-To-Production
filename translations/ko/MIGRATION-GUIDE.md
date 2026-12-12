# 마이그레이션 가이드 — Microsoft Foundry Agent Framework (2026년 7월)

이 가이드는 과정 샘플이 처음 작성될 당시 기준으로 삼았던 SDK 표면을
다음에서 사용되는 Microsoft Agent Framework 패키지에 대응시킵니다: **2026년 7월 마이그레이션**. 각 매핑과
아래 서명은 당시 설치된 패키지를 조사해 검증한 것입니다
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK 스냅샷이며, 최신 API 참조 문서가 아닙니다.** 루트 `requirements.txt` 은 이제 이 기록된 마이그레이션 당시보다 최신 버전의
> 패키지를 선택합니다. 과정 환경에서는 이 내용을 사용하고, 업데이트하기 전에
> 다음 문서를 참고하세요: [현재 Foundry 통합 참조 문서](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> 및 [모델 공급자 참조 문서](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK 호출을 업데이트하기 전에. 아래의 이전/이후 스니펫은 과거의 마이그레이션 예시입니다.

현재 과정을 위해서는 다음에 구성 요소 패키지를 설치하세요: [requirements.txt](../../requirements.txt).
특히 아래 표에 있는 예전 `client.get_toolbox()` 호출을 그대로 옮기지 마세요:
다음을 사용하세요: [실행 가능한 Toolbox 소비자](../../lesson-6-toolbox/toolbox_agent.py).
로컬 프레임워크 에이전트 대신 버전이 지정된 에이전트 리소스를 사용하려면 다음을 비교하세요:
[저장된 프롬프트 및 관리형 하네스 예시](./lesson-2-agent-development/saved-agents/README.md)
와 [호스팅 런타임](./lesson-4-agentdeployment/README.md).

> **중요한 이유:** 브랜드가 다음으로 변경되면서 **Microsoft Foundry**, 클라이언트 표면이 바뀌었습니다
> 다음에서 `agent_framework.azure` (기존 `AzureAI*` 클래스로) 다음으로 **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). 기존의 최상위 호스팅 도구 클래스는
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) 제거되었으며, 호스팅
> 도구는 이제 생성됩니다 <strong>클라이언트에서</strong> 다음 방법을 통해 `get_*_tool(...)` 팩터리 메서드.

---

## 1. 가져오기 및 클라이언트 매핑

| 이전 (과정 샘플) | 신규 (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → 반환값 `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (클라이언트 측 MCP) | 변경 없음 — 여전히 `from agent_framework import MCPStreamableHTTPTool` |

**자격 증명 매개변수 이름 변경:** 기존 클라이언트는 다음을 받았습니다: `async_credential=...`;
`FoundryChatClient` 은 다음을 받습니다: `credential=...`.

---

## 2. 검증된 서명

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## 3. 이전 / 이후 — 호스팅 MCP 도구를 사용하는 단일 에이전트

<strong>이전</strong> (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

<strong>이후</strong> (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## 4. 이전 / 이후 — 호스팅 파일 검색 (벡터 저장소)

<strong>이전</strong> (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

<strong>이후</strong>:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. 더 이상 사용되지 않는 비동기 패턴

<strong>이전</strong> (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` 은 더 이상 사용되지 않습니다. 호스팅 방식을 사용하는 것이 좋습니다: `client.get_mcp_tool(...)`
(수동 연결 없이), 또는 클라이언트 측 방식을 반드시 사용해야 한다면 `MCPStreamableHTTPTool`, 이를 다음으로 감싸세요:
다음 `asyncio.run(...)` 또는 다음 `async with` 컨텍스트에서.

---

## 6. 마이그레이션 당시의 고급 표면

| 기능 | 가져오기 |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **관측 가능성 / 평가** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **호스팅 에이전트 런타임** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **참고.** 위 스니펫은 2026년 7월 패키지를 대상으로 가져오기 및 서명을 검증했습니다.
> 엔드투엔드 실행에는 Microsoft Foundry 프로젝트와 배포된 채팅
> 모델, 그리고 (파일 검색용) 데이터가 채워진 벡터 저장소가 추가로 필요합니다.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->