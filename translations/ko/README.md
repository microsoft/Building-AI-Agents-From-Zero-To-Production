# AI 에이전트: 처음부터 프로덕션까지 구축하기

![AI 에이전트: 처음부터 프로덕션까지 구축하기](../../translated_images/ko/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 다국어 지원

#### 번역 제공: [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[아랍어](../ar/README.md) | [벵골어](../bn/README.md) | [불가리아어](../bg/README.md) | [버마어 (미얀마)](../my/README.md) | [중국어 (간체)](../zh-CN/README.md) | [중국어 (번체, 홍콩)](../zh-HK/README.md) | [중국어 (번체, 마카오)](../zh-MO/README.md) | [중국어 (번체, 대만)](../zh-TW/README.md) | [크로아티아어](../hr/README.md) | [체코어](../cs/README.md) | [덴마크어](../da/README.md) | [네덜란드어](../nl/README.md) | [에스토니아어](../et/README.md) | [핀란드어](../fi/README.md) | [프랑스어](../fr/README.md) | [독일어](../de/README.md) | [그리스어](../el/README.md) | [히브리어](../he/README.md) | [힌디어](../hi/README.md) | [헝가리어](../hu/README.md) | [인도네시아어](../id/README.md) | [이탈리아어](../it/README.md) | [일본어](../ja/README.md) | [칸나다어](../kn/README.md) | [크메르어](../km/README.md) | [한국어](./README.md) | [리투아니아어](../lt/README.md) | [말레이어](../ms/README.md) | [말라얄람어](../ml/README.md) | [마라티어](../mr/README.md) | [네팔어](../ne/README.md) | [나이지리아 피진어](../pcm/README.md) | [노르웨이어](../no/README.md) | [페르시아어 (파르시어)](../fa/README.md) | [폴란드어](../pl/README.md) | [포르투갈어 (브라질)](../pt-BR/README.md) | [포르투갈어 (포르투갈)](../pt-PT/README.md) | [펀자브어 (구르무키 문자)](../pa/README.md) | [루마니아어](../ro/README.md) | [러시아어](../ru/README.md) | [세르비아어 (키릴 문자)](../sr/README.md) | [슬로바키아어](../sk/README.md) | [슬로베니아어](../sl/README.md) | [스페인어](../es/README.md) | [스와힐리어](../sw/README.md) | [스웨덴어](../sv/README.md) | [타갈로그어 (필리핀어)](../tl/README.md) | [타밀어](../ta/README.md) | [텔루구어](../te/README.md) | [태국어](../th/README.md) | [터키어](../tr/README.md) | [우크라이나어](../uk/README.md) | [우르두어](../ur/README.md) | [베트남어](../vi/README.md)

> **로컬에서 복제하고 싶으신가요?**
>
> 이 리포지토리에는 50개 이상의 언어 번역이 포함되어 있어 다운로드 크기가 크게 늘어납니다. 번역을 제외하고 복제하려면 sparse checkout을 사용하세요:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> 이렇게 하면 훨씬 빠르게 다운로드하면서 과정을 완료하는 데 필요한 모든 항목을 얻을 수 있습니다.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI 에이전트 개발 수명 주기의 기본 사항을 가르치는 과정

[![GitHub 라이선스](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub 기여자](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub 이슈](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub 풀 리퀘스트](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR 환영](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 시작하기

이 과정에서는 AI 에이전트 구축 및 배포의 기본 사항을 다루는 강의를 제공합니다.

각 강의는 이전 강의 내용을 바탕으로 하므로 처음부터 시작해 끝까지 차례대로 진행하는 것을 권장합니다.

AI 에이전트 주제에 대해 더 알아보고 싶다면 다음을 살펴보세요: [초보자를 위한 AI 에이전트 과정](https://aka.ms/ai-agents-beginners).

### 다른 학습자와 만나고 궁금한 점에 대한 답변을 받아보세요

막히는 부분이 있거나 AI 에이전트 구축에 관해 궁금한 점이 있으면 전용 Discord 채널에 참여하세요: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 필요한 항목

강의 1과 5에서는 설계 및 프로덕션 관련 의사 결정을 다룹니다. 나머지 강의에는 실행 가능한 샘플이 포함되어 있습니다. 다음을 할 수 있습니다: [이 리포지토리를 포크하여](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 자신만의 사본을 만드세요.

현재 이 과정에서는 다음을 사용합니다:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — 배포된 **GPT-5 시리즈** 모델이 있는 프로젝트 (예를 들어 `gpt-5.1`). <strong>퇴역한</strong> GPT-4o / GPT-4.1 모델은 사용하지 마세요.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — 실행하기 전에 다음을 사용해 로그인하세요: `az login` 모든 샘플을 실행하기 전에
- **Python 3.12 이상**

시작하기 전에 이러한 서비스에 액세스할 수 있는지 확인하세요.

**모델 수명 주기:** Foundry 모델은 공지된 일정에 따라 퇴역합니다. 2026년 12월 10일 기준으로 Microsoft Learn에는 다음과 같이 나와 있습니다: `gpt-5-codex` (코딩 에이전트의 모델은) 다음 날짜에 퇴역합니다: **2027년 3월 17일** 그리고 `gpt-5.1` 다음 날짜에 **2027년 7월 13일**; 최신 GPT-5 및 GPT-6 모델을 일반적으로 사용할 수 있습니다. 대부분의 텍스트 에이전트 샘플은 다음과 같은 환경 변수에서 배포 이름을 읽습니다: `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` 또는 `MODEL_DEPLOYMENT`일부 샘플은 해당 변수가 필수이고 다른 샘플은 기본값을 제공합니다. 최신 모델로 전환하려면 모델을 배포한 다음 샘플의 변수나 저장된 에이전트 구성을 변경하세요. 강의 8의 `azure.yaml`처럼 일부 매니페스트에서는 모델을 직접 지정합니다. 시작하기 전에 [모델 퇴역 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 을 확인하세요. 매주 실행되는 CI 검사는 이 과정에서 언급하는 모델의 퇴역이 임박하면 경고합니다.

### 컨테이너에서 개발하기

이 [devcontainer 구성은](../../.devcontainer/devcontainer.json) Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, Python 및 Bicep용
VS Code 확장을 제공합니다. GitHub Codespaces에서도 사용할 수 있습니다.

1. 로컬 개발을 위해 Docker Desktop (또는 Docker 호환 런타임) 과 VS Code용 **Dev Containers** 확장을 설치한 다음 Docker를 시작하세요.
2. VS Code에서 이 리포지토리를 열고 명령 팔레트에서 **Dev Containers: Reopen in Container** 를 실행하거나 이 리포지토리에 Codespace를 만드세요.
3. 설정이 루트 Python 요구 사항을 설치할 때까지 기다리세요. Python 및 새 터미널에 대해 자동으로 선택되는 `/home/vscode/.venvs/course`환경이 사용됩니다. 호스트 OS에서 만든 가상 환경을 활성화하지 마세요.
4. 루트에 `.env` 파일을 [`.env.example`](../../.env.example)에서 복사해 만들고, 기존 값은 유지하면서 Microsoft Foundry 프로젝트 및 모델 설정을 입력하세요.
5. 컨테이너 터미널에서 다음을 사용해 로그인하세요: `az login --use-device-code`. 배포 강의에서는 다음 명령도 실행하세요: `azd auth login --use-device-code`.

강의의 지침에 따라 샘플을 실행하세요. DevUI 포트 **8090-8096**, 와 A2A
서버 포트, **9000**, 그리고 ChatKit 포트 **3000** 와 **8001** 는 자동으로 포워딩됩니다.
컨테이너 설정 중에는 에이전트가 시작되지 않으며 Azure 리소스도 프로비저닝되지 않습니다.

강의 4에는 백엔드, 호스팅 에이전트 및 프런트엔드 관련 추가 종속성이 있습니다. 강의의
[설정 지침](./lesson-4-agentdeployment/README.md)을 따르고, 각 Python 구성 요소가 자체 요구 사항을 사용하도록 별도의
가상 환경을 사용하세요.
프런트엔드 디렉터리에서 다음 명령으로 프런트엔드 패키지를 설치하세요: `npm ci`
해당 프런트엔드 디렉터리에서

개발 컨테이너의 Python 3.12로 과정 샘플과 ChatKit을 실행할 수 있습니다. 하지만
호스팅 런타임 자체에는 Python 3.13을 사용하는 Dockerfile이나 강의의 `azd` 소스
배포를 사용하세요. 두 방법 모두 개발 컨테이너와 별도로 런타임을 선택합니다.

브라우저 기반 GitHub Codespaces를 사용하는 경우 해당 디렉터리에서 프런트엔드를 시작하고,
전달된 호스트 이름을 명시적으로 허용하세요. 다음 명령을 실행하면 됩니다:
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

컨테이너는 호스트 Docker 데몬에 액세스하여 강의 4 이미지를 빌드할 수 있습니다. 신뢰할 수 있는 리포지토리만
컨테이너에서 여세요. Docker 액세스 권한을 통해 호스트 데몬을 제어할 수 있기 때문입니다.
호스트의 Azure 자격 증명은 컨테이너에 탑재되지 않으므로 컨테이너를 다시 빌드한
후 컨테이너 내부에서 다시 로그인하세요. 기존 `.env` 파일은 컨테이너 설정 과정에서 덮어쓰지 않습니다.

> **💰 비용 및 정리.** 실습 강의에서는 실제 Azure 리소스, 즉 Microsoft Foundry
> 프로젝트, 모델 배포, 벡터 저장소, 그리고 (강의 4~6의) 호스팅 에이전트 및 도구 상자를 만듭니다.
> 이러한 리소스가 존재하는 동안 비용이 발생할 수 있습니다. 강의 또는 과정을 마치면 더 이상 필요하지 않은
> 리소스를 삭제하세요. 가장 간단한 방법은 모든 리소스를 전용 리소스 그룹에 넣고 작업이 끝났을 때
> 그룹 전체를 삭제하는 것입니다:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundry 포털에서 개별 에이전트, 벡터 저장소 및 도구 상자를 삭제할 수도 있습니다.

> **모델에 대한 참고 사항.** 이 과정에서는 모든 모델을 다음을 통해 제공합니다: **Microsoft Foundry**. 이 과정은 **GitHub Models를**
> 사용하지 않습니다. GitHub Models는 *2026년 7월 30일에 퇴역했습니다.*, Microsoft Foundry가 **공식 마이그레이션 경로입니다. GitHub Models를 호출하는 기존 코드가 있다면** 대신 Foundry 모델 배포를 지정하세요.
> 먼저 다음을 살펴보세요:
> 에이전트 유형 선택

Foundry 프롬프트 에이전트와 호스팅 에이전트, Microsoft Copilot 하네스 [(미리 보기),](./lesson-1-agent-design/README.md#choosing-an-agent-type)
Foundry의 **(Microsoft 365 Copilot 에이전트를 비교할 수 있습니다. 이 과정에서는 Developer Onboarding Agent의)** 로직을 코드에 유지하고 Foundry가 프로덕션 호스팅을 관리합니다.
코드에서 차이를 확인하려면
저장된 프롬프트 에이전트 및 관리형 하네스 실습을 실행하세요. 기본 프롬프트 에이전트는 온보딩 체크리스트를 반환합니다. 하네스 예제는 이를 대화 작업 공간에 저장하고 다음 차례에 다시 읽어옵니다. Foundry가 자체 Python 프로세스를 실행하도록 하려면 대신

강의 4를 [사용하세요. 모델, 도구 또는 미리 보기 런타임을 선택하기 전에](./lesson-2-agent-development/saved-agents/README.md)Foundry 가용성 표 [를 확인하세요.](./lesson-4-agentdeployment/README.md) 강의 [설명](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 에이전트 설계

## "개발자 온보딩" 에이전트 사용 사례와 효과적인 에이전트를 설계하는 방법을 소개합니다.

| **에이전트 개발**         | **Microsoft Agent Framework를 사용해**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [신규 개발자의 온보딩을 돕는 전문 에이전트 모음을 구축합니다.](./lesson-1-agent-design/README.md)       | 에이전트 평가  |
| [Microsoft Foundry를 사용해 AI 에이전트의 성능과 개선 방법을 알아봅니다.](./lesson-2-agent-development/README.md)  | 에이전트 배포 (Microsoft Foundry 호스팅 에이전트와 OpenAI ChatKit을 사용해 AI 에이전트를 프로덕션 환경에 배포하는 방법을 알아봅니다.)프로덕션용 호스팅 에이전트       |
| [호스팅 에이전트를 기업용 프로덕션 환경으로 가져오세요. 호스팅 에이전트와 기능 호스트, 자체 스토리지 사용, 메모리 및 거버넌스를 다룹니다.](./lesson-3-agent-evals/README.md)  | Microsoft Toolbox |
| [도구를 한 번 정의하고 중앙에서 관리하세요. 도구 상자를 구축하고, 단일 MCP 엔드포인트를 통해 에이전트에서 사용하며, 도구의 버전을 안전하게 관리합니다.](./lesson-4-agentdeployment/README.md)   | 과정       |
| [설명](./lesson-5-hosted-agents-production/README.md)   | 에이전트 설계       |
| ["개발자 온보딩" 에이전트 사용 사례와 효과적인 에이전트를 설계하는 방법을 소개합니다.](./lesson-6-toolbox/README.md)   | 도구를 한 번 정의하고 중앙에서 관리하세요. 도구 상자를 구축하고, 단일 MCP 엔드포인트를 통해 에이전트에서 사용하며, 도구의 버전을 안전하게 관리합니다.       |
| [멀티 에이전트 및 A2A](./lesson-7-multi-agent-a2a/README.md)   | 에이전트를 네트워크 서비스로 구성: 개방형 Agent-to-Agent를 통해 에이전트를 노출하고 (A2A) 프로토콜을 사용해 원격 에이전트를 피어로 사용합니다.       |
| [자체 AKS에서 호스팅되는 에이전트 (미리 보기)](./lesson-8-hosted-agents-on-aks/README.md)   | 직접 운영하는 Kubernetes 클러스터에서 호스팅 에이전트를 실행하세요. 자체 AKS를 가져와 공유 운영 모델, 클러스터 사전 점검, 배포 안내를 이용할 수 있습니다.       |
| [Agent Optimizer (미리 보기)](./lesson-9-agent-optimizer/README.md)   | 평가 기반 반복을 통해 에이전트를 개선하세요. 기준 점수를 매기고, Agent Optimizer가 후보를 제안하도록 한 다음, 최적의 후보를 검토하고 적용합니다.       |
| [루틴 (미리 보기)](./lesson-10-routines/README.md)   | 일정에 따라 또는 이벤트에 응답해 에이전트를 실행하고, 실행 기록을 확인하고, 토큰을 더 이상 소비하지 않도록 루틴을 삭제합니다.       |
| [음성 에이전트](./lesson-11-voice-agents/README.md)   | 에이전트에 음성을 부여하세요. 관리형 음성 에이전트를 만들고, 마이크 없이 Python에서 대화하고, 이벤트 흐름, 지연 시간 및 보안을 살펴봅니다.       |
| [프로덕션 모니터링](./lesson-12-production-monitoring/README.md)   | 에이전트를 출시한 후 운영하세요. 추적 데이터를 Application Insights로 보내고, KQL로 쿼리하고, 지속적 평가로 실시간 트래픽을 채점합니다 (미리 보기).       |
| [CI/에이전트용 CD](./lesson-13-agent-cicd/README.md)   | 에이전트의 성능 저하를 방지하세요. GitHub Actions에서 평가와 스모크 테스트를 실행하고, 테스트된 버전을 프로덕션으로 승격합니다.       |
| [메모리와 스킬 (미리 보기)](./lesson-14-memory-and-skills/README.md)   | 대화 전반에 걸쳐 에이전트에 장기 메모리를 제공하고, 에이전트에 연결하는 재사용 가능한 버전 관리 스킬을 패키징합니다.       |


## 샘플 검증

이 [과정 검증 워크플로](../../.github/workflows/smoke-test-hosted-agent.yml) 는 풀 리퀘스트, 다음 브랜치로의 푸시 `main`및 매주 실행됩니다. 매주 실행되는 검사는 이 저장소 외부의 변경 사항도 포착합니다. 여기에는 종속성, 새로운 azd 또는 Foundry 확장 릴리스, 이동된 문서가 포함됩니다. 이 작업은 패키지를 설치하기 위해 네트워크 액세스가 필요하지만, **Azure 계정, 모델 배포, PAT 또는 실제 `.env`**.

| 검사 | 로컬에서 재현 |
| --- | --- |
| Python 샘플 동작 및 SDK 호환성 | 사용 **별도의 가상 환경을** 저장소 루트에 (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (런타임에 맞는 3.13)을 사용하고, `lesson-4-agentdeployment/chatkit-server` (3.12)을 사용합니다. 각 환경에서 다음을 실행합니다. `python -m pip install -r requirements.txt`, `python -m pip check`, 그다음 `python -m unittest discover -v -s tests`. |
| 저장소 계약 | 루트 테스트 스위트의 일부입니다 (`tests/test_repository_contracts.py`). azd 정의가 존재하지 않는 진입점, Dockerfile 또는 프로젝트 폴더를 가리키거나, 문서화되지 않은 변수를 읽거나, CI에서 실행하지 않는 테스트 스위트가 있으면 실패합니다. 또한 소스에서 사용 중단된 모델, 레거시 클라이언트, 라이브 식별자 또는 비밀이 있는지 검사합니다. |
| ChatKit 프런트엔드 | 에서 `lesson-4-agentdeployment/chatkit-server/frontend`을 실행하고 `npm ci` 및 `npm run build` Node.js 22를 사용합니다. |
| 배포 패키징 | CI는 선택적 레지스트리 Bicep을 컴파일하고, 고정된 요구 사항을 기반으로 Lesson 4 호스팅 에이전트 및 Lesson 8 AKS 에이전트 Docker 이미지를 빌드하고, `/readiness` 를 각각 검사합니다. 또한 `azd ai agent doctor --local-only` 라우팅할 수 없는 테스트 엔드포인트를 사용해 과정의 모든 `azure.yaml` 에서 (호스팅된 관리형 하네스와 [AKS 호스팅](./lesson-8-hosted-agents-on-aks/README.md) 을 실행합니다). 풀 리퀘스트에서는 고정된 azd 및 확장 버전을 사용합니다 (`.github/azd-extensions.txt`). 매주 실행할 때는 최신 버전도 설치합니다( `azd ext install microsoft.foundry`). 에이전트를 배포하지는 않습니다. |
| 워크플로 구문 | CI는 과정 워크플로와 Lesson 13의 배포 및 평가 템플릿에 대해 actionlint를 실행합니다. 로컬에서는 다음을 실행합니다. `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| 문서화된 azd 명령 | `python .github/scripts/check_azd_docs.py` 은 Markdown 예제와 GitHub Actions `run:` 블록을 검사하고, 설치된 CLI에 `azd` 명령, 하위 명령 또는 플래그가 없으면 실패합니다. 에 나열된 확장 프로그램을 설치한 후 실행하세요. `.github/azd-extensions.txt`. 로그인은 필요하지 않습니다. |
| 모델 수명 주기 | 매주 실행할 때 `python .github/scripts/check_model_lifecycle.py` 소스에 언급된 모든 모델을 다음과 비교합니다. [Learn의 사용 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). 사용 중단 180일 전에는 경고하고, 60일 전에는 실패합니다. |
| 문서 및 구문 | CI는 추적 중인 Python 파일을 컴파일하고 소스 Markdown의 로컬 경로, 앵커 및 공개 링크를 확인합니다. 생성된 번역은 편집하지 않습니다. |

**Azure가 필요한 경우:** 로컬 검사를 통해 모델이 해당 지역에서 사용 가능한지, ID가 데이터에 액세스할 수 있는지, 에이전트가 유용한 답변을 제공하는지는 확인할 수 없습니다. 기존 <strong>배포를</strong> 스모크 테스트하려면 다음을 실행하세요. **Foundry 과정 검증 → 워크플로 실행** 에서 `main`을 선택합니다 `hosted`, `prompt`또는 `harness` 해당 에이전트 이름을 입력합니다. 프롬프트/하네스 검사는 저장된 런타임을 확인하고, 에이전트 범위의 Responses 엔드포인트를 통해 프롬프트를 보내고, 완료된 비어 있지 않은 텍스트를 요구한 다음 대화를 정리합니다. 호스팅 검사는 [Lesson 4 스모크 테스트 사례](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)를 사용합니다. 어느 작업도 에이전트를 배포하지 않습니다.

저장소 변수 `FOUNDRY_PROJECT_ENDPOINT`와 비밀을 구성합니다 `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` 그리고 `AZURE_SUBSCRIPTION_ID` 에 대해 [OIDC 페더레이션 GitHub ID](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) 에 **Foundry User** 액세스 권한을 부여해 테스트 프로젝트에 연결합니다. 모델 및 도구 호출에는 요금이 발생할 수 있습니다. 품질 평가에는 [Lesson 3](./lesson-3-agent-evals/README.md) 을 사용하세요. 스모크 테스트 통과는 품질 점수를 의미하지 않습니다.

## 🎒 다른 과정

저희 팀은 다른 과정도 제작합니다! 다음 과정을 확인하세요:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![초보자를 위한 LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![초보자를 위한 LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![초보자를 위한 LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / 에이전트
[![초보자를 위한 AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 AI 에이전트](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### 생성형 AI 시리즈
[![초보자를 위한 생성형 AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![생성형 AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![생성형 AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![생성형 AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### 핵심 학습
[![초보자를 위한 ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 데이터 과학](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 사이버 보안](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![초보자를 위한 웹 개발](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 XR 개발](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot 시리즈
[![AI 페어 프로그래밍을 위한 Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C#용 Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot 어드벤처](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 기여

이 프로젝트는 기여와 제안을 환영합니다. 대부분의 기여를 위해서는 다음에 동의해야 합니다.
기여자 라이선스 계약 (CLA) 기여물을 사용할 권리를 보유하며 실제로 당사에 부여한다는 점을 명시하는
기여물 사용 권한입니다. 자세한 내용은 다음을 참조하세요. <https://cla.opensource.microsoft.com>.

풀 리퀘스트를 제출하면 CLA 봇이 자동으로 귀하의
CLA 제출 필요 여부를 확인하고 PR에 적절한 표시를 합니다 ((예: 상태 검사, 댓글)). 봇이 제공하는 안내를
따르기만 하면 됩니다. CLA를 사용하는 모든 저장소에서 한 번만 이 절차를 거치면 됩니다.

이 프로젝트는 다음을 채택했습니다: [Microsoft 오픈 소스 행동 강령](https://opensource.microsoft.com/codeofconduct/).
자세한 내용은 다음을 참조하세요: [행동 강령 FAQ](https://opensource.microsoft.com/codeofconduct/faq/) 또는
문의하세요 [opencode@microsoft.com](mailto:opencode@microsoft.com) 추가 질문이나 의견이 있으면 연락해 주세요.

## 상표

이 프로젝트에는 프로젝트, 제품 또는 서비스의 상표나 로고가 포함될 수 있습니다. Microsoft 상표 또는 로고를 승인받아 사용하는 경우
다음 사항을 준수해야 합니다.
[Microsoft 상표 및 브랜드 지침](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
수정된 버전의 프로젝트에서 Microsoft 상표 또는 로고를 사용해 혼동을 일으키거나 Microsoft가 후원하는 것으로 오해하게 해서는 안 됩니다.
타사 상표 또는 로고를 사용하는 경우 해당 타사의 정책을 따라야 합니다.

## 도움 받기

막히거나 AI 앱 개발에 관해 궁금한 점이 있으면 다음에 참여하세요:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

제품에 대한 의견이 있거나 개발 중 오류가 발생하면 다음을 방문하세요:

[![Microsoft Foundry 개발자 포럼](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->