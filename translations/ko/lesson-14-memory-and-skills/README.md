# 레슨 14: Foundry 에이전트를 위한 장기 메모리 및 재사용 가능한 기술 (미리 보기)

> **상태: 미리 보기. 2026년 12월 10일 Learn에서 확인.** 메모리 저장소, 메모리 검색 도구, Foundry
> 기술 및 Microsoft Copilot 하네스는 모두 미리 보기 기능입니다. 이름, 제한 사항 및 지역은
> 변경될 수 있습니다. 자세한 내용은 [Microsoft Azure 미리 보기 보충 사용 약관](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## 학습할 내용

- 방법 **메모리 저장소** 가 대화 간에 사용자 정보를 유지하는지, 그리고 이것이
  대화 저장소 [레슨 5](../lesson-5-hosted-agents-production/README.md).
- 사용자별로 메모리 범위를 지정하고, 메모리 검색 도구를 사용해 에이전트에 연결하고,
  사용자의 메모리를 삭제하는 방법
- 방법 <strong>기술</strong> (버전이 지정된 `SKILL.md` 패키지), 버전 2를 게시하고 고정된
  버전을 에이전트에 연결합니다.
- 기술이 [레슨 6](../lesson-6-toolbox/README.md).

## 필수 조건

| 필요 항목 | 세부 정보 |
|------|--------|
| Foundry 프로젝트 | 메모리를 지원하는 지역의 Microsoft Foundry 프로젝트 (및 기술 연결 단계의 Copilot 하네스). Learn 페이지에서 확인하세요 [출처](#sources). |
| 역할 | 프로젝트의 Foundry 사용자 |
| 채팅 모델 | 하나의 `gpt-5.1` 배포 (`FOUNDRY_MODEL`) |
| 임베딩 모델 | 동일한 프로젝트의 임베딩 배포 (`MEMORY_EMBEDDING_MODEL`). Learn의 예에서는 `text-embedding-3-small`를 사용합니다. 선택하기 전에 모델 지원 종료 일정을 확인하세요. |
| 도구 | Python 3.12 이상, Azure CLI 로그인 (`az login`), `azd` 1.40.2 이상 및 `azure.ai.skills` 1.0.1 확장 |
| 패키지 | `pip install -r requirements.txt` (사용 `azure-ai-projects` 2.11.0) |
| 비용 | 임베딩 배포, 모델 호출 및 메모리 추출에는 요금이 부과됩니다. 용량을 작게 유지하고 마지막에 정리하세요. |

## 1. 개념

### 메모리와 대화 기록 비교

| | 대화 저장소 (레슨 5) | 메모리 저장소 (이 레슨, 미리 보기) | 직접 저장하는 기록 |
|---|---|---|---|
| 포함 내용 | 한 대화의 모든 차례 | 정리된 사용자 정보, 요약 및 학습된 지침 | 직접 설계한 내용 |
| 수명 | 대화 하나 | 사용자별 키를 사용해 여러 대화에 걸쳐 저장 `scope` | 삭제할 때까지 |
| 추출 | 없음 (재생) | 채팅 모델이 자동으로 처리한 다음 검색을 위해 임베딩 | 직접 작성 |
| 필요 항목 | 대화 ID | 채팅 모델, 임베딩 모델, 사용자별 범위 | 데이터베이스 및 검색 코드 |
| 삭제 | 대화 삭제 | `delete_scope` 사용자별로 삭제하거나 저장소 삭제 | 사용자 코드 |

에이전트가 <em>학습한</em> 개인 정보를 메모리에 사용하세요. 선별된
회사 지식에는 Foundry IQ 또는 AI Search를 사용하고, 사용자 자신의 문서에는 파일 검색을 사용하세요.

### 기술, 도구 및 MCP 비교

| | 도구 또는 MCP 서버 ([레슨 6](../lesson-6-toolbox/README.md)) | 기술 (이 레슨, 미리 보기) |
|---|---|---|
| 정의 | 호출 가능한 엔드포인트로, <em>작업을</em> 수행합니다 | 다음이 포함된 폴더 `SKILL.md` 모델에 <em>방법을</em> 설명하는 파일 |
| 버전 관리 | 도구 상자 버전 | 변경 불가능한 기술 버전 및 변경 가능한 기본 버전 |
| 코드 실행 | 예, 서버에서 | 아니요, 지침입니다 (및 선택적 참조 파일) |

기술은 Microsoft Copilot 하네스를 사용하는 프롬프트 에이전트에 고정할 수 있습니다 (미리 보기), 연결하거나
도구 상자에 추가하거나 에이전트 프로젝트에 다운로드할 수 있습니다.

## 2. 메모리

### 임베딩 배포 만들기

메모리 저장소에는 임베딩 배포가 필요합니다. Foundry 계정에서 배포를 만드세요 (배포는 다음에 생성됩니다.
구독이 아니라 계정). 이 레슨에는 용량 1이면 충분합니다. 만약 `Standard` 이 제공되지 않는다면
해당 지역에서 `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### 환경 설정

복사 `.env.example`한 다음 값을 입력하고 내보내세요. 단일 세션 예시:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### 저장소와 에이전트를 만든 다음 데모 실행

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` 은 메모리 저장소를 만들고 (`MemoryStoreDefaultDefinition` 채팅 및 임베딩 모델과 함께
사용자 프로필 및 채팅 요약을 활성화하고) 다음이 포함된 프롬프트 에이전트를 만듭니다: `MemorySearchPreviewTool`. 도구의
범위는 `{{$userId}}`이며 Foundry는 매 호출 시 보내는 `x-memory-user-id` 헤더에서 이 값을 가져옵니다.

`demo` 은 세 가지 대화를 실행합니다:

1. Alice는 채식주의자이며 다크 로스트 커피를 좋아하고 Python으로 일한다고 말합니다.
2. 스크립트는 **한 번** (기본값 70초) 을 기다립니다. 추출은 비동기식이며 디바운스되기 때문입니다
   `update_delay`.
3. Alice의 새 대화에서 무엇을 주문할지 묻습니다. 에이전트는 그녀의 정보를 기억합니다.
4. Bob의 새 대화에서 같은 질문을 합니다. 에이전트는 Bob에 대해 아무것도 모릅니다.

관찰된 출력 (축약됨):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### 사용자 메모리 확인 및 삭제

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

다섯 항목에는 프로필 정보, 채팅 요약 및 두 가지 <em>절차적</em> 항목이 포함되었습니다 (학습된
지침). 절차적 메모리는 기본적으로 켜져 있으므로 입력한 정보보다 더 많은 항목이 나타날 수 있습니다.

### 개인 정보 보호 및 안전

- 메모리 저장소에는 개인 데이터가 저장됩니다. 사용자에게 저장되는 내용을 알리고 삭제 방법을 제공하세요
  (`delete_scope` 사용자별로 적용됩니다. 저장소 삭제는 되돌릴 수 없습니다).
- 사용 `user_profile_details` 을 사용해 민감한 데이터를 제외하고, `default_ttl_seconds` (생성 시 설정)
  하여 자동 만료를 적용하세요.
- 프롬프트 인젝션으로 메모리가 오염될 수 있습니다. 콘텐츠 안전을 적용하고 적대적 테스트를 수행하세요.
- 제한 사항: 저장소당 범위 100개, 범위당 메모리 10,000개. VNet에서는 지원되지 않습니다.

## 3. 기술

이 폴더에 있는 두 기술 버전은 `skills/dev-onboarding/v1` 및 `v2`입니다. 버전 2에는
필수 보안 교육 단계가 추가됩니다. 각 폴더에는 `SKILL.md` 다음이 포함된 `name` 파일이 있습니다: `description` 및
front matter (둘 다 따옴표 없이 작성해야 합니다. 이름은 소문자, 숫자, 하이픈으로 구성되며 최대 64자입니다).

### azd 사용

명령 그룹은 `azd ai skill` (단수형)입니다. front matter의 `name` 값은 기술 이름과 일치해야 하므로
생성할 기술과 이름이 일치하는 폴더의 복사본을 `name` 사용하세요.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` 은 기존 버전을 변경하지 않고 다음 버전을 만듭니다. `--set-default-version` 은
롤백에 사용할 기본 버전을 변경합니다.

### SDK 사용

`manage_skill.py` 은 `project.beta.skills`을 사용합니다. 폴더를 압축하며 (을 `SKILL.md` 아카이브
루트에)두고 이름을 확인한 다음 업로드합니다.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

버전을 업로드하면 해당 버전이 기본 버전이 되므로 롤백하려면 `default` 을 실행하세요.

### 에이전트에 연결하고 질문하기

연결하려면 Microsoft Copilot 하네스를 지원하는 지역과 프로젝트가 필요합니다 (미리 보기). 에이전트가 기본 버전 변경에 따라 바뀌지 않도록
버전을 고정하세요:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

응답은 버전 2 보안 단계를 포함해 기술의 체크리스트를 따랐습니다. 하네스 에이전트는
자체 에이전트 엔드포인트를 통해서만 접근할 수 있으며 매 호출마다 대화가 필요합니다. 이를
`ask` 처리합니다.

## 4. 정리

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API를 사용해 기술 에이전트를 삭제한 (`force`)다음 임베딩 배포를 삭제하세요:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## 문제 해결

| 증상 | 해결 방법 |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | 사용 `--sku-name GlobalStandard`. |
| Alice의 두 번째 세션에서 이전 정보가 기억나지 않음 | 추출은 비동기식입니다. 다음 시간보다 더 오래 기다리거나 `MEMORY_UPDATE_DELAY`값을 늘리세요 `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` 인증 오류와 함께 실패 | azd는 자체 로그인을 사용합니다. 다음을 실행하세요 `azd auth login`. SDK 스크립트는 다음을 사용합니다 `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | 사용 `get_openai_client(agent_name=...)` 로서 `manage_skill.py ask` 도 동작합니다. |
| `conversation parameter is required` | 먼저 대화를 만들고 해당 ID를 전달하세요. |
| 기술 업로드가 거부됨 | 따옴표 없이 `name` 및 `description`작성하고 이름은 기술 이름과 같게 하며 파일은 최대 512개까지 가능합니다. |

## 검증 항목

**실시간 (2026년 12월 10일, 일회용 프로젝트, 미국 노스 센트럴):** 임베딩 배포 만들기,
메모리 저장소 및 에이전트 만들기, 한 사용자의 대화 간 정보 기억 및 다른 사용자와의 격리 확인,
`search_memories`, `delete_scope`저장소 및 에이전트 삭제, SDK 기술 생성, 두 번째 버전, 목록 조회,
버전, 기본 버전 전환, Copilot 하네스 에이전트에 연결, 하나의 `ask`및 삭제, 임베딩
배포 삭제.

**실시간 검증하지 않음:** 해당 `azd ai skill` 명령은 (테스트
환경에서 azd 인증이 실패하여 CLI 도움말을 기준으로 오프라인에서만 확인했습니다), `azd ai skill download`또한
기술을 도구 상자에 연결하는 작업도 확인하지 않았습니다.

**오프라인:** `tests/test_memory_and_skills.py` 에서 기술 front matter와 버전, README
명령 및 샘플 헬퍼를 네트워크 없이 확인합니다.

## 출처

- [Foundry Agent Service의 메모리](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [메모리 만들기 및 사용](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [기술](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot 하네스에서 도구 및 기술 사용](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [모델 지원 종료 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills 형식](https://agentskills.io)

## 다음 단계

다시 이동: [레슨 5](../lesson-5-hosted-agents-production/README.md) 으로 이동해 대화 저장소를 살펴보거나
다음으로 이동해 [레슨 6](../lesson-6-toolbox/README.md) 도구를 관리하고 기술을 도구 상자에 연결하는 방법을 살펴보세요.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->