# 레슨 7: 멀티 에이전트 오케스트레이션 및 에이전트 간 통신 (A2A)

레슨 6을 통해 [레슨 6](../lesson-6-toolbox/README.md) 거버넌스가 적용된 도구와 호스팅 에이전트를 구축할 수 있습니다.
하지만 실제 시스템에서는 <strong>하나의</strong> 에이전트만 사용하는 경우가 드뭅니다. 규모가 커지면 <strong>여러</strong> 에이전트를 조합하게 됩니다. 그중 일부는 직접
소유하고, 일부는 다른 팀이 소유하며, 일부는 다른 조직에서 운영합니다. 이 레슨에서는
에이전트가 어떻게 **함께 작동하는지**.

앞서
[레슨 2의 `agent-orchestration.py`](../lesson-2-agent-development/README.md)에서 다룬 <strong>핸드오프</strong>
패턴을 통해 멀티 에이전트 설계의 한 가지 유형을 살펴봤습니다. 이 패턴에서는 분류 에이전트가 전문 에이전트에게 요청을 전달합니다. **단일 프로세스 내에서**. 이 레슨에서는 한 단계
더 나아가 **에이전트 간 통신 (A2A)**, 독립적으로 실행되는 에이전트를 위한 개방형 프로토콜인
**네트워크 서비스** 와 프로세스, 팀, 조직의 경계를 넘어 서로 호출하는 방법을 알아봅니다.

## 학습 목표

이 레슨을 마치면 다음을 할 수 있습니다.

- 다음의 차이점을 설명합니다. **프로세스 내 오케스트레이션** (핸드오프/워크플로) 및
  **에이전트 간 통신 (A2A)** 통신을 이해하고 적절한 방식을 선택합니다.
- A2A의 구성 요소를 설명합니다. **에이전트 카드**, <strong>기술</strong>, <strong>작업</strong>, 및 <strong>검색</strong>.
- **다음과 같이 노출합니다.** Microsoft Agent Framework 에이전트를 A2A 서비스로 `A2AExecutor`.
- **다음과 같이 사용합니다.** 원격 에이전트를 네트워크 피어로 `A2AAgent`.
- A2A에 엔터프라이즈 고려 사항을 적용합니다. **보안, ID, 거버넌스, 관측 가능성 및 비용**.

---

## 사전 요구 사항

1. 완료한 [레슨 2](../lesson-2-agent-development/README.md) (에이전트 개발 및 오케스트레이션).
2. 현재 모델 배포가 있는 **Microsoft Foundry** 프로젝트 (예를 들어 `gpt-5.1`그리고
   `gpt-5-codex` 코딩 예제용)사용 중단된 GPT-4o는 피하세요 / GPT-4.1.
3. **Azure CLI** 인증 완료: `az login`.
4. **Python 3.12+** 과정 종속 항목 설치 완료 (`pip install -r ../requirements.txt`).
   레슨 7에서는 미리 보기 `agent-framework-a2a`, `a2a-sdk`및 `uvicorn` 패키지를 추가합니다.
5. `FOUNDRY_PROJECT_ENDPOINT` 그리고 `FOUNDRY_MODEL` 다음 위치에 설정합니다. `.env` (과정 README를 참조하세요).

---

## 에이전트가 함께 작동하는 두 가지 방식

하나의 '멀티 에이전트' 패턴만 있는 것은 아닙니다. 다음과 같이 <strong>경계에</strong>:

| 패턴 | 에이전트 실행 위치 | 연결 방식 | 사용 시점 |
|---------|------------------|------------------|----------|
| **핸드오프 / 워크플로** (레슨 2) | 단일 프로세스, 단일 코드베이스 | 메모리 내 그래프 (`HandoffBuilder`, `WorkflowBuilder`) | 모든 에이전트를 직접 소유하고 함께 배포하는 경우. |
| **에이전트 간 통신 (A2A)** (이번 레슨) | 별도의 서비스, 별도의 수명 주기 | 개방형 **A2A 프로토콜** HTTP를 통한 통신, 다음을 통한 검색 **에이전트 카드** | 에이전트를 서로 다른 팀이 소유하거나/조직이 독립적으로 확장하거나 서로 다른 프레임워크로 작성한 경우. |

핸드오프는 **애플리케이션 내부의 라우팅에 관한 것이고**. A2A는 **에이전트를 다음과 같이
독립 서비스로** 조합하는 방식입니다. 즉, 에이전트에서 함수 호출을 마이크로서비스로 전환하는 것과 같습니다.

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

> **함께 조합할 수 있습니다.** 다음으로 구축한 오케스트레이터는 `HandoffBuilder` 다음을 포함할 수 있습니다. **원격 A2A 에이전트를**
> 참여자로 사용할 수 있습니다. 프로세스 내부 라우팅과 어디서든 실행되는 서비스를 함께 이용하는 방식입니다.

---

## 2. A2A의 구성 요소

A2A는 **개방형 프로토콜이며** (Microsoft 전용이 아니므로)A2A 에이전트는 Microsoft
Agent Framework, LangGraph, 사용자 지정 코드 또는 다른 회사의 기술 스택에서 사용할 수 있습니다. 중요한 개념은 네 가지입니다.

- **에이전트 카드** — 에이전트의
  `/.well-known/agent-card.json`에 게시되는 간단한 JSON 문서로, 에이전트의 **이름, 설명, URL, 버전,
  기술 및 기능을 알립니다<strong>. 이를 통해 클라이언트는 </strong>원격 에이전트가 무엇을 할 수 있는지** 검색합니다.
- <strong>기술</strong> — 에이전트가 할 수 있다고 선언한 작업입니다 (`id`, `name`, `description`, `tags`,
  `examples`). 클라이언트 (와 모델은) 이를 바탕으로 해당 에이전트를 호출할지 결정합니다.
- <strong>작업</strong> — A2A 에이전트 호출은 <strong>작업이며</strong> 다음과 같은 수명 주기를 가집니다. (제출됨 → 작업 중 →
  완료됨/실패함). 서버는 작업을 다음에 추적합니다. **작업 저장소**; 스트리밍 업데이트도 지원됩니다.
- <strong>검색</strong> — URL만 제공받은 클라이언트는 에이전트 카드를 가져와 에이전트 호출 방법을 파악합니다.

---

## 3. 에이전트를 A2A 서비스로 노출 — `a2a_server.py`

다음 **빌드/서빙** 측에서는 Microsoft Agent Framework 에이전트를 `A2AExecutor` 로 감싸고
A2A HTTP 애플리케이션에 마운트합니다. 자세한 내용은 [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py)을 참조하세요. 핵심 연결 코드는 다음과 같습니다.

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

에이전트 코드가 <strong>변경되지</strong> — `A2AExecutor` 않았다는 점에 주목하세요. 어댑터가 기존 에이전트를 프로토콜에 맞게 연결합니다.
에이전트 카드를 통해 에이전트를 **검색할 수 있으므로** 모든 A2A 클라이언트에서 찾을 수 있습니다.

---

## 4. 원격 에이전트 사용 — `a2a_client.py`

다음 <strong>사용</strong> 측에서는 원격 에이전트에 연결하고 **URL을 통해**, 에이전트 카드를 가져온 뒤 호출합니다.
마치 로컬 에이전트처럼 사용합니다. 자세한 내용은 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

이것이 A2A의 핵심입니다. 호출자 입장에서 원격
`agent_framework` 에이전트는 다른 어떤 에이전트와도 똑같이 동작하므로 워크플로에 추가하거나 해당 에이전트에 핸드오프할 수 있습니다. 실행 위치는
다른 프로세스나 다른 컴퓨터일 수 있고, 다른 팀이 소유할 수도 있습니다.

### 처음부터 끝까지 실행

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

코딩 도우미의 응답이 A2A 프로토콜을 통해 도착하는 것을 확인할 수 있습니다. 다음을 여세요.
`http://localhost:9000/.well-known/agent-card.json` 브라우저에서 게시된 에이전트 카드를 확인합니다.

---

## 5. 엔터프라이즈 고려 사항

에이전트를 네트워크 서비스로 전환하면 분산 시스템과 동일한 고려 사항이 생깁니다.
여기에 AI 관련 고려 사항도 몇 가지 더해집니다.

- **ID 및 인증.** A2A 에이전트를 인증 없이 노출하지 마세요. 에이전트 카드에는
  `security` / `security_schemes`가 포함되며, `A2AAgent` 은 다음을 지원합니다. `auth_interceptor` 따라서 호출자는
  자격 증명을 첨부합니다. (OAuth 전달자 토큰, API 키). Entra ID를 사용하고 / 프로덕션 환경의 서비스 간 인증에는 관리형 ID를
  사용하세요. 서비스는 게이트웨이 뒤에 두세요.
- **거버넌스.** A2A를 다음과 결합하세요. [레슨 6의 Toolbox](../lesson-6-toolbox/README.md): 원격
  에이전트를 다음과 같이 게시할 수 있습니다. **A2A 도구** 로 거버넌스가 적용된 도구 상자 안에 배치하면 RBAC, 자격 증명 주입
  및 가드레일 정책을 중앙에서 적용할 수 있습니다.
- **관측 가능성.** 이제 요청이 프로세스 경계를 넘으므로 호출 전반에 추적 정보를 전달하세요.
  활성화하세요. [Foundry 관측 가능성 / OpenTelemetry](../lesson-3-agent-evals/README.md) 를 <strong>모두</strong> 에
  오케스트레이터와 각 원격 에이전트에서 활성화하면 종단 간 추적을 하나로 확인할 수 있습니다.
- **버전 관리.** 에이전트 카드에는 `version`이 있습니다. API처럼 관리하세요. 하위 호환되는 변경은 안전하지만,
  기술의 계약을 손상시키는 변경에는 새 버전과 소비자를 위한 마이그레이션 기간이 필요합니다.
- **안정성.** 원격 에이전트는 서로 독립적으로 실패합니다. 시간 제한을 설정하고 (`A2AAgent(timeout=...)`)부분적인 실패를 처리하며
  느린 피어 하나가 전체 오케스트레이션을 막지 않도록 하세요.
- **비용.** 모든 원격 에이전트 호출은 별도의 모델 호출입니다. 여러 에이전트에 병렬 요청을 보내면 토큰 비용이 증가하므로
  예산을 확보하고 여러 에이전트에 모두 요청을 보내기보다 **가장 적합한 에이전트 하나로** 라우팅하는 방식을 우선하세요.

---

## 실습 과제

1. **두 번째 서비스 추가.** 복사하여 `a2a_server.py` 다음을 노출합니다. **employee-search** 에이전트를 포트
   9001에서 자체 에이전트 카드 및 기술과 함께 실행하세요. 두 서비스를 모두 실행하고 클라이언트가 각 서비스에 호출하도록 하세요.
2. **원격 피어 오케스트레이션.** 간단한 `HandoffBuilder` (또는 일반 라우터를) 구축하고 참여자로
   두 개의 `A2AAgent`를 포함하세요. 두 서비스에 연결한 뒤 질의를 적절한 서비스로 라우팅합니다.
3. **보안 설정.** 다음을 `auth_interceptor` 클라이언트에 추가하고 서버에서 전달자 토큰을 요구하세요.
   토큰이 없으면 무엇이 실패하나요? 프로덕션 환경에서는 토큰을 어디에 저장해야 하나요?
4. **핸드오프와 A2A 비교.** 두 개의 짧은 단락을 작성하세요. 어떤 경우에 레슨 2의 프로세스 내
   핸드오프를 유지하고, 어떤 경우에 A2A의 추가 복잡성을 감수할 만한가요? 각각 구체적인 예를 들어 보세요.

---

## 자료

- [에이전트 간 통신 (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [멀티 에이전트 오케스트레이션 — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [A2A 프로토콜 사양](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service — 멀티 에이전트 패턴](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**이전:** [레슨 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->