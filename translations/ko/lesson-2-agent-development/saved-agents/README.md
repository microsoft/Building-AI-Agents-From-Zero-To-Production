# 두 개의 Foundry 프롬프트 런타임으로 동일한 온보딩 작업 실행하기

하나의 [저장된 프롬프트 에이전트](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) 는 Foundry 프로젝트에서 이름과 버전을 가집니다. Foundry는 해당 지침을 실행합니다. 이는 Python이 모델 호출을 오케스트레이션하는 Lesson 2 DevUI 샘플과 다르며, [Lesson 4의 호스팅 에이전트](../../lesson-4-agentdeployment/README.md)의 경우에는 Foundry가 **사용자의 코드**.

| 직접 해보기 | 확인할 사항 |
| --- | --- |
| [기본 프롬프트 런타임](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | 버전이 지정된 에이전트가 체크리스트 질문에 답합니다. 컨테이너, 사용자 지정 오케스트레이션 또는 하네스 도구는 필요하지 않습니다. |
| [Microsoft Copilot 하네스 (미리 보기)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | 여전히 프롬프트 에이전트입니다. 에이전트는 체크리스트를 관리형 작업 공간에 기록하고 다음 턴에서 읽을 수 있습니다. 실행할 Docker 이미지나 로컬 하네스는 필요하지 않습니다. |

## 1. 기본 프롬프트 에이전트 만들기

루트 요구 사항을 설치하고 [루트 요구 사항](../../../../requirements.txt)을 설치하고 `az login`로그인한 다음 [`.env.example`](../../../../.env.example) 에 복사합니다 `.env` 저장소 루트에 `FOUNDRY_PROJECT_ENDPOINT` 설정하고 `FOUNDRY_MODEL` 다음을 <strong>프로젝트</strong> 엔드포인트와 **배포 이름**. ID에 다음 권한이 필요합니다: **Foundry User** 해당 프로젝트에 대한 액세스 권한

저장소 루트에서 다음을 실행합니다:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

다음이 `Created onboarding-…, version …` 뒤에 비어 있지 않은 체크리스트가 출력되는지 확인합니다. 스크립트는 고유한 이름의 에이전트를 만들고, 대화를 시작하고, 에이전트의 Responses 엔드포인트를 호출한 뒤 종료 시 대화와 샘플 에이전트를 삭제합니다. SDK의 `allow_preview=True` 는 **에이전트 범위 클라이언트**; 를 활성화하지만 Copilot 하네스는 활성화하지 않습니다. 이 호출은 모델 사용량을 발생시킵니다. 정리 전에 프로세스를 중단한 경우 Foundry에서 출력된 샘플 에이전트만 삭제하세요.

## 2. 관리형 Copilot 하네스 사용해 보기 (공개 미리 보기)

다음 항목을 사용합니다: **새 에이전트 이름**: 이 미리 보기 기간에는 기존 에이전트 버전을 변경해 하네스를 추가하거나 제거할 수 없습니다. 먼저 다음을 확인하세요: [지원되는 지역 및 모델](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) 배포는 추론과 도구 호출을 지원해야 합니다. BYOM(Bring Your Own Model) 배포는 지원되지 않습니다. 이 미리 보기에는 프로덕션 SLA가 없습니다.

다음을 사용합니다: **기존 학습 프로젝트** 와 모델 배포를 사용합니다. 다음을 설치하고 [azd 및 Foundry 확장](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)로그인한 다음 `azd auth login`터미널에서 엽니다. 해당 셸에서 미리 보기를 활성화합니다: `managed-harness` 터미널에서 엽니다. 해당 셸에서 미리 보기를 활성화합니다:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash에서는 다음을 사용합니다: `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`환경을 명시적으로 설정합니다. 이 환경은 저장소의 Python `.env`과 별개입니다. 아래 자리 표시자를 기존 값으로 바꾸세요. 만약 `onboarding-checklist` 이 이미 사용 중이라면 배포 전에 서비스의 `name` 을 `azure.yaml` 에서 새 이름으로 변경하세요.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

게시된 버전을 확인합니다. 정의에는 `kind: prompt`, `harness.type: microsoft_copilot_preview`가 있어야 하며, 하네스 도구 모음에서는 파일 읽기만/쓰기가 활성화되어 있어야 합니다. 이 예제에는 셸, 웹 액세스, 하위 에이전트 또는 도구 연결이 필요하지 않습니다.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

파일이 기록되었다는 주장만 보지 말고 응답 추적에서 파일 작업을 확인합니다. SDK 출력에서는 다음과 같은 `function_call` 항목이 표시됩니다: `create` 및 `view`각 항목 뒤에 `function_call_output`가 옵니다. 두 번째 턴은 **동일한 대화**. 를 사용해야 합니다. 새 대화에는 별도의 작업 공간이 생성되어 파일을 볼 수 없습니다. 이는 영구적인 문서 저장소가 아닙니다. SDK 코드에서는 매 요청마다 에이전트의 <strong>에이전트</strong> Responses 엔드포인트와 명시적인 대화를 사용하세요. 여기서는 프로젝트 수준의 Responses 엔드포인트를 대신 사용할 수 없습니다.

체크리스트를 텍스트로 다시 읽는 것은 다운로드 가능한 파일을 반환하는 것과 다릅니다. 생성된 파일을 반환하거나 Toolbox를 사용하려면 **에이전트 ID** 에도 프로젝트의 Foundry User 권한이 있어야 합니다. 개발자에게만 권한을 부여하는 것으로는 충분하지 않습니다. 이 실습에는 두 기능 모두 필요하지 않습니다.

완료되면 `azd ai agent delete` 이 예제의 디렉터리에서 실행합니다. 확인 메시지에서 대상 이름을 검토하고 <strong>절대로</strong> 공유 프로젝트나 리소스 그룹을 삭제하지 마세요. 스크립트에서는 `--no-prompt` 도 명시적인 동의로서 `--force` 가 필요합니다. 자세한 내용은 다음을 참조하세요: [Copilot 하네스 사용](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) 현재 도구, 파일, ID 및 미리 보기 제한 사항을 확인하세요.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->