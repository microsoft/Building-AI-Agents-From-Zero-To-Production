# 강의 12: 프로덕션 환경에서 에이전트 모니터링 (추적, KQL, 지속적 평가)

> **상태:** 2026년 12월 10일 확인. 서버 측 추적은 일반 공급 상태이며, 클라이언트 측
> 추적, 지속적 평가 및 평가 경고는 **(미리 보기)**. 실행한 단계
> 실제 Microsoft Foundry 프로젝트에서 **검증된 항목**.

[강의 3](../lesson-3-agent-evals/README.md) 에서는 에이전트를 출시하기 전에 평가하는 방법을 배웠고
관측 가능성도 소개했습니다. 이 강의에서는 출시 <strong>후</strong>: 실제 사용자가 어떤 경험을 하는지, 얼마나 빠르고 비용이 얼마나 드는지, 품질이 저하되는지를
로그를 일일이 읽지 않고 확인하는 방법을 다룹니다.

## 학습 내용

- 작업 영역 기반 **Application Insights** 리소스를 Foundry 프로젝트에 연결하여 모든 에이전트 실행의 추적 데이터를 수집합니다.
- 추가 **클라이언트 측 추적** (미리 보기) 를 설정하여 자체 코드와 에이전트 실행이 하나의 추적 ID를 공유하도록 합니다.
- 다음 데이터를 **KQL**: 로 조회합니다. 최근 실행, 지연 시간 백분위수, 오류율, 토큰 사용량 및 비용.
- 다음을 연결합니다. **지속적 평가 규칙** (미리 보기) 를 설정하여 실제 응답의 일부를 자동으로 채점한 다음 점수를 확인합니다.
- 다음 기능의 `azd ai agent monitor` 작동 방식 (호스팅된 에이전트에만 해당) 과 경고가 적용되는 위치를 알아봅니다.

## 필수 조건

- 강의 1~3을 완료하고, 다음이 있는 Microsoft Foundry 프로젝트: `gpt-5.1` 배포 `az login` 완료.
- Python 3.12 이상 및 `pip install -r requirements.txt` 리포지토리 루트에 있어야 하며,
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights 리소스와 Log Analytics 작업 영역을 만들 권한, **Log Analytics Reader**
  쿼리를 실행할 수 있도록 해당 리소스에 대한 권한, 그리고 **Foundry User** 프로젝트의 관리 ID에 대한 권한 (평가 규칙에 필요).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 하며 자리 표시자를 채워야 합니다.

## 1. Application Insights를 프로젝트에 연결

Log Analytics 작업 영역과 작업 영역 기반 Application Insights 리소스를 만든 다음 연결합니다.
Foundry 포털에서 **운영 > 관리** (또는 **빌드 > 에이전트 > 추적**) 을 선택하고 <strong>연결</strong> 을 눌러
Application Insights 리소스를 연결합니다. 그러면 프롬프트 및 호스팅 에이전트의 서버 측 추적 데이터가 자동으로 전송됩니다.
코드를 추가할 필요가 없습니다.

포털에서는 클릭 한 번으로 처리할 수 있습니다. 스크립트로 설정하려면 먼저 리소스를 만든 다음 `az`을 사용하고, 프로젝트에
범주의 연결을 추가합니다. `AppInsights` (연결은 ARM에서 프로젝트의 하위 리소스입니다.):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

연결 문자열을 `.env` 에 `APPLICATIONINSIGHTS_CONNECTION_STRING` 로, 구성 요소의 ARM ID를
`APPINSIGHTS_RESOURCE_ID`로 설정합니다. App Insights 리소스를 만들면 리소스 그룹에 *Failure Anomalies* 스마트 감지기
경고 규칙도 생성됩니다. 정리할 때 이를 기억하세요. [정리](#clean-up).

## 2. 에이전트를 만들고 추적 데이터 내보내기

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (클라이언트 측 추적은 **미리 보기 기능이며**) Azure Monitor 내보내기를 구성하고, 프로젝트 Responses 엔드포인트를 통해 세 가지
질문을 보내고 **추적 ID**. 요청은 반드시
이 포함된 프로젝트 엔드포인트를 통해 전송해야 합니다. `agent_reference`그렇지 않으면 지속적 평가에서 요청을 확인할 수 없습니다.
프롬프트와 답변은 <strong>아닙니다</strong> 를 전달하지 않으면 기록되지 않습니다. 개발 환경에서만 사용하세요. `--record-content`를 전달하지 않는 한 기록되지 않습니다.
`--entra-auth` 연결 문자열 키 대신 Entra ID로 내보내기 (실제 환경에서 검증되지 않음).

Application Insights에 원격 분석 데이터가 표시되기까지 몇 분 걸립니다. 잠시 기다린 다음 쿼리하세요. Application Insights를
연결한 직후에는 서버 측 스팬이 라우팅되기 시작할 때까지 몇 분 걸릴 수 있습니다.
실제 확인에서는 연결 직후 보낸 처음 세 번의 실행에서 클라이언트 측 스팬만 전송되었고,
나중에 보낸 실행에서는 두 종류의 스팬이 모두 생성되었습니다. 서버 측 스팬이 누락된 경우 잠시 기다렸다가 질문을 더 보내세요.

## 3. KQL로 원격 분석 데이터 조회

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

위의 가격은 자리 표시자입니다. Foundry 가격 페이지에서 최신 수치를 확인하세요.
에이전트 스팬은 `dependencies` 테이블에 저장됩니다. 실제 실행에서 모두 확인된 쿼리 사용 필드는 다음과 같습니다.

| 의 필드 `customDimensions` | 의미 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 스팬을 생성한 에이전트 및 버전 |
| `gen_ai.request.model`, `gen_ai.response.model` | 요청한 모델과 응답을 생성한 모델 (응답에는 날짜 접미사가 포함됩니다) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 모델 호출별 토큰 수, `chat` 스팬 기준 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 추적을 대화 또는 응답에 연결 |

놀라울 수 있는 점이 두 가지 있습니다.

- **각 실행은 두 번 표시됩니다.** 서비스에서 `invoke_agent <name>:<version>` 를 생성하고, 클라이언트 측 추적을 사용하는 경우
  프로세스에서 `invoke_agent <name>`을 생성합니다. 서비스 스팬에는 `gen_ai.agent.version`이 있습니다. 실행 수, 양 및
  오류 쿼리에서는 각 실행을 한 번만 세도록 서비스 스팬만 사용합니다.
- **모델 이름에는 날짜 접미사가 붙습니다** (예를 들어 `gpt-5.1-2025-11-13`)가 붙으므로 배포 이름이 아닌 모델별로 그룹화하세요.

실제 실행에서 관찰된 결과 (질문 3개): `chat` p50 약 1.7초, 서비스 `invoke_agent` p50 약 2.5초, 그리고
입력 토큰 266개와 출력 토큰 505개였습니다. 실패가 없어서 오류 쿼리는 행을 반환하지 않았습니다. 도구 호출
실패 쿼리 (`execute_tool`) 도 같은 방식으로 작성했지만 **실제 환경에서 검증되지 않음**: 데모 에이전트에는 도구가 없습니다.

## 4. 지속적 평가로 실제 트래픽 채점 (미리 보기)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

규칙은 `responseCompleted`에서 트리거되어 응답의 일정 비율을 샘플링하며 (`--sampling-rate`) 로 비용을 제한합니다.
`--max-hourly-runs` (서비스 기본값은 시간당 100회 실행입니다). 샘플링된 각 응답은 하나의 평가
실행으로 생성되어 평가기가 점수를 매깁니다 (기본 평가기: 관련성, 작업 준수, 폭력성)입니다. 실제
트래픽에서는 낮은 샘플링 비율을 사용하세요. `scheduled` 변형 (`--interval-hours`, `--max-traces`) 은 최근 추적을 일정 간격으로 채점하며
**미리 보기 기능** 이며 **실제 환경에서 검증되지 않았습니다**.

실제 결과: 응답 세 건에서 완료된 실행 세 건이 생성되었습니다. 에이전트가 올바르게 거부한 주제와 무관한 요청은
관련성 점수 1.0을 받았고 해당 임계값을 통과하지 못했습니다. 따라서 조치를 취하기 전에 실패를 읽어야 합니다.
거부가 올바른 동작일 수도 있습니다.

**어떤 API인가요??** 이 과정에서는 `openai_client.evals.create` 와 `project_client.evaluation_rules.create_or_update`
를 사용합니다. 현재 Learn의 지속적 평가 페이지에 문서화된 방식이기 때문입니다. OpenAI SDK는
`DeprecationWarning` Evals API가 더 이상 사용되지 않는다는 메시지를 출력하고, Learn에는 이에 대한 언급이 없습니다. 페이지를 다시 확인하세요.
이를 기반으로 개발하기 전에 확인하세요. 이 강의에서는 대체 API를 추측하지 않습니다.

## 5. 다음을 사용해 실시간 로그 모니터링 `azd ai agent monitor`

다음의 경우 <strong>호스팅된</strong> 에이전트에는 (강의 4, 5, 8) 컨테이너 로그를 스트리밍할 수 있습니다.

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

이 강의의 프롬프트 에이전트에서는 작동하지 않습니다. 플래그는 `azd ai agent monitor
--help` (azd agents 1.3.1) 을 기준으로 확인했지만 명령은 **실제 환경에서 검증되지 않았습니다**.

## 6. 경고 및 대시보드 (다음 단계)

실제 환경에서 검증되지는 않았지만, Application Insights를 만들면 *Failure Anomalies* 경고 규칙도 생성됩니다.
Foundry의 **빌드 > 에이전트 > 모니터링** 탭에는 반복 평가와 예약된 레드팀 테스트가 표시됩니다 (미리 보기)
및 평가 경고 (미리 보기). 자체 KQL을 이용한 Azure Monitor 경고 규칙, (예를 들어 오류율이
임계값을 초과하는 경우) 는 다음 단계이며, `kql_queries.py`.

## 검증된 항목

에서 쿼리를 바탕으로 만들 수 있습니다.
2026년 12월 10일에 azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0, openai 3.63.0을 사용해 실제 프로젝트에서 다음을 검증했습니다. `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 리소스 생성, 프로젝트 연결, `errors` 그리고 `gen_ai.agent.version`에 대한 최종 필터를 사용한
결과를 두 종류 스팬의 원시 개수와 비교하여 확인했습니다. `trace`, `latency` 그리고 `tokens` 이전 실행에서),
`create_evaluation_rule.py` (평가기, continuous, list, results, pause, resume, delete) 와 정리를 확인했습니다.
의 `errors` 쿼리는 실패가 없어서 행을 반환하지 않았으므로, 실제 환경에서 실패 경로는 실행되지 않았습니다.
**실제 환경에서 검증되지 않음:** 예약된 규칙, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
도구 호출 실패 쿼리, 경고 규칙 및 포털 보기. 오프라인 테스트는
`tests/test_production_monitoring.py` 네트워크가 필요하지 않습니다.

## 정리

다음 순서로 삭제하세요. 먼저 예약된 규칙을 삭제하여 비용 청구를 중단합니다.

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## 문제 해결

| 증상 | 해결 방법 |
|---|---|
| 쿼리 결과에 행이 없음 | 실행 후 몇 분 기다립니다. 시간 범위와 `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | 를 확인합니다. 컴퓨터가 느린 경우 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 평가 실행이 실패로 종료됨 | 가 포함된 프로젝트 Responses 엔드포인트를 통해 에이전트를 호출합니다. `agent_reference`. |
| 평가 규칙이 거부됨 | 프로젝트 관리 ID에 **Foundry User** 역할을 Foundry 리소스에 부여합니다. |
| 쿼리 액세스가 거부됨 | 다음 역할을 추가합니다. **Log Analytics Reader** (및 보호된 테이블에 대한 Privileged Monitoring Data Reader). |
| 쿼리 API에서 HTTP 429 응답 | 도우미가 대기 후 재시도합니다. 시간 범위를 줄이세요. |
| 개수가 두 배로 표시됨 | 클라이언트 및 서비스 스팬을 모두 세고 있습니다. 다음을 기준으로 필터링하세요. `gen_ai.agent.version`. |

## 자료

- [Foundry 에이전트 추적 설정](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [클라이언트 측 추적 (미리 보기)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [지속적 및 예약 평가 (미리 보기)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [에이전트 모니터링 대시보드](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 다음 단계

- 다음 신호를 사용해 에이전트를 개선하세요: [강의 9](../../../lesson-9-agent-optimizer).
- 평가를 기준으로 릴리스를 통제하고 안전하게 배포하세요: [강의 13](../../../lesson-13-agent-cicd).
- 다음을 사용해 반복 실행 또는 이벤트 기반 실행을 예약하세요: [강의 10: 루틴](../lesson-10-routines/README.md) (미리 보기).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->