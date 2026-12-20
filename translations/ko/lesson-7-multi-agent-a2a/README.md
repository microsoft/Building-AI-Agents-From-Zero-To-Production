# 레슨 7: 멀티 에이전트 오케스트레이션 및 에이전트 간 통신 (A2A)

작성자: [레슨 6](../lesson-6-toolbox/README.md) 에서는 거버넌스가 적용된 도구와 호스팅 에이전트를 만들 수 있습니다.
하지만 실제 시스템에서는 거의 <strong>하나의</strong> 에이전트만 사용하지 않습니다. 규모를 확장하면서 <strong>여러</strong> 에이전트를 구성하게 됩니다. 일부는 여러분이
소유하고, 일부는 다른 팀이 소유하며, 또 일부는 완전히 다른 조직에서 실행됩니다. 이 레슨에서는
에이전트들이 어떻게 **함께 작동하는지**.

이미 다음에서 멀티 에이전트 설계의 한 형태를 살펴봤습니다.
[레슨 2의 `agent-orchestration.py`](../lesson-2-agent-development/README.md): <strong>핸드오프</strong>
패턴에서는 트리아지 에이전트가 전문가 에이전트에게 작업을 전달합니다. **단일 프로세스 내부에서**. 이 레슨에서는
한 단계 더 나아가 **에이전트 간 (A2A)**, 독립적으로 실행되는 에이전트들을 위한 개방형 프로토콜인
**네트워크 서비스** 이며 프로세스, 팀, 조직의 경계를 넘어 서로를 호출합니다.

## 학습 목표

이 레슨을 마치면 다음을 할 수 있습니다.

- 다음의 차이를 설명합니다. **프로세스 내 오케스트레이션** (핸드오프/워크플로) 와
  **에이전트 간 (A2A)** 통신을 이해하고 적합한 방식을 선택합니다.
- A2A의 구성 요소를 설명합니다. **에이전트 카드**, <strong>기술</strong>, <strong>작업</strong>, 및 <strong>검색</strong>.
- <strong>공개</strong> Microsoft Agent Framework 에이전트를 A2A 서비스로 `A2AExecutor`.
- <strong>사용</strong> 원격 에이전트를 네트워크 피어로 `A2AAgent`.
- A2A에 엔터프라이즈 고려 사항을 적용합니다. **보안, ID, 거버넌스, 관측 가능성 및 비용**.

---

## 사전 요구 사항

1. 완료한 [레슨 2](../lesson-2-agent-development/README.md) (에이전트 개발 및 오케스트레이션).
2. 서버에는 <strong>서버</strong>, 다음이 필요합니다. **Microsoft Foundry** 프로젝트와 `gpt-5-codex` 배포가 필요하며,
   **Azure CLI** 에 인증되어 있어야 합니다. `az login`. 로컬 클라이언트에는 Azure 자격 증명이 필요하지 않습니다.
3. **Python 3.12+** 과정 의존성이 설치되어 있어야 합니다. (`python -m pip install -r requirements.txt`
   리포지토리 루트에서). `agent-framework-a2a` <strong>어댑터</strong> 는 프리릴리스 버전입니다. 이 샘플은
   1.x A2A Python SDK와 해당 `http-server` 추가 기능 및 HTTP 제공용 Uvicorn을 사용합니다.
4. 루트에서 `FOUNDRY_PROJECT_ENDPOINT` 를 설정합니다. `.env`. 코딩 배포에 사용자 지정
   이름이 있다면 `FOUNDRY_CODING_MODEL` 에 해당 이름을 설정합니다. 기본값은 `gpt-5-codex`.

---

## 1. 에이전트가 협업하는 두 가지 방식

단 하나의 '멀티 에이전트' 패턴만 있는 것은 아닙니다. 적합한 패턴은 여러분의 <strong>경계에</strong>:

| 패턴 | 에이전트 실행 위치 | 연결 방식 | 사용 시점 |
|---------|------------------|------------------|----------|
| **핸드오프 / 워크플로** (레슨 2) | 하나의 프로세스, 하나의 코드베이스 | 메모리 내 그래프 (`HandoffBuilder`, `WorkflowBuilder`) | 모든 에이전트를 직접 소유하고 함께 배포하는 경우 |
| **에이전트 간 (A2A)** (이 레슨) | 별도의 서비스, 별도의 수명 주기 | 개방형 **A2A 프로토콜** HTTP를 통한 통신, 다음을 이용한 검색 **에이전트 카드** | 에이전트의 소유 팀이 서로 다르거나/조직이 다르고, 독립적으로 확장되거나, 서로 다른 프레임워크로 작성된 경우 |

핸드오프는 애플리케이션 내부의 **라우팅에 관한 것입니다.**. A2A는 에이전트를 **독립적인 서비스로
구성하는 방식입니다.** 즉, 함수 호출에서 마이크로서비스로 이동하는 것에 대응하는 에이전트의 방식입니다.

여기서 구축하는 사용자 지정 멀티 에이전트 오케스트레이션 및 네트워크 A2A 피어는 Foundry의
**호스팅 에이전트** 경로에 해당합니다. Microsoft 365 Copilot의 **사용자 지정 엔진 에이전트도** 다음을 지원합니다.
에이전트 간 시나리오
Microsoft Copilot 하네스의 **(미리 보기)** 기능은 Foundry에서 기본 제공 하위 에이전트에 작업을 위임할 수 있지만,
이는 독립적으로 배포된 네트워크 A2A 피어와 같은 경계를 의미하지는 않습니다.
Foundry의 [관리형 A2A 도구](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
는 원격 에이전트를 <strong>호출하는</strong> 별도의 방법입니다. `a2a` 프로토콜 1.0용은 일반 공급 상태이며,
`a2a_preview` 프로토콜 0.3용은 여전히 미리 보기 상태입니다. 여기서는 **서버와 클라이언트를 직접 실행합니다.**;
샘플에서는 둘 다 배포하지 않습니다.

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

> **이들은 함께 구성됩니다..** 다음을 사용해 구축한 오케스트레이터에는 `HandoffBuilder` 포함할 수 있습니다. **원격 A2A 에이전트를**
> 참여자로 포함할 수 있으며, 서비스 자체는 어디서든 실행되면서 프로세스 내 라우팅에 참여합니다.

---

## 2. A2A의 구성 요소

A2A는 **개방형 프로토콜이며** (Microsoft 전용이 아닙니다.)따라서 A2A 에이전트는 Microsoft
Agent Framework, LangGraph, 사용자 지정 코드 또는 다른 회사의 스택에서 사용할 수 있습니다. 중요한 개념은 네 가지입니다.

- **에이전트 카드** — 다음 위치에 게시되는 작은 JSON 문서로,
  `/.well-known/agent-card.json`에이전트의 정보를 알립니다. **이름, 설명, URL, 버전,
  기술 및 기능을 포함합니다.<strong>. 이를 통해 클라이언트는 원격 에이전트가 무엇을 할 수 있는지 </strong>검색해** 확인합니다.
- <strong>기술</strong> — 에이전트가 할 수 있다고 선언한 작업입니다. (`id`, `name`, `description`, `tags`,
  `examples`)클라이언트 (와 모델은) 이를 바탕으로 해당 에이전트를 호출할지 결정합니다.
- <strong>작업</strong> — 서비스는 메시지를 바로 반환하거나 요청을 다음과 같은 <strong>작업으로</strong> (접수됨 →
  진행 중 → 완료/실패)상태로 추적할 수 있습니다. 이 서버는 작업을 메모리에 추적하고 에이전트의
  스트리밍 텍스트를 <strong>아티팩트로</strong>: 게시합니다. 아티팩트는 클라이언트가 완료된 작업에서 읽는 출력입니다.
- <strong>검색</strong> — URL만 제공받은 클라이언트는 에이전트 카드를 가져와 에이전트 호출 방법을 파악합니다.

---

## 3. 에이전트를 A2A 서비스로 공개하기 — `a2a_server.py`

다음 **빌드/및 제공** 측에서는 코딩 도우미를 `A2AExecutor`로 감쌉니다.
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 는 두 가지를 수행합니다. 먼저 에이전트 카드에서
선언하는 것은 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`입니다. 클라이언트는
메시지를 보낼 위치와 메시지를 인코딩하는 방법을 모두 파악합니다. 둘째, 서버는 두 개의 경로를 등록합니다.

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

에이전트 코드는 **변경되지 않습니다.** — `A2AExecutor` 는 기존 에이전트를 프로토콜에 맞게 조정합니다.
샘플의 `FoundryTextExecutor` 은 Responses 스트림의 한 가지 세부 사항을 보존합니다. 최종
텍스트 스냅샷이 **대체합니다.** 스트리밍된 조각에 답변을 다시 덧붙이지 않습니다.
에이전트 카드는 에이전트를 **검색 가능하게 만들어** 모든 A2A 클라이언트가 찾을 수 있도록 합니다.

---

## 4. 원격 에이전트 사용하기 — `a2a_client.py`

다음 <strong>사용</strong> 측은 원격 에이전트에 연결합니다. **URL을 통해**, 에이전트 카드를 가져온 다음 로컬 에이전트와
똑같이 호출합니다. 다음을 참조하세요. [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

여기에 `url` 신뢰할 수 있는 서버의 기본 URL이 있습니다. 이것만 `url` 에 전달하면 `A2AAgent` 다음을 구성하게 됩니다.
게시된 카드를 가져오는 대신 최소한의 카드를 구성합니다.

이것이 바로 A2A의 핵심입니다. 호출자 입장에서 원격 에이전트는 다른
`agent_framework` 에이전트와 똑같이 작동하므로 워크플로에 넣거나 작업을 넘길 수 있습니다. 다만 원격 에이전트는
다른 프로세스와 다른 컴퓨터에서 실행되며 다른 팀이 소유합니다.

### 처음부터 끝까지 실행하기

다음 명령을 **리포지토리 루트에서**, 실행하고, 두 터미널 모두에서 과정 환경을 사용합니다.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

코딩 도우미의 응답이 A2A 프로토콜을 통해 도착하는 것을 확인할 수 있습니다. 브라우저에서
`http://localhost:9000/.well-known/agent-card.json` 를 열면 게시된 에이전트 카드를 볼 수 있습니다.
포트 9000이 사용 중이면 두 `A2A_PORT` 항목과 `A2A_SERVER_URL` 항목을 `.env`에서 변경합니다. 다음을 유지하세요. `A2A_HOST`
루프백으로 설정하세요. 데모에는 **인증이 없습니다.**. Ctrl+C를 눌러 서버를 중지합니다.

**Azure 없이 실행하려면:** 를 실행합니다. `python -m unittest discover -s tests -p test_toolbox_a2a.py`A2A
테스트는 사용 가능한 루프백 포트에서 서버를 시작하고, 에이전트 카드를 검색한 다음 실제
JSON-RPC 요청을 `A2AAgent`통해 전송합니다. 모델 기반 에이전트만 결정적 에이전트로 대체됩니다.

---

## 5. 엔터프라이즈 고려 사항

에이전트를 네트워크 서비스로 전환하면 모든 분산 시스템에서와 같은 고려 사항이 생깁니다.
여기에 AI 특유의 고려 사항도 몇 가지 더해집니다.

- **ID 및 인증.** 에이전트 카드의 `security_schemes` 및 `security_requirements`
  **항목은 인증을 설명하지만**, 이를 강제하지는 않습니다. 배포 전에 인증을 강제하고
  각 호출자의 작업 및 컨텍스트 ID에 대한 권한을 확인합니다. 클라이언트는 다음을 사용해 자격 증명을 첨부할 수 있습니다.
  `auth_interceptor`네트워크 피어에는 HTTPS와 신뢰할 수 있는 에이전트 URL을 사용하세요.
- **거버넌스.** A2A를 다음과 결합합니다. [레슨 6의 Toolbox](../lesson-6-toolbox/README.md): 원격
  에이전트를 **A2A 도구로** 거버넌스가 적용되는 도구 상자에 게시하면 RBAC, 자격 증명 주입,
  및 보호 정책을 중앙에서 적용할 수 있습니다.
- **관측 가능성.** 이제 요청이 프로세스 경계를 넘으므로 호출 전반에 걸쳐 추적 정보를 전달해야 합니다.
  활성화하세요. [Foundry 관측 가능성 / OpenTelemetry를](../lesson-3-agent-evals/README.md) 다음에서 <strong>모두</strong> 오케스트레이터와
  각 원격 에이전트에 적용해 종단 간 추적 하나를 확인할 수 있게 합니다.
- **버전 관리.** 에이전트 카드에는 `version`가 있습니다. API처럼 취급하세요. 하위 호환되는 변경은 안전하지만,
  기술의 계약을 깨는 변경에는 새 버전과 소비자를 위한 마이그레이션 기간이 필요합니다.
- **안정성.** 원격 에이전트는 서로 독립적으로 실패합니다. 시간 제한을 설정하고 (`A2AAgent(timeout=...)`) 다음을
  부분적인 실패를 처리하세요. `InMemoryTaskStore` 는 재시작 시 작업이 사라집니다. 프로덕션 복제본에는
  소유권 확인 기능이 있는 공유 영구 저장소가 필요합니다.
- **비용.** 원격 에이전트는 모델을 한 번도 호출하지 않거나, 한 번 또는 여러 번 호출할 수 있습니다. 호출을 여러 곳으로 분산하면 토큰
  비용이 늘어날 수 있으므로 여러 에이전트에 브로드캐스트하기보다 적합한 <strong>하나의</strong> 에이전트로 라우팅하는 편이 좋습니다.

피어를 즉시 호출하는 대신 일정이나 이벤트에 따라 나중에 실행할 에이전트가 필요하다면 다음을 참조하세요.
[레슨 10: 루틴](../lesson-10-routines/README.md) (미리 보기).

---

## 실습 과제

1. **두 번째 서비스 추가.** 를 복사해 `a2a_server.py` 직원 검색 <strong>에이전트를</strong> 포트
   9001에서 자체 에이전트 카드와 기술을 갖춘 서비스로 공개합니다. 두 서비스를 모두 실행하고 클라이언트가 각각 호출하도록 합니다.
2. **원격 피어 오케스트레이션.** 간단한 `HandoffBuilder` (또는 일반 라우터를) 만들고, 참여자에
   두 개의 `A2AAgent`를 포함해 두 서비스에 연결합니다. 쿼리를 적절한 서비스로 라우팅합니다.
3. **보안 적용.** 클라이언트에 `auth_interceptor` 를 추가하고 서버에서 전달자 토큰을 요구합니다.
   토큰이 없으면 무엇이 실패할까요? 프로덕션에서는 토큰을 어디에 저장해야 할까요?
4. **핸드오프와 A2A 비교.** 다음과 같은 경우를 각각 설명하는 짧은 문단 두 개를 작성합니다. 레슨 2의 프로세스 내
   핸드오프를 언제 유지해야 하며, A2A의 추가적인 복잡성이 정당화되는 경우는 언제인가요? 각각 구체적인 예를 들어 보세요.

---

## 리소스

- [A2A 에이전트 자체 호스팅 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [워크플로 기능 및 멀티 에이전트 오케스트레이션 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 프로토콜 사양](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service에서 A2A 엔드포인트에 연결](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot 하네스에서 프롬프트 에이전트 사용 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio의 Microsoft Copilot 하네스 기반 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot의 선언형 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework와 Foundry Agent Service 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework를 사용하여 원격 A2A 에이전트에 연결](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**이전:** [레슨 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->