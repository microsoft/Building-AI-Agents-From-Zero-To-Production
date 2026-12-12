# 강의 3: Microsoft Foundry를 사용한 에이전트 평가

《 **"AI 에이전트를 처음부터 프로덕션까지 구축하기"** 》 과정의 세 번째 강의에 오신 것을 환영합니다!

강의 [2](../lesson-2-agent-development/README.md) 에서 에이전트를 만들었습니다. 이번 강의에서는
훨씬 더 어려운 질문에 답하는 방법을 알아봅니다. **에이전트가 제대로 작동하는가?** 실행되는 에이전트를 배포하는 일은
쉽지만, 요청을 올바르게 전달하고 데이터에 근거한 답변을 유지하며
도구를 제대로 사용하는지 아는 것이 데모와 프로덕션 시스템을 가릅니다.

이번 강의에서는 다음 내용을 다룹니다.

- 에이전트 평가가 중요한 이유와 기존 테스트와의 차이
- 다음의 차이 **관측 가능성**, **스모크 테스트**, 및 <strong>평가</strong>
- 측정할 멀티 에이전트 워크플로
- 기본 제공되는 **Microsoft Foundry 평가기** (관련성, 근거성, 도구 호출 정확도, 도구 출력 활용도)
- 의 평가 파이프라인을 단계별로 살펴보기 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 실행 방법과 결과 읽는 법

---

## 에이전트를 평가해야 하는 이유

기존 단위 테스트는 다음을 검증합니다. `add(2, 2) == 4`. 에이전트는 그런 식으로 작동하지 않습니다. 동일한
프롬프트도 실행할 때마다 표현이 달라질 수 있고, 도구 호출 순서도 달라질 수 있으며,
‘정답’은 참이나 거짓이라기보다 정도의 문제인 경우가 많습니다. 정확히 일치하는 문자열을 검증할 수 없습니다.

대신 에이전트를 다음과 같은 **품질 차원** 에서 모델 기반 *평가기를 사용해 평가합니다* ((이를
‘LLM을 심판으로 사용하기’라고도 부릅니다)) 그리고 도구 사용을 결정론적으로 검사합니다. 이를 통해 다음과 같은 사항을 알 수 있습니다.

- 답변이 실제로 질문에 응답했는가? (<strong>관련성</strong>)
- 답변이 검색된 데이터로 뒷받침되는가, 아니면 에이전트가 환각을 일으켰는가? (<strong>근거성</strong>)
- 에이전트가 올바른 인수로 적절한 도구를 호출했는가? (**도구 호출 정확도**)
- 에이전트가 도구에서 반환된 내용을 실제로 활용했는가? (**도구 출력 활용도**)

### 서로 보완하는 세 가지 품질 계층

이들은 서로 경쟁하는 기법이 아닙니다. 프로덕션 에이전트는 세 가지를 모두 사용합니다.

| 계층 | 답하는 질문 | 비용 | 실행 시점 | 다루는 강의 |
|-------|--------------------|------|--------------|------------|
| **관측 가능성 / 추적** | *에이전트가 단계별로 무엇을 했는가?* | 원격 분석 데이터 수집 및 보존에 비용이 발생할 수 있음 | 설정 후 프로덕션 환경에서 지속적으로 | 이번 강의 |
| **스모크 테스트** | *에이전트에 접속할 수 있고 기본 프롬프트를 따르는가?* | 한 번 이상의 실시간 모델 호출 | 이 과정에서는 배포 후 수동으로 | [강의 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>평가</strong> | *응답의 <strong>품질이</strong> 어느 정도인가?* | 느리고 모델 사용량에 따라 비용 발생 | 필요 시 / 야간 / 출시 전 | 이번 강의 |

스모크 테스트는 ‘고장 났는가?’에 답하고, 평가는 ‘잘 작동하는가?’에 답합니다. 둘 다 필요합니다.

---

## 사전 준비 사항

1. 완료한 [강의 2의](../lesson-2-agent-development/README.md) (에이전트와 벡터 저장소).
2. 다음 항목을 준비합니다. **Microsoft Foundry** 프로젝트, **Foundry 사용자** 역할, 심판용 채팅 배포. 다음을 확인하세요. [클라우드 평가 사전 준비 사항](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI에** 인증하고, `az login`.
4. **Python 3.12+** 및 강의 2의 가상 환경을 활성화합니다. 저장소 루트에서 다음을 실행하세요.

   ```bash
   python -m pip install -r requirements.txt
   ```

5. 저장소 루트의 기존 설정을 재사용합니다. `.env`:

   | 변수 | 용도 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry 프로젝트 엔드포인트 (`https://<account>.services.ai.azure.com/api/projects/<project>`). 에이전트의 `FoundryChatClient` <strong>및</strong> 평가 헬퍼에서 읽습니다. |
   | `FOUNDRY_MODEL` | 에이전트가 <strong>실행되는</strong> 모델 배포 (예: `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | 코딩 요청용 배포 (기본값으로 사용 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 강의 2에서 만든 직원 디렉터리 벡터 저장소 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 평가기가 사용하는 **모델 배포** (기본값은 `FOUNDRY_MODEL`이며, 그다음 `gpt-5.1`) |

> 평가기도 모델을 사용하므로, `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 심판에 사용할 배포를 지정합니다. 에이전트가 사용하는 모델과
> 같을 필요는 없습니다.

---

## 평가할 워크플로

무언가를 평가하려면 먼저 실행해야 합니다. 이번 강의에서는 다음을 재사용합니다. **개발자 온보딩**
멀티 에이전트 워크플로. 여기서는 <strong>분류</strong> 코디네이터가 세 명의 전문가에게 작업을 넘깁니다.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

이 워크플로는 Microsoft Agent Framework의 <strong>핸드오프</strong> 오케스트레이션으로 구축되었습니다. 평가의 핵심
개념은 **모든 에이전트 턴이 서버 측에 저장되고** 다음으로 식별된다는 것입니다.
`response_id`. 이 ID를 평가 서비스에 전달합니다.

---

## 평가 파이프라인 단계별 살펴보기

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 는 6단계 파이프라인을 구현합니다. 각 단계에서 무엇을 하는지
그리고 그 이유를 살펴보겠습니다.

### 1단계 — 워크플로를 실행하고 응답 ID 추적하기

이 샘플은 각 에이전트의 기본 옵션에 `store=True` 을 전달하고 `workflow.run(query, stream=True)`을 실행합니다. 각 에이전트의 경우 고유한 `AgentResponseUpdate.response_id`을 기록합니다. 응답 ID는 전체 대화가 아니라 저장된 모델 응답 하나를 식별합니다. 저장된 응답은 평가에 사용할 원본
자료입니다. 즉, <em>실제</em> 프로덕션 환경을 반영한 응답을 평가하며, 다시 생성한
응답을 평가하는 것이 아닙니다.

### 2단계 — 수집한 내용 요약하기

간단한 요약을 출력해 에이전트별로 생성된 응답 수를 확인할 수 있습니다. 이를 통해 워크플로에서
평가하려는 에이전트가 실제로 실행되었는지 확인합니다.

### 3단계 — 최종 응답 가져오기

각 에이전트의 마지막 `response_id` 은 프로젝트의 OpenAI 호환
클라이언트를 통해 가져옵니다. (`project_client.get_openai_client().responses.retrieve(...)`) 이를 통해 평가 대상이 될
텍스트를 미리 볼 수 있습니다.

### 4단계 — 평가 만들기

평가는 기본 제공 Foundry 평가기 네 개를 **사용해 생성됩니다.**:

| 평가기 | `evaluator_name` | 측정 항목 |
|-----------|------------------|------------------|
| 관련성 | `builtin.relevance` | 응답이 사용자의 요청에 답하는가? |
| 근거성 | `builtin.groundedness` | 응답이 검색된/도구 데이터로 뒷받침되는가 (아니면 환각인가?)? |
| 도구 호출 정확도 | `builtin.tool_call_accuracy` | 올바른 인수로 적절한 도구를 호출했는가? |
| 도구 출력 활용도 | `builtin.tool_output_utilization` | 에이전트가 답변에 도구 결과를 실제로 활용했는가? |

각 평가기는 다음에 지정된 배포로 초기화됩니다. `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **이 네 가지를 사용하는 이유?** 관련성과 근거성은 *답변 품질*; 을 측정하고, 두 가지 도구
> 평가기는 *에이전트 동작* 을 측정합니다. 이는 기존 NLP 지표가 전혀 포착하지 못하는 부분입니다. 따라서
> 도구를 사용하며 여러 에이전트로 구성된 시스템에서는 도구 지표에서 실제 회귀 문제가 발견되는 경우가 많습니다.

### 5단계 — 평가 실행하기

수집한 `response_id`은 `evals.runs.create(...)` 을 데이터 원본으로 전달됩니다. 그러면
서비스가 저장된 각 응답을 모든 평가기에 통과시켜 다시 평가합니다.

### 6단계 — 모니터링하고 결과 읽기

완료되면 샘플은 결과 개수를 출력하고
**`report_url`** 을 표시합니다. 이는 Foundry 포털의 상세 링크로, 지표별 점수,
통과/및 실패 횟수, 개별 평가 응답을 확인할 수 있습니다. 실행에 실패하거나 취소되면 오류가 발생합니다. 샘플은 15분 후 폴링을 중지하지만, 클라우드 실행을 <strong>취소하지는</strong> 않습니다. 출력된 ID를 사용해 포털에서 확인하세요.

---

## 실행하기

```bash
python lesson-3-agent-evals/agent-evals.py
```

기본적으로 첫 번째 예제 질의를 평가합니다.
(`"I'm new here! Has anyone worked at Microsoft here?"`)학습 및 코딩을 위한 예제 질의 두 개가 더
에 포함되어 있습니다. 이를 통해 `run_evaluation_workflow()` 변수를 바꿔 `query` 더 많은 에이전트를 한 번의 실행에서 거치는 라우팅 시나리오를 시험할 수
있습니다.

예상되는 콘솔 실행 흐름:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## 관측 가능성과 추적

평가를 통해 *응답의 품질* 을 알 수 있다면, **관측 가능성** 을 통해 *응답이 생성된 과정*
을 알 수 있습니다. 평가 스크립트는 저장된 응답 ID를 사용하며 추적을 활성화하지 않고 Application Insights 리소스도 필요로 하지 않습니다. 추적을 사용하려면 Application Insights를 프로젝트에 연결하고, 가상 환경에 선택적 내보내기 도구를 설치한 다음, `create_agents`을 구성한 직후 한 번 활성화하세요. `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

점수가 낮은 이유를 조사할 때 추적을 사용하세요. 예를 들어 직원 에이전트가 파일 검색을 호출했는지 확인할 수 있습니다. 실제 직원 데이터를 다룰 때는 민감한 콘텐츠 기록을 비활성화하세요. 원격 분석 데이터 수집 및 보존에 비용이 발생할 수 있습니다.

---

## ‘실행’에서 ‘우수함’으로: 실무에서 활용하기

- **출시 전 게이트.** 새 프롬프트나 모델을
  승격하기 전에 고정된 대표 질의 집합으로 평가를 실행합니다. 이전 버전과 점수를 비교하고, 점수 하락을
  회귀로 간주하세요.
- **야간 품질 신호.** 평가를 예약 실행해 데이터나 종속성
  변경으로 인한 품질 저하를 포착하세요.
- **스모크 테스트와 함께 사용.** 배포된 엔드포인트에서 [강의 4의 스모크 테스트](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  를 실행하세요. 심층 품질 검사는 일정에 따라 또는 출시 전에 평가로 수행합니다. 이 과정에서는 어느 검사도 모든 병합 시 자동으로 실행되지 않습니다.

---

## SDK 호환성 참고 사항

이 샘플은 프로젝트 범위의 OpenAI 클라이언트와 [저장된 응답 평가 계약](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)을 사용합니다. 안내를 따라 진행할 때는 과정에서 고정한 종속성 버전을 유지하세요. 특정 도구 지표에 점수가 없다면 해당 응답에 실제 도구 호출이나 도구 출력이 포함되었는지 확인하세요. 핸드오프만 있는 응답은 완전한 답변이 아닙니다.

OpenAI 클라이언트 라이브러리에서 OpenAI Evals API에 관한 사용 중단 경고가 표시될 수 있습니다. 이 샘플은 **사용자의 Foundry 프로젝트 엔드포인트를 호출하며**, OpenAI Evals API를 호출하는 것이 `api.openai.com`아닙니다. Azure 서비스 계약은 위의 Microsoft Foundry 가이드를 참조하세요.

---

## 다음 단계

평가는 출시 후에도 계속됩니다. [강의 12](../lesson-12-production-monitoring/README.md) 에서는 지속적 평가로 실제 트래픽의 점수를 측정하고, [강의 9](../lesson-9-agent-optimizer/README.md) 에서는 평가 데이터 세트를 사용해 에이전트를 자동으로 개선하며 (미리 보기)기능을 활용합니다. 또한 [강의 13](../lesson-13-agent-cicd/README.md) 에서는 평가와 스모크 테스트를 끌어오기 요청 게이트로 사용합니다.

---

## 리소스

- [생성형 AI 모델 및 애플리케이션 평가 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [생성형 AI용 기본 제공 평가기](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry의 관측 가능성](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [에이전트 핸드오프 오케스트레이션](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트와 함께 Microsoft Copilot 하네스 사용 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio에서 Microsoft Copilot 하네스로 구동되는 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot용 선언적 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service와 Microsoft Agent Framework 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [에이전트 추적 개요 및 비용 고려 사항](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->