# 레슨 10: 루틴을 사용해 일정 또는 이벤트에 따라 에이전트 실행하기 (미리 보기)

> **미리 보기.** 루틴과 `azd ai routine` 확장 기능은 미리 보기 상태이며 변경될 수 있습니다. 이 레슨은 2026년 12월 10일에 Microsoft Learn 및 실제 서비스와 대조해 확인했습니다 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

지금까지는 에이전트 실행을 매번 직접 시작했습니다. <strong>루틴</strong> 은 트리거가 발생하면 Microsoft Foundry가 에이전트를 대신 호출하도록 합니다. 지정한 시각, cron 일정 또는 이벤트가 도착했을 때 실행할 수 있습니다. 이 레슨에서는 간단한 '스탠드업 요약' 에이전트를 만들고, 일회성 루틴과 cron 루틴으로 실행한 뒤 실행 내역을 살펴보고 모든 항목을 삭제합니다.

## 검증된 항목

| 항목 | 상태 |
|------|--------|
| 오프라인 테스트 (`tests/test_routines.py`): YAML 스키마, cron 최소 간격, 헬퍼 로직, README 명령, 식별자 없음 | 로컬에서 통과. CI에서 모든 풀 리퀘스트마다 실행 |
| Python SDK로 에이전트와 루틴 생성. 일회성 루틴과 `*/5` cron 루틴이 각각 실행되어 완료됨. `enable`, `disable`, `dispatch`, `list`, `delete` | 2026년 12월 10일 실제 실행 |
| `azd ai routine create --file`, `show`, `delete` | 실제 실행. `list` 루틴이 존재하는데도 "No routines found"가 반환됨. SDK를 사용해 `list` (참조 [문제 해결](#troubleshooting)) |
| 루틴 실행에 대한 에이전트 응답 읽기 | **검증되지 않음.** 실행 레코드에는 `response_id`가 포함되지만, 테스트에서 Responses API로 가져오려 했을 때 404가 반환됨 |
| 이벤트 트리거 (`github_issue`Teams `custom`) | **실행하지 않음.** GitHub 또는 Teams 연결이 필요합니다. Learn 자료만을 바탕으로 설명합니다 |
| `azd ai routine update`와 `create` 그리고 `--trigger/--at/--time-zone` 플래그 | **실제 실행으로 검증되지 않음** |

## 학습 목표

- 루틴이 무엇이고 무엇이 아닌지 설명합니다.
- 트리거를 선택합니다 (일회성, 반복, 이벤트) 하고 제한 사항을 준수합니다.
- 루틴을 YAML 파일로 작성하거나 명령줄 또는 Python에서 만듭니다.
- 실행 기록을 확인하고 루틴을 일시 중지하며 <strong>삭제하여</strong> 토큰이 계속 사용되지 않도록 합니다.

## 사전 요구 사항

- 레슨 1~2 (프롬프트 에이전트) 그리고 호스팅된 경우에는 [레슨 4](../lesson-4-agentdeployment/README.md) 및 [레슨 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry 프로젝트와 `gpt-5.1` 배포. 프로젝트는 [지원되는 지역](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North 또는 Norway East 제외).
- 프로젝트에서 **Foundry User** 역할 (이상) 이 필요합니다.
- Python 3.12 이상, Azure CLI (`az login`) 및 Azure Developer CLI (`azd`) (routines 확장 기능 포함): `azd ext install azure.ai.routines`.

> **비용.** 루틴은 삭제할 때까지 계속 실행되며, 실행될 때마다 모델이 작동합니다. 만든 모든 루틴을 삭제하세요. 머릿속에 가장 먼저 떠올릴 것은 [정리](#clean-up) 섹션이지, 마지막에 떠올릴 내용이 아닙니다.

## 1. 루틴이란

루틴은 저장된 규칙입니다. 구성은 다음과 같습니다. **트리거 하나** 와 **작업 하나**. 트리거가 발생하면 Foundry는 저장해 둔 입력으로 에이전트를 호출합니다. 루틴은 다음과 다릅니다.

| 루틴이 아닌 것 | 이유 |
|-----------|-----|
| 에이전트 간 [A2A](../lesson-7-multi-agent-a2a/README.md) 호출 | A2A는 기다리는 동안 한 에이전트가 다른 에이전트를 호출하는 방식입니다. 루틴에는 호출자가 없습니다. 나중에 플랫폼이 호출자가 됩니다. |
| CI 작업 또는 컴퓨터의 cron | Foundry에서 에이전트의 ID로 실행되므로 노트북이 꺼져 있어도 작동합니다. |
| 호스팅된 에이전트 자체의 루프 | 호스팅된 에이전트는 호출될 때 코드를 실행합니다. 루틴은 에이전트를 호출할 <em>시점</em> 을 결정합니다. 호스팅 에이전트 전용 리마인더 도구를 사용하면 에이전트가 스스로 일정을 예약할 수 있습니다. |

### 트리거

| 트리거 `type` | 발생 시점 | 제한 사항 |
|----------------|-------|--------|
| `schedule` | 5개 필드 cron 표현식에 따라 | 실행 간격은 최소 5분 (서비스에서 거부합니다 `*/2 * * * *`); `time_zone` 필수 (IANA 또는 Windows 이름) |
| `timer` | UTC 오프셋이 포함된 ISO 8601 시각에 한 번 | 한 번만 실행되며 반복되지 않음 |
| `github_issue` | 이슈가 열리거나 닫힐 때 | GitHub 연결, 소유자, 리포지토리 및 `issue_event` |
| `custom` (Teams) | 새 채널 메시지가 도착할 때 | Teams 연결 및 채널 세부 정보 필요 |

### 작업, 입력 및 ID

- 작업은 `invoke_agent_responses_api` (Responses 프로토콜) 또는 `invoke_agent_invocations_api`입니다. 다음 중 하나만 사용해 대상을 지정하세요. `agent_name` 또는 `agent_endpoint_id`. 프롬프트 에이전트와 호스팅 에이전트는 지원되지만 워크플로 에이전트는 지원되지 않습니다.
- `input` 은 에이전트가 받는 내용입니다. 이벤트 트리거에서는 이벤트 페이로드가 이를 대체합니다.
- 기본적으로 루틴은 **에이전트의 ID**. `authorization.identity: creator` 를 사용해 실행하지만, 루틴을 만들 때만 이 설정을 지정할 수 있습니다.
- 디스패치 실패는 (최대 5회 재시도됩니다). 에이전트가 작업을 마쳤을 때가 아니라 에이전트 엔드포인트가 2xx 상태 코드로 호출을 수락했을 때 실행이 완료로 표시됩니다.

### YAML 파일 또는 명령줄?

| 사용 대상 | 시점 |
|-----|------|
| YAML 파일 (`--file`또는 `manage_routines.py create FILE`) | 검토와 반복이 쉽고, 소스 제어에 포함 가능 |
| 플래그 (`azd ai routine create --trigger ...`) | 간단한 실험 |

**도구마다 필드 이름이 다릅니다.** 의 파일은 [`routines/`](../../../lesson-10-routines/routines) camelCase 이름을 사용하며 `azd` 은 다음을 기대합니다 (`cronExpression`, `timeZone`, `agentName`). `azd` 거부되었습니다 snake_case 에서 `--file` 테스트에서. REST API와 Python SDK는 snake_case (`cron_expression`)을 사용하므로 `manage_routines.py` 에서 변환해 줍니다.

## 2. 대상 에이전트 만들기

샘플 에이전트에는 지침만 포함됩니다. 몇 가지 메모를 세 개의 글머리표로 된 스탠드업 요약으로 바꿉니다. 엔드포인트를 설정한 다음 에이전트를 만드세요.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. 전송 없이 루틴 미리 보기

`--dry-run` 파일을 검증하고 (cron 최소 간격, 시간대, 트리거 하나, 에이전트 필드 하나를 확인한 뒤) SDK 요청 본문을 출력합니다. 아무것도 생성되지 않습니다.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 지금부터 5분 뒤에 한 번 실행

`--run-in-minutes` 파일의 대체 날짜를 UTC 기준 '현재 시각에서 N분 후'로 바꿉니다.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

만든 직후에는 `runs` 이미 실행 하나가 표시되며, `Running` 단계는 `queued`입니다. 시간이 지난 뒤 다시 실행하면 `Finished` / `completed`로 바뀌고, `attempt_source` `timer_delivery`와 `response_id` 및 `task_id`이 표시됩니다. 테스트에서는 트리거 시각으로부터 약 1초 뒤에 실행이 종료되었습니다.

다음 명령으로 루틴을 즉시 실행합니다: `dispatch`. 입력은 이번 실행에만 적용됩니다.

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. 일정에 따라 실행한 다음 일시 중지

평일 루틴을 만들고 목록을 확인한 뒤 비활성화했다가 다시 활성화합니다. 비활성화된 루틴은 실행되지 않습니다.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

두 `*.disabled.yaml` 파일에는 다음을 사용해 만든 루틴이 있습니다: `enabled: false`: 금요일 마무리 요약과, 다음을 사용하는 루틴: `authorization.identity: creator`. 비활성 상태로 만들고 `show`을 사용해 확인한 다음, 실제로 실행하려는 경우에만 활성화하세요.

## 6. 같은 작업을 `azd`

`azd` 으로도 같은 파일을 읽을 수 있습니다. 명령에는 프로젝트 엔드포인트가 필요합니다 (`-p`, 또는 `azd ai project set`) 및 로그인된 `az` 세션이 필요합니다. 컴퓨터가 느리면 Azure CLI 토큰이 캐시될 때까지 첫 호출에서 로그인 오류가 날 수 있습니다. 한 번 `az account get-access-token` 을 실행한 다음 재시도하세요.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

플래그는 예를 들어 다음과 같은 간단한 실험에 사용합니다: `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. 트리거 유형, 작업 유형, 디스패치 ID는 생성할 때만 설정할 수 있으며, `update` 은 나머지 설정을 변경합니다. 전체 목록은 `azd ai routine create --help` 을 실행해 확인하세요.

## 정리

먼저 **루틴을 삭제한 다음 에이전트를 삭제하세요**. 루틴을 남겨 두면 더 이상 존재하지 않는 에이전트를 계속 호출하거나, 에이전트가 존재한다면 토큰을 계속 사용할 수 있습니다. 생성되지 않은 이름은 "not found"를 반환할 뿐입니다.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` 에이전트를 삭제하기 전에 본인 소유 항목이 아무것도 표시되지 않아야 합니다.

## 오프라인 항목 테스트

리포지토리 루트에서 실행합니다: `python -m unittest discover -v -s tests -p test_routines.py`. Azure 액세스는 필요하지 않습니다.

## 문제 해결

| 증상 | 원인 및 해결 방법 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | cron 간격이 5분 미만입니다. 다음 값을 사용하세요: `*/5` 또는 그보다 느린 간격. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 다음에 `azd` 만들기 명령을 전달했지만 snake_case 파일입니다. camelCase를 사용하거나 다음 명령으로 만드세요: `manage_routines.py`. |
| `azd` 에서 오류가 발생함 `AzureDeveloperCLICredential: exit status 1` | 토큰 가져오기가 느립니다. 다음을 실행하세요 `az` 한 번 실행한 다음 재시도하세요. `az account get-access-token` 을 한 번 실행한 다음 재시도하세요. |
| `azd ai routine list` 에 "No routines found"가 표시됨 | 서비스에 루틴이 있었던 1.0.0에서 확인된 문제입니다. 다음을 사용하세요 `python manage_routines.py list`. |
| 일회성 루틴이 실행되지 않음 | `at` 이 과거 시각이거나 UTC 오프셋이 없거나 루틴이 비활성화되어 있습니다. |
| 실행의 `response_id` | 을 가져올 때 404 발생 `runs` 테스트에서 확인된 문제입니다. 대신 다음에서 실행 레코드를 읽으세요 |
| 권한 오류 | 프로젝트에 Foundry User 이상이 필요합니다. |

## 다음 단계

- 에서 루틴 실행, 비용 및 실패를 모니터링하세요 [레슨 12: 프로덕션 모니터링](../lesson-12-production-monitoring/README.md).
- 다음에서 에이전트 간 호출과 비교하세요 [레슨 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## 출처

- [루틴으로 에이전트 실행 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [호스팅 에이전트용 리마인더 도구 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->