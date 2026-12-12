# 강의 9: Agent Optimizer로 에이전트 최적화하기 (미리 보기)

강의 [강의 3](../lesson-3-agent-evals/README.md) 에서 에이전트를 측정했습니다. 이제 Microsoft
Foundry가 **에이전트를 대신 개선하도록 합니다**. 이 **에이전트 최적화 도구는** 작은 테스트 집합으로 에이전트를 실행하고,
답변에 점수를 매기고, 더 나은 구성을 제안해 그 구성에도 점수를 매긴 다음, 가장 좋은 구성을 알려 줍니다.
최적 구성을 검토하고 적용한 뒤 다시 배포합니다.

> **미리 보기.** 에이전트 최적화 도구와 `azd ai agent optimize` 명령은 **미리 보기**
> (Microsoft Learn에서 2026년 12월 10일 확인)을 사용한다는 것은 명령, 플래그 및 출력이 릴리스에 따라
> 변경될 수 있고,
> [Microsoft Azure 미리 보기용 추가 사용 약관이](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 적용되며, 구독이 사용 허가를 받아야 할 수 있다는 뜻입니다 (Learn에는 HTTP 400 오류가
> `optimize` "구독이 허용 목록에 없음"으로 표시되어 있습니다). 플래그를 신뢰하기 전에 도구 버전을 고정하고
> `azd ai agent optimize --help` 를 다시 읽으세요. 실행할 때마다 **모델과
> 에이전트가**, 호출되므로 요금이 발생합니다.

> **이 저장소에서 검증한 내용.** 2026년 12월 10일에 `azd` 1.40.2 및
> `azure.ai.agents` 1.3.1로 실시간 실행하여 init, deploy, invoke, `optimize` (직접 플래그, `gpt-5.1` 두
> 모델, 후보 2개,), `status`, `status --candidate`, `list`, `download`, `apply`와
> 최적 후보의 재배포 및 invoke, 그리고 정리 명령을 검증했습니다 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **실시간으로 검증하지 않음:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`이며, `cancel` 실행 중인 작업에서
> (완료된 작업에 cancel을 사용하면 오류가 반환됩니다). 오프라인 테스트에서는 명령, 플래그, 샘플 파일을 확인합니다.

## 학습 목표

이 강의를 마치면 다음을 할 수 있습니다.

- 에이전트 최적화 도구가 무엇을 변경하는지 설명하기 (지침, 도구 설명, 모델) 그리고 무엇을
  절대 변경하지 않는지 (코드, 도구 로직, 매개 변수 유형).
- 호스팅 에이전트를 **최적화에 적합하게** 준비하기 `load_config()` 및 `.agent_configs/baseline/` 폴더를 사용합니다.
- 작업 수준의 기준을 포함하는 작은 평가 데이터 세트를 작성하고 기준선, 데이터 세트,
  평가자, 목표, 후보, 상태, 적용 또는 배포, 다운로드, 취소 및 목록 조회의 루프를 실행하기.
- 결과 표를 읽고 점수 향상이 실제인지 판단하기.
- 다음 중에서 선택하기 <strong>최적화</strong>, **직접 지침 편집** 또는 **강의 3 평가 실행**.

---

## 사전 요구 사항

1. [강의 3](../lesson-3-agent-evals/README.md) (평가) 및
   [강의 4](../lesson-4-agentdeployment/README.md) (에서 소스 코드로 호스팅 에이전트를 배포했습니다).
2. 다음이 제공되는 지역의 Microsoft Foundry 프로젝트
   [호스팅 에이전트](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   호스팅 에이전트 최적화는 Norway East를 제외하고 호스팅 에이전트를 사용할 수 있는 모든 지역에서 제공됩니다.
3. 역할: **Foundry 사용자** 프로젝트에 대한 (배포, 호출 및 최적화 실행을 위한)프로젝트
   또는 모델 배포를 만들려면 더 많은 권한이 필요합니다. (소유자 또는 역할 할당 역할이 포함된 기여자).
4. 프로젝트에 있는 **`gpt-5.1` 배포** . 이 강의에서는 에이전트에 이를 사용하고, *평가 모델은*
   (답변에 점수를 매기며,) 최적화 모델은 *후보를 작성합니다* (. 세 가지 모두에)를 사용하세요. `gpt-5.1` 사용하세요.
   모델 [사용 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   을 확인한 뒤 모델 사용 계획을 세우세요.
5. 도구: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 및
   **`azure.ai.agents` 1.3.1** 확장 (`azd extension install azure.ai.agents`), Python 3.12 이상.
6. **비용.** 작업 8개, 평가자 1개, 후보 2개로 한 번 실행하면 에이전트가 다음 항목을 평가합니다.
   (기준선 1개 + 후보 2개) x 행 8개이며, 심사 모델은 모든 답변에 점수를 매깁니다. Learn의 추정 공식은
   다음에 있습니다. [에이전트 최적화 도구 비용 및 토큰 사용량](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   추정치와 포털에 표시되는 금액 모두 지출 한도가 아닙니다. 만든 리소스를 삭제하려면 (다음을 참조하세요.
   [정리](#clean-up)).

> **안전 우선.** 실행 중 최적화 도구는 **에이전트의 도구를 실제로 호출합니다**, 에이전트의
> 권한으로 실행됩니다. 실제 시스템에서 무언가를 쓰거나 보내거나 삭제하는 도구가 있는 에이전트는 절대 최적화하지 마세요.
> 이 강의의 도구는 메모리 내의 가상 데이터만 읽습니다.

---

## 1. 최적화 도구의 기능 (과 기능이 아닌 것)

최적화 도구에 다음을 제공합니다. <strong>기준선</strong> (현재 에이전트가 로드하는 구성), **데이터 세트**
(검사가 포함된 작업), <strong>평가자</strong> (점수 산정 방법) 및 <strong>목표</strong>. 그러면 다음 루프가 진행됩니다.

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| 변경하는 항목 | 변경하지 않는 항목 |
| --- | --- |
| <strong>지침</strong> (`instructions.md`) | Python 코드, 프레임워크 또는 호스팅 어댑터 |
| **도구 설명** 및 매개 변수 설명 (`tools.json`) | 도구 로직, 매개 변수 유형, 기본값 및 필수 필드 |
| <strong>기술</strong> (호스팅 에이전트에서만 사용하는 `skills/` 폴더이며 이 강의에서는 사용하지 않음) | 데이터, 지식 원본 또는 인프라 |
| <strong>모델</strong> (검색할 다른 배포를 제공하는 경우에만 `--target-model`) | 데이터 세트와 평가자 |

에이전트가 호출하는 항목은 `load_config()` 시작 시점입니다. 실행 중인 작업이 없으면 기준선을 반환하고,
작업 중에는 서비스가 *동일한 코드를* 후보에 적용하므로 후보를 시험하기 위해 코드를 편집할 필요가 없습니다.

### 어떤 에이전트 유형을 사용할까요?

Learn 개요에 따르면 **프롬프트 에이전트는** Foundry 포털에서 최적화하고, (반면 <strong>최적화</strong>
탭을 사용합니다) 그리고 **호스팅 에이전트는** Azure Developer CLI에서 최적화합니다. 이 강의에서는 CLI를 사용하므로 대상은
간단한 **호스팅 에이전트입니다**. 프롬프트 에이전트는 코드를 변경할 필요가 없고, 제출 전에 포털에서 비용 추정치를 보여 줍니다
나중에 프롬프트 에이전트에 포털을 사용해 볼 만한 좋은 이유입니다
([빠른 시작: 프롬프트 에이전트 최적화](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 최적화, 직접 편집 또는 평가 중 무엇을 선택할까요?

| 상황 | 사용할 항목 |
| --- | --- |
| 에이전트가 잘 작동하는지 아직 모르는 경우 | 먼저 [강의 3](../lesson-3-agent-evals/README.md) 평가를 실행하세요. 신뢰할 수 있는 기준선 없이 최적화하면 비용만 낭비됩니다. |
| 명확한 버그 하나 (잘못된 어조, 빠진 규칙) | 직접 지침을 편집하세요. 더 빠르고 무료입니다. |
| 여러 작업에서 작은 약점이 발견되거나 여러 가지 재작성 및 모델을 공정하게 시험하려는 경우 | 최적화 도구를 사용하세요. 모든 후보를 동일한 데이터 세트로 시험합니다. |
| 약점이 도구 코드, 데이터 또는 검색 기능에 있는 경우 | 코드나 데이터를 수정하세요. 최적화 도구는 모델이 읽는 내용만 변경합니다. |
| 에이전트의 점수가 이미 상위권에 가까운 경우 | 개선할 여지가 없습니다. Learn에서는 0.03 미만의 개선을 "노이즈"라고 합니다. |

---

## 2. 샘플: 의도적으로 성능을 낮춘 온보딩 에이전트

`onboarding-agent/` 는 가상의 회사용 소규모 호스팅 에이전트입니다. (Contoso)입니다. 이 에이전트에는 세 가지
읽기 전용 도구가 있으며 (동료 찾기, 학습 경로 찾기, 체크리스트 가져오기를 수행합니다). 기준선은 다음과 같은 부분에서 약합니다.
따라서 최적화 도구가 개선할 부분이 있습니다.

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` 전체 통합은 다음과 같습니다.

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

기준선 지침에 "열 단어 이하"라고 되어 있어 에이전트는 체크리스트를 나열하거나
작동하는 코드를 반환할 수 없습니다. 따라서 각 작업의 `ground_truth` 기준에 따른 완성도가 낮습니다. 최적화 도구가 해결하는 격차가 바로 이것입니다.

### 데이터 세트

데이터 세트는 **JSONL**: 형식으로, 각 줄에 고유한 `name`값과 `query`값, 그리고 선택적 작업 수준
`criteria` (항목(각각 `name` 및 구체적이고 테스트 가능한 `instruction`)항목)이 들어갑니다. 선택한 평가자는 모든
작업에서 실행되며, 기준은 작업별 검사를 추가합니다.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

학습하는 동안 작업을 3~10개로 유지하세요. 경계 사례도 포함하세요. (알 수 없는 주제, 범위를 벗어난
요청)등 약한 지침이 실패하는 상황을 포함하세요.

---

## 3. 실습

모든 작업은 `lesson-9-agent-optimizer`에서 실행하세요. 다음을 사용합니다. **새롭고 고유한 에이전트 이름**. Foundry 에이전트는
프로젝트 내에서 이름이 고유해야 하므로 이름을 재사용하면 해당 에이전트의 새 버전이 만들어집니다.

### 1단계. azd 프로젝트를 만들고 기준선 배포

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*관찰 결과: 기준선은 간결하게, 열 단어 이하로 답변합니다.*

> 만약 `init` 에서 로그인되지 않았다고 표시되거나 GitHub에서 템플릿을 복제하려고 하면,
> Git 저장소 안에서 (이 과정의 저장소를 복제한 위치에서) 다시 시도하세요. 다음을 사용하면 `--debug` 성공했지만
> 단순 호출은 실패했습니다. 문서화된 동작이 아니라 저희 환경에서 발생한 일시적인 로그인 문제였습니다.

### 2단계. 최적화 도구 실행

가장 간단한 형식은 데이터 세트와 평가자를 직접 전달합니다. `builtin.task_adherence` 은
에이전트가 요청된 작업을 수행했는지 판단하고, `builtin.response_completeness` 는 각 답변을
행의 `ground_truth`와 비교하여 지나치게 간결한 기준선을 드러냅니다.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| 플래그 | 의미 |
| --- | --- |
| `--dataset` | 로컬 JSONL 파일 또는 등록된 데이터 세트(예: `name:version`. |
| `--evaluator` | 기본 제공 평가자 또는 사용자 지정 평가자입니다. 플래그를 반복해 여러 평가자를 추가합니다. |
| `--eval-model` | 답변에 <strong>점수를</strong> 매기는 모델입니다. |
| `--optimize-model` | 후보를 <strong>작성하는</strong> 모델입니다 (`gpt-5.1` 이 과정에서는). 필수입니다. |
| `--goal` | `improve_quality` (기본값) 또는 `reduce_cost`. |
| `--max-candidates` | 생성할 후보 수입니다. Learn에 따르면 후보 2개는 약 5~10분이 걸리며 기본값은 5입니다. |
| `--target-model` | 서비스 모델로 검색할 다른 배포입니다. 다음과 함께 사용하세요. `--goal reduce_cost`. 에이전트의 현재 모델과 동일한 모델은 제외됩니다. |
| `--no-wait` | 작업을 기다리는 대신 제출하고 작업 ID를 반환합니다. |

> `azd` 1.40.2에서는 `azure.ai.agents` 1.3.1 **기존 에이전트를 거부합니다 `eval.yaml`**. 이전
> 메모에 해당 항목이 있다면 다음을 사용해 평가를 만드세요. `azd ai eval init` (다음을 참조하세요.
> [평가 데이터 세트 및 평가자 만들기](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> 를 전달하거나, `--eval <name>`를 사용하세요 `--config` 최적화 요청 파일과 함께.

### 3단계. 실행 모니터링

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

작업 8개에서 후보 2개를 실행하면 약 8~16분이 걸립니다. 검증을 완료하기 전에 검색이 멈추면 후보 상태가 `-`
로 표시될 수 있지만, 실행 자체는 성공합니다.

### 4단계. 후보 검토

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5단계. 최적 후보 적용, 차이 검토, 재배포

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 는 후보를 `.agent_configs/<candidate-id>/` 에 기록하고 `azd deploy` 배포합니다.
`azd ai agent optimize deploy --candidate <candidate-id>` 는 파일을 건드리지 않고
API를 통해 직접 버전을 만듭니다. Learn에서는 `apply` 그런 다음 `deploy` 간단한
테스트 이상의 작업에는 변경 사항을 검토하고 소스 제어에 기록할 수 있으므로 이를 권장합니다.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6단계. 기준선과 최적화 결과 비교

같은 질문을 다시 호출하고 1단계의 결과와 비교하세요.

### 7단계. 실행 관리

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 은 작업이 대기 중이거나 진행 중일 때만 작동합니다. `download` 은 후보가 다음과 같이
선언하는 파일을 가져옵니다. (예를 들어 추적 분석 보고서)입니다. 경로는
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 결과 읽기

검증에서 실제로 실행한 결과 (작업 8개, 평가자 2개, `--max-candidates 2`약 16분):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

결과를 읽는 방법:

- 점수는 0.0~1.0의 종합 점수입니다. Learn은 0.03 미만의 향상을 잡음으로 간주합니다. 이 향상도
  (+0.28) 는 크지만, **8개 작업**, 에서 나온 것이므로 증거가 아니라 신호로 받아들이세요.
- **작업당 비용** 도 중요합니다. 승자는 기준 에이전트보다 작업당 비용이 약 2.7배 더 듭니다.
- **배포하기 전에 diff를 검토하세요.** 승리한 지침은 한 줄에서 약 66줄로 늘어났고
  데이터 세트에서 가져온 이름과 답변을 인용했습니다. 이는 **테스트 세트에 과적합된 것**.
  이므로, 최적화 프로그램이 본 적 없는 작업으로 적용된 에이전트를 다시 테스트하세요 (분리된 파일이나 Lesson 3
  평가) 를 거친 뒤 배포하세요.
- 모든 후보의 점수가 기준 에이전트보다 낮다면 배포하지 마세요. 그것도 유효한 결과입니다.
- 기준 에이전트의 점수가 이미 1.0이면 작업이 일찍 종료됩니다 (“모든 후보가 이미
  만점을 달성함”)을 뜻합니다. 두 번의 검증 실행에서 이를 확인했습니다. 기준 에이전트가 이미 평가 기준을 충족하면
  최적화 프로그램은 개선할 부분이 없으므로 데이터 세트를 더 어렵게 만들거나 최적화를 건너뛰세요.

검증에서 얻은 실용적인 결과:

- `builtin.task_adherence` 만으로도 간결한 기준 에이전트가 1.0점을 받았습니다. 에이전트가 자체
  지침을 따랐기 때문입니다. 여기에 `builtin.response_completeness` 를 추가하고 각 행에 `ground_truth` 를 더하자
  약점이 드러났습니다. 개선하려는 항목을 측정하는 평가기를 선택하세요.
- 다운로드한 작업별 결과에서 평가자의 판단 근거는 작업 수준의
  `criteria`을 인용하지 않았으므로 판단 근거에만 의존하지 말고 `ground_truth` 및 평가기를 사용하세요.
- 한 실행에서는 도구만 사용하는 후보의 점수가 기준 에이전트보다 낮았습니다. 후보가 더 나쁠 수도 있습니다.
- `apply` 을 기록하고 `.agent_configs/<candidate>/`와 `baseline_opt_<job>` 백업 폴더를 만들며
  `OPTIMIZATION_CANDIDATE_ID` 서비스 아래에 `env` 를 설정합니다. 이 `azure.yaml`를 사용해
  `load_config()` 는 후보를 선택합니다. `azd deploy <service-name>`.
- CLI는 `metadata.yaml` 를 키 `tool_file` (단수형).
- `azd ai agent init` 를 사용해 프로젝트의 엔드포인트를 기록했습니다 `azure.yaml`; 이 파일은 소스 제어에서 제외하세요.

---

## 정리

최적화 작업을 실행하면 프로젝트에 리소스가 남습니다. 완료한 뒤 삭제하세요:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

azd 프로젝트 폴더에서 실행하세요. `<service-name>` 는 `services:` 아래에 있는 키이며 `azure.yaml`,
배포된 에이전트의 키와 다를 수 있습니다 `name:`. azd는 에이전트 이름이 서비스 이름과 같지 않으면 이를 거부합니다. 다음을 유지하세요:
서비스 이름 `--force` 에이전트가 호출된 뒤에는 이를 유지하세요. 그렇지 않으면 세션이 삭제를 막아 서비스가
HTTP 409를 반환할 수 있습니다.

생성되는 것은 에이전트뿐만이 아닙니다. 각 작업은 또한 다음 항목을 등록합니다: <strong>평가</strong>
(`agent_optimization_eval_...`)하나, `opt-inline-...` **데이터 세트**, 하나, 그리고 `eval-data-<timestamp>`
각 평가 실행마다 하나의 데이터 세트를 생성합니다. 이 강의의 검증에서는 작업 3개로 평가 3개와
데이터 세트 43개 (평가 실행 40개)를 남겼습니다. 평가 명령은 `azure.ai.evaluations`
확장 프로그램에서 제공되고, 데이터 세트 명령은 별도의 `azure.ai.dataset` 확장 프로그램에서 제공됩니다. 두 확장 프로그램 모두
<strong>베타</strong>, 이며 `microsoft.foundry` 패키지에는 어느 것도 포함되어 있지 않습니다. 이를 설치한 다음
azd 프로젝트 폴더에서 남은 항목을 삭제하세요:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

평가를 삭제하면 실행 기록은 삭제되지만 데이터 세트는 남으므로 둘 다 삭제해야 합니다. 다음 `eval-data-`
접두사는 다른 `azd ai eval` 워크플로에서 남긴 데이터 세트에도 사용됩니다. 예를 들어
[Lesson 13](../lesson-13-agent-cicd/README.md)에 해당합니다. 따라서 접두사로 삭제하기 전에 데이터 세트를 열어 행과 생성
시간을 확인하세요. 1.3.1에는 `optimize delete` 명령이 없으므로 작업은
`optimize list` 기록에 남습니다.

---

## 문제 해결

| 증상 | 가능한 원인 | 해결 방법 |
| --- | --- | --- |
| `optimize` 에서 HTTP 400을 반환함 | 구독에서 미리 보기 기능이 허용되지 않음 | Microsoft 담당자에게 액세스 권한을 요청하세요 (Learn). |
| `legacy optimization/eval configuration is not supported` | 레거시 에이전트 `eval.yaml` 또는 최상위 `--config` 키가 있는 `agent` 파일 | 플래그, `--eval`또는 최신 최적화 요청 파일을 사용하세요. |
| `a dataset is required` / `at least one evaluator is required` | 누락된 `--dataset` 또는 `--evaluator` | 둘 다 전달하세요. |
| `optimization_model ... required` | 없음 `--optimize-model` | 배포된 모델을 전달하세요. `gpt-5.1` 모델. |
| 시작 시 구성을 찾을 수 없음 | `.agent_configs/baseline` 가 배포되지 않음 | 폴더를 `main.py` 옆에 두고, `.agentignore`. |
| 작업이 멈춤 | 서비스 문제 | `azd ai agent optimize cancel <operation-id>` 한 뒤 다시 시도하세요. |
| HTTP 429 | 공유 모델 할당량 | 기다렸다가 다시 시도하세요. 행과 후보 수를 줄이세요. |

---

## 출처

- [에이전트 최적화 프로그램이란?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [에이전트 최적화 프로그램에 맞게 에이전트 준비하기](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [에이전트 지침, 기술, 도구 및 모델 최적화하기](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [평가 데이터 세트 및 평가기 만들기](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [에이전트 최적화 프로그램 비용 및 토큰 사용량](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [빠른 시작: 호스팅된 에이전트 최적화하기](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 다음 단계

- 돌아가기: [Lesson 3: 에이전트 평가](../lesson-3-agent-evals/README.md) 에서 더 강력한 평가기를 만드세요.
- 계속 진행: [Lesson 12: 프로덕션 모니터링](../lesson-12-production-monitoring/README.md) 에서 프로덕션 환경의 최적화된 에이전트를 모니터링하세요.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->