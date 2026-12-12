# AGENTS.md

AI 코딩 에이전트와 (인간 기여자를 위한 지침) 이 저장소에서 작업하는
자동화 에이전트라면 먼저 이 파일을 읽고 지침을 따르세요.

## 이 저장소의 개요

**제로에서 프로덕션까지 AI 에이전트 구축** 은 Microsoft 학습 과정입니다. 개발자에게
에서 AI 에이전트를 설계, 구축, 평가, 배포 및 운영하는 방법을 가르칩니다. **Microsoft Foundry** 을 사용하여
**Microsoft Agent Framework (MAF)**. 콘텐츠는 일련의 강의로 구성되며, 각 강의에는
`README.md` 와 실행 가능한 Python 샘플이 포함됩니다.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

루트 문서: `README.md` (여기서 시작), `MIGRATION-GUIDE.md` (SDK 마이그레이션 세부 정보), `CHANGELOG.md`.

## 핵심 원칙

1. **비밀 정보를 커밋하지 마세요..** 다음 파일만 `*.env.example` 파일은 추적되며, 실제 `.env` 파일은
   Git에서 무시됩니다. 샘플이나 문서에 엔드포인트, 키, 토큰 또는 연결 문자열을 하드코딩하지 마세요.
2. **수정하지 마세요 `translations/` 또는 `translated_images/`.** 이 파일들은 번역 GitHub Action에서 자동 생성됩니다
   직접 편집하지 마세요. 최상위 강의의 소스
   파일만 변경하세요.
3. **폐기된 모델은 사용하지 않기.** 사용 **`gpt-5.1`** 채팅용/평가 및 **`gpt-5-codex`** 코딩용.
   절대 <strong>사용하지</strong> 마세요 `gpt-4o`, `gpt-4.1`, 그 밖의 폐기된 모델도 도입하지 말고, GitHub Models를 사용하지 마세요 *GitHub Models*
   (2026년 7월 30일에 지원 종료) — 모든 모델은 Microsoft Foundry를 통해 제공됩니다. 모델 지원은
   [Learn에 게시된 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026년 12월 10일 기준, `gpt-5-codex` 은 2027년 3월 17일에, `gpt-5.1` 은 2027년 7월 13일에 지원 종료됩니다. 매주 실행되는
   `check_model_lifecycle.py` 작업은 180일 전에 경고하고 60일 전에 실패합니다. 이 경우 대체 모델을 배포하고 기본값을 변경한 다음
   대체 모델을 배포하고 기본값을 변경하고, `.env.example` 파일을 `azure.yaml` 문서와 함께 수정한 뒤, 병합 전에
   강의의 라이브 검사를 다시 실행하세요.
4. **현재 SDK 인터페이스를 사용하세요.** 샘플은 다음에 고정된 Agent Framework 구성 요소 패키지를 대상으로 합니다 `requirements.txt`
   와 함께 `FoundryChatClient` 그리고 **Responses API**. 이전
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 패턴을 다시 도입하지 마세요.
5. **최신 용어를 사용하세요**: *Microsoft Foundry* ("Azure AI Foundry"가 아님), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *자체 AKS 클러스터의 호스팅 에이전트 (BYO AKS, 미리 보기)*.

## 설정

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

요구 사항: **Python 3.12+**, 및 **Azure CLI**, 그리고 다음에 액세스할 수 있어야 합니다: **Microsoft Foundry** 프로젝트
배포된 GPT-5 시리즈 모델이 있어야 합니다. 각 강의 README에는 해당 강의의 사전 요구 사항과 필요한 환경 변수가 나와 있습니다
필요한 (있는 경우 강의 수준의 `.env.example` 항목을 참조하세요).

## 샘플 실행

대부분의 lesson-2 샘플은 로컬 **DevUI** 를 전용 포트에서 실행합니다 ((예: 8090–8096)); A2A
서버는 lesson 7에서 포트 9000을 수신합니다. 각 샘플의 독스트링을 확인하세요/정확한 명령과 포트는 README를 참조하세요
샘플은 실제 Foundry 엔드포인트를 호출하므로 유효한 `.env` 및 `az login`.

## 변경 사항 검증

다음을 사용하세요: [README의 검증 명령](./README.md#validate-the-samples).
각 Python 계약 테스트 모음을 해당 테스트에 필요한 환경에서 실행하세요 `requirements.txt`.

- **정적 검사 (를 커밋 전에 통과해야 합니다):** 모든 샘플을 바이트 컴파일하세요.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell에서:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 링크:** CI는 lychee를 사용해 모든 소스 Markdown을 검사합니다. 로컬 앵커는 오프라인으로 확인하고
  공개 링크는 다음을 사용해 확인하세요 `.github/lychee.toml`.
- **오프라인 계약 테스트:** `tests/test_repository_contracts.py` 는 azd가
  `azure.yaml` 없는 프로젝트, 진입점 또는 Dockerfile을 가리키거나, README나
  `.env.example` 에 문서화되지 않은 변수를 읽거나, CI 매트릭스에 테스트 모음이 누락된 경우 빌드를 실패 처리합니다. 또한 소스에서
  폐기된 모델, 레거시 클라이언트, GitHub Models 엔드포인트, 실제 식별자 또는 비밀 정보도 검색합니다. 테스트
  메시지에는 파일과 규칙이 표시되며, 일치한 값은 표시되지 않습니다.
- **azd 정의 및 문서화된 명령:** 다음 `manifests` CI 작업은 다음에 나열된 azd 확장을 설치합니다
  에 `.github/azd-extensions.txt`를 실행하며 `azd ai agent doctor --local-only` 매번 `azure.yaml` 에서
  찾은 항목과 함께 `python .github/scripts/check_azd_docs.py`를 실행합니다. 이 명령은 Markdown 예제와
  GitHub Actions `run:` 블록에서 `azd` 설치된 CLI에 없는 명령, 하위 명령 및 플래그를 검사합니다. 풀 리퀘스트에서는 고정된 azd 및
  확장 버전을 사용합니다. 주간 일정에서는 최신 릴리스도 실행하므로
  상위 버전의 변경 사항이 학습자에게 적용되기 전에 여기서 드러납니다. 다음을 입력하세요 (`azd ext install
  microsoft.foundry`)그러면
  `docs-check: skip` 폐기된 명령을 의도적으로 보여 주는 코드 블록을 예외 처리할 수 있습니다.
  로컬에서는 같은 확장을 설치한 다음 저장소 루트에서 스크립트를 실행하세요.
- **모델 수명 주기:** 주간 일정 및 수동 실행에서 실행되며 (풀 리퀘스트에서는 실행되지 않습니다. 이 검사는
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` 을 읽어 소스에서 사용되는 모든 모델 이름을 찾고 Learn의 지원 종료 일정과 비교합니다. 지원 종료 180일 전에는 경고하고
  60일 전 또는 모델 지원 종료 후에는 실패 처리합니다. 과정에서 사용을 금지한 모델은 검사 대상에서 제외됩니다.
  모델 지원 종료 검사
- **스모크 테스트:** `.github/workflows/smoke-test-hosted-agent.yml` 기존 호스팅된
  기본 프롬프트 또는 관리형 하네스 배포를 호출할 수 있습니다 (`workflow_dispatch` 에서 `main`의 OIDC).
  PR 검사에는 Azure 자격 증명이나 배포가 필요하지 않습니다. AKS 호스팅 강의는
  (8강) 에 대해서는 오프라인 검사만 수행합니다. 단위 테스트와 `azd ai agent doctor --local-only`.

CI는 자동으로 `.py` 파일과 `azure.yaml` 정의를 검색하므로 워크플로를 수정하지 않아도 새 샘플이 검사 대상에 포함됩니다. 새 테스트 모음은
워크플로에 추가할 필요가 있으며 (옆의 `tests/` 폴더에 `requirements.txt`) 매트릭스 항목 하나를 추가해야 합니다
`python-samples` ; 추가될 때까지 계약 테스트는 실패합니다. 실패하는 코드는 커밋하지 마세요
`py_compile`.

## 커밋 규칙

- 명확하고 명령형인 메시지를 사용해 범위가 분명한 커밋을 작성하세요.
- 에이전트 지원을 받아 작성한 커밋에는 공동 작성자 트레일러를 포함하세요:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 생성된 캐시, 가상 환경 또는 `.env` 파일은 커밋하지 마세요 (이 항목은 모두 Git에서 무시됩니다).

## 특정 변경 사항을 적용할 위치

| 변경 사항 | 위치 |
|--------|----------|
| 과정 설명 / 강의 텍스트 | `lesson-*/README.md` (소스에서만 수정 — 절대로 `translations/`) |
| 실행 가능한 코드 | `lesson-*/**.py`, `setup_vector_store.py` |
| 종속성 | `requirements.txt` 파일 (버전을 고정하세요). Dependabot은 매주 그룹별 업데이트를 엽니다. 과정 검증 워크플로를 통과한 경우에만 병합하세요 |
| 환경 변수 문서 | `.env.example`, 강의 수준의 `.env.example` |
| CI / 정적 검사 | `.github/workflows/` |
| AI 어시스턴트를 위한 과정 기술 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->