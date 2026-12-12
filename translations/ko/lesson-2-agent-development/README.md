# 레슨 2 에이전트 개발

레슨 1에서는 온보딩 질문을 도구에 연결했습니다. 여기서는 첫 번째 로컬 에이전트를 구성하고, 직원 디렉터리에서 답변을 확인한 다음, 코디네이터가 요청을 전문가에게 전달하는 과정을 살펴봅니다.

## 도구 및 설정 지침

### Microsoft Foundry

샘플은 Python 프로세스에서 실행되며 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) 를 모델 추론 및 호스팅 도구에 사용합니다. 해당 DevUI를 여는 것은 에이전트를 배포하는 것이 아닙니다. 메시지를 보내고 파일을 저장하면 요금이 발생할 수 있습니다.

### OpenAI 모델

이 과정의 에이전트 코드 샘플은 OpenAI 모델을 사용하도록 설정되어 있으며, 플랫폼으로는 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

다음 안내에 따라 [Microsoft Foundry 리소스 설정](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) 을 완료한 후 `gpt-5.1` 을 채팅용으로 배포하세요. 코딩 요청의 경우에도 사용할 `gpt-5-codex` 을 같은 프로젝트에 배포한 후 다음을 기록하세요 **배포 이름**, 모델 이름과 같을 필요는 없습니다.

### Microsoft Agent Framework

앞서 언급했듯이, AI 에이전트를 생성 및 조율하기 위해 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)를 사용합니다.

저장소 루트에서 **Python 3.12 이상** 으로 가상 환경을 만들고 활성화합니다. 그런 다음 버전이 고정된 강의 패키지를 설치합니다:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure 인증

에이전트는 Azure CLI 자격증명(`AzureCliCredential`)을 사용해 Microsoft Foundry에 인증하므로,
샘플을 실행하기 전에 반드시 로그인해야 합니다:

```bash
az login
# 구독이 여러 개인 경우 Foundry 프로젝트가 포함된 구독을 선택하세요:
az account set --subscription "<your-subscription-id>"
```

계정에 다음이 있는지 확인하세요 **Foundry User** 역할이 Foundry 프로젝트에 할당되어 에이전트를 빌드
하고 테스트할 수 있도록 하세요. 이 역할의 이전 이름은 **Azure AI User**; 입니다. 역할 ID와 핵심
권한은 변경되지 않았습니다. 다음을 참조하세요 [Foundry 역할 기반 액세스 제어](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
이름 변경이 진행되는 동안 포털에 이전 이름이 계속 표시되는 경우.

### .env 변수 설정

본 과정의 코드 샘플을 실행하려면, 이 프로젝트 루트 디렉터리에 `.env` 파일을 생성해야 합니다.

편리하게 제공된 `.env.example` 파일을 복사해 사용할 수 있습니다:

```bash
cp .env.example .env
``` 

다음 배포 설정을 입력하세요:

| 변수 | 설명 | 찾는 위치 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 내 Foundry <strong>프로젝트</strong> 엔드포인트이며, 끝은 `/api/projects/<project>` | Foundry 포털 → 내 프로젝트 → <strong>개요</strong> → <em>엔드포인트</em> |
| `FOUNDRY_MODEL` | 에이전트가 실행되는 모델 배포 이름 (예: `gpt-5.1`) | Foundry 포털 → **모델 + 엔드포인트** |
| `FOUNDRY_CODING_MODEL` | 코딩에 사용되는 배포 (기본값은 `gpt-5-codex`) | 같은 프로젝트 → **모델 + 엔드포인트** |

### 직원 벡터 스토어 생성

직원 에이전트, 핸드오프 워크플로 및 Lesson 3에서는 직원 디렉터리를 검색합니다. 이 디렉터리는
Microsoft Foundry **벡터 저장소에 저장되어 있습니다**. 한 번 생성한 다음 출력되는 ID를 다음 위치에 복사하세요 `.env`
로 `VECTOR_STORE_ID` (저장소 루트에서 실행하여 사용자의 `.env`):

```bash
python setup_vector_store.py
```

두 설정 진입점은 동일한 [`data/employees.md`](../data/employees.md) 를 새 저장소에 업로드합니다. 둘 중 하나만 실행하세요. 자체 스토리지 계정을 사용하는 경우 확인해야 하는 [파일 검색 권한](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)에는 **Storage Blob Data Contributor** 가 업로드에 필요한 권한으로 포함됩니다.

### 샘플 실행하기

각 에이전트는 자체 로컬 DevUI를 실행합니다. 예를 들면:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

여세요 `http://localhost:8090`. DevUI가 bearer token을 요청하면 **로컬 DevUI 토큰** 을 터미널에서 복사해 붙여넣으세요. Azure나 GitHub 자격 증명은 사용하지 마세요. “Who manages the AI Engineering Team?”을 입력해 보고 답변을 [`data/employees.md`](../data/employees.md)와 대조하세요. 서버를 Ctrl+C로 중지하세요. Lesson 3에서 벡터 저장소를 재사용하고, 과정을 마치면 프로젝트에서 벡터 저장소와 업로드한 파일을 삭제하세요.

## 이번 레슨의 에이전트들

각 샘플은 Microsoft Agent Framework로 만든 독립 실행형 에이전트입니다. 이들은 함께
[Lesson 1](../lesson-1-agent-design/README.md)에서 설계한 시나리오를 구현합니다.

| 샘플 | 레슨 1 시나리오 | 사용 도구 | 포트 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 시나리오 1 — 직원 검색 | Foundry 호스팅 **파일 검색** 벡터 저장소 기반 | 8090 |
| `task-recommendation-agent.py` | 시나리오 2 — 작업 추천 | **GitHub MCP** 서버 (호스팅된 MCP 도구) | 8095 |
| `azure-learning-agent.py` | 시나리오 3 — 코드 어시스턴트 (리서치) | **Microsoft Learn MCP** 서버 (호스팅된 MCP 도구) | 8092 |
| `coding-agent.py` | 시나리오 3 — 코드 어시스턴트 (코드) | 코딩 모델을 직접 사용하며 Code Interpreter 도구는 사용하지 않음 | 8093 |
| `learning-recommendation-agent.py` | 지원 에이전트 | Learn MCP + 추론 | 8091 |
| `agent-orchestration.py` | 사람, 학습 및 코딩 관련 질문을 라우팅 (GitHub를 호출하지 않음) | 다중 에이전트 <strong>핸드오프</strong> 오케스트레이션 | 8094 |

핸드오프를 시험해 보려면 `python lesson-2-agent-development/agent-orchestration.py` 을 실행하고 포트 8094를 엽니다. “HTTP 트리거 Azure Function의 Python 예제를 보여 주세요.”라고 요청하세요. triage가 문서화를 위해 learning agent에 넘긴 다음 코드 조각을 위해 coding agent에 넘기는지 확인하세요. 생성된 코드는 직접 실행하기 전에 검토하세요.

> **Task Recommendation Agent에 대한 참고 사항.** `task-recommendation-agent.py` 에는
> `GITHUB_PERSONAL_ACCESS_TOKEN` 이 필요합니다. 사용자의 `.env` (에서 만드세요
> <https://github.com/settings/personal-access-tokens/new>). 에이전트는 개발자의 최근
> GitHub 커밋과 지정한 리포지토리의 열린 이슈를 읽습니다. 세분화된 단기 유효
> 읽기 전용 <strong>콘텐츠</strong> 및 <strong>이슈</strong> 권한만 원하는 리포지토리에 부여하세요.
> 에이전트는 토큰을 Foundry를 거쳐 GitHub로 전달합니다. DevUI에 붙여넣지 마세요.

Foundry의 버전 관리 리소스와 이러한 인프로세스 에이전트를 비교하려면 다음으로 이동하세요 [저장된 프롬프트 에이전트 및 Microsoft Copilot 하네스 예제](./saved-agents/README.md). 사용자가 입력하는 대신 에이전트와 대화하게 하려면 다음을 참조하세요 [강의 11: 음성 에이전트](../lesson-11-voice-agents/README.md).

## 리소스

- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트와 함께 Microsoft Copilot 하네스 사용 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio의 Microsoft Copilot 하네스 기반 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot의 선언형 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework와 Foundry Agent Service 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry의 역할 기반 액세스 제어](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->