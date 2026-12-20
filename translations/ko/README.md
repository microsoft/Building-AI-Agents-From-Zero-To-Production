# 처음부터 프로덕션까지 AI 에이전트 구축하기

![처음부터 프로덕션까지 AI 에이전트 구축하기](../../translated_images/ko/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 다국어 지원

#### 번역 관리: [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[아랍어](../ar/README.md) | [벵골어](../bn/README.md) | [불가리아어](../bg/README.md) | [버마어 (미얀마)](../my/README.md) | [중국어 (간체)](../zh-CN/README.md) | [중국어 (번체, 홍콩)](../zh-HK/README.md) | [중국어 (번체, 마카오)](../zh-MO/README.md) | [중국어 (번체, 대만)](../zh-TW/README.md) | [크로아티아어](../hr/README.md) | [체코어](../cs/README.md) | [덴마크어](../da/README.md) | [네덜란드어](../nl/README.md) | [에스토니아어](../et/README.md) | [핀란드어](../fi/README.md) | [프랑스어](../fr/README.md) | [독일어](../de/README.md) | [그리스어](../el/README.md) | [히브리어](../he/README.md) | [힌디어](../hi/README.md) | [헝가리어](../hu/README.md) | [인도네시아어](../id/README.md) | [이탈리아어](../it/README.md) | [일본어](../ja/README.md) | [칸나다어](../kn/README.md) | [크메르어](../km/README.md) | [한국어](./README.md) | [리투아니아어](../lt/README.md) | [말레이어](../ms/README.md) | [말라얄람어](../ml/README.md) | [마라티어](../mr/README.md) | [네팔어](../ne/README.md) | [나이지리아 피진어](../pcm/README.md) | [노르웨이어](../no/README.md) | [페르시아어 (파르시어)](../fa/README.md) | [폴란드어](../pl/README.md) | [포르투갈어 (브라질)](../pt-BR/README.md) | [포르투갈어 (포르투갈)](../pt-PT/README.md) | [펀자브어 (구르무키 문자)](../pa/README.md) | [루마니아어](../ro/README.md) | [러시아어](../ru/README.md) | [세르비아어 (키릴 문자)](../sr/README.md) | [슬로바키아어](../sk/README.md) | [슬로베니아어](../sl/README.md) | [스페인어](../es/README.md) | [스와힐리어](../sw/README.md) | [스웨덴어](../sv/README.md) | [타갈로그어 (필리핀어)](../tl/README.md) | [타밀어](../ta/README.md) | [텔루구어](../te/README.md) | [태국어](../th/README.md) | [터키어](../tr/README.md) | [우크라이나어](../uk/README.md) | [우르두어](../ur/README.md) | [베트남어](../vi/README.md)

> **로컬에서 클론하기?**
>
> 이 리포지토리에는 50개 이상의 언어 번역이 포함되어 있어 다운로드 크기가 크게 늘어납니다. 번역 없이 클론하려면 sparse checkout을 사용하세요:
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
> 이렇게 하면 다운로드 시간을 크게 줄이면서 과정을 완료하는 데 필요한 모든 것을 가져올 수 있습니다.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI 에이전트 개발 수명 주기의 기본을 가르치는 과정

[![GitHub 라이선스](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub 기여자](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub 이슈](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub 풀 리퀘스트](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR 환영](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 시작하기

이 과정에는 AI 에이전트를 구축하고 배포하는 기본 사항을 다루는 강의가 포함되어 있습니다.

각 강의는 이전 강의를 바탕으로 구성되므로, 처음부터 시작해 끝까지 순서대로 진행하는 것을 권장합니다.

AI 에이전트 주제를 더 살펴보고 싶다면 다음을 확인하세요. [초보자를 위한 AI 에이전트 과정](https://aka.ms/ai-agents-beginners).

### 다른 학습자를 만나고 궁금한 점에 대한 답변을 받아보세요

막히거나 AI 에이전트 구축에 관해 궁금한 점이 있으면 전용 Discord 채널에 참여하세요: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 필요한 항목

강의 1과 5에서는 설계 및 프로덕션 관련 결정을 중점적으로 다룹니다. 나머지 강의에는 실행 가능한 샘플이 포함되어 있습니다. 다음을 할 수 있습니다. [이 리포지토리를 포크하여](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 자신만의 복사본을 만들 수 있습니다.

현재 이 과정에서는 다음을 사용합니다.

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — 배포된 **GPT-5 계열** 모델이 있는 프로젝트 (예를 들어 `gpt-5.1`). <strong>사용하지</strong> 않는 / GPT-4.1 모델을 사용하세요.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — 샘플을 실행하기 전에 `az login` 로그인하세요
- **Python 3.12 이상**

시작하기 전에 이러한 서비스에 액세스할 수 있는지 확인하세요.

**모델 수명 주기:** Foundry 모델은 공개된 일정에 따라 사용 중단됩니다. 2026년 12월 10일 기준으로 Microsoft Learn에는 `gpt-5-codex` (코딩 에이전트의 모델이) 사용 중단되는 날짜가 **2027년 3월 17일** 및 `gpt-5.1` 2027년 7월 13일로 <strong>나와</strong>; 있습니다. 최신 GPT-5 및 GPT-6 모델은 일반 공급 상태입니다. 대부분의 텍스트 에이전트 샘플은 다음과 같은 환경 변수에서 배포 이름을 읽습니다. `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` 또는 `MODEL_DEPLOYMENT`; 일부 샘플은 이 변수가 필요하지만 다른 샘플은 기본값을 제공합니다. 최신 모델로 전환하려면 모델을 배포하고 샘플의 변수 또는 저장된 에이전트 구성을 변경하세요. 강의 8의 항목을 포함해 일부 매니페스트에서는 모델을 직접 지정합니다. `azure.yaml`. [모델 사용 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 을 확인한 후 시작하세요. 매주 실행되는 CI 검사에서 이 과정에 명시된 모델이 사용 중단 시점에 가까워지면 경고합니다.

### 컨테이너에서 개발하기

의 [devcontainer 구성](../../.devcontainer/devcontainer.json) 은 공개
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` 이미지를 사용하며 Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI를 제공합니다. (`azd`), Docker CLI, 그리고 VS Code용 Python 및 Bicep
확장도 제공합니다. GitHub Codespaces에서도 작동합니다. `3-` 접두사는
이미지의 주 버전을 고정하며, `3.12` 는 Python을 과정의 CI에서 사용하는 버전으로 고정합니다.
컨테이너 설정에는 비공개 레지스트리나 Azure 로그인이 필요하지 않습니다.

1. 로컬에서 개발하려면 Docker Desktop (또는 Docker 호환 런타임과) VS Code **Dev Containers** 확장을 설치한 다음 Docker를 시작하세요.
2. VS Code에서 이 리포지토리를 열고 **Dev Containers: Reopen in Container** 를 명령 팔레트에서 실행하거나 리포지토리용 Codespace를 만드세요.
3. 설정이 Python 및 새 터미널에 자동으로 선택되는 루트 Python 요구 사항을 `/home/vscode/.venvs/course`에 설치할 때까지 기다리세요. 호스트 OS에서 만든 가상 환경은 활성화하지 마세요.
4. 루트에 `.env` 파일을 [`.env.example`](../../.env.example)에서 만들고, 기존 값을 유지하면서 Microsoft Foundry 프로젝트 및 모델 설정을 입력하세요.
5. 컨테이너 터미널에서 `az login --use-device-code`로 로그인하세요. 배포 강의에서는 `azd auth login --use-device-code`.

도 실행하세요. 샘플을 실행하려면 강의의 안내를 따르세요. DevUI 포트 **8090-8096**, 와 A2A
서버 포트, **9000**, 그리고 ChatKit 포트 **3000** 및 **8001** 는 자동으로 포워딩됩니다.
컨테이너 설정 중에는 에이전트가 시작되지 않으며 Azure 리소스도 프로비저닝되지 않습니다.

강의 4에는 추가 백엔드, 호스팅 에이전트 및 프런트엔드 종속성이 있습니다. 강의의
[설정 안내](./lesson-4-agentdeployment/README.md)를 따르고, 각 Python 구성 요소가 자체 요구 사항을 사용하도록 별도의
가상 환경을 사용하세요.
프런트엔드 디렉터리에서 `npm ci`
를 사용해 프런트엔드 패키지를 설치하세요.

개발 컨테이너의 Python 3.12에서는 과정 샘플과 ChatKit을 실행할 수 있습니다. 하지만
호스팅 런타임 자체에는 Python 3.13을 사용하는 Dockerfile 또는 강의의 `azd` 소스
배포를 사용하세요. 두 방식 모두 개발 컨테이너와 별도로 런타임을 선택합니다.

브라우저 기반 GitHub Codespaces를 사용할 때는 해당 디렉터리에서 프런트엔드를 시작하고,
포워딩된 호스트 이름을 명시적으로 허용하세요. 다음 명령을 실행하면 됩니다.
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

컨테이너는 호스트 Docker 데몬에 액세스해 강의 4 이미지를 빌드할 수 있습니다. Docker 액세스 권한은 호스트 데몬을 제어할 수 있게 하므로
신뢰할 수 있는 리포지토리만 컨테이너에서 여세요.
Azure 자격 증명은 호스트에서 마운트되지 않으므로 컨테이너를 다시 빌드한
후에는 다시 로그인하세요. 기존 `.env` 파일은 컨테이너 설정으로 덮어쓰지 않습니다.

> **💰 비용 및 정리.** 실습 강의에서는 실제 Azure 리소스, 즉 Microsoft Foundry
> 프로젝트, 모델 배포, 벡터 저장소, 그리고 (강의 4~6의) 호스팅 에이전트와 도구 상자를 만듭니다.
> 이러한 리소스는 존재하는 동안 비용이 발생할 수 있습니다. 강의 또는 과정을 마치면 더 이상 필요하지 않은
> 리소스를 삭제하세요. 가장 간단한 방법은 전용 리소스 그룹에 모든 항목을 넣고 작업이 끝나면 전체 그룹을 삭제하는 것입니다.
> 다음과 같이 실행하세요:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundry 포털에서 개별 에이전트, 벡터 저장소 및 도구 상자를 삭제할 수도 있습니다.

> **모델 관련 참고 사항.** 이 과정에서는 모든 모델을 **Microsoft Foundry를 통해 제공합니다.**. 이 과정은 <strong>사용하지</strong>
> 않습니다. *GitHub Models는*, 2026년 7월 30일에 **사용 중단되었으며,** Microsoft Foundry가 공식 마이그레이션 경로입니다. GitHub Models를 호출하는 이전 코드가 있다면 Foundry
> 모델 배포를 대신 가리키도록 변경하세요.
> 대신 해당 배포를 사용하세요.

다음부터 시작하세요: [에이전트 유형 선택](./lesson-1-agent-design/README.md#choosing-an-agent-type)
Foundry 프롬프트 및 호스팅 에이전트, Microsoft Copilot 하네스 **(미리 보기)** 버전
과 Microsoft 365 Copilot 에이전트를 비교해 보세요. 이 과정에서는 Developer Onboarding Agent의
로직을 코드에 유지하고, 프로덕션 호스팅은 Foundry에서 관리합니다.

코드에서 차이를 확인하려면 [저장된 프롬프트 에이전트 및 관리형 하네스 실습](./lesson-2-agent-development/saved-agents/README.md)을 실행하세요. 기본 프롬프트 에이전트는 온보딩 체크리스트를 반환합니다. 하네스 예제에서는 이를 대화 작업 영역에 저장하고 다음 차례에 다시 읽어옵니다. Foundry에서 자체 Python 프로세스를 실행해야 하는 경우에는 [강의 4를](./lesson-4-agentdeployment/README.md) 대신 사용하세요. 모델, 도구 또는 미리 보기 런타임을 선택하기 전에 [Foundry 가용성 표](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 를 확인하세요.

## 🗃️ 강의

| <strong>강의</strong>         | <strong>설명</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [에이전트 설계](./lesson-1-agent-design/README.md)       | "Developer Onboarding" 에이전트 사용 사례를 소개하고 효과적인 에이전트를 설계하는 방법을 다룹니다.  |
| [에이전트 개발](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework를 사용하여 (MAF)새 개발자의 온보딩을 돕는 전문 에이전트 모음을 구축합니다.       |
| [에이전트 평가](./lesson-3-agent-evals/README.md)  | Microsoft Foundry를 사용하여 AI 에이전트의 성능을 확인하고 개선 방법을 알아봅니다. |
| [에이전트 배포](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry 호스팅 에이전트와 OpenAI ChatKit을 사용하여 AI 에이전트를 프로덕션에 배포하는 방법을 살펴봅니다.       |
| [프로덕션 호스팅 에이전트](./lesson-5-hosted-agents-production/README.md)   | 호스팅 에이전트를 엔터프라이즈 프로덕션 환경으로 가져갑니다. 호스팅 에이전트와 기능 호스트 비교, 자체 스토리지, 메모리 및 거버넌스를 다룹니다.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | 도구를 한 번 정의하고 중앙에서 관리하세요. 도구 상자를 만들고, 단일 MCP 엔드포인트를 통해 에이전트에서 사용하며, 도구의 버전을 안전하게 관리할 수 있습니다.       |
| [멀티 에이전트 및 A2A](./lesson-7-multi-agent-a2a/README.md)   | 에이전트를 네트워크 서비스로 구성하세요. 개방형 Agent-to-Agent (A2A) 프로토콜을 통해 에이전트를 노출하고 원격 에이전트를 피어로 사용할 수 있습니다.       |
| [자체 AKS에서 호스팅되는 에이전트 (미리 보기)](./lesson-8-hosted-agents-on-aks/README.md)   | 직접 운영하는 Kubernetes 클러스터에서 호스팅 에이전트를 실행하세요. 자체 AKS, 공유 운영 모델, 클러스터 사전 확인 및 배포 안내를 다룹니다.       |
| [Agent Optimizer (미리 보기)](./lesson-9-agent-optimizer/README.md)   | 평가 기반 루프로 에이전트를 개선하세요. 기준 점수를 측정하고 Agent Optimizer가 후보를 제안하도록 한 다음, 최적의 후보를 검토하고 적용합니다.       |
| [루틴 (미리 보기)](./lesson-10-routines/README.md)   | 일정에 따라 또는 이벤트에 응답해 에이전트를 실행하고 실행 기록을 확인하며, 토큰을 더 이상 사용하지 않도록 루틴을 삭제하세요.       |
| [음성 에이전트](./lesson-11-voice-agents/README.md)   | 에이전트에 음성을 부여하세요. 관리형 음성 에이전트를 만들고, 마이크 없이 Python에서 대화하며, 이벤트 흐름과 지연 시간 및 보안을 다룹니다.       |
| [프로덕션 모니터링](./lesson-12-production-monitoring/README.md)   | 에이전트 출시 후 운영하세요. Application Insights로 추적 데이터를 보내고, KQL로 쿼리하며, 지속적 평가로 실시간 트래픽을 점수화합니다 (미리 보기).       |
| [에이전트용 CI/CD](./lesson-13-agent-cicd/README.md)   | 에이전트의 회귀를 방지하세요. GitHub Actions에서 평가와 스모크 테스트를 실행하고, 테스트를 통과한 버전을 프로덕션으로 승격합니다.       |
| [메모리 및 스킬 (미리 보기)](./lesson-14-memory-and-skills/README.md)   | 대화 간에 유지되는 장기 메모리를 에이전트에 제공하고, 에이전트에 연결할 수 있는 재사용 가능한 버전 관리 스킬을 패키징하세요.       |


## 샘플 검증

이 [과정 검증 워크플로](../../.github/workflows/smoke-test-hosted-agent.yml) 은(는) 풀 리퀘스트와 푸시, `main`및 매주 실행됩니다. 주간 실행은 종속성, 새 azd 또는 Foundry 확장 릴리스, 이동된 문서 등 이 리포지토리 외부의 변경 사항을 감지합니다. 패키지를 설치하려면 이 작업에 네트워크 액세스가 필요하지만, **Azure 계정, 모델 배포, PAT 또는 실제 자격 증명은 필요하지 않습니다 `.env`**.

| 검사 | 로컬에서 재현 |
| --- | --- |
| Python 샘플 동작 및 SDK 호환성 | 사용 **별도의 가상 환경** 리포지토리 루트에서 (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (런타임에 맞는 3.13)및 `lesson-4-agentdeployment/chatkit-server` (3.12)를 각각 실행합니다. 각 환경에서 `python -m pip install -r requirements.txt`, `python -m pip check`을 실행한 다음 `python -m unittest discover -v -s tests`. |
| 개발 컨테이너 | CI는 전체 `.devcontainer` 구성을 빌드합니다. 여기에는 기능과 `postCreateCommand`가 포함되며, 그런 다음 `python -m pip check` 및 루트 테스트 모음을 `vscode` 과정 가상 환경에서 실행합니다. 재현하려면 VS Code 또는 Codespaces에서 개발 컨테이너를 다시 빌드하고 해당 터미널에서 검사를 실행하세요. 리포지토리 계약 테스트에서는 Python 버전이 과정 CI 매트릭스와 일치해야 합니다. |
| 리포지토리 계약 | 루트 테스트 모음의 일부 (`tests/test_repository_contracts.py`)입니다. azd 정의가 존재하지 않는 진입점, Dockerfile 또는 프로젝트 폴더를 가리키거나, 문서화되지 않은 변수를 읽거나, CI에서 실행하지 않는 테스트 모음이 있으면 실패합니다. 또한 소스에서 더 이상 사용하지 않는 모델, 레거시 클라이언트, 실제 식별자 또는 비밀 정보를 검색합니다. |
| ChatKit 프런트엔드 | 에서 `lesson-4-agentdeployment/chatkit-server/frontend`를 실행하고 `npm ci` 와 `npm run build` 를 Node.js 22에서 실행합니다. |
| 배포 패키징 | CI는 선택적 레지스트리 Bicep을 컴파일하고, 고정된 요구 사항을 사용해 Lesson 4 호스팅 에이전트와 Lesson 8 AKS 에이전트의 Docker 이미지를 빌드한 뒤, 각각에서 `/readiness` 를 확인합니다. 또한 `azd ai agent doctor --local-only` 마다 라우팅할 수 없는 테스트 엔드포인트로 `azure.yaml` 를 과정의 (호스팅 관리형 하네스 및 [AKS 호스팅](./lesson-8-hosted-agents-on-aks/README.md) 에서 실행합니다). 풀 리퀘스트에서는 고정된 azd 및 확장 버전을 사용하고 (`.github/azd-extensions.txt`); 주간 실행에서는 최신 버전도 설치합니다 `azd ext install microsoft.foundry`. 에이전트는 배포하지 않습니다. |
| 워크플로 구문 | CI는 과정 워크플로와 Lesson 13의 배포 및 평가 템플릿에 actionlint를 실행합니다. 로컬에서는 다음을 실행하세요 `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| 문서화된 azd 명령 | `python .github/scripts/check_azd_docs.py` 은 Markdown 예제와 GitHub Actions `run:` 블록을 검사하며, 설치된 CLI에 `azd` 명령, 하위 명령 또는 플래그가 없으면 실패합니다. 여기에 나열된 확장을 설치한 후 실행하세요 `.github/azd-extensions.txt`; 로그인은 필요하지 않습니다. |
| 모델 수명 주기 | 주간 실행에서 `python .github/scripts/check_model_lifecycle.py` 는 소스에 이름이 나온 모든 모델을 [Learn의 사용 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)과 비교합니다. 사용 중단 180일 전에 경고하고 60일 전에 실패합니다. |
| 문서 및 구문 | CI는 추적 중인 Python 파일을 컴파일하고 소스 Markdown의 로컬 경로, 앵커 및 공개 링크를 확인합니다. 생성된 번역은 편집하지 않습니다. |

**Azure가 필요한 작업:** 로컬 검사를 통해서는 해당 지역에서 모델을 사용할 수 있는지, ID가 데이터에 액세스할 수 있는지, 또는 에이전트가 유용한 답변을 제공하는지 확인할 수 없습니다. 기존 <strong>배포를</strong> 스모크 테스트하려면 다음을 실행하세요 **Foundry 과정 검증 → 워크플로 실행** 에서 `main`를 선택하거나 `hosted`, `prompt`또는 `harness` 해당 에이전트 이름을 입력합니다. 프롬프트/하네스 검사는 저장된 런타임을 확인하고, 에이전트 범위의 Responses 엔드포인트를 통해 프롬프트를 보내며, 비어 있지 않은 텍스트로 완료되는지 확인한 다음 대화를 정리합니다. 호스팅 검사는 [Lesson 4 스모크 테스트 사례](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)를 사용합니다. 어느 작업도 에이전트를 배포하지 않습니다.

리포지토리 변수 `FOUNDRY_PROJECT_ENDPOINT`를 구성하고, 시크릿 `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` 및 `AZURE_SUBSCRIPTION_ID` 를 구성하여 [OIDC 페더레이션 GitHub ID](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) 에 **Foundry User** 권한을 부여해 테스트 프로젝트에 액세스하도록 합니다. 모델 및 도구 호출에는 요금이 발생할 수 있습니다. 품질 평가에는 [Lesson 3](./lesson-3-agent-evals/README.md) 을 사용하세요. 스모크 테스트 통과는 품질 점수가 아닙니다.

## 🎒 다른 과정

저희 팀은 다른 과정도 제공합니다! 다음 과정을 확인하세요:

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
[![C용 Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot 어드벤처](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 기여

이 프로젝트는 기여와 제안을 환영합니다. 대부분의 기여는 다음에 동의해야 합니다:
기여자 라이선스 계약 (CLA) 귀하에게 권리가 있음을 선언하고 실제로 당사에 부여하는
기여물 사용 권한입니다. 자세한 내용은 다음을 참조하세요 <https://cla.opensource.microsoft.com>.

풀 리퀘스트를 제출하면 CLA 봇이 귀하에게
CLA 제출이 필요한지 자동으로 판단하고 PR에 적절한 표시를 합니다 ((예: 상태 확인, 댓글).)봇이 제공하는 안내를 따르기만 하면 됩니다. 당사의 CLA를 사용하는 모든 리포지토리에서 이 절차를 한 번만 수행하면 됩니다.
이 프로젝트는 다음을 채택했습니다:

Microsoft 오픈 소스 행동 강령 [자세한 내용은 다음을 참조하세요:](https://opensource.microsoft.com/codeofconduct/).
행동 강령 FAQ [또는](https://opensource.microsoft.com/codeofconduct/faq/) 문의하세요
추가 질문이나 의견이 있으면 [opencode@microsoft.com](mailto:opencode@microsoft.com) 로 연락해 주세요.

## 상표

이 프로젝트에는 프로젝트, 제품 또는 서비스를 나타내는 상표나 로고가 포함될 수 있습니다. Microsoft의 상표 또는 로고를 승인된 방식으로 사용하는 경우
을 준수해야 하며
[Microsoft 상표 및 브랜드 지침](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
에 따라야 합니다. 이 프로젝트의 수정된 버전에서 Microsoft 상표나 로고를 사용해 혼동을 일으키거나 Microsoft의 후원을 받는다는 인상을 주어서는 안 됩니다.
제3자 상표나 로고를 사용하는 경우 해당 제3자의 정책을 따라야 합니다.

## 도움 받기

막히거나 AI 앱 빌드에 관해 궁금한 점이 있으면 다음에 참여하세요:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

제품에 대한 의견이 있거나 빌드 중 오류가 발생하면 다음을 방문하세요:

[![Microsoft Foundry 개발자 포럼](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->