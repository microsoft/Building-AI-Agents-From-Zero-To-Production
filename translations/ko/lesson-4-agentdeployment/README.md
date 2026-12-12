# 레슨 4: Microsoft Foundry 호스팅 에이전트와 ChatKit을 사용한 에이전트 배포

이 레슨에서는 도구를 사용하는 에이전트를 Microsoft Foundry에 호스팅 에이전트로 배포하고, 에이전트와 상호 작용할 ChatKit 기반 프런트엔드를 만드는 방법을 보여 줍니다.

## 아키텍처

호스팅 에이전트는 **단일 `DevOnboardingAgent`** (실행되며 `gpt-5.1`) 다음 두 가지 호스팅 도구를 사용해 개발자 온보딩 관련 질문에 답변합니다: **File Search** 직원 디렉터리 벡터 저장소를 검색하는 도구와 **Microsoft Learn MCP** 도구입니다. ChatKit React 프런트엔드는 FastAPI 백엔드와 통신하고, 백엔드는 Foundry **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## 필수 조건

1. **Microsoft Foundry 프로젝트** 호스팅 에이전트와 사용할 도구를 지원하는 지역의 프로젝트
   (이 과정의 예제에서는 미국 중북부를 사용합니다. 최신 [사용 가능 여부](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** 인증 완료 (`az login`)
3. **Azure Developer CLI** (`azd`) 및 권장 배포를 위한 Microsoft Foundry 확장
4. **Python 3.13** 호스팅 런타임용 (ChatKit은 Python 3.12도 지원하며)그리고 **Node.js 22.12+** Vite용
5. 동일한 프로젝트에 `gpt-5.1` 배포 및 직원 디렉터리 벡터 저장소 **가 필요합니다**. 필요한 경우 [과정의 벡터 저장소 설정 스크립트](../../../setup_vector_store.py) 를 사용하세요.
6. 에이전트의 ID에는 배포를 위한 **Foundry Project Manager** 역할과 적절한 모델 및 도구 액세스 권한이 필요합니다. 자세한 내용은 [호스팅 에이전트 권한](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 빠른 시작

> **호스팅 에이전트를 사용하는 이유?** 프롬프트 에이전트를 사용하면 Foundry가 모델, 지침
> 및 지원되는 도구의 구성을 실행하고, 호스팅 에이전트는 자체 코드와 프레임워크를 실행합니다.
> 이 과정에서는 Microsoft Agent Framework의 오케스트레이션, 종속성 및 향후
> 핸드오프에 대한 제어권을 유지하면서 Foundry가 호스팅을 관리합니다.
> 아래 배포는 레슨 2~3의 전체 다중 에이전트
> 워크플로가 아니라, 도구를 사용하는 단일 온보딩 에이전트로 시작합니다.
> 자신의 시나리오에 맞는 런타임을 선택하기 전에 레슨 1의 [에이전트 유형 선택](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> 을 다시 살펴보세요.

### 1. 환경 변수 설정

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. 호스팅 에이전트 배포

**옵션 A: 소스를 배포합니다. 다음을 사용하는 것이 `azd` (권장됩니다. Docker나 레지스트리가 필요하지 않습니다).** 에서 시작하세요
`lesson-4-agentdeployment`. 매니페스트는 기존 프로젝트와 모델을 사용합니다. 이 샘플을 실행하려고
새 프로젝트를 프로비저닝하지 마세요. 다음을 사용하면 `azd` 1.40.2와 `azure.ai.agents` 1.3.1
확장을 사용할 때 비대화형 Python 스캐폴드가 기본적으로 코드 배포를 선택합니다. 여기서는 템플릿이
이미 이를 선택하고 있습니다: `codeConfiguration` Python 3.13을 지정하고 `main.py`. `azd deploy` 원격 빌드를 위해
소스를 업로드합니다. 인접한 Dockerfile을 <strong>빌드하지</strong> 않습니다. 서비스의
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 는 가상 환경, `.env` 파일 및
기타 로컬 아티팩트를 업로드에서 제외합니다. 배포 및 호출에는 요금이 부과될 수 있습니다.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

다음에 사용할 새 대상 디렉터리를 `init`만드세요. 이후 `azd` 명령을 실행하고 에이전트를 변경할 때는 해당
초기화된 복사본을 사용하세요. 프로젝트 **리소스 ID를** 사용하세요. 다음에 있는 `--project-id`HTTPS API 엔드포인트는 사용하지 마세요.
배포는 다음 항목을 읽습니다: `azd` 환경 **이 아니라** 레슨 `.env`의 환경입니다. Foundry가 값을 주입합니다. `FOUNDRY_PROJECT_ENDPOINT`;
매니페스트는 모델 및 벡터 저장소 값을 제공합니다. 사용 중인 버전이 다음 상태가 될 때까지 기다리세요:
<strong>활성</strong>, 그런 다음 레슨의 `HOSTED_AGENT_NAME` 값을 `.env` 배포된 에이전트 이름 **으로 설정하세요. 이 이름은**
에서 확인할 수 있습니다. `show`다른 사람의 에이전트 이름을 재사용하면 그 사람의 에이전트 버전이 생성됩니다.
엔드포인트, 세션 파일 및 로그를 확인하려면 다음을 참조하세요: [배포된 호스팅 에이전트
운영](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
다음도 참조하세요: [Agent Framework를 사용한 호스팅](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**옵션 B: 자체 Linux 컨테이너 등록.** 기존 레지스트리를 사용하세요. 푸시 권한이 필요하며
Foundry 프로젝트의 관리 ID에는 **AcrPull** (또는 **Container Registry Repository
Reader** 역할이 ABAC 사용 레지스트리에 있어야)합니다. 자세한 내용은 [컨테이너 요구 사항 및 권한](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
을 참조하세요. 레슨의 `IMAGE_URI` 값을 `.env` 레지스트리 로그인 서버, 리포지토리 및 고유 태그로 설정하세요.
에서 `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry는 등록된 각 버전을 자동으로 프로비저닝합니다. 선택 사항인 [레지스트리 Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
은 ACR과 리소스 그룹만 생성하며, Foundry를 구성하거나 레지스트리 역할을 할당하지 않습니다.

### 3. ChatKit 백엔드 시작

리포지토리 루트에서 **새 터미널을 여세요**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

서버가 다음을 로드합니다: `../.env`. 방문할 주소: `http://127.0.0.1:8001/health` Foundry를 호출하지 않고 로컬 준비 상태를 확인합니다
메시지를 보내면 개발자 ID와 지정된 에이전트의 기본 릴리스를 사용합니다.
ChatKit은 자체 로컬 SQLite 대화 기록을 유지하고 각 턴마다 최근 메시지를
전송합니다.

### 4. ChatKit 프런트엔드 시작

다른 터미널에서 **리포지토리 루트를 여세요**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

열 주소: `http://localhost:3000`. Vite는 `/chatkit` 로 프록시합니다 `127.0.0.1:8001`. 백엔드 포트를 변경하는 경우
Vite를 시작할 때 설정하세요. 두 서버 모두 `BACKEND_URL` 단일 사용자용 로컬 데모입니다 **다른 사용자에게 프록시나 백엔드를 공개하지 마세요.**.
프로덕션 환경에는 인증, 사용자별
저장소 컨텍스트, 동일 출처의 `/chatkit` 경로, 그리고 등록된 공개 `VITE_CHATKIT_API_DOMAIN_KEY`
프런트엔드 빌드 시점의 값이 필요합니다. 브라우저에서도 OpenAI ChatKit CDN에 액세스할 수 있어야 합니다.

### 5. 애플리케이션 테스트

브라우저에서 `http://localhost:3000` 를 열고 다음 질문을 해 보세요:

**직원 검색:**
- "저는 새로 입사했는데! Microsoft에서 근무한 적이 있는 사람이 있나요?"
- "Azure Functions 경험이 있는 사람은 누구인가요?"

**학습 자료:**
- "Kubernetes 학습 경로를 만들어 주세요"
- "클라우드 아키텍처 분야에서 어떤 자격증을 취득해야 하나요?"

**코딩 도움말:**
- "CosmosDB에 연결하는 Python 코드를 작성하는 데 도움을 주세요"
- "Azure Function을 만드는 방법을 보여 주세요"

**두 도구에 걸친 질문:**
- "클라우드 엔지니어로 일을 시작합니다. 누구와 연결하고 무엇을 배워야 하나요?"

## 프로젝트 구조

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## 에이전트와 도구

호스팅 에이전트는 **단일 에이전트** (`DevOnboardingAgent`이며, 다음에 정의되어 `hosted-agent/main.py`) 세 가지 온보딩 영역을 처리합니다. 별도의 하위 에이전트를 오케스트레이션하는 대신 각 기능을 도구로 노출합니다 (또는 모델이 직접 처리하도록 합니다):

| 기능 | 처리 방식 | 도구 |
|-----------|------------------|------|
| **직원 검색 및 연결** | 직원 디렉터리 벡터 저장소에 대한 Foundry 호스팅 File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **학습 및 교육** | Microsoft Learn MCP 서버 (호스팅 MCP 도구) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **코딩 지원** | 다음에서 직접 처리합니다: `gpt-5.1` 모델 — 외부 도구 없음 | — |

에이전트는 다음을 사용해 생성되며 `Agent(client=client, ...)` 8088 포트에서 제공됩니다. 다음과 함께
`ResponsesHostServer(agent).run()`. 호스트 어댑터가 Responses 기록을 처리하므로 내부 모델
클라이언트는 중복 대화 기록을 별도로 저장하지 않습니다.

> **설계 참고.** 이 레슨의 초기 초안에서는 `HandoffBuilder` 다중 에이전트 워크플로를 사용했습니다 (분류 → 전문가). 배포가 간단하고 온보딩 스타일의 질의응답을 쉽게 추론할 수 있도록 제공되는 에이전트는 도구를 사용하는 단일 에이전트입니다. 다중 에이전트 오케스트레이션과 핸드오프 예제는 레슨 2와 레슨 3을 참조하세요.

## 호스팅 에이전트 스모크 테스트 (CI 게이트)

호스팅 에이전트가 "성공적으로" 배포되었다는 것은 제어 평면이
정의를 수락했다는 것만 의미합니다. 에이전트가 실제로 답변한다는 것을 <strong>증명하지는</strong> 않습니다. 종속성 누락,
잘못된 모델 라우팅 또는 만료된 연결로 인해 에이전트가 성공 상태로 표시되지만 아무 응답도 하지 않을 수 있습니다.

이 레슨에는 가벼운 **스모크 테스트가 포함되어 있으며** 빠르고 저렴한 배포 후
게이트 역할을 합니다. 이 테스트는 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action을 사용해 에이전트의 Foundry **Responses** 엔드포인트에 프롬프트를 POST
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
하고 반환된 텍스트를 확인합니다. 배포 오류, 인증 회귀,
시스템 프롬프트 변경 및 스레드 처리 문제를 몇 초 만에 감지합니다.

> 스모크 테스트는 <strong>아닙니다</strong> 다음의 전체 평가를 대체하지 않습니다:
> [레슨 3](../lesson-3-agent-evals/README.md) — 스모크 테스트는 보완책입니다. 스모크 테스트는
> 다음에 답합니다: *"에이전트에 연결할 수 있는가, 응답하는가, 기본적인 프롬프트 기대 사항을 따르는가?"*;
> 평가는 다음에 답합니다: *"응답의 품질은 어떤가?"*. 저렴한 게이트를 모든 배포에서 실행하세요.

### 테스트 항목

카탈로그는 다음 위치에 있으며 [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
에이전트의 세 가지 영역과 프롬프트 준수 및 다중 턴 스레드 처리를 테스트합니다:

| 테스트 | 검증 내용 |
|------|------------------|
| `reachability` | 에이전트가 비어 있지 않고 주제에 부합하는 텍스트로 응답하는지 |
| `employee-search` | 파일 검색 영역에서 정상적인 `200` (응답을 반환하는지(응답은 데이터에 따라 달라짐)) |
| `learning-path` | 학습 영역에서 주제를 반영하고 경로 형태의 답변을 생성하는지 |
| `coding-assistance` | 코딩 영역에서 코드 형태의 Python 답변을 반환하는지 |
| `prompt-adherence-offtopic` | 응답에 특정 케이크 레시피 용어가 없는지(품질 평가가 아닌 대리 지표) |
| `threading-turn-1/2` | 를 통해 대화 상태가 턴 간에 유지되는지 `previous_response_id` |

### CI에서 실행

다음 [Foundry 과정 검증 워크플로](../../../.github/workflows/smoke-test-hosted-agent.yml)
은 Azure 계정 없이 Python 동작, 프런트엔드 빌드, 배포 패키징 및 문서를 확인합니다.
자세한 내용은 다음을 참조하세요: [샘플 검증](../README.md#validate-the-samples) 및 로컬 명령.
Azure 연결 스모크 테스트는 별도로 실행합니다. Actions에서 **Foundry 과정 검증 → Run
workflow** 를 선택하고 `main`를 지정한 다음 `hosted` 기존 에이전트를 지정하세요. 요금이 부과되는 프롬프트를 전송하며,
리소스를 배포하지는 않습니다.

이 리포지토리 <strong>변수와</strong> 및 <strong>시크릿을</strong> 스모크 작업에 설정하세요:

| 종류 | 이름 | 값 |
|------|------|-------|
| 변수 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 변수 | `HOSTED_AGENT_NAME` | 배포된 에이전트 이름 (예: `dev-onboarding` — 배포 이름과 일치해야 함) |
| 시크릿 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC 페더레이션 ID `azure/login` |

실행기 ID에는 다음 역할이 필요합니다: **Foundry User** 다음 범위의 **Foundry 프로젝트** 에서
이 샘플의 Responses 및 대화 작업에 필요합니다. 이 역할의 이전 이름은 **Azure AI User**;
였으며 역할 ID는 변경되지 않았습니다. 이름 변경 기간에는 역할 ID를 사용하세요:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### 로컬에서 실행

푸시하기 전에 동일한 카탈로그를 실행할 수 있습니다. 다음 범위의 데이터 평면 토큰을 가져오세요:
`https://ai.azure.com/` 그리고 실행기가 배포를 가리키도록 설정하세요:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

종료 코드: `0` 모두 통과 `1` 어설션 실패 `2` 실행기 오류 (잘못된 카탈로그 / 토큰).

## 검증 결과

2026년 12월 10일, 임시 Microsoft Foundry 프로젝트에서 다음 `gpt-5.1` 배포를 대상으로 확인했습니다.

| 단계 | 결과 |
|------|--------|
| `setup_vector_store.py` 인덱싱 완료를 기다린 후 에이전트가 직원 디렉터리 관련 질문에 답변함 | 실행 완료 |
| 호스팅 에이전트 로컬 실행: 근거가 있는 디렉터리 답변 및 코딩 답변 | 실행 완료 |
| 옵션 A 소스 배포, `show`, `doctor`하나의 세션에서 두 번 호출하여 첫 번째 턴의 내용을 회상함 | 이전 빌드의 `azure.ai.agents` 확장 (beta.22) 및 다시 `azd` 1.40.2와 `azure.ai.agents` 1.3.1 |
| 에 있는 스모크 사례 `hosted-agent/tests/smoke-tests.json` 배포된 에이전트를 대상으로 | 첫 실행은 에이전트가 주제에서 벗어난 요청에 답변하여 7개 중 6개를 통과했습니다. 다음의 범위 지침을 `main.py` 강화한 뒤 다시 실행하자 두 도구 체인 모두에서 7개 중 7개를 통과했습니다 |
| 배포된 에이전트를 대상으로 ChatKit 백엔드 테스트: 스트리밍 응답, 재시작 후 대화 재생 | 이전 확장 빌드로만 실행했습니다. 프런트엔드는 빌드했지만 브라우저를 통해 테스트하지 않았습니다 |
| `azd ai agent delete --force` | 실행 완료; 에이전트와 해당 버전은 제거되었습니다 |
| 오프라인 테스트 (`hosted-agent` 2, `chatkit-server` 4), 컨테이너 빌드 및 `/readiness` 프로브 | 테스트와 컨테이너 빌드는 로컬에서 통과하며; `/readiness` HTTP 200을 반환하고 Docker 상태 확인도 통과합니다. 이는 풀 리퀘스트 CI 검사로 구성되어 있습니다. 수정된 워크플로는 아직 GitHub에서 실행되지 않았습니다 |

**실행되지 않음:** 옵션 B (`deploy.py` 자체 레지스트리에 푸시하고 이미지를 등록하는 것), 수동
GitHub Actions 스모크 작업 및 GitHub 호스팅 CI 컨테이너 빌드.

## 문제 해결

### 에이전트가 응답하지 않음
- 호스팅 에이전트가 Microsoft Foundry에 배포되어 실행 중인지 확인하세요
- 다음이 `HOSTED_AGENT_NAME` 배포와 일치하고 릴리스 버전이 **활성 상태인지**

### 벡터 저장소 오류
- 다음이 `VECTOR_STORE_ID` 올바르게 설정되었는지 확인하세요
- 벡터 저장소에 직원 데이터가 있는지 확인하세요

### 인증 오류
- 실행하여 `az login` 자격 증명을 새로 고치세요
- Microsoft Foundry 프로젝트에 액세스할 수 있는지 확인하세요

## 리소스

- [Microsoft Foundry 호스팅 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit 자체 호스팅 예제](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI 스모크 테스트 GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions로 Microsoft Foundry 에이전트 스모크 테스트하기 (블로그)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service 개요](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service의 프롬프트 에이전트](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [프롬프트 에이전트와 함께 Microsoft Copilot 하네스 사용하기 (미리 보기)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 하네스 발표 및 호스팅 에이전트 복원력](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio에서 Microsoft Copilot 하네스로 구동되는 에이전트](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot의 선언형 에이전트와 사용자 지정 엔진 에이전트 비교](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework와 Foundry Agent Service 통합](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry의 역할 기반 액세스 제어](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 다음 단계

전용 테스트 **에이전트의 경우**, 실행하고 `azd ai agent show --output json` 초기화된 복사본에서
이름을 확인한 후 실행할 `azd ai agent delete --force`. 이렇게 하면 삭제되며 **모든 버전**
이 삭제되고 에이전트 세션이 종료됩니다. 테스트 대화와 직원 디렉터리
벡터 저장소 **및 별도로 업로드한 원본 파일은** 이 연습을 위해 만든 경우에만 삭제하세요.
만든 이미지를 삭제하세요. 전용 실습
리소스 그룹에 공유 프로젝트, 모델 또는 데이터가 포함되어 있지 않은지 확인한 후에만 삭제하세요. 그리고
로컬 서버를 중지하고 더 이상 `chatkit-server/chatkit_onboarding.db` 기록이 필요하지 않다면 삭제하세요.

에이전트는 Microsoft가 관리하는 인프라에서 실행됩니다. 엔터프라이즈 프로덕션 환경으로 전환하여 —
데이터 저장 위치를 제어하고 ((데이터 주권, 프라이빗 네트워킹, 자체 Azure 사용
Cosmos DB / Storage / AI Search) 및 도구를 관리하려면 — 계속해서 다음을 살펴보세요:
**[5과: 프로덕션 호스팅 에이전트](../lesson-5-hosted-agents-production/README.md)**, 에서는
핵심적인 차이를 설명합니다 **호스팅 에이전트** 와 **기능 호스트**.

에이전트를 배포한 후에는 다음도 할 수 있습니다 [루틴을 사용해 일정에 따라 실행하고](../lesson-10-routines/README.md)
(미리 보기) 및 [프로덕션 환경에서 모니터링할 수 있습니다](../lesson-12-production-monitoring/README.md).
스모크 테스트와 평가로 변경 사항을 검증한 다음 테스트된 버전을 승격하는 방법은 다음을 참조하세요
[13과: 에이전트 CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->