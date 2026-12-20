# 2강 에이전트 개발

1강에서는 온보딩 질문을 도구에 연결했습니다. 이 강에서는 첫 번째 로컬 에이전트를 구성하고, 직원 디렉터리에서 답변을 확인한 다음, 코디네이터가 요청을 전문 에이전트에게 전달하는 방식을 살펴봅니다.

## 도구 및 설정 안내

### Microsoft Foundry

샘플은 Python 프로세스에서 실행되며 다음을 사용합니다 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) 모델 추론 및 호스팅된 도구를 사용합니다. DevUI를 열어도 에이전트가 배포되지는 않습니다. 메시지를 보내고 파일을 저장하면 요금이 발생할 수 있습니다.

### OpenAI 모델

이 과정의 에이전트 코드 샘플은 다음을 통해 OpenAI 모델을 사용하도록 설정되어 있습니다 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

다음을 따르세요 [Microsoft Foundry 리소스 설정](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) 을 배포하여 `gpt-5.1` 채팅에 사용하세요. 코딩 요청을 처리하려면 같은 프로젝트에 다음도 배포하세요 `gpt-5-codex` 그리고 **배포 이름**, 은 모델 이름과 다를 수 있습니다.

### Microsoft Agent Framework

앞서 언급한 대로, 다음을 사용하여 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) AI 에이전트를 만들고 오케스트레이션합니다.

리포지토리 루트에서 다음을 사용해 가상 환경을 만들고 **Python 3.12 이상** 버전을 설치한 뒤 활성화하세요. 그런 다음 버전이 고정된 과정 패키지를 설치합니다.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure 인증

에이전트는 Azure CLI 자격 증명을 사용해 Microsoft Foundry에 인증합니다
(`AzureCliCredential`)따라서 샘플을 실행하기 전에 로그인해야 합니다:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

계정에 **Foundry 사용자** 역할이 Foundry 프로젝트에 부여되어 있어야 에이전트를 빌드
하고 테스트할 수 있습니다. 이 역할은 이전에 다음 이름으로 불렸습니다 **Azure AI 사용자**; 역할 ID와 핵심
권한은 변경되지 않았습니다. 자세한 내용은 다음을 참조하세요 [Foundry 역할 기반 액세스 제어](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
이름 변경이 진행되는 동안 포털에 이전 이름이 표시되더라도 참고하세요.

### .env 변수 설정

이 과정의 코드 샘플을 실행하려면 프로젝트의 루트 디렉터리에 `.env` 파일을 만들어야 합니다. 

더 간편하게 하려면 제공된 `.env.example` 파일을 복사하면 됩니다:

```bash
cp .env.example .env
``` 

다음 배포 설정을 입력하세요:

| 변수 | 설명 | 찾는 위치 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry <strong>프로젝트</strong> 엔드포인트. 끝부분은 다음과 같습니다 `/api/projects/<project>` | Foundry 포털 → 프로젝트 → <strong>개요</strong> → <em>엔드포인트</em> |
| `FOUNDRY_MODEL` | 에이전트가 사용하는 모델 배포 이름 (예: `gpt-5.1`) | Foundry 포털 → **모델 + 엔드포인트** |
| `FOUNDRY_CODING_MODEL` | 코딩에 사용되는 배포 (기본값: `gpt-5-codex`) | 같은 프로젝트 → **모델 + 엔드포인트** |

### 직원 벡터 저장소 만들기

직원 에이전트, 핸드오프 워크플로 및 3강에서는 다음에 저장된 직원 디렉터리를 검색합니다
Microsoft Foundry **벡터 저장소**. 한 번 만들고 출력된 ID를 다음 위치에 복사하세요 `.env`
다음으로 `VECTOR_STORE_ID` (리포지토리 루트에서 실행하면 해당 항목을 가져옵니다 `.env`):

```bash
python setup_vector_store.py
```

두 설정 진입점은 동일한 항목을 업로드합니다 [`data/employees.md`](../data/employees.md) 새 저장소에 업로드하므로 하나만 실행하세요. 자체 저장소 계정을 사용하는 경우 다음을 확인하세요 [파일 검색 권한](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)및 **Storage Blob Data Contributor** 업로드에 필요한 권한을 확인하세요.

### 샘플 실행

각 에이전트는 자체 로컬 DevUI를 실행합니다. 예를 들면 다음과 같습니다:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

열기 `http://localhost:8090`. DevUI에서 베어러 토큰을 요청하면 Azure 또는 GitHub 자격 증명이 아니라 터미널에 표시된 **로컬 DevUI 토큰** 을 붙여 넣으세요. “AI Engineering Team의 관리자는 누구인가요?”라고 물어보고 답변을 다음과 대조해 확인하세요 [`data/employees.md`](../data/employees.md). Ctrl+C를 눌러 서버를 중지하세요. 3강에서도 벡터 저장소를 재사용하고, 과정을 마치면 프로젝트에서 해당 저장소와 업로드한 파일을 삭제하세요.

## 이 강의의 에이전트

각 샘플은 Microsoft Agent Framework로 만든 독립형 에이전트입니다. 이들은 함께 다음 시나리오를
구현합니다. 설계한 시나리오는 [1강](../lesson-1-agent-design/README.md):

| 샘플 | 1강 시나리오 | 사용 도구 | 포트 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 시나리오 1 — 직원 검색 | Foundry 호스팅 **파일 검색** 벡터 저장소 기반 | 8090 |
| `task-recommendation-agent.py` | 시나리오 2 — 작업 추천 | **GitHub MCP** 서버 (호스팅된 MCP 도구) | 8095 |
| `azure-learning-agent.py` | 시나리오 3 — 코드 도우미 (조사) | **Microsoft Learn MCP** 서버 (호스팅된 MCP 도구) | 8092 |
| `coding-agent.py` | 시나리오 3 — 코드 도우미 (코드) | 코딩 모델을 직접 사용하며 Code Interpreter 도구는 사용하지 않음 | 8093 |
| `learning-recommendation-agent.py` | 지원 에이전트 | Learn MCP + 추론 | 8091 |
| `agent-orchestration.py` | 사람, 학습 및 코딩 관련 질문을 전달합니다 (GitHub를 호출하지 않음) | 다중 에이전트 <strong>핸드오프</strong> 오케스트레이션 | 8094 |

핸드오프를 시도하려면 다음을 시작하세요 `python lesson-2-agent-development/agent-orchestration.py` 그리고 8094 포트를 여세요. “HTTP 트리거를 사용하는 Azure Function의 Python 예제를 보여 주세요.”라고 요청해 보세요. 문서 검색을 위해 분류 에이전트가 학습 에이전트에 요청을 넘긴 다음, 코드 조각을 얻기 위해 코딩 에이전트에 전달하는지 확인하세요. 직접 실행하기 전에 생성된 코드를 검토하세요.

> **작업 추천 에이전트 참고 사항.** `task-recommendation-agent.py` 에는 다음이 필요합니다
> `GITHUB_PERSONAL_ACCESS_TOKEN` 에 있는 `.env` (에서 만드세요
> <https://github.com/settings/personal-access-tokens/new>). 지정한 리포지토리에서 개발자의 최근
> GitHub 커밋과 미해결 이슈를 읽습니다. 읽기 전용 권한이 있는 세분화된 단기
> 토큰을 사용하고 <strong>콘텐츠</strong> 및 <strong>이슈</strong> 권한은 필요한 리포지토리에만 부여하세요.
> 에이전트는 Foundry를 거쳐 토큰을 GitHub에 전달합니다. DevUI에 토큰을 붙여 넣지 마세요.

프로세스 내 에이전트와 Foundry의 버전 관리 리소스를 비교하려면 다음으로 넘어가세요 [저장된 프롬프트 에이전트 및 Microsoft Copilot 하네스 예제](./saved-agents/README.md). 사용자가 직접 입력하는 대신 에이전트와 대화하게 하려면 다음을 참조하세요 [11강: 음성 에이전트](../lesson-11-voice-agents/README.md).

## 리소스

- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트와 함께 Microsoft Copilot 하네스 사용 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio의 Microsoft Copilot 하네스 기반 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot의 선언형 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service와 Microsoft Agent Framework 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry의 역할 기반 액세스 제어](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->