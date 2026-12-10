# AI 에이전트: 기초부터 프로덕션까지

![AI 에이전트: 기초부터 프로덕션까지](../../translated_images/ko/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 다국어 지원

#### 번역 유지 관리: [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[아랍어](../ar/README.md) | [벵골어](../bn/README.md) | [불가리아어](../bg/README.md) | [버마어 (미얀마)](../my/README.md) | [중국어 (간체)](../zh-CN/README.md) | [중국어 (번체, 홍콩)](../zh-HK/README.md) | [중국어 (번체, 마카오)](../zh-MO/README.md) | [중국어 (번체, 대만)](../zh-TW/README.md) | [크로아티아어](../hr/README.md) | [체코어](../cs/README.md) | [덴마크어](../da/README.md) | [네덜란드어](../nl/README.md) | [에스토니아어](../et/README.md) | [핀란드어](../fi/README.md) | [프랑스어](../fr/README.md) | [독일어](../de/README.md) | [그리스어](../el/README.md) | [히브리어](../he/README.md) | [힌디어](../hi/README.md) | [헝가리어](../hu/README.md) | [인도네시아어](../id/README.md) | [이탈리아어](../it/README.md) | [일본어](../ja/README.md) | [칸나다어](../kn/README.md) | [크메르어](../km/README.md) | [한국어](./README.md) | [리투아니아어](../lt/README.md) | [말레이어](../ms/README.md) | [말라얄람어](../ml/README.md) | [마라티어](../mr/README.md) | [네팔어](../ne/README.md) | [나이지리아 피진어](../pcm/README.md) | [노르웨이어](../no/README.md) | [페르시아어 (파르시어)](../fa/README.md) | [폴란드어](../pl/README.md) | [포르투갈어 (브라질)](../pt-BR/README.md) | [포르투갈어 (포르투갈)](../pt-PT/README.md) | [펀자브어 (구르무키 문자)](../pa/README.md) | [루마니아어](../ro/README.md) | [러시아어](../ru/README.md) | [세르비아어 (키릴 문자)](../sr/README.md) | [슬로바키아어](../sk/README.md) | [슬로베니아어](../sl/README.md) | [스페인어](../es/README.md) | [스와힐리어](../sw/README.md) | [스웨덴어](../sv/README.md) | [타갈로그어 (필리핀어)](../tl/README.md) | [타밀어](../ta/README.md) | [텔루구어](../te/README.md) | [태국어](../th/README.md) | [터키어](../tr/README.md) | [우크라이나어](../uk/README.md) | [우르두어](../ur/README.md) | [베트남어](../vi/README.md)

> **로컬에서 직접 클론하기?**
>
> 이 저장소에는 50개 이상의 언어 번역이 포함되어 있어 다운로드 크기가 크게 늘어납니다. 번역 파일을 제외하고 클론하려면 sparse checkout을 사용하세요:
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
> 이렇게 하면 다운로드 시간을 크게 줄이면서 과정을 완료하는 데 필요한 모든 파일을 받을 수 있습니다.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI 에이전트 개발 수명 주기의 기본을 가르치는 과정

[![GitHub 라이선스](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub 기여자](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub 이슈](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub 풀 리퀘스트](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR 환영](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 시작하기

이 과정에는 AI 에이전트를 빌드하고 배포하는 기본 내용을 다루는 강의가 포함되어 있습니다.

각 강의는 이전 강의 내용을 바탕으로 구성되므로 처음부터 시작해 끝까지 차례대로 진행하는 것을 권장합니다.

AI 에이전트 관련 주제를 더 살펴보고 싶다면 다음을 확인해 보세요: [초보자를 위한 AI 에이전트 과정](https://aka.ms/ai-agents-beginners).

### 다른 학습자와 만나고 질문에 대한 답변을 받아 보세요

AI 에이전트 구축 중 막히거나 궁금한 점이 있으면 다음의 전용 Discord 채널에 참여하세요: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 필요한 항목

각 강의에는 로컬에서 실행할 수 있는 코드 샘플이 있습니다. 다음을 할 수 있습니다: [이 저장소를 포크하여](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 자신만의 복사본을 만들 수 있습니다.

이 과정에서는 현재 다음을 사용합니다:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — 배포된 **GPT-5 시리즈** 모델이 포함된 프로젝트 (예를 들어 `gpt-5.1`). 다음은 **사용하지 마세요** 지원이 종료된 GPT-4o 및 / GPT-4.1 모델을 사용하지 마세요.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — 실행 전에 다음을 사용해 로그인하세요: `az login` 샘플을 실행하기 전에
- **Python 3.12 이상**

시작하기 전에 이러한 서비스에 액세스할 수 있는지 확인하세요.

> **💰 비용 및 정리.** 실습 강의에서는 실제 Azure 리소스, 즉 Microsoft Foundry
> 프로젝트, 모델 배포, 벡터 저장소와 (4~6강에서) 호스팅 에이전트 및 도구 상자를 생성합니다.
> 이러한 리소스가 존재하는 동안 비용이 발생할 수 있습니다. 강의나 과정을 마치면 더 이상 필요하지 않은
> 리소스를 삭제하세요. 가장 간단한 방법은 모든 리소스를 전용 리소스
> 그룹에 넣고 완료한 후 그룹 전체를 삭제하는 것입니다:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundry 포털에서 개별 에이전트, 벡터 저장소 및 도구 상자도 삭제할 수 있습니다.

> **모델 관련 참고 사항.** 이 과정에서는 모든 모델을 **Microsoft Foundry를 통해 제공합니다.**. 이 과정은 <strong>사용하지</strong>
> 않습니다 *지원이 종료되는 GitHub Models를*, 2026년 7월 30일에 <strong>종료됩니다</strong> — Microsoft Foundry가
> 공식적인 마이그레이션 경로입니다. GitHub Models를 호출하는 기존 코드가 있다면 해당 코드를 Foundry의
> 모델 배포를 가리키도록 변경하세요.

모델 호스팅 및 서비스와 관련한 더 많은 옵션이 곧 제공될 예정입니다. 

## 🗃️ 강의

| <strong>강의</strong>         | <strong>설명</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [에이전트 설계](./lesson-1-agent-design/README.md)       | "개발자 온보딩" 에이전트 사용 사례와 효과적인 에이전트 설계 방법을 소개합니다.  |
| [에이전트 개발](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework를 사용하여 (MAF)신규 개발자의 온보딩을 지원하는 여러 전문 에이전트를 빌드합니다.       |
| [에이전트 평가](./lesson-3-agent-evals/README.md)  | Microsoft Foundry를 사용하여 AI 에이전트의 성능과 개선 방법을 알아봅니다. |
| [에이전트 배포](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry 호스팅 에이전트와 OpenAI ChatKit을 사용하여 AI 에이전트를 프로덕션에 배포하는 방법을 알아봅니다.       |
| [프로덕션 호스팅 에이전트](./lesson-5-hosted-agents-production/README.md)   | 호스팅 에이전트를 엔터프라이즈 프로덕션 환경으로 가져갑니다. 호스팅 에이전트와 기능 호스트 비교, 자체 스토리지 사용, 메모리 및 거버넌스를 다룹니다.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | 도구를 한 번 정의하고 중앙에서 관리하세요. 도구 상자를 빌드하고, 하나의 MCP 엔드포인트를 통해 에이전트에서 사용하며, 도구 버전을 안전하게 관리합니다.       |
| [다중 에이전트 및 A2A](./lesson-7-multi-agent-a2a/README.md)   | 에이전트를 네트워크 서비스로 구성합니다. 개방형 Agent-to-Agent를 통해 에이전트를 노출하고 (A2A) 프로토콜을 통해 원격 에이전트를 피어로 사용합니다.       |


## 🎒 다른 과정

저희 팀에서 제작한 다른 과정도! 확인해 보세요:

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
[![초보자를 위한 기계 학습](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 데이터 과학](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 사이버 보안](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![초보자를 위한 웹 개발](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![초보자를 위한 XR 개발](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot 시리즈
[![AI 페어 프로그래밍을 위한 Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot for C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot 어드벤처](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 기여하기

이 프로젝트는 기여와 제안을 환영합니다. 대부분의 기여를 하려면 다음 내용에 동의해야 합니다:
기여자 라이선스 계약 (CLA) 기여물을 사용할 권리가 있으며 실제로 그 권리를 당사에 부여함을 명시하는
권리입니다. 자세한 내용은 다음을 참조하세요: <https://cla.opensource.microsoft.com>.

풀 리퀘스트를 제출하면 CLA 봇이 제공해야 하는 항목이 있는지 자동으로 확인하고
CLA를 적절히 표시합니다. (예: 상태 확인, 댓글)안내를 따르기만 하면 됩니다.
봇이 제공합니다. CLA를 사용하는 모든 저장소에서 이 절차는 한 번만 수행하면 됩니다.

이 프로젝트는 다음을 채택했습니다: [Microsoft 오픈 소스 행동 강령](https://opensource.microsoft.com/codeofconduct/).
자세한 내용은 다음을 참조하세요: [행동 강령 FAQ](https://opensource.microsoft.com/codeofconduct/faq/) 또는
문의하세요: [opencode@microsoft.com](mailto:opencode@microsoft.com) 추가 질문이나 의견이 있으면 연락해 주세요.

## 상표

이 프로젝트에는 프로젝트, 제품 또는 서비스의 상표나 로고가 포함되어 있을 수 있습니다. Microsoft 상표나 로고를 승인받아 사용하는 경우
상표 또는 로고의 사용은 다음을 따르고 준수해야 합니다:
[Microsoft 상표 및 브랜드 지침](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
이 프로젝트의 수정된 버전에서 Microsoft 상표나 로고를 사용하여 혼동을 일으키거나 Microsoft의 후원을 암시해서는 안 됩니다.
타사 상표나 로고를 사용하는 경우 해당 타사의 정책을 따라야 합니다.

## 도움 받기

AI 앱을 빌드하는 데 어려움을 겪거나 궁금한 점이 있으면 다음에 참여하세요:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

제품에 대한 의견이 있거나 빌드 중 오류가 발생하면 다음을 방문하세요:

[![Microsoft Foundry 개발자 포럼](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->