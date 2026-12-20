# 레슨 9: Agent Optimizer로 에이전트 최적화 (미리 보기)

레슨 [레슨 3](../lesson-3-agent-evals/README.md) 에서 에이전트를 측정했습니다. 이제 Microsoft
Foundry가 **에이전트를 개선하도록 합니다**. 은 **에이전트 최적화 도구** 가 소규모 테스트 세트로 에이전트를 실행하고,
답변을 채점한 뒤 더 나은 구성을 제안하고, 제안된 구성도 채점해 어느 구성이 가장 좋은지 알려줍니다.
최고 구성을 검토하고 적용한 다음 다시 배포합니다.

> **미리 보기.** 에이전트 최적화 도구와 `azd ai agent optimize` 명령은 **미리 보기**
> (Microsoft Learn 확인일: 2026년 12월 10일). 이는 명령, 플래그 및 출력이
> 릴리스마다 달라질 수 있다는 뜻입니다. 따라서
> [Microsoft Azure 미리 보기용 추가 사용 약관](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 이 적용되며, 구독이 사용 허용 목록에 추가되어야 할 수 있습니다 (Learn에는 HTTP 400 오류가
> `optimize` 에 대해 "구독이 허용 목록에 없음"으로 표시됩니다). 플래그에 의존하기 전에 도구 버전을 고정하고
> `azd ai agent optimize --help` 을 다시 확인하세요. 실행할 때마다 **모델을 호출하며
> 에이전트**, 사용 요금이 발생합니다.

> **이 리포지토리에서 검증한 항목.** 2026년 12월 10일, `azd` 1.40.2 및
> `azure.ai.agents` 1.3.1로 라이브 실행하여 init, deploy, invoke, `optimize` (직접 플래그, `gpt-5.1` 두
> 모델 모두, 후보 2개), `status`, `status --candidate`, `list`, `download`, `apply`,
> 최고 후보 재배포 및 invoke, 정리 명령을 확인했습니다 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **라이브 검증 안 됨:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, 그리고 `cancel` 실행 중인 작업의
> (완료된 작업에서 cancel을 실행하면 오류가 반환됩니다). 오프라인 테스트에서는 명령, 플래그 및 샘플 파일을 확인합니다.

## 학습 목표

이 레슨을 마치면 다음을 할 수 있습니다.

- 에이전트 최적화 도구가 변경하는 항목을 설명합니다 (지침, 도구 설명, 모델) 과 변경하지 않는 항목을 설명합니다
  절대 변경하지 않는 항목 (코드, 도구 로직, 매개 변수 유형).
- 호스팅 에이전트를 **최적화에 적합하게** 만듭니다. 이를 위해 `load_config()` 와 `.agent_configs/baseline/` 폴더를 사용합니다.
- 작업 수준 기준이 포함된 소규모 평가 데이터 세트를 작성하고 기준선, 데이터 세트,
  평가자, 목표, 후보, 상태, 적용 또는 배포, 다운로드, 취소 및 목록 확인의 과정을 실행합니다.
- 결과 표를 읽고 점수 향상이 실제인지 판단합니다.
- 다음 중에서 선택합니다. <strong>최적화하기</strong>, **직접 지침 수정하기** 또는 **레슨 3 평가 실행하기**.

---

## 필수 조건

1. [레슨 3](../lesson-3-agent-evals/README.md) (평가) 및
   [레슨 4](../lesson-4-agentdeployment/README.md) (에서 소스 코드로 호스팅 에이전트를 배포했습니다).
2. Microsoft Foundry 프로젝트. 다음 지역에 있어야 합니다.
   [호스팅 에이전트를 사용할 수 있는 지역](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   호스팅 에이전트 최적화는 Norway East를 제외하고 호스팅 에이전트를 사용할 수 있는 모든 지역에서 사용할 수 있습니다.
3. 역할: **Foundry 사용자** 프로젝트에서 (배포, 호출 및 최적화 실행에 필요합니다).
   프로젝트를 만들거나 모델 배포를 만들려면 더 높은 권한이 필요합니다. (소유자 또는 역할 할당 역할이 추가된 기여자).
4. 프로젝트에 **`gpt-5.1` 배포** 가 있어야 합니다. 이 레슨에서는 이를 에이전트, *평가 모델*
   (은 답변을 채점하고) 및 *최적화 모델* (은 후보 구성을 작성하는 데 사용합니다). 세 항목 모두에 `gpt-5.1` 을 사용하세요.
   모델을 기준으로 계획을 세우기 전에 [모델 사용 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   을 확인하세요.
5. 도구: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 및
   **`azure.ai.agents` 1.3.1** 확장 (`azd extension install azure.ai.agents`), Python 3.12 이상.
6. **비용.** 작업 8개, 평가자 1개, 후보 2개를 사용한 한 번의 실행에서는 다음 횟수만큼 에이전트를 평가합니다.
   (기준선 1회 + 후보 2개) x 8행이며, 평가자는 모든 답변을 채점합니다. Learn의 예상 비용 산출 공식은
   에 나와 있습니다. [에이전트 최적화 도구 비용 및 토큰 사용량](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   예상 비용이나 포털에 표시된 금액은 지출 한도가 아닙니다. 만든 리소스를 삭제하세요 (자세한 내용은
   [정리](#clean-up)).

> **안전이 우선입니다.** 실행 중에 최적화 도구는 **실제로 에이전트의 도구를 호출합니다**, 에이전트의
> 권한으로 호출합니다. 실제 시스템에서 무언가를 쓰거나 전송하거나 삭제하는 도구가 있는 에이전트는 절대 최적화하지 마세요.
> 이 레슨의 도구는 메모리에만 있는 가상의 데이터를 읽을 뿐입니다.

---

## 1. 최적화 도구가 하는 일 (과 하지 않는 일)

최적화 도구에 다음을 제공합니다. **기준 구성** (현재 에이전트가 로드하는 구성), **데이터 세트**
(검사가 포함된 작업), <strong>평가자</strong> (채점 방법) 및 <strong>목표</strong>. 그러면 다음 과정을 반복합니다.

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
| <strong>기술</strong> (— `skills/` 폴더; 호스팅 에이전트에만 해당하며 이 레슨에서는 사용하지 않음) | 데이터, 지식 원본 또는 인프라 |
| <strong>모델</strong> (검색 대상으로 다른 배포를 제공한 경우에만 `--target-model`) | 데이터 세트와 평가자 |

에이전트 호출은 `load_config()` 시작 시 이루어집니다. 실행 중인 작업이 없으면 기준 구성을 반환하고, 실행 중에는
서비스가 *동일한 코드* 를 후보 구성에 연결하므로 후보를 시험하려고 코드를 수정할 필요가 없습니다.

### 어떤 유형의 에이전트를 사용할까요?

Learn 개요에 따르면 **프롬프트 에이전트** 는 Foundry 포털에서 최적화됩니다 (— <strong>최적화</strong>
탭에서) 그리고 **호스팅 에이전트** 는 Azure Developer CLI에서 최적화됩니다. 이 레슨에서는 CLI를 사용하므로 대상은 다음과 같습니다.
간단한 **호스팅 에이전트**. 프롬프트 에이전트는 코드를 변경할 필요가 없으며 제출하기 전에 포털에서 비용 예상치를 보여 줍니다
따라서 나중에 프롬프트 에이전트에 포털을 사용해 보는 것도 좋습니다
([빠른 시작: 프롬프트 에이전트 최적화](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 최적화, 직접 편집 또는 평가 중 무엇을 선택할까요?

| 상황 | 사용할 항목 |
| --- | --- |
| 에이전트가 제대로 작동하는지 아직 모르는 경우 | 먼저 [레슨 3](../lesson-3-agent-evals/README.md) 평가를 실행하세요. 신뢰할 수 있는 기준선 없이 최적화하면 비용만 낭비됩니다. |
| 명확한 버그 하나 (잘못된 어조, 누락된 규칙) | 직접 지침을 수정하세요. 더 빠르고 무료입니다. |
| 여러 작업에 걸쳐 작은 문제가 많거나 여러 재작성 및 모델을 공정하게 시험하려는 경우 | 최적화 도구: 모든 후보를 동일한 데이터 세트로 시험합니다. |
| 문제가 도구 코드, 데이터 또는 검색에 있는 경우 | 코드나 데이터를 수정하세요. 최적화 도구는 모델이 읽는 내용만 변경합니다. |
| 에이전트 점수가 이미 상위권인 경우 | 얻을 것이 없습니다. Learn은 0.03 미만의 향상을 "잡음"으로 봅니다. |

---

## 2. 샘플: 일부러 성능을 낮춘 온보딩 에이전트

`onboarding-agent/` 는 가상의 회사용 소규모 호스팅 에이전트입니다. (Contoso)입니다. 에이전트에는 세 가지
읽기 전용 도구가 있습니다. (동료 검색, 학습 경로 검색, 체크리스트 가져오기). 기준 구성은
최적화 도구가 수정할 수 있도록 의도적으로 약하게 만들었습니다.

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

`main.py` 통합의 전부입니다.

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

기준 지침에 "열 단어 이하"라고 되어 있어 에이전트는 체크리스트를 나열하거나
작동하는 코드를 반환할 수 없습니다. 따라서 각 작업의 `ground_truth` 기준에 따른 완성도가 낮습니다. 최적화 도구는 이러한 격차를 줄입니다.

### 데이터 세트

데이터 세트는 **JSONL 형식이며,**: 각 줄에 고유한 `name`과 `query`그리고 선택적 작업 수준
`criteria` (을 포함하고, 각 기준은 `name` 구체적이고 테스트 가능한 `instruction`)을 추가합니다. 선택한 평가자는 모든
작업에 실행되며, 기준은 작업별 검사를 추가합니다.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

익숙해지는 동안에는 작업을 3~10개로 유지하세요. 다음과 같은 가장자리 사례를 포함하세요. (알 수 없는 주제, 범위를 벗어난
요청). 지침이 약하면 이런 사례에서 문제가 드러나기 때문입니다.

---

## 3. 실습

모든 작업은 `lesson-9-agent-optimizer`에서 실행하세요. 다음과 같은 **새롭고 고유한 에이전트 이름**. Foundry 에이전트는
프로젝트 내에서 이름이 고유해야 합니다. 따라서 이름을 재사용하면 해당 에이전트의 새 버전이 만들어집니다.

### 1단계. azd 프로젝트를 만들고 기준 구성을 배포합니다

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

*관찰 결과: 기준 구성은 간결하게, 열 단어 이하로 답변합니다.*

> 다음과 같은 경우 `init` 로그인되어 있지 않다는 메시지가 표시되거나 GitHub에서 템플릿을 복제하려고 하면,
> Git 리포지토리 안에서 (이 과정의 클론을 사용하여) 다시 시도하세요. 저희 환경에서는 `--debug` 를 사용했을 때 성공했습니다.
> 일반 호출은 성공하지 못했습니다. 이는 저희 환경에서 발생한 간헐적인 로그인 문제였으며 문서화된 동작은 아닙니다.

### 2단계. 최적화 도구를 실행합니다

가장 간단한 방법은 데이터 세트와 평가자를 직접 전달하는 것입니다. `builtin.task_adherence` 은
에이전트가 요청을 수행했는지 판단하고, `builtin.response_completeness` 은 각 답변을
행의 `ground_truth`와 비교합니다. 이를 통해 지나치게 간결한 기준 구성의 문제가 드러납니다.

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
| `--dataset` | 로컬 JSONL 파일 또는 다음과 같이 등록된 데이터 세트 `name:version`. |
| `--evaluator` | 기본 제공 또는 사용자 지정 평가자입니다. 플래그를 반복하여 평가자를 추가할 수 있습니다. |
| `--eval-model` | 답변을 <strong>채점하는</strong> 모델입니다. |
| `--optimize-model` | 후보를 <strong>작성하는</strong> 모델입니다 (`gpt-5.1` 이 과정에서는). 필수입니다. |
| `--goal` | `improve_quality` (기본값) 또는 `reduce_cost`. |
| `--max-candidates` | 생성할 후보 수입니다. Learn 기준으로 후보 2개는 약 5~10분이 걸립니다. 기본값은 5입니다. |
| `--target-model` | 서비스 모델로 검색할 다른 배포입니다. 다음과 함께 사용하세요. `--goal reduce_cost`. 에이전트의 현재 모델과 같은 모델은 제외됩니다. |
| `--no-wait` | 작업을 제출하고 기다리는 대신 작업 ID를 반환합니다. |

> `azd` 1.40.2에서 `azure.ai.agents` 1.3.1 **기존 에이전트는 거부됩니다 `eval.yaml`**. 이전
> 메모에 해당 내용이 있다면 다음을 사용하여 평가를 만드세요. `azd ai eval init` (참고:
> [평가 데이터 세트 및 평가자 만들기](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> 를 전달하거나 `--eval <name>`를 사용하세요 `--config` 최적화 요청 파일과 함께.

### 3단계. 실행을 지켜봅니다

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

작업 8개에서 후보 2개를 처리하는 실행은 약 8~16분이 걸립니다. 검색이 검증을 마치기 전에 중단되면 후보에 `-`
가 표시될 수 있지만, 실행은 계속 성공합니다.

### 4단계. 후보를 검토합니다

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5단계. 최상의 후보를 적용하고 차이를 검토한 다음 재배포합니다

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 은 후보를 `.agent_configs/<candidate-id>/` 에 기록하고 `azd deploy` 이를 배포합니다.
`azd ai agent optimize deploy --candidate <candidate-id>` 는 파일을 건드리지 않고
API를 통해 직접 버전을 만듭니다. Learn은 `apply` 그런 다음 `deploy` 간단한
테스트를 넘어서는 모든 작업에 사용할 것을 권장합니다. 변경 사항을 검토하고 소스 제어에 저장할 수 있기 때문입니다.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6단계. 기준 구성과 최적화된 구성을 비교합니다

같은 질문을 다시 호출하여 1단계의 결과와 비교합니다.

### 7단계. 실행을 관리합니다

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 은 작업이 대기 중이거나 진행 중일 때만 작동합니다. `download` 은 후보가 선언한 파일을 가져옵니다
예를 들면 (추적 분석 보고서)입니다. 경로는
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

읽는 방법:

- 점수는 0.0부터 1.0까지의 종합 점수입니다. Learn에서는 0.03 미만의 향상을 노이즈로 간주합니다. 이 향상은
  (+0.28) 크지만 **8개 작업에 대한 결과이므로**, 확증이 아니라 신호로 보세요.
- **작업당 비용** 도 중요합니다. 우승 후보의 작업당 비용은 기준선보다 약 2.7배 높습니다.
- **배포하기 전에 차이를 검토하세요.** 우승한 지침은 한 줄에서 약 66개 단어로 늘어났고
  데이터 세트에서 가져온 이름과 답변도 인용했습니다. 이는 **테스트 세트에 대한 과적합**.
  입니다. 적용된 에이전트를 최적화 도구가 본 적 없는 작업으로 다시 테스트하세요 (보류 파일이나 Lesson 3
  평가) 를 거친 뒤 배포하세요.
- 모든 후보의 점수가 기준선보다 낮으면 배포하지 마세요. 그것도 유효한 결과입니다.
- 기준선 점수가 이미 1.0이면 작업이 일찍 종료됩니다 ("모든 후보가 이미
  만점을 달성")하기 때문입니다. 두 차례의 검증 실행에서 이를 확인했습니다. 기준선이 이미 평가자의 기준을 충족하면
  최적화 도구가 개선할 것이 없으므로 데이터 세트를 더 어렵게 만들거나 최적화를 건너뛰세요.

검증에서 얻은 실용적인 결과:

- `builtin.task_adherence` 만으로도 간결한 기준선에 1.0점을 줬습니다. 에이전트가 실제로 자신의
  지침을 따랐기 때문입니다. 여기에 `builtin.response_completeness` 와 행마다 `ground_truth` 를 추가하자 약점이 드러났습니다. 개선하려는 항목을 측정하는 평가자를 선택하세요.
  원하는 것을 측정하는 평가자를 선택하세요.
- 다운로드한 작업별 결과에서 평가자의 근거는 작업 수준의
  `criteria`를 인용하지 않았으므로, 그것만 믿지 말고 `ground_truth` 와 평가자를 사용하세요.
- 한 번의 실행에서는 도구만 사용하는 후보의 점수가 기준선보다 낮았습니다. 후보의 성능이 더 나쁠 수도 있습니다.
- `apply` 을 기록하고 `.agent_configs/<candidate>/`, `baseline_opt_<job>` 백업 폴더를 만들며
  `OPTIMIZATION_CANDIDATE_ID` 서비스 아래에 `env` 를 설정합니다 `azure.yaml`. 이것이
  `load_config()` 이후 후보를 선택하는 방식입니다. `azd deploy <service-name>`.
- CLI는 `metadata.yaml` 키를 사용해 `tool_file` (단수형으로 다시 씁니다).
- `azd ai agent init` 프로젝트 엔드포인트를 `azure.yaml`에 기록하므로 해당 파일을 소스 제어에서 제외하세요.

---

## 정리

최적화 작업을 실행하면 프로젝트에 리소스가 남습니다. 작업을 마치면 삭제하세요:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

azd 프로젝트 폴더에서 실행하세요. `<service-name>` 아래의 키는 `services:` 에 있으며 `azure.yaml`,
배포된 에이전트의 키와 다를 수 있습니다 `name:`입니다. azd는 에이전트 이름이 동시에
서비스 이름이 아닌 경우 이를 거부합니다. 다음 항목은 `--force` 에이전트를 호출한 후에도 유지하세요. 이 항목이 없으면 서비스가
HTTP 409를 반환할 수 있습니다. 세션이 삭제를 막기 때문입니다.

생성되는 것은 에이전트뿐만이 아닙니다. 각 작업은 <strong>평가</strong>
(`agent_optimization_eval_...`)하나와 `opt-inline-...` **데이터 세트**, 하나를 등록하며 `eval-data-<timestamp>`
평가 실행마다 데이터 세트도 하나씩 만듭니다. 이 강의의 검증에서는 작업 3개로 평가 3개와
데이터 세트 43개 (평가 실행 40개)가 남았습니다. 평가 명령은 `azure.ai.evaluations`
확장 기능에서 제공되고, 데이터 세트 명령은 별도의 `azure.ai.dataset` 확장 기능에서 제공됩니다. 두 확장 기능은 모두
<strong>베타</strong>, 이며 `microsoft.foundry` 패키지에는 어느 것도 포함되어 있지 않습니다. 설치한 다음
azd 프로젝트 폴더에 남은 항목을 삭제하세요:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

평가를 삭제하면 실행은 삭제되지만 데이터 세트는 남으므로 둘 다 삭제하세요. 또한 `eval-data-`
접두사는 다른 `azd ai eval` 워크플로에서 남긴 데이터 세트에도 사용됩니다. 예를 들어
[Lesson 13](../lesson-13-agent-cicd/README.md)에서 생성된 데이터 세트가 있습니다. 따라서 접두사로 삭제하기 전에 데이터 세트를 열어 행과 생성
시간을 확인하세요. 1.3.1에는 `optimize delete` 명령이 없으므로 작업은
`optimize list` 기록에 남습니다.

---

## 문제 해결

| 증상 | 가능성이 높은 원인 | 해결 방법 |
| --- | --- | --- |
| `optimize` 에서 HTTP 400을 반환함 | 미리 보기 구독이 허용되지 않음 | Microsoft 담당자에게 액세스 권한을 요청하세요 (Learn). |
| `legacy optimization/eval configuration is not supported` | 레거시 에이전트 `eval.yaml` 또는 최상위 `--config` 키가 있는 `agent` 파일 | 플래그를 사용하거나 `--eval`최신 최적화 요청 파일을 사용하세요. |
| `a dataset is required` / `at least one evaluator is required` | 이 누락됨 `--dataset` 또는 누락됨 `--evaluator` | 둘 다 전달하세요. |
| `optimization_model ... required` | 없음 `--optimize-model` | 배포된 모델을 전달하세요. `gpt-5.1` 모델. |
| 시작 시 구성을 찾을 수 없음 | `.agent_configs/baseline` 이 배포되지 않음 | 폴더를 `main.py` 옆에 두고 소스 제어에서 제외하세요 `.agentignore`. |
| 작업이 멈춤 | 서비스 문제 | `azd ai agent optimize cancel <operation-id>` 그런 다음 다시 시도하세요. |
| HTTP 429 | 공유 모델 할당량 | 기다렸다가 다시 시도하세요. 행과 후보 수를 줄이세요. |

---

## 출처

- [에이전트 최적화 도구란 무엇인가요?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [에이전트 최적화 도구를 사용할 수 있도록 에이전트 준비하기](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [에이전트 지침, 기술, 도구 및 모델 최적화하기](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [평가 데이터 세트와 평가자 만들기](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [에이전트 최적화 도구의 비용과 토큰 사용량](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [빠른 시작: 호스팅된 에이전트 최적화하기](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 다음 단계

- 돌아가기: [Lesson 3: 에이전트 평가](../lesson-3-agent-evals/README.md) 더 강력한 평가자를 만들려면
- 계속해서 [Lesson 12: 프로덕션 모니터링](../lesson-12-production-monitoring/README.md) 프로덕션에서 최적화된 에이전트를 모니터링하려면

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->