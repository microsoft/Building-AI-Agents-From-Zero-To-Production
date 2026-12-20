# AGENTS.md

AI 코딩 에이전트를 위한 지침 (및 인간 기여자) 이 저장소에서 작업하는 경우. 여기서 변경 작업을 수행하는
자동화된 에이전트라면 먼저 이 파일을 읽고 지침을 따르세요.

## 이 저장소의 목적

**처음부터 프로덕션까지 AI 에이전트 구축** 은 Microsoft 학습 과정입니다. 이 과정에서는 개발자에게
다음을 사용하여 AI 에이전트를 설계, 구축, 평가, 배포 및 운영하는 방법을 가르칩니다: **Microsoft Foundry** 를 사용하며,
**Microsoft Agent Framework (MAF)**. 콘텐츠는 각기
`README.md` 및 실행 가능한 Python 샘플을 포함하는 일련의 강의로 구성됩니다.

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

## 핵심 규칙

1. **비밀 정보를 절대 커밋하지 마세요..** 추적되는 파일은 `*.env.example` 파일뿐이며, 실제 `.env` 파일은
   git에서 무시됩니다. 샘플이나 문서에 엔드포인트, 키, 토큰 또는 연결 문자열을 하드코딩하지 마세요.
2. **다음 파일은 수정하지 마세요: `translations/` 또는 `translated_images/`.** 이 파일은 자동으로 생성됩니다. 생성 작업은
   번역 GitHub Action입니다. 직접 수정하지 말고, 최상위 강의
   파일만 변경하세요.
3. **더 이상 사용되지 않는 모델 금지.** 다음을 사용하세요: **`gpt-5.1`** 채팅용/평가용으로, **`gpt-5-codex`** 코딩용으로 사용하세요.
   다음을 <strong>사용</strong> 하지 `gpt-4o`, `gpt-4.1`, 또는 사용이 중단된 다른 모델을 사용하지 마세요. 또한 다음도 사용하지 마세요: *GitHub Models*
   (2026년 7월 30일 사용 중단) — 모든 모델은 Microsoft Foundry를 통해 제공됩니다. 모델은 다음 일정에 따라 사용이 중단됩니다:
   [Learn에 게시된 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026년 12월 10일 기준으로, `gpt-5-codex` 은 2027년 3월 17일에, `gpt-5.1` 은 2027년 7월 13일에 사용이 중단됩니다. 매주 실행되는
   `check_model_lifecycle.py` 작업은 180일 전에 경고하고 60일 전에 실패합니다. 이 경우 대체 모델을 배포하고 기본값을 변경한 다음,
   파일과 `.env.example` 문서를 함께 변경하고, 병합하기 전에 `azure.yaml` 강의의 실시간 검사를 다시 수행하세요.
   강의의 실시간 검사를 다시 수행하세요.
4. **최신 SDK 인터페이스를 사용하세요..** 샘플은 다음에 고정된 Agent Framework 구성 요소 패키지를 대상으로 합니다: `requirements.txt`
   와 `FoundryChatClient` 및 **Responses API**. 이전
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 패턴을 다시 도입하지 마세요.
5. **최신 용어를 사용하세요.**: *Microsoft Foundry* (‘Azure AI Foundry’가 아님), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *자체 AKS 클러스터에서 호스팅되는 에이전트 (BYO AKS, 미리 보기)*.

## 설정

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

요구 사항: **Python 3.12+**, 및 **Azure CLI**, 와 다음에 대한 액세스 권한: **Microsoft Foundry** 프로젝트
배포된 GPT-5 시리즈 모델이 포함된 프로젝트. 각 강의 README에는 해당 강의의 사전 요구 사항과 필요한 환경 변수가 나열되어 있습니다.
필요한 환경 변수 (강의별 `.env.example` 가 있는 경우).

## 샘플 실행

대부분의 lesson-2 샘플은 로컬 **DevUI를** 전용 포트에서 실행합니다 ((예: 8090–8096).)A2A
lesson 7의 서버는 포트 9000에서 수신 대기합니다. 정확한 명령을 확인하려면 각 샘플의 docstring과/README를 확인하세요. 샘플은 정확한 명령과 포트를 확인하세요.
또한 포트를 확인하세요. 샘플은 실제 Foundry 엔드포인트를 호출하므로 유효한 `.env` 및 `az login`.

## 변경 사항 검증

다음을 사용하세요: [README의 검증 명령](./README.md#validate-the-samples).
각 Python 계약 테스트 모음을 해당 환경에서 실행하세요. `requirements.txt`.

- **정적 검사: (커밋 전에 통과해야 합니다.):** 모든 샘플을 바이트 컴파일하세요.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell에서:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 링크:** CI는 모든 소스 Markdown을 lychee로 검사합니다. 로컬 앵커는 오프라인에서 확인하고,
  공개 링크는 다음으로 확인하세요: `.github/lychee.toml`.
- **오프라인 계약 테스트:** `tests/test_repository_contracts.py` azd
  `azure.yaml` 가 존재하지 않는 프로젝트, 진입점 또는 Dockerfile을 가리키거나 README 또는
  `.env.example` 에 문서화되지 않은 변수를 읽는 경우, 또는 테스트 모음이 CI 매트릭스에서 누락된 경우 빌드에 실패합니다. 또한 소스에서
  사용 중단된 모델, 레거시 클라이언트, GitHub Models 엔드포인트, 실제 식별자 또는 비밀 정보를 검색합니다. 오류
  메시지에는 파일과 규칙이 표시되며, 일치한 값은 표시되지 않습니다.
- **azd 정의 및 문서화된 명령:** 다음 `manifests` CI 작업은 다음에 나열된 azd 확장을 설치합니다:
  에서 `.github/azd-extensions.txt`을 실행하고 `azd ai agent doctor --local-only` 모든 `azure.yaml` 발견 항목에서 실행하며
  을 실행합니다. 이 작업은 `python .github/scripts/check_azd_docs.py`을 검사하는데,
  GitHub Actions `run:` 블록의 명령, 하위 명령 및 플래그가 설치된 `azd` CLI에 없는지 확인합니다. 끌어오기 요청에서는 고정된 azd 및
  확장 버전을 사용합니다. 주간 일정 실행에서는 최신 릴리스도 사용하므로
  상위 프로젝트의 변경 사항이 학습자에게 전달되기 전에 여기서 드러납니다. 의도적으로 사용 중단된 명령을 예시로 들 경우, 코드 블록 바로 앞 줄에 (`azd ext install
  microsoft.foundry`)을 넣으세요.
  `docs-check: skip` 을 코드 블록 앞 줄에 넣어 사용 중단된 명령의 의도적인 예시를 제외 처리하세요.
  로컬에서는 동일한 확장을 설치한 다음 저장소 루트에서 스크립트를 실행하세요.
- **모델 수명 주기:** 주간 일정 및 수동 실행에서 실행되며 (Microsoft Learn을 읽기 때문에 끌어오기 요청에서는 실행되지 않습니다.
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` 소스에서 사용되는 모든 모델 이름을 찾아
  Learn의 사용 중단 일정과 비교합니다. 사용 중단 180일 전에는 경고하고, 60일 전부터 실패 처리하며, 모델이 사용 중단되면 역시 실패 처리합니다.
  과정에서 금지한 모델은 무시합니다.
- **스모크 테스트:** `.github/workflows/smoke-test-hosted-agent.yml` 기존에 호스팅된 항목을 호출할 수 있습니다:
  기본 프롬프트 또는 관리형 하네스 배포 (`workflow_dispatch` 에서 `main`OIDC).
  끌어오기 요청 검사에는 Azure 자격 증명이나 배포가 필요하지 않습니다. AKS 호스팅 강의는
  (Lesson 8) 에서만 오프라인으로 검사합니다. 단위 테스트와 `azd ai agent doctor --local-only`.

CI는 자동으로 검색합니다: `.py` 파일과 `azure.yaml` 정의를 검색하므로 워크플로를 수정하지 않아도 새 샘플이 검사 대상에 포함됩니다. 새 테스트 모음은
워크플로에 반영되어야 합니다. 새 테스트 모음은 (옆의 `tests/` 폴더에 `requirements.txt`) 항목 하나를 추가해야 하며,
`python-samples` 매트릭스에 추가될 때까지 계약 테스트가 실패합니다. 실패하는 코드를 커밋하지 마세요:
`py_compile`.

## 커밋 규칙

- 명확하고 명령형인 메시지로 범위가 명확한 커밋을 작성하세요.
- 에이전트 지원을 받아 커밋하는 경우 공동 작성자 푸터를 포함하세요:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
생성된 캐시, 가상 환경 또는 `.env` 파일은 커밋하지 마세요. (모두 git에서 무시되는 항목입니다.).

## 변경할 위치

| 변경 내용 | 위치 |
|--------|----------|
| 강의 서술 콘텐츠 / 강의 텍스트 | `lesson-*/README.md` (소스만 수정하세요 — 절대 `translations/`) |
| 실행 가능한 코드 | `lesson-*/**.py`, `setup_vector_store.py` |
| 종속성 | `requirements.txt` 파일 (버전은 고정된 상태로 유지하세요). Dependabot은 매주 업데이트를 묶어서 엽니다. 과정 검증 워크플로가 통과한 경우에만 병합하세요. |
| 환경 변수 문서 | `.env.example`, 강의별 `.env.example` |
| CI / 정적 검사 | `.github/workflows/` |
| AI 어시스턴트용 과정 기술 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->