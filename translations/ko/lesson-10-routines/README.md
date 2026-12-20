# 레슨 10: 루틴을 사용해 일정 또는 이벤트에 따라 에이전트 실행 (미리 보기)

> **미리 보기.** 루틴과 `azd ai routine` 확장 기능은 미리 보기 상태이며 변경될 수 있습니다. 이 레슨은 2026년 12월 10일 Microsoft Learn 및 라이브 서비스에 맞춰 확인했습니다 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

지금까지는 모든 에이전트 실행을 직접 시작했습니다. <strong>루틴</strong> 은 트리거가 발생할 때, 즉 특정 시각이나 cron 일정에 도달하거나 이벤트가 도착할 때 Microsoft Foundry가 에이전트를 호출하도록 합니다. 이 레슨에서는 작은 "스탠드업 요약" 에이전트를 만들고, 일회성 루틴과 cron 루틴으로 실행하고, 실행을 확인한 다음 모든 항목을 삭제합니다.

## 검증 결과

| 항목 | 상태 |
|------|--------|
| 오프라인 테스트 (`tests/test_routines.py`): YAML 스키마, cron 최소 간격, 도우미 로직, README 명령, 식별자 없음 | 로컬에서 통과. CI는 모든 풀 리퀘스트에서 실행 |
| Python SDK로 에이전트와 루틴 생성. 일회성 루틴과 `*/5` cron 루틴이 각각 실행되어 완료됨. `enable`, `disable`, `dispatch`, `list`, `delete` | 2026년 12월 10일 라이브 실행 |
| `azd ai routine create --file`, `show`, `delete` | 라이브 실행. `list` 루틴이 있었는데도 "No routines found"를 반환함. SDK를 사용해 `list` (참조 [문제 해결](#troubleshooting)) |
| 루틴 실행에 대한 에이전트의 응답 읽기 | **확인되지 않음.** 실행 레코드에는 `response_id`가 표시되지만, 테스트에서 Responses API로 가져오자 404가 반환됨 |
| 이벤트 트리거 (`github_issue`Teams `custom`) | **실행하지 않음.** GitHub 또는 Teams 연결이 필요하며, Learn의 설명만 다룹니다 |
| `azd ai routine update`그리고 `create` 다음과 함께 `--trigger/--at/--time-zone` 플래그 | **라이브에서 실행하지 않음** |

## 학습 목표

- 루틴이 무엇인지, 무엇이 아닌지 설명합니다.
- 트리거를 선택하고 (일회성, 반복, 이벤트) 각 트리거의 제한을 준수합니다.
- 루틴을 YAML 파일로 작성하거나 명령줄 또는 Python에서 만듭니다.
- 실행 기록을 읽고, 루틴을 일시 중지하고, <strong>삭제하여</strong> 토큰 사용을 중단합니다.

## 필수 조건

- 레슨 1~2 (프롬프트 에이전트) 그리고 호스팅된 경우에는 [레슨 4](../lesson-4-agentdeployment/README.md) 및 [레슨 5](../lesson-5-hosted-agents-production/README.md).
- 다음이 있는 Microsoft Foundry 프로젝트: `gpt-5.1` 배포. 프로젝트는 [지원되는 지역](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) ((영국 서부, 스위스 서부, 일본 서부, 아랍에미리트 북부, 노르웨이 동부 제외)).
- 프로젝트에 **Foundry 사용자** 역할 (이상) 이 필요합니다.
- Python 3.12 이상, Azure CLI (`az login`) 및 Azure Developer CLI (`azd`) 와 routines 확장 기능: `azd ext install azure.ai.routines`.

> **비용.** 루틴은 삭제할 때까지 계속 실행되며, 실행될 때마다 모델이 작동합니다. 만든 루틴은 모두 삭제하세요. 가장 먼저 기억해야 할 것은 [정리](#clean-up) 섹션이지, 마지막이 아닙니다.

## 1. 루틴이란

루틴은 저장된 규칙입니다. **트리거 하나** 와 **작업 하나**. 로 구성됩니다. 트리거가 발생하면 Foundry는 저장된 입력으로 에이전트를 호출합니다. 루틴은 다음과 다릅니다.

| 해당하지 않는 것 | 이유 |
|-----------|-----|
| A2A [A2A](../lesson-7-multi-agent-a2a/README.md) 호출 | 은 기다리는 동안 한 에이전트가 다른 에이전트를 호출하는 방식입니다. 루틴에는 호출자가 없습니다. 나중에 플랫폼이 호출자가 됩니다. |
| CI 작업 또는 컴퓨터의 cron | Foundry에서 에이전트의 ID로 실행되므로 노트북이 꺼져 있어도 작동합니다. |
| 호스팅된 에이전트 자체의 루프 | 호스팅된 에이전트는 호출될 때 코드를 실행합니다. 루틴은 호출 <em>시점</em> 을 결정합니다. 호스팅 에이전트 전용 알림 도구를 사용하면 에이전트가 대신 스스로 실행 일정을 예약할 수 있습니다. |

### 트리거

| 트리거 `type` | 발생 시점 | 제한 |
|----------------|-------|--------|
| `schedule` | 5개 필드 cron 식 기준 | 실행 간격은 최소 5분 (서비스에서 거부합니다 `*/2 * * * *`); `time_zone` 필수 (IANA 또는 Windows 시간대 이름) |
| `timer` | UTC 오프셋을 포함한 ISO 8601 시각에 한 번 | 한 번만 실행되며 반복되지 않음 |
| `github_issue` | 이슈가 열리거나 닫힐 때 | GitHub 연결, 소유자, 리포지토리 및 `issue_event` |
| `custom` (Teams) | 새 채널 메시지가 도착할 때 | Teams 연결 및 채널 세부 정보 필요 |

### 작업, 입력 및 ID

- 작업은 `invoke_agent_responses_api` (Responses 프로토콜) 또는 `invoke_agent_invocations_api`입니다. 다음 중 정확히 하나로 대상을 지정합니다. `agent_name` 또는 `agent_endpoint_id`입니다. 프롬프트 에이전트와 호스팅 에이전트는 작동하지만 워크플로 에이전트는 작동하지 않습니다.
- `input` 는 에이전트가 받는 내용입니다. 이벤트 트리거에서는 이벤트 페이로드가 이를 대체합니다.
- 기본적으로 루틴은 **에이전트의 ID**. `authorization.identity: creator` 로 실행됩니다. 사용자로 실행되도록 설정할 수 있지만 루틴을 만들 때만 지정할 수 있습니다.
- 실패한 디스패치는 최대 (5회 재시도됩니다). 에이전트가 작업을 마쳤을 때가 아니라 에이전트 엔드포인트가 2xx 상태 코드로 호출을 수락하면 실행이 완료로 표시됩니다.

### YAML 파일 또는 명령줄?

| 사용할 항목 | 사용 시점 |
|-----|------|
| YAML 파일 (`--file`또는 `manage_routines.py create FILE`) | 검토 및 반복이 쉽고 소스 제어에 넣을 수 있음 |
| 플래그 (`azd ai routine create --trigger ...`) | 빠른 실험 |

**도구마다 필드 이름이 다름.** 의 파일은 [`routines/`](../../../lesson-10-routines/routines) camelCase 이름을 사용하지만 `azd` 에서는 (`cronExpression`, `timeZone`, `agentName`). `azd` 거부된 snake_case 형식인 `--file` 을 테스트에서 사용했습니다. REST API와 Python SDK는 snake_case (`cron_expression`)를 사용하므로 `manage_routines.py` 에서 변환해 줍니다.

## 2. 대상 에이전트 만들기

샘플 에이전트에는 지침만 있습니다. 몇 가지 메모를 세 개의 글머리표로 된 스탠드업 요약으로 바꿉니다. 엔드포인트를 설정한 다음 에이전트를 만드세요.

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

`--dry-run` 파일의 유효성을 검사하고 (cron 최소 간격, 시간대, 트리거 하나, 에이전트 필드 하나를 확인한 뒤) SDK 본문을 출력합니다. 아무것도 생성되지 않습니다.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 5분 후 한 번 실행

`--run-in-minutes` 파일의 자리 표시자 날짜를 "현재 시각 + N분"에 해당하는 UTC 시각으로 바꿉니다.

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

만든 직후 `runs` 에는 이미 실행 하나가 표시되며, `Running` 단계는 `queued`입니다. 지정한 시각이 지난 후 다시 실행하면 `Finished` / `completed`으로 바뀌고, `attempt_source` `timer_delivery`와 `response_id` 및 `task_id`이 표시됩니다. 테스트에서는 트리거 시각에서 약 1초 후 실행이 종료되었습니다.

다음을 사용해 루틴을 요청 시 실행하세요: `dispatch`. 입력은 이번 실행에만 적용됩니다.

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. 일정에 따라 실행한 다음 일시 중지

평일 루틴을 만들고 목록을 확인한 다음 비활성화했다가 다시 활성화합니다. 비활성화된 루틴은 실행되지 않습니다.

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

두 `*.disabled.yaml` 파일은 다음을 사용해 만든 루틴을 보여 줍니다: `enabled: false`: 금요일 마무리 요약과 다음을 사용하는 루틴입니다. `authorization.identity: creator`. 비활성 상태로 만들고 `show`로 내용을 읽은 뒤, 실제로 필요할 때만 활성화하세요.

## 6. 동일한 작업을 다음으로 수행 `azd`

`azd` 는 동일한 파일을 읽습니다. 명령에는 프로젝트 엔드포인트 (`-p`또는 `azd ai project set`) 와 로그인된 `az` 세션이 필요합니다. 느린 컴퓨터에서는 Azure CLI 토큰이 캐시될 때까지 첫 호출이 로그인 오류로 실패할 수 있습니다. 다음을 한 번 실행하고 다시 시도하세요. `az account get-access-token` .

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

플래그는 빠른 실험용입니다. 예를 들면 `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`입니다. 트리거 유형, 작업 유형 및 디스패치 ID는 만들 때만 설정할 수 있으며, `update` 는 나머지 항목을 변경합니다. 전체 목록은 다음을 실행하세요. `azd ai routine create --help` .

## 정리

먼저 **루틴을 삭제한 다음 에이전트를 삭제하세요**. 남겨 둔 루틴은 더 이상 존재하지 않는 에이전트를 계속 호출하거나, 에이전트가 존재하면 토큰을 계속 사용합니다. 생성되지 않은 이름은 단순히 "not found"를 보고합니다.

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

`list` 에이전트를 삭제하기 전에 내 항목이 더 이상 표시되지 않는지 확인해야 합니다.

## 오프라인 부분 테스트

리포지토리 루트에서 실행합니다: `python -m unittest discover -v -s tests -p test_routines.py`. Azure 액세스는 필요하지 않습니다.

## 문제 해결

| 증상 | 원인 및 해결 방법 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | cron 간격이 5분 미만입니다. 다음을 사용하거나 `*/5` 그보다 긴 간격을 사용하세요. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 다음에 `azd` 만들기 명령과 함께 snake_case 파일을 전달했습니다. camelCase를 사용하거나 다음을 사용해 만드세요. `manage_routines.py`. |
| `azd` 가 다음 오류와 함께 실패함: `AzureDeveloperCLICredential: exit status 1` | 토큰 가져오기가 느립니다. 다음을 실행하고 `az` 한 번 `az account get-access-token` 다시 시도하세요. |
| `azd ai routine list` 에 "No routines found"라고 표시됨 | 서비스에 루틴이 있었지만 1.0.0에서 확인된 문제입니다. 다음을 사용하세요. `python manage_routines.py list`. |
| 일회성 루틴이 실행되지 않음 | `at` 가 과거 시각이거나 UTC 오프셋이 없거나 루틴이 비활성화되어 있습니다. |
| 실행의 `response_id` | 을 가져올 때 404가 발생함 `runs` 테스트에서 확인된 문제입니다. 대신 다음에서 실행 레코드를 읽으세요. |
| 권한 오류 | 프로젝트에서 Foundry 사용자 이상의 역할이 필요합니다. |

## 다음 단계

- 에서 루틴 실행, 비용 및 실패를 모니터링하세요. [레슨 12: 프로덕션 모니터링](../lesson-12-production-monitoring/README.md).
- 다음에서 에이전트 간 호출과 비교하세요. [레슨 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## 출처

- [루틴을 사용해 에이전트 실행 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [호스팅된 에이전트용 알림 도구 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->