# 변경 기록

다음 항목에 대한 모든 주요 변경 사항은 **Building AI Agents from Zero to Production** 여기에 기록되어 있습니다.

형식은 다음을 기반으로 합니다 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
이 과정은 버전이 지정된 소프트웨어 패키지가 아니라 계속 발전하는 커리큘럼이므로, 변경 사항은
시맨틱 버전 번호가 아니라 변경 사항이 반영된 날짜별로 묶었습니다.

## 2026년 7월 13일

### 추가됨
- **공개 공유를 위한 저장소 정리** — 전용 `.gitignore` 으로 강화했습니다
  Python / 노트북 / 비밀 정보 / OS 섹션 (환경 파일 변형을 포함하면서 `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), 모든 `*.env.example`
  추적 파일을 유지했습니다. 다음 항목도 추가했습니다 `CHANGELOG.md`, `AGENTS.md` 기여자/에이전트 가이드 및 과정 스킬
  파일.

### 변경됨
- 저장소를 공개 공유에 적합하도록 준비했습니다. 게시된 문서에서 개인 정보 및 실제 환경 식별자를 제거하고
  (계정, 프로젝트, 리소스 그룹 및 ID 이름을) 내부
  현대화/갭 분석 보고서를 저장소 밖으로 옮겼습니다 (학습자용 요약은 이
  변경 기록에 있습니다).

## [2026 Foundry modernisation]

과정을 다음에 맞추기 위한 기술, 용어 및 커리큘럼 전면 개편
**Microsoft Foundry 2026** 플랫폼. 코드 수준의 마이그레이션 세부 정보는 `MIGRATION-GUIDE.md` 에서 확인하세요.

### 추가됨
- **레슨 5 – 프로덕션 호스팅 에이전트** (`lesson-5-hosted-agents-production/`): 호스팅 에이전트와
  기능 호스트, 자체 Cosmos DB 사용 / 스토리지 / AI Search, 메모리 및 스레드 지속성,
  호스팅 MCP 승인 워크플로 및 거버넌스 체크리스트.
- **레슨 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): 도구를 한 번 정의하고 중앙에서 관리하며
  실행 가능한 사용 예제 추가 (`toolbox_agent.py`) 이를 통해 다음을 경유하여 toolbox에 연결합니다
  단일 MCP 엔드포인트.
- **레슨 7 – 다중 에이전트 및 A2A** (`lesson-7-multi-agent-a2a/`): 공개
  Agent-to-Agent (A2A) 프로토콜을 통해 에이전트를 노출하고 (`a2a_server.py`) 원격 에이전트를 피어로 사용합니다
  (`a2a_client.py`). 실제 환경에서 엔드투엔드 검증을 완료했습니다.
- **작업 추천 에이전트** (`lesson-2-agent-development/task-recommendation-agent.py`):
  GitHub 원격 MCP 서버를 도구로 사용하여 시나리오 2 레슨 1을 구현합니다.
- **벡터 저장소 설정 스크립트** (`setup_vector_store.py`): 벡터 저장소를 만들고 데이터를 채웁니다
  직원 검색 에이전트에 필요한 (이전에 참조되었지만 누락된).
- **CI 스모크 테스트 및 정적 검사** (`.github/workflows/smoke-test-hosted-agent.yml`): `static` 작업에서
  `py_compile` 및 markdown-link-check를 모든 PR에서 실행하고/푸시 시 `smoke` 작업에서 AI Smoke Test
  액션을 배포된 호스팅 에이전트 대상으로 실행합니다 (OIDC, `workflow_dispatch`).
- **사전 요구 사항 및 설정 안내** 각 레슨과 루트 README에 추가
  (Python 3.12 이상, `az login`모델 안내, 비용 및 정리).
- **새로운 대표 문서**: `MIGRATION-GUIDE.md`.

### 변경됨
- **브랜드 변경**: *Azure AI Foundry* → **Microsoft Foundry** 과정 전반에서 사용하도록 변경했습니다.
- **SDK 마이그레이션** 최신 Microsoft Agent Framework 인터페이스에 맞췄습니다. 이제 샘플에서는
  `agent-framework` `1.2.0` 와 함께 `FoundryChatClient` 및 **Responses API**, 를 사용하며
  이전 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 패턴을 대체합니다.
- **종속성 버전 고정**: `requirements.txt` 이제 다음 항목의 버전을 고정합니다 `agent-framework`, `agent-framework-foundry`
  및 관련 패키지를 사용하며, 버전이 고정되지 않은 프리릴리스를 설치하지 않아 샘플을 재현 가능하게 했습니다.
- **환경 변수** 간의 일관성을 맞췄으며 `deploy.py`, `agent.yaml`, `main.py` 및
  `.env.example` 파일도 정리했습니다.
- README 아키텍처 다이어그램과 에이전트/시나리오 카탈로그를 제공되는 코드에 맞게 다시 작성했습니다.

### 수정됨
- 루트 README에서 레슨 4로 연결되는 잘못된 링크를 수정했습니다 (`lesson-4-agentdeployment`).
- 내용이 비어 있던 레슨 3 README를 작성했습니다 (평가 및 관측 가능성).
- 더 이상 사용되지 않는 `asyncio.get_event_loop().run_until_complete` 패턴을
  학습 추천 에이전트에서 교체했습니다.

### 사용 중단됨 / 제거됨
- 지원 종료된 다음 항목의 사용을 모두 제거했습니다 **GPT-4o / GPT-4.1** 모델. 채팅 및 평가 샘플은 이제 다음을 사용합니다
  **gpt-5.1**; 코딩 샘플은 다음을 사용합니다 **gpt-5-codex**.
- 다음 사항을 문서화했습니다 **GitHub Models** 지원 종료 예정입니다 (2026년 7월 30일); 이 과정은 모든 모델을 제공합니다
  Microsoft Foundry를 통해 제공하며 GitHub Models에 의존하지 않습니다.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->