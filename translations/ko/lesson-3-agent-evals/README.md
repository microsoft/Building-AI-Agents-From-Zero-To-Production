# 강의 3: Microsoft Foundry를 사용한 에이전트 평가

「 **"AI 에이전트를 처음부터 프로덕션까지 구축하기"** 과정의!

지난 [2강](../lesson-2-agent-development/README.md) 에서 에이전트를 구축했습니다. 이번 강의에서는
훨씬 더 어려운 질문에 답하는 방법을 배웁니다. **에이전트가 제대로 작동하는가?** 작동하는 에이전트를 배포하는 일은
쉽지만, 올바르게 라우팅하고 데이터에 근거하며
도구를 제대로 사용하는지 아는 것이 데모와 프로덕션 시스템을 구분합니다.

이번 강의에서는 다음 내용을 다룹니다.

- 에이전트 평가가 중요한 이유와 기존 테스트와 다른 점
- 다음의 차이 **관측 가능성**, **스모크 테스트**, 와 <strong>평가</strong>
- 측정할 다중 에이전트 워크플로
- 기본 제공되는 **Microsoft Foundry 평가기** (관련성, 근거성, 도구 호출 정확도, 도구 출력 활용도)
- 평가 파이프라인을 단계별로 살펴보기 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 실행 방법과 결과 읽는 방법

---

## 에이전트를 평가해야 하는 이유

기존 단위 테스트는 다음을 단언합니다 `add(2, 2) == 4`. 에이전트는 그런 방식으로 작동하지 않습니다. 동일한
프롬프트도 실행할 때마다 다른 표현의 결과를 낼 수 있고, 도구 호출 순서도 달라질 수 있으며,
“정답”은 참 또는 거짓이라기보다 정도의 문제인 경우가 많습니다. 정확히 일치하는 문자열을 단언할 수 없습니다.

대신 에이전트는 다음과 같은 **품질 차원** 을 기준으로 모델 기반 *평가기를 사용해* ((또한
“LLM을 심판으로 사용”이라고도 부름)) 평가하고, 도구 사용에 대해서는 결정론적 검사를 수행합니다. 이를 통해 다음과 같은 점을 알 수 있습니다.

- 답변이 실제로 질문에 답했는가? (<strong>관련성</strong>)
- 답변이 검색된 데이터에 근거하는가, 아니면 에이전트가 환각을 일으켰는가? (<strong>근거성</strong>)
- 에이전트가 올바른 인수로 올바른 도구를 호출했는가? (**도구 호출 정확도**)
- 에이전트가 도구에서 반환된 내용을 실제로 사용했는가? (**도구 출력 활용도**)

### 서로 보완하는 세 가지 품질 계층

이 기법들은 서로 경쟁하는 것이 아닙니다. 프로덕션 에이전트는 세 가지를 모두 사용합니다.

| 계층 | 답하는 질문 | 비용 | 실행 시점 | 다루는 강의 |
|-------|--------------------|------|--------------|------------|
| **관측 가능성 / 추적** | *에이전트가 단계별로 무엇을 했는가?* | 텔레메트리 수집 및 보관에는 비용이 발생할 수 있음 | 구성 후 프로덕션에서 지속적으로 | 이번 강의 |
| **스모크 테스트** | *에이전트에 접속할 수 있고 기본 프롬프트를 따르는가?* | 하나 이상의 실시간 모델 호출 | 이 과정에서는 배포 후 수동으로 | [4강](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>평가</strong> | *응답이 얼마나 <strong>훌륭한</strong> 가??* | 느리고 모델 사용량에 따라 비용이 발생 | 필요할 때 / 야간에 / 출시 전 | 이번 강의 |

스모크 테스트는 “고장 났는가?”에 답하고, 평가는 “잘 작동하는가?”에 답합니다. 둘 다 필요합니다.

---

## 사전 준비 사항

1. 완료한 [2강](../lesson-2-agent-development/README.md) (에이전트 + 벡터 저장소).
2. 다음이 필요합니다. **Microsoft Foundry** 프로젝트와 **Foundry 사용자** 역할, 그리고 심판 역할을 할 채팅 배포입니다. 다음을 확인하세요. [클라우드 평가 사전 요구 사항](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** 인증 완료: `az login`.
4. **Python 3.12+** 및 2강의 가상 환경 활성화. 저장소 루트에서 다음을 실행합니다.

   ```bash
   python -m pip install -r requirements.txt
   ```

5. 저장소 루트의 다음 항목을 재사용합니다. `.env`:

   | 변수 | 용도 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry 프로젝트 엔드포인트 (`https://<account>.services.ai.azure.com/api/projects/<project>`). 에이전트의 `FoundryChatClient` <strong>와</strong> 평가 도우미에서 읽습니다. |
   | `FOUNDRY_MODEL` | 에이전트가 <strong>실행되는</strong> 모델 배포 (예: `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | 코딩 요청용 배포 (기본값은 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 2강에서 만든 직원 디렉터리 벡터 저장소 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 평가기에서 사용하는 모델 배포 <strong>평가기</strong> (기본값은 `FOUNDRY_MODEL`이며, 이어서 `gpt-5.1`) |

> 평가기 자체도 모델을 기반으로 하므로, `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 어떤 배포가 평가를 수행할지 지정합니다. 에이전트가 사용하는 모델과 동일할 필요는
> 없습니다.

---

## 평가할 워크플로

무언가를 평가하려면 먼저 실행해야 합니다. 이번 강의에서는 다음을 재사용합니다. **개발자 온보딩**
다중 에이전트 워크플로: <strong>분류</strong> 코디네이터가 세 명의 전문 에이전트에게 작업을 넘깁니다.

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
`response_id`이 ID를 평가 서비스에 전달합니다.

---

## 평가 파이프라인 단계별 살펴보기

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 는 6단계 파이프라인을 구현합니다. 각 단계의 작업은 다음과 같습니다.
그리고 그 이유도 살펴보겠습니다.

### 1단계 — 워크플로 실행 및 응답 ID 추적

샘플은 전달합니다. `store=True` 각 에이전트의 기본 옵션에 지정하고 실행합니다. `workflow.run(query, stream=True)`각 에이전트에 대해 서로 다른 `AgentResponseUpdate.response_id`를 각각 기록합니다. 응답 ID는 전체 대화가 아니라 저장된 모델 응답 하나를 식별합니다. 저장된 응답은 평가 대상이 되는 원시
자료입니다. 즉, 평가하는 것은 <em>실제</em> 프로덕션과 유사한 응답이지, 다시 생성된
응답이 아닙니다.

### 2단계 — 캡처한 내용 요약

간단한 요약을 출력해 각 에이전트가 생성한 응답 수를 확인할 수 있으므로, 워크플로가 평가하려는 에이전트를
실제로 실행했는지 확인할 수 있습니다.

### 3단계 — 최종 응답 가져오기

각 에이전트의 마지막 `response_id` 응답은 프로젝트의 OpenAI 호환
클라이언트를 통해 가져오므로 (`project_client.get_openai_client().responses.retrieve(...)`) 평가 대상이 될
텍스트를 미리 볼 수 있습니다.

### 4단계 — 평가 생성

평가는 다음 네 가지 **기본 제공 Foundry 평가기**:

| 평가기 | `evaluator_name` | 측정 항목 |
|-----------|------------------|------------------|
| 관련성 | `builtin.relevance` | 응답이 사용자의 요청에 답하는가? |
| 근거성 | `builtin.groundedness` | 응답이 검색된 데이터에 근거하는가?/도구 데이터에 (환각이 아닌가?)? |
| 도구 호출 정확도 | `builtin.tool_call_accuracy` | 올바른 인수로 올바른 도구를 호출했는가? |
| 도구 출력 활용도 | `builtin.tool_output_utilization` | 에이전트가 답변에 도구 결과를 실제로 사용했는가? |

각 평가기는 다음에 지정된 배포로 초기화됩니다. `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **이 네 가지를 선택한 이유?** 관련성과 근거성은 *응답 품질*; 두 가지 도구
> 평가기에서는 *에이전트 동작* 을 측정합니다. 이는 기존 NLP 측정 지표로는 전혀 포착할 수 없는 부분입니다. 도구를 사용하는
> 다중 에이전트 시스템에서는 도구 관련 지표에서 실제 회귀가 드러나는 경우가 많습니다.

### 5단계 — 평가 실행

캡처한 `response_id`응답은 데이터 원본으로 `evals.runs.create(...)` 에 전달됩니다. 그러면
서비스가 저장된 각 응답을 모든 평가기에 다시 입력합니다.

### 6단계 — 모니터링 및 결과 읽기

완료되면 샘플은 결과 개수를 출력하고
**`report_url`** 를 제공합니다. 이는 Foundry 포털로 연결되는 딥 링크로, 측정 지표별 점수,
통과/및 실패 횟수, 그리고 개별 평가 응답을 확인할 수 있습니다. 실패하거나 취소된 실행은 오류를 발생시킵니다. 샘플은 15분 후 폴링을 중단하지만 클라우드 실행을 <strong>취소하지는</strong> 않습니다. 출력된 ID를 사용해 포털에서 확인하세요.

---

## 실행하기

```bash
python lesson-3-agent-evals/agent-evals.py
```

기본적으로 첫 번째 예제 쿼리를 평가합니다.
(`"I'm new here! Has anyone worked at Microsoft here?"`)학습 및 코딩을 위한 두 개의 추가 예제 쿼리가
에 포함되어 있습니다. `run_evaluation_workflow()` 변수를 바꿔 `query` 라우팅 시나리오를 시도해
한 번의 실행에서 더 많은 에이전트를 작동시킬 수 있습니다.

예상 콘솔 흐름:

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

## 관측 가능성 및 추적

평가를 통해 *응답이 얼마나 훌륭했는지* 알 수 있고, **관측 가능성을 통해** 응답을 만들어 내기 위해 *무슨 일이 있었는지*
알 수 있습니다. 평가 스크립트는 저장된 응답 ID를 사용하며 추적을 활성화하거나 Application Insights 리소스를 필요로 하지 않습니다. 추적을 사용하려면 Application Insights를 프로젝트에 연결하고, 가상 환경에 선택적 내보내기 도구를 설치한 다음, `create_agents`을 구성한 직후 한 번 활성화하세요. `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

점수가 낮은 이유를 조사할 때 추적을 사용하세요. 예를 들어 직원 에이전트가 파일 검색을 호출했는지 확인할 수 있습니다. 실제 직원 데이터를 다룰 때는 민감한 콘텐츠 기록을 끄세요. 텔레메트리 수집 및 보관에는 비용이 발생할 수 있습니다.

---

## “실행”에서 “우수함”까지: 실제 활용 방법

- **출시 전 기준.** 대표 쿼리로 구성된 고정 세트에 대해 평가를 실행한 후
  새 프롬프트나 모델을 승격하세요. 이전 버전과 점수를 비교하고, 점수가 낮아지면
  회귀로 간주하세요.
- **야간 품질 신호.** 데이터 또는 종속성의
  변경으로 인한 편차를 감지하도록 평가를 예약하세요.
- **스모크 테스트와 함께 사용.** 배포된 엔드포인트에 대해 [4강의 스모크 테스트를](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  실행하세요. 더 심층적인 품질 검사를 위해 일정에 따라 또는 출시 전에 평가를 사용하세요. 이 과정에서는 두 검사 모두 병합할 때마다 자동으로 실행되지 않습니다.

---

## SDK 호환성 참고 사항

샘플은 프로젝트 범위의 OpenAI 클라이언트와 [저장된 응답 평가 계약](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)을 사용합니다. 안내에 따라 실습할 때는 과정에서 고정한 종속성을 유지하세요. 도구별 지표에 점수가 없는 경우 해당 응답에 실제 도구 호출 또는 도구 출력이 포함되어 있었는지 확인하세요. 핸드오프만 포함된 응답은 완전한 답변이 아닙니다.

OpenAI 클라이언트 라이브러리에서 OpenAI Evals API에 대한 사용 중단 경고가 표시될 수 있습니다. 이 샘플은 **사용자 Foundry 프로젝트 엔드포인트를**, 호출하며 `api.openai.com`는 호출하지 않습니다. Azure 서비스 계약은 위의 Microsoft Foundry 가이드를 참조하세요.

---

## 다음 단계

평가는 출시 후에도 계속됩니다. [12강](../lesson-12-production-monitoring/README.md) 에서는 지속적 평가를 통해 실시간 트래픽의 점수를 매기고, [9강](../lesson-9-agent-optimizer/README.md) 에서는 평가 데이터 세트를 사용해 에이전트를 자동으로 개선하는 (미리 보기)를 활용하며, [13강](../lesson-13-agent-cicd/README.md) 에서는 평가와 스모크 테스트를 끌어오기 요청의 게이트로 만듭니다.

---

## 자료

- [생성형 AI 모델 및 애플리케이션 평가 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [생성형 AI용 기본 제공 평가기](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry의 관측 가능성](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [에이전트 핸드오프 오케스트레이션](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트와 함께 Microsoft Copilot 하네스 사용 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio의 Microsoft Copilot 하네스 기반 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot의 선언적 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework와 Foundry Agent Service 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [에이전트 추적 개요 및 비용 고려 사항](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->