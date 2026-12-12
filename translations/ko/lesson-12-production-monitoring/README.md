# 강의 12: 프로덕션에서 에이전트 모니터링하기 (추적, KQL, 지속적 평가)

> **상태:** 2026년 12월 10일 확인. 서버 측 추적은 일반 공급 상태이며, 클라이언트 측
> 추적, 지속적 평가 및 Evaluation Alerts는 **(미리 보기)**. 실행한 단계
> 실제 Microsoft Foundry 프로젝트에서 실행한 내용은 **검증된 항목**.

[3과](../lesson-3-agent-evals/README.md) 에이전트를 출시하기 전에 평가하는 방법을 배웠고
관찰 가능성을 소개했습니다. 이 강의에서는 출시 <strong>후</strong>: 실제 사용자가 어떤 경험을 하는지, 속도와 비용은 어느 정도인지, 품질이 저하되는지 알아보는 방법을 다룹니다
로그를 직접 읽지 않아도 됩니다.

## 학습 내용

- 작업 영역 기반 **Application Insights** 리소스를 Foundry 프로젝트에 연결하여 모든 에이전트 실행에서 추적을 생성합니다.
- 추가 **클라이언트 측 추적** (미리 보기) 를 추가하여 자체 코드와 에이전트 실행이 하나의 추적 ID를 공유하도록 합니다.
- 다음으로 원격 분석을 쿼리합니다 **KQL**: 최근 실행, 지연 시간 백분위수, 오류율, 토큰 사용량 및 비용을 확인합니다.
- 연결 **지속적 평가 규칙** (미리 보기) 을 설정하여 실시간 응답 샘플을 자동으로 채점한 다음 점수를 확인합니다.
- 알아두기 `azd ai agent monitor` 기능 (호스트된 에이전트에만 해당) 와 경고의 역할을 파악합니다.

## 필수 조건

- 1~3과를 완료하고, 다음을 포함한 Microsoft Foundry 프로젝트가 있어야 합니다 `gpt-5.1` 배포 `az login` 완료.
- Python 3.12 이상 및 `pip install -r requirements.txt` 저장소 루트에 있어야 하며, 다음도 필요합니다
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights 리소스와 Log Analytics 작업 영역을 만들 권한, **Log Analytics Reader**
  쿼리를 실행할 수 있도록 해당 리소스에 대한 권한, 그리고 **Foundry User** 프로젝트의 관리 ID에 대한 권한 (평가 규칙에 필요).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 자리 표시자를 입력합니다.

## 1. Application Insights를 프로젝트에 연결

Log Analytics 작업 영역과 작업 영역 기반 Application Insights 리소스를 만든 다음 연결합니다:
Foundry 포털에서 다음을 선택합니다 **운영 > 관리** (또는 **빌드 > 에이전트 > 추적**) 을 선택하고 <strong>연결</strong> 을 선택하여
Application Insights 리소스를 연결합니다. 그러면 프롬프트 에이전트와 호스트된 에이전트의 서버 측 추적이 자동으로 전송됩니다.
코드를 추가할 필요가 없습니다.

포털에서는 한 번의 클릭으로 이 작업을 수행합니다. 스크립트로 설정하려면 다음을 사용해 리소스를 만들고 `az`를 실행한 다음, 프로젝트에 범주가
인 연결을 추가합니다 `AppInsights` (이 연결은 ARM에서 프로젝트의 하위 항목입니다):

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

연결 문자열을 다음 위치에 `.env` 로 `APPLICATIONINSIGHTS_CONNECTION_STRING` 구성 요소의 ARM ID를 다음 위치에
`APPINSIGHTS_RESOURCE_ID`로 입력합니다. App Insights 리소스를 만들면 리소스 그룹에 *Failure Anomalies* 스마트 탐지기
경고 규칙도 생성됩니다. 이 규칙은 다음에서 기억해 둡니다 [정리](#clean-up).

## 2. 에이전트를 만들고 추적 내보내기

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (클라이언트 측 추적을 **미리 보기**) 설정하면 Azure Monitor 내보내기가 구성되고, 세 가지
질문을 프로젝트 Responses 엔드포인트에 보내고 **추적 ID**. 요청은 반드시
및 `agent_reference`가 설정된 프로젝트 엔드포인트를 통해 전송해야 합니다. 그렇지 않으면 지속적 평가에서 요청을 확인할 수 없습니다.
프롬프트와 답변은 <strong>기본적으로</strong> 를 전달하지 않으면 기록되지 않습니다 `--record-content`; 개발 중에만 사용하세요.
`--entra-auth` 연결 문자열 키 대신 Entra ID로 내보냅니다 (실제 환경에서 검증되지 않음).

원격 분석이 Application Insights에 표시되기까지 몇 분 정도 걸립니다. 한 번 기다린 다음 쿼리하세요. Application Insights를
연결한 직후에는 서비스가 서버 측 스팬을 해당 리소스로 라우팅하기 시작하는 데 몇 분이 걸릴 수 있습니다:
실제 환경 확인에서는 연결 직후 전송한 처음 세 번의 실행에서 클라이언트 측 스팬만 생성되었고,
나중에 전송한 실행에서는 양쪽 스팬이 모두 생성되었습니다. 서버 측 스팬이 없다면 잠시 기다린 후 질문을 더 보내세요.

## 3. KQL로 원격 분석 쿼리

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

위의 가격은 예시입니다. Foundry 가격 책정 페이지에서 최신 수치를 확인하세요.
에이전트 스팬은 `dependencies` 테이블에 저장됩니다. 쿼리에서 사용하는 필드는 모두 실제 실행에서 확인했습니다:

| 의 필드 `customDimensions` | 의미 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 스팬을 생성한 에이전트와 버전 |
| `gen_ai.request.model`, `gen_ai.response.model` | 요청한 모델과 응답한 모델 (응답에는 날짜 접미사가 포함됩니다) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 모델 호출별 토큰 수, `chat` 스팬 기준 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 추적을 대화 또는 응답과 연결 |

사람들이 의외라고 느끼는 점 두 가지:

- **각 실행이 두 번 표시됩니다.** 서비스에서 `invoke_agent <name>:<version>` 를 내보내며, 클라이언트 측 추적을 사용하면
  사용자 프로세스에서도 `invoke_agent <name>`를 내보냅니다. 서비스 스팬에는 `gen_ai.agent.version`이 포함됩니다. 실행 수, 사용량 및
  오류 쿼리에서는 각 실행을 한 번만 집계하도록 서비스 스팬만 포함합니다.
- **모델 이름에는 날짜 접미사가 붙습니다** (예를 들어 `gpt-5.1-2025-11-13`)처럼 표시되므로 배포 이름이 아니라 모델별로 그룹화하세요.

실제 실행에서 관찰된 내용 (질문 3개): `chat` p50 약 1.7초, 서비스 `invoke_agent` p50 약 2.5초, 그리고
입력 토큰 266개와 출력 토큰 505개였습니다. 실패가 없었으므로 오류 쿼리는 행을 반환하지 않았습니다. 도구 호출
실패 쿼리도 (`execute_tool`) 같은 방식으로 작성했지만 **실제 환경에서 검증되지 않음**: 데모 에이전트에는 도구가 없습니다.

## 4. 지속적 평가로 실시간 트래픽 채점 (미리 보기)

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

규칙은 다음을 기준으로 실행됩니다 `responseCompleted`응답의 일정 비율을 샘플링하고 (`--sampling-rate`) 다음 설정으로 비용을 제한합니다
`--max-hourly-runs` (서비스 기본값은 시간당 100회 실행입니다). 샘플링된 각 응답은 하나의 평가
실행이 되며 평가기가 점수를 매깁니다 (기본값: 관련성, 작업 준수, 폭력성). 실제
트래픽에서는 낮은 샘플링 비율을 사용하세요. A `scheduled` 변형은 (`--interval-hours`, `--max-traces`) 타이머에 따라 최근 추적을 채점합니다. 이 기능은
**미리 보기** 상태이며 **실제 환경에서 검증되지 않았습니다**.

실제 결과: 응답 세 개에서 완료된 실행 세 개가 생성되었습니다. 에이전트가 올바르게
거절한 주제에서 벗어난 요청은 관련성 점수 1.0을 받았고 해당 임계값을 충족하지 못했습니다. 이는 조치를 취하기 전에 실패 내용을 확인해야 한다는 점을 상기시켜 줍니다.
거절이 올바른 동작일 수도 있습니다.

**어떤 API인가요?** 이 과정에서는 다음을 사용합니다 `openai_client.evals.create` 및 `project_client.evaluation_rules.create_or_update`
현재 Learn의 지속적 평가 페이지에 문서화된 방식이기 때문입니다. OpenAI SDK는
`DeprecationWarning` Evals API가 더 이상 사용되지 않는다는 메시지를 출력하며, Learn에는 이에 대한 언급이 없습니다. 페이지를
다시 확인한 후 구현하세요. 이 강의에서는 대체 API를 추측하지 않습니다.

## 5. 다음으로 실시간 로그 모니터링 `azd ai agent monitor`

다음 유형의 <strong>호스트된</strong> 에이전트라면 (4, 5, 8과에서) 컨테이너 로그를 스트리밍할 수 있습니다:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

이 강의의 프롬프트 에이전트에서는 작동하지 않습니다. 플래그는 `azd ai agent monitor
--help` (azd agents 1.3.1) 을 기준으로 확인했지만, 명령은 **실제 환경에서 검증되지 않았습니다**.

## 6. 경고 및 대시보드 (다음 단계)

Application Insights를 만들면 *Failure Anomalies* 경고 규칙도 생성된다는 점 외에는 실제 환경에서 검증되지 않았습니다.
Foundry의 **빌드 > 에이전트 > 모니터링** 탭에는 반복 평가, 예약된 레드팀 테스트 (미리 보기)
및 Evaluation Alerts (미리 보기)가 표시됩니다. 자체 KQL을 기반으로 Azure Monitor 경고 규칙을 설정하는 것, 예를 들어 오류율이 (임계값보다
높을 때 경고하는 것이) 다음 단계입니다. 다음 쿼리를 바탕으로 규칙을 만드세요 `kql_queries.py`.

## 검증된 항목

2026년 12월 10일, azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 및 openai 3.63.0을 사용하여 실제 프로젝트에서 검증했습니다:
리소스 및 프로젝트 연결 만들기, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 그리고 `errors` 에 최종 필터를 적용하는 작업 `gen_ai.agent.version`, 확인
두 스팬 유형을 모두 포함하는 원시 개수와 비교 `trace`, `latency` 및 `tokens` 이전 실행에서),
`create_evaluation_rule.py` (평가자, 지속적 평가, 목록, 결과, 일시 중지, 다시 시작, 삭제) 및 정리.
다음 `errors` 쿼리는 실패가 없어서 행을 반환하지 않았으므로 실패 경로는 실제 환경에서 실행해 보지 못했습니다.
**실제 환경에서 검증되지 않음:** 예약 규칙, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
도구 호출 실패 쿼리, 경고 규칙 및 포털 화면. 오프라인 테스트는
`tests/test_production_monitoring.py` 네트워크가 필요하지 않습니다.

## 정리

다음 순서로 삭제합니다. 청구가 중단되도록 예약 규칙부터 삭제하세요:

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
| 쿼리에서 행을 반환하지 않음 | 실행 후 몇 분 기다립니다. 시간 범위와 다음 항목을 확인하세요 `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | 속도가 느린 컴퓨터라면 다음을 설정합니다 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 평가 실행이 실패로 종료됨 | 에이전트를 호출할 때 `agent_reference`. |
| 를 포함한 프로젝트 Responses 엔드포인트를 사용하세요 | 평가 규칙 권한이 거부됨 **프로젝트 관리 ID에 다음 역할을 부여합니다** Foundry 리소스에 대한 권한. |
| 쿼리가 거부됨 | 다음 역할을 추가합니다 **Log Analytics Reader** (및 보호된 테이블용 Privileged Monitoring Data Reader). |
| 쿼리 API에서 HTTP 429 오류가 발생함 | 도우미가 대기 후 재시도합니다. 시간 범위를 줄이세요. |
| 개수가 두 배로 표시됨 | 클라이언트 스팬과 서비스 스팬을 모두 집계하고 있습니다. 다음을 기준으로 필터링하세요 `gen_ai.agent.version`. |

## 출처

- [Foundry 에이전트의 추적 설정](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [클라이언트 측 추적 (미리 보기)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [지속적 평가 및 예약된 평가 (미리 보기)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [에이전트 모니터링 대시보드](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 다음 단계

- 다음 신호를 사용하여 에이전트를 개선하세요 [9과](../../../lesson-9-agent-optimizer).
- 평가를 기준으로 릴리스를 승인하고 안전하게 배포하세요 [13과](../../../lesson-13-agent-cicd).
- 반복 또는 이벤트 기반 실행을 예약하세요 [10과: 루틴](../lesson-10-routines/README.md) (미리 보기).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->