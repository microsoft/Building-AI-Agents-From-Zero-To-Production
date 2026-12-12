# 강의 7: 멀티 에이전트 오케스트레이션 및 에이전트 간 통신 (A2A)

작성: [강의 6](../lesson-6-toolbox/README.md) 에서는 관리되는 도구와 호스팅 에이전트를 만들 수 있습니다.
하지만 실제 시스템에서는 <strong>하나의</strong> 에이전트만 사용하는 경우가 드뭅니다. 규모를 확장하면 <strong>여러</strong> 에이전트를 조합하게 됩니다. 일부는 여러분이
소유하고, 일부는 다른 팀이 소유하며, 일부는 완전히 다른 조직에서 실행됩니다. 이번 강의에서는 에이전트가
함께 작동하는 방식 **을 다룹니다.**.

멀티 에이전트 설계의 한 형태는 이미
[강의 2의 `agent-orchestration.py`](../lesson-2-agent-development/README.md)에서 살펴봤습니다. 바로 <strong>핸드오프</strong>
패턴으로, 트리아지 에이전트가 전문가 에이전트에게 작업을 전달합니다 **단일 프로세스 내부에서**. 이번 강의에서는
한 단계 더 나아가 **에이전트 간 통신 (A2A)**, 을 살펴봅니다. 이는 독립적으로 실행되는 에이전트를 위한 개방형 프로토콜입니다
**네트워크 서비스** 로서 프로세스, 팀, 조직의 경계를 넘어 서로 호출합니다.

## 학습 목표

이번 강의를 마치면 다음을 할 수 있습니다:

- 다음의 차이를 설명합니다: **프로세스 내 오케스트레이션** (핸드오프/워크플로) 와
  **에이전트 간 통신 (A2A)** 의 차이를 설명하고 적절한 방식을 선택합니다.
- 다음과 같은 A2A 구성 요소를 설명합니다: **에이전트 카드**, <strong>기술</strong>, <strong>작업</strong>, 및 <strong>검색</strong>.
- **다음 방법을 사용해** Microsoft Agent Framework 에이전트를 A2A 서비스로 노출합니다 `A2AExecutor`.
- **다음 방법을 사용해** 원격 에이전트를 네트워크 피어로 사용합니다 `A2AAgent`.
- A2A에 엔터프라이즈 고려 사항을 적용합니다: **보안, ID, 거버넌스, 관찰 가능성 및 비용**.

---

## 사전 요구 사항

1. 완료한 [강의 2](../lesson-2-agent-development/README.md) (에이전트 개발 및 오케스트레이션).
2. 서버에는 <strong>서버</strong>, 다음이 필요합니다: **Microsoft Foundry** 프로젝트와 `gpt-5-codex` 배포, 그리고
   **Azure CLI** 인증 완료 상태. 로컬 클라이언트에는 Azure 자격 증명이 필요하지 않습니다. `az login`. 로컬 클라이언트에는 Azure 자격 증명이 필요하지 않습니다.
3. **Python 3.12+** 및 과정 종속성 설치 완료 (`python -m pip install -r requirements.txt`
   저장소 루트에서). `agent-framework-a2a` <strong>어댑터</strong> 는 시험판입니다. 이 샘플은 다음을 사용합니다:
   1.x A2A Python SDK의 `http-server` 추가 기능과 HTTP 제공을 위한 Uvicorn.
4. 루트에서 `FOUNDRY_PROJECT_ENDPOINT` 를 설정합니다 `.env`. 코딩 배포에 사용자 지정
   이름이 있다면 `FOUNDRY_CODING_MODEL` 을 해당 이름으로 설정합니다. 기본값은 `gpt-5-codex`.

---

## 1. 에이전트 간 협업 방식 두 가지

단일한 "멀티 에이전트" 패턴은 없습니다. 적절한 패턴은 여러분의 <strong>경계</strong>:

| 패턴 | 에이전트 실행 위치 | 연결 방식 | 사용 시기 |
|---------|------------------|------------------|----------|
| **핸드오프 / 워크플로** (강의 2) | 단일 프로세스, 단일 코드베이스 | 메모리 내 그래프 (`HandoffBuilder`, `WorkflowBuilder`) | 모든 에이전트를 소유하고 함께 배포합니다. |
| **에이전트 간 통신 (A2A)** (이번 강의) | 별도 서비스, 별도 수명 주기 | 개방형 **A2A 프로토콜** HTTP를 통해, 다음을 통해 검색 **에이전트 카드** | 에이전트가 서로 다른 팀이나/조직에 속해 있거나, 독립적으로 확장되거나, 서로 다른 프레임워크로 작성된 경우. |

핸드오프는 **애플리케이션 내부의 라우팅**. A2A는 다음과 같습니다: **에이전트를
독립 서비스로** 조합하는 것 — 함수 호출에서 마이크로서비스로 이동하는 것과 비슷한 에이전트 버전입니다.

여기서 구축하는 사용자 지정 멀티 에이전트 오케스트레이션과 네트워크 A2A 피어는 Foundry의
**호스팅 에이전트** 경로에 해당합니다. Microsoft 365 Copilot의 **사용자 지정 엔진 에이전트** 도 지원합니다
에이전트 간 시나리오.
Microsoft Copilot 하네스 **(미리 보기)** 는 Foundry에서 기본 제공 하위 에이전트에 작업을 위임할 수 있지만,
독립적으로 배포된 네트워크 A2A 피어와 같은 경계는 아닙니다.
Foundry의 [관리형 A2A 도구](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
는 원격 에이전트를 <strong>호출하는</strong> 별도의 방법입니다: `a2a` 프로토콜 1.0은 정식 출시되었으며,
`a2a_preview` 프로토콜 0.3은 아직 미리 보기입니다. 여기서는 직접 **서버와 클라이언트를 실행합니다**;
샘플에서는 어느 쪽도 배포하지 않습니다.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **이들은 함께 조합됩니다.** 다음을 사용해 구축한 오케스트레이터에는 `HandoffBuilder` 다음이 **원격 A2A 에이전트**
> 참여자로 포함될 수 있습니다. 즉, 어디에서든 실행되는 서비스로 프로세스 내 라우팅을 수행합니다.

---

## 2. A2A 구성 요소

A2A는 **개방형 프로토콜** (이며 Microsoft에 국한되지 않으므로)A2A 에이전트는 Microsoft
Agent Framework, LangGraph, 사용자 지정 코드 또는 다른 회사의 스택에서 사용할 수 있습니다. 중요한 개념은 네 가지입니다:

- **에이전트 카드** — 다음 위치에 게시되는 작은 JSON 문서입니다:
  `/.well-known/agent-card.json`. 이 문서에는 에이전트의 **이름, 설명, URL, 버전,
  기술 및 기능이 안내됩니다<strong>. 클라이언트는 이를 통해 원격 에이전트가 할 수 있는 일을 </strong>검색합니다** .
- <strong>기술</strong> — 에이전트가 할 수 있다고 선언한 작업 (`id`, `name`, `description`, `tags`,
  `examples`). 클라이언트 (와 모델은) 이를 바탕으로 에이전트를 호출할지 결정합니다.
- <strong>작업</strong> — 서비스는 메시지를 바로 반환하거나 요청을 다음과 같은 <strong>작업</strong> (으로 추적할 수 있습니다: 제출됨 →
  진행 중 → 완료됨/실패함). 이 서버는 작업을 메모리에 추적하며 에이전트의
  스트리밍된 텍스트를 <strong>아티팩트</strong>: 로 게시합니다. 클라이언트는 완료된 작업에서 이 출력을 읽습니다.
- <strong>검색</strong> — URL만 전달받은 클라이언트는 에이전트 카드를 가져와 에이전트 호출 방법을 파악합니다.

---

## 3. 에이전트를 A2A 서비스로 노출 — `a2a_server.py`

의 **구축/제공** 측에서는 코딩 도우미를 다음으로 래핑합니다: `A2AExecutor`.
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 에서는 두 가지 작업을 합니다. 먼저 에이전트 카드가
선언합니다 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: 클라이언트는
메시지를 보낼 위치와 인코딩 방법을 모두 알게 됩니다. 두 번째로 서버에 두 경로를 연결합니다:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

에이전트 코드는 **변경되지 않음** — `A2AExecutor` 으로, 기존 에이전트를 프로토콜에 맞게 조정합니다.
샘플의 `FoundryTextExecutor` 은 Responses 스트림의 한 가지 세부 사항을 유지합니다. 최종
텍스트 스냅샷 <strong>은</strong> 스트리밍 조각에 답변을 다시 덧붙이지 않고 이를 대체합니다.
에이전트 카드를 통해 에이전트를 **검색할 수 있으므로** 모든 A2A 클라이언트가 찾을 수 있습니다.

---

## 4. 원격 에이전트 사용 — `a2a_client.py`

의 <strong>사용</strong> 측에서는 URL을 통해 원격 에이전트에 연결하고 **URL로**, 에이전트 카드를 가져온 다음 로컬 에이전트와
똑같이 호출합니다. 다음을 참조하세요: [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

여기서 `url` 는 신뢰할 수 있는 서버의 기본 URL입니다. 다음만 전달하면 `url` 을 `A2AAgent` 구성하게 됩니다
게시된 카드를 가져오는 대신 최소한의 카드만 생성합니다.

이것이 바로 A2A의 핵심입니다. 호출자 입장에서 원격 에이전트는 다른 모든
`agent_framework` 에이전트와 똑같이 작동하므로 워크플로에 넣거나 핸드오프할 수 있습니다. 실행 위치가
다른 프로세스, 다른 컴퓨터이며 소유 팀도 다르더라도 마찬가지입니다.

### 처음부터 끝까지 실행

다음 명령을 **저장소 루트에서**, 실행하고 두 터미널 모두에서 과정 환경을 사용합니다.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

코딩 도우미의 응답이 A2A 프로토콜을 통해 도착하는 것을 볼 수 있습니다. 게시된 에이전트 카드를 보려면 브라우저에서
`http://localhost:9000/.well-known/agent-card.json` 를 엽니다.
포트 9000이 사용 중이면 다음을 모두 변경합니다: `A2A_PORT` 및 `A2A_SERVER_URL` 의 `.env`. `A2A_HOST`
는 루프백에 바인딩된 상태로 둡니다. 데모에는 **인증이 없습니다**. Ctrl+C를 눌러 서버를 중지합니다.

**Azure 없이 실행:** 을 실행합니다 `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
테스트는 사용 가능한 루프백 포트에서 서버를 시작하고, 에이전트 카드를 검색한 다음 실제
JSON-RPC 요청을 다음을 통해 전송합니다 `A2AAgent`. 모델 기반 에이전트만 결정론적 에이전트로 대체합니다.

---

## 5. 엔터프라이즈 고려 사항

에이전트를 네트워크 서비스로 전환하면 분산 시스템과 동일한 고려 사항이 생깁니다. 여기에
AI 관련 고려 사항도 추가됩니다:

- **ID 및 인증.** 에이전트 카드의 `security_schemes` 및 `security_requirements`
  **은 인증을**, 설명하지만 강제하지는 않습니다. 배포하기 전에 인증을 강제하고
  각 호출자의 작업 및 컨텍스트 ID를 승인합니다. 클라이언트는 다음을 사용해 자격 증명을 첨부할 수 있습니다:
  `auth_interceptor`. 네트워크 피어에는 HTTPS와 신뢰할 수 있는 에이전트 URL을 사용합니다.
- **거버넌스.** A2A를 다음과 결합합니다: [강의 6의 Toolbox](../lesson-6-toolbox/README.md): 원격
  에이전트를 **A2A 도구** 로 관리되는 도구 상자에 게시하면 RBAC, 자격 증명 주입,
  및 가드레일 정책을 중앙에서 적용할 수 있습니다.
- **관찰 가능성.** 이제 요청이 프로세스 경계를 넘으므로 호출 전반에 추적 정보를 전달합니다.
  사용 [Foundry 관찰 가능성 / OpenTelemetry](../lesson-3-agent-evals/README.md) 를 <strong>양쪽</strong> 모두에 설정합니다
  오케스트레이터와 각 원격 에이전트에서 설정하면 처음부터 끝까지 하나의 추적을 확인할 수 있습니다.
- **버전 관리.** 에이전트 카드에는 `version`이 있습니다
  . API와 같이 취급합니다. 변경 사항 추가는 안전하지만, 기술 계약을 변경하면 새 버전과 소비자를 위한 마이그레이션 기간이 필요합니다.
- **안정성.** 원격 에이전트는 서로 독립적으로 실패합니다. 시간 제한을 설정하고 (`A2AAgent(timeout=...)`) 또한
  부분 실패를 처리합니다. `InMemoryTaskStore` 는 재시작 시 작업을 잃습니다. 프로덕션 복제본에는
  소유권 확인 기능이 있는 공유 영구 저장소가 필요합니다.
- **비용.** 원격 에이전트는 모델을 한 번도 호출하지 않거나, 한 번 또는 여러 번 호출할 수 있습니다. 여러 에이전트로 분산하면 토큰
  비용이 증가할 수 있습니다. 다수에게 브로드캐스트하기보다는 <strong>하나의</strong> 적절한 에이전트로 라우팅하는 방식을 우선합니다.

피어를 즉시 호출하는 대신 일정이나 이벤트에 따라 나중에 실행해야 하는 에이전트는 다음을 참조하세요:
[강의 10: 루틴](../lesson-10-routines/README.md) (미리 보기).

---

## 실습

1. **두 번째 서비스 추가.** 을 복사해 `a2a_server.py` 노출합니다 **employee-search** 에이전트를 자체 에이전트 카드와 기술을 사용해 포트
   9001에서 실행합니다. 두 서비스를 모두 실행하고 클라이언트가 각각 호출하도록 합니다.
2. **원격 피어 오케스트레이션.** 간단한 `HandoffBuilder` (또는 일반 라우터) 를 만들어 참여자에
   두 개의 `A2AAgent`서비스를 가리키는 항목을 포함합니다. 쿼리를 적절한 서비스로 라우팅합니다.
3. **보안 적용.** 클라이언트에 `auth_interceptor` 를 추가하고 서버에서 전달자 토큰을 요구합니다.
   토큰이 없으면 무엇이 작동하지 않나요? 프로덕션에서는 토큰을 어디에 저장해야 하나요?
4. **핸드오프와 A2A 비교.** 짧은 문단 두 개를 작성합니다. 어떤 경우에 강의 2의 프로세스 내
   핸드오프를 유지하고, 어떤 경우에 A2A의 추가 복잡성을 감수할 만한가요? 각각 구체적인 예를 들어 보세요.

---

## 자료

- [자체 호스팅 A2A 에이전트 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [워크플로 기능 및 멀티 에이전트 오케스트레이션 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 프로토콜 사양](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service에서 A2A 엔드포인트에 연결](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트에서 Microsoft Copilot 하네스 사용 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio의 Microsoft Copilot 하네스 기반 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot용 선언형 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework와 Foundry Agent Service 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework를 사용해 원격 A2A 에이전트에 연결](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**이전:** [강의 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->