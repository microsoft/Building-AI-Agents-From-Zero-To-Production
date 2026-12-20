# 레슨 11: Foundry 음성 에이전트로 에이전트에 목소리 부여하기

> **상태 (2026년 12월 10일 Microsoft Learn 기준 확인).** Microsoft Foundry **음성 에이전트는
> 정식 출시되었습니다 (GA)<strong>. 주변의 일부 기능은 여전히 </strong>미리 보기**: GPT-Live 음성 에이전트
> (`sub_protocol: live`), 즉 `microsoft-realtime-flash-1` 모델, SIP 바인딩, 전화 캠페인,
> 통화 후 전달, 인라인 하위 에이전트, WebRTC입니다. 이 레슨에서는 GA 경로만 사용하며 모든
> 미리 보기 기능을 표시합니다. *미리 보기* 는 서비스 수준 계약이 없고 기능이 변경될 수 있으며 Microsoft가 프로덕션 사용을
> 권장하지 않음을 의미합니다.

> **검증된 항목.** 2026년 12월 10일에 임시 Foundry 프로젝트에서 실행:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), 관리형
> 음성 에이전트를 만들고 `voice_client.py` 를 사용해 `--text` 인사말, 도구 호출, 대화 기록 및 오디오 `--wav` (를 확인했습니다
> 까지). **완료까지 실행하지 않음:** `azd deploy` 실행하지 않음 (마지막 섹션 참조), 마이크 클라이언트,
> 호스팅 래퍼 경로 및 플레이그라운드. 오프라인 테스트는 Azure 계정 없이 CI에서 실행됩니다.

에서 [레슨 2](../lesson-2-agent-development/README.md) 에서는 텍스트 에이전트를 만들었습니다. 실제 사용자는 입력하는 대신
손을 쓰지 않고 말한 뒤 1초 이내에 답을 듣고 싶어 하는 경우가 많습니다. 바로 **음성 에이전트**
가 그런 역할을 합니다. 이 레슨에서는 단일 `azd` 명령으로 에이전트를 만들고 배포한 다음, Python에서 에이전트와
마이크 없이 **대화합니다.**.

## 학습 내용

- 음성 에이전트와 이전에 만든 텍스트 에이전트의 차이
- 음성 에이전트를 실행하는 두 가지 방법: <strong>관리형</strong> (Foundry가 모든 것을 호스팅) 또는 **호스팅 래퍼** (사용자 코드가
  답변을 생성).
- 실시간 모델, 음성, 턴 감지 및 전사 설정의 역할
- 클라이언트가 WebSocket을 통해 연결되는 방식과 대화에서 표시되는 이벤트 순서
- 입력한 텍스트나 녹음된 오디오 파일로 테스트하는 방법 및 (선택적으로) 마이크를 사용하는 방법
- 대기 시간, 비용, 지역 및 보안 기본 사항

## 필수 구성 요소

1. [레슨 2](../lesson-2-agent-development/README.md) (에서 에이전트, 지침 및 도구의 개념을 알고 있습니다).
2. 음성 에이전트를 사용할 수 있는 지역의 Microsoft Foundry 프로젝트 (참조:
   [지원 지역](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   및 프로젝트의 <strong>모델</strong> 페이지).
3. 프로젝트에서 **Foundry 사용자** 역할 (이 있어야 에이전트를 만들고 호출할 수 있습니다).
4. Azure CLI에 로그인되어 있어야 합니다 (`az login`), **Azure Developer CLI (`azd`) 1.37.0 이상** 및
   `azure.ai.agents` 확장 **1.0.0 이상** (이 레슨은 azd 1.40.2 및 확장 1.3.1로 실행했습니다), 그리고
   **Python 3.12 이상**.
5. **비용 안내.** 음성 에이전트에는 실시간 모델 입력 및 출력 (오디오 토큰)과 전사에 대한 음성
   인식 비용, 추가하는 전화 또는 아바타 기능 비용이 청구됩니다. 짧은 테스트 대화는
   몇 센트가 들지만 세션을 열어 둔다고 해서 비용이 발생하는 것은 아닙니다. 자세한 내용은
   [음성 기반 에이전트 가격](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

레슨 폴더에서 Python을 설정합니다:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. 음성 에이전트와 텍스트 에이전트 비교

음성 <strong>에이전트</strong> 는 Foundry 에이전트이며, 런타임이 실시간 **음성 간** 세션입니다. 요청과 응답을 주고받는
방식이 아닙니다. 오디오는 하나의 열린 연결을 통해 양방향으로 흐릅니다. Foundry는
세션을 **Voice Live**, 를 통해 실행합니다. Voice Live는 음성 인식, **턴 주고받기** ((사용자가
말을 멈춘 시점 파악),)모델 및 음성 합성을 처리하는 서비스입니다.

| | 텍스트 에이전트 (레슨 2) | 음성 에이전트 |
|---|---|---|
| 입력 및 출력 | 텍스트, 요청 하나와 응답 하나 | 양방향 스트리밍 오디오 (텍스트도 사용 가능) |
| 연결 | HTTPS (Responses API) | 대화마다 WebSocket 하나 |
| 턴 종료를 결정하는 주체 | 사용자 (메시지 전송) | 서비스 (턴 감지) |
| 사용자가 끼어들 수 있나요? | 아니요 | 예 (끼어들기) |
| 테스트 방법 `azd ai agent invoke` | 예 | **아니요.** 음성 클라이언트가 아닙니다. 플레이그라운드나 이 레슨의 |
| 상호 작용 모드 | 변경 가능 | **생성 시 고정.** 전환하려면 다른 에이전트를 만드세요 |

두 가지 <strong>아키텍처가</strong> 있습니다. 서비스는 선택한 모델에 따라 아키텍처를 결정합니다:

| 아키텍처 | 흐름 | 다음과 같은 경우 선택 |
|---|---|---|
| **네이티브 음성 간** (실시간 모델) | 오디오 입력, 모델, 오디오 출력 | 가장 자연스럽고 지연 시간이 짧은 대화를 원합니다. 이 레슨에서는 이 아키텍처를 사용합니다 |
| <strong>계단식</strong> | 음성 인식, 텍스트 모델, 음성 합성 | 텍스트 모델, 전사 전체 제어 또는 Azure 음성이 필요하고 더 긴 지연 시간을 감수할 수 있습니다 |

## 2. 관리형 또는 호스팅 래퍼?

| 옵션 | 로직 실행 주체 | 상태 | 사용 시점 |
|---|---|---|---|
| **관리형 음성 에이전트** (`kind: prompt-voice`, `modelType: managed`) | Foundry. 코드도 컨테이너도 필요 없고, **직접 모델을 배포할 필요도 없습니다** | 정식 출시 | 지침과 도구만으로 충분합니다. **이 레슨** |
| 사용자 모델을 사용하는 관리형 음성 에이전트 (`modelType: self_deployed`) | 사용자가 만든 배포의 Foundry | 정식 출시 | 자체 배포를 사용해야 합니다 (할당량, 규정 준수, 계단식 텍스트 모델) |
| **호스팅 음성 래퍼** (`conversationEngine: { type: hosted_agent }`) | 사용자의 호스팅 에이전트 ([레슨 4](../lesson-4-agentdeployment/README.md)) 가 답변 텍스트를 생성하고 음성 래퍼가 음성을 추가합니다 | Learn 문서를 확인하세요. 일부 항목은 미리 보기로 표시되어 있습니다 | 프레임워크나 비공개 데이터 액세스와 같은 사용자 지정 코드가 로직에 필요합니다 |

두 관리형 옵션은 동일한 클라이언트 환경을 제공합니다. 호스팅 래퍼는 하나의
`azure.yaml` (호스팅 대상과 이를 가리키는 음성 래퍼, 두 서비스를 `conversationEngine`)추가합니다. 이 레슨에서는
배포하지 않습니다. 다음부터 시작하세요:
[Learn 안내](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 대화에 영향을 주는 설정

| 설정 | 기능 | 이 레슨에서의 설정 |
|---|---|---|
| <strong>모델</strong> (`model.id`) | 실시간 음성 모델. 다음을 사용하면 `modelType: managed`, <strong>서비스가</strong> 모델을 호스팅합니다 | `gpt-realtime-2.1` |
| <strong>음성</strong> (`voice`, 또는 `audio.output.voice`) | 에이전트의 목소리입니다. Azure 표준 음성은 다음과 같습니다: `en-US-AvaNeural` | `en-US-AvaNeural` |
| **턴 감지** (`audio.input.turnDetection`) | 호출자가 말을 마친 시점입니다. 기본적으로 켜져 있습니다. 유형에는 `server_vad` (침묵 기반), `semantic_vad` 및 Azure 의미 기반 유형이 포함됩니다 | 기본값 |
| <strong>전사</strong> (`audio.input.transcription`) | 로그 및 표시에 사용하는 호출자 발화 텍스트입니다. 모델 <em>이름</em> (예: `azure-speech`)이며 배포 이름은 아닙니다 | 기본값 |
| <strong>인사말</strong> (`greeting`) | 세션 시작 시 에이전트가 말하는 내용 | 템플릿 |
| <strong>지침</strong> | 음성 프롬프트는 간결해야 합니다. 성격, 환경 ((“통화 중”)), 어조, 목표, 제한 사항 | 참조: `azure.yaml` |
| <strong>도구</strong> (`tools`) | 에이전트가 호출할 수 있는 함수입니다. 클라이언트가 `function` 도구를 실행하고 결과를 반환합니다 | `get_onboarding_checklist` |
| **오디오 형식** | 기본값은 24 kHz, 16비트 모노 PCM | 동일 |

이 폴더에서 `azure.yaml` 를 엽니다. 위에서 설정하는 모든 항목은 코드가 필요 없는 하나의 서비스 블록입니다.
Learn에는 고급 필드 전체 목록이 나와 있습니다
[음성 에이전트 구성](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **지원 중단 일정을 확인하면서 모델을 선택하세요.** 실시간 모델은 공개된 일정에 따라 지원이 중단됩니다. 2026년 12월 10일 기준 Learn에 표시된
> 일정은 `gpt-realtime` (2025-08-28) 2027년 3월 2일 지원 중단 (대체 모델
> `gpt-realtime-2.1`), `gpt-realtime-mini` 2027년 6월 15일 지원 중단 (대체 모델 `gpt-realtime-2.1-mini`) 및
> `gpt-live-1` 2027년 9월 10일 지원 중단 (대체 모델 `gpt-live-1.1`)입니다. 하지만 `azd` 도움말에는 여전히
> `gpt-realtime` 이 기본값으로 표시되므로, 이 레슨에서는 명시적으로 `gpt-realtime-2.1` 를 설정합니다. 빌드하기 전에
> [모델 지원 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 을 확인하세요. 텍스트 에이전트에 적용되는 과정 정책인 `gpt-5.1` 은 실시간 모델에는 적용되지 않습니다. 실시간 모델은
> 각기 다른 지원 중단 일정을 가진 별도의 모델 계열입니다.

## 4. 음성 에이전트 만들기 및 배포

`azd ai agent init --kind prompt-voice` 가 매니페스트를 생성합니다. 이 리포지토리에는 Dev Buddy의 지침, 인사말 및 도구가 이미 포함된
결과물이 있으므로, `init` 를 건너뛰고 `azure.yaml` 그대로 사용하면 됩니다.
무엇을 `init` 생성하는지 확인하려면 빈 임시 폴더에서 실행하세요:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

이 명령은 `kind: prompt-voice`, `modelType: managed`, `model.id` 및 `voice`를 기록합니다. 다음 `--voice`
플래그는 <strong>새</strong> 음성 에이전트에만 사용됩니다. 나중에 음성을 변경하려면 `azure.yaml`를 편집하세요. 참고로 `init` 기존
프로젝트에 실행해도 프로젝트 엔드포인트가 `azure.yaml`에 기록됩니다. 실제
엔드포인트가 포함된 파일은 커밋하지 마세요.

이 레슨의 에이전트를 배포하려면 `azure.yaml` 을 빈 폴더에 복사한 다음 `azd ai agent init`
을 실행하고 프로젝트를 선택하거나 이미 보유한 프로젝트를 지정하세요. 아래 단계는
폴더 안에 있다고 가정합니다. 이 폴더에는 `azure.yaml` 가 `dev-onboarding-voice` 서비스 및 azd 환경을 정의합니다:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` 은 프로젝트가 아직 없을 때만 필요합니다. 기존 프로젝트를 재사용하는 경우에는
건너뛰세요. 엔드포인트 출력에서 다음으로 끝나는 `endpoints.voice` 값을 찾으세요: `/endpoint/protocols/voice?api-version=v1`.
이것이 음성 프로토콜의 WebSocket 주소입니다.

## 5. 마이크 없이 Python에서 연결

`voice_client.py` 은 Foundry SDK를 사용해 에이전트에 대한 Voice Live WebSocket을 엽니다
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) 및 사용자 고유의 로그인 정보를 사용합니다
(`DefaultAzureCredential`). 프로젝트 엔드포인트와 에이전트 이름만 있으면 됩니다:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

클라이언트는 인사말을 출력하고 질문을 실행하며, 도구 호출이 있으면 로컬에서 처리하고, 대화 기록과
수신한 오디오 양, 첫 오디오까지 걸린 시간 및 수신한 이벤트 유형을 출력합니다. 녹음된
질문을 마이크 입력처럼 들려주려면 24 kHz, 16비트, 모노 WAV 파일을 `--wav question.wav`와 함께 전달합니다. 클라이언트는
실시간 속도로 파일을 스트리밍한 다음, 턴 감지에서 발화가 끝났음을 알 수 있도록 1초간 무음을 보냅니다.

### 이벤트 흐름

프로토콜을 외울 필요는 없지만, 이벤트 순서를 알면 디버깅에 도움이 됩니다:

| 단계 | 이벤트 (별도 표시가 없으면 서버에서 클라이언트로 전송) | 의미 |
|---|---|---|
| 1 | `session.created`, `session.updated` | 세션이 에이전트 설정으로 열렸습니다 |
| 2 | `response.created`그다음 `response.output_audio.delta` 및 `response.output_audio_transcript.*` | 인사말이 재생됩니다 |
| 3 | `conversation.item.create` 그리고 `response.create` (클라이언트에서 서버로 전송) | 텍스트 턴을 보냅니다. 오디오의 경우 대신 `input_audio_buffer.append` 를 보냅니다 |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | 턴 감지에서 발화 시작 및 종료를 감지했습니다 (오디오만) |
| 5 | `conversation.item.input_audio_transcription.completed` | 사용자가 말한 내용의 텍스트 |
| 6 | `response.function_call_arguments.done` | 에이전트가 도구를 요청합니다. 다음을 사용해 응답합니다: `function_call_output` 항목과 `response.create` |
| 7 | `response.output_audio.delta` (여러), `response.output_audio_transcript.done` | 음성 답변이 작은 청크로 전송되며, 도착하는 대로 재생합니다 |
| 8 | `response.done` | 턴이 종료되었습니다. `status` 은 `completed`이거나 종료 이유가 표시됩니다. |

모든 데이터는 하나의 WebSocket에서 주고받는 JSON 텍스트이고, 오디오는 `delta`. 브라우저에서는
동일한 이벤트를 사용하므로 SDK는 이를 형식이 지정된 객체로 제공합니다.

## 6. 선택 사항: 마이크 사용하기

`voice_mic.py` 마이크 오디오를 에이전트로 스트리밍하고 응답을 재생하며, 말을 시작하면 끼어들 수 있습니다 (말을 시작하면
대기 중인 오디오가 삭제됩니다). 에이전트가 자신의 음성을 듣지 않도록 헤드셋을 사용하세요.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> 이 단계는 **선택 사항이며** 이 과정에서는 검증하지 않았습니다. 테스트 장비에 오디오 하드웨어가 없었기 때문입니다. 문제가
> 발생하면 Foundry 포털 플레이그라운드에서 동일한 에이전트를 테스트하세요 (**빌드 > 에이전트 >** 에이전트 **> 열기
> 플레이그라운드에서**) 클라이언트 문제와 에이전트 문제를 구분할 수 있습니다.

## 7. 지연 시간, 비용, 지역 및 보안

- **지연 시간.** 자연스러운 대화에서는 1초보다 훨씬 짧은 시간 안에 첫 오디오가 재생되어야 합니다. 클라이언트는
  *첫 오디오까지 걸린 시간*. 을 출력합니다. 도구 호출은 여기에 시간을 더하므로 도구를 빠르게 유지하고, 중간 응답을 사용하세요 (짧은
  "잠시만 기다려 주세요") 와 같은 응답을 느린 도구에 사용하세요. 계단식 아키텍처에서는 단계마다 홉이 추가됩니다.
- **비용.** 요금은 오디오 토큰과 음성 서비스 사용량을 기준으로 부과되므로, 오랫동안 아무 말도 하지 않은 세션도
  비용이 발생합니다. 더 이상 필요하지 않은 세션은 종료하세요. `response.done` 이벤트에 예상 비용이 포함될 수 있으며
  클라이언트가 이를 출력합니다. 청구 금액이 아니라 추정치로 취급하세요.
- **지역 및 모델.** 사용 가능 여부는 프로젝트 지역, 모델, 음성 및 구독에 따라 달라집니다.
  포털의 <strong>모델</strong> 페이지를 확인하세요. 이 강의 내용만 확인해서는 안 됩니다.
- **보안.** 웹 페이지나 모바일 앱에 키 또는 토큰을 절대 넣지 마세요. Python 클라이언트는 다음을 사용해 로그인합니다.
  Microsoft Entra ID 계정. 브라우저 앱은 다음에서 수명이 짧은 자격 증명을 받아야 합니다. **자체
  백 엔드**, 에서 ID와 Foundry User 역할을 보유합니다. 전체 오디오나 대본을 기록하지 마세요.
  음성으로 사람을 식별할 수 있으므로 `.gitignore` 제외합니다 `*.wav`.
- **보호 장치.** 에이전트가 암호나 토큰을 요청해서는 안 된다는 내용을 지침에 명시하세요. 이 강의의 지침처럼 말입니다.
  그리고 다음과 같이 콘텐츠 안전 정책을 추가하세요. [5강](../lesson-5-hosted-agents-production/README.md).

## 8. 정리

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

다음을 추가하세요 `--force` 활성 세션이나 최근 세션이 있는 에이전트는 그렇지 않으면 삭제되지 않기 때문입니다. 로컬
`reply.wav` 파일을 삭제하세요. 만약 `azd` 전용 프로젝트를 만들었다면, `azd down` 다음을 삭제합니다 **전체 리소스
그룹**: 공유 프로젝트에서는 절대 실행하지 마세요.

## 문제 해결

| 증상 | 원인 | 해결 방법 |
|---|---|---|
| `azd ai agent invoke` 음성 대화를 시작할 수 없다고 표시됨 | 음성 에이전트는 텍스트 에이전트가 아닙니다 | 다음 또는 플레이그라운드를 사용하세요 `voice_client.py` 또는 플레이그라운드 |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 변수가 설정되지 않음 | 프로젝트 엔드포인트로 설정하세요 (로 `/api/projects/<project>`) |
| `Could not get an access token` | 로그인되지 않음 | 실행하세요 `az login` |
| `403` 연결할 때 권한 오류가 발생함 | 역할 누락 | 다음을 요청하세요 **Foundry User** 프로젝트에 대한 |
| 배포 시 모델 또는 음성이 거부됨 | 해당 지역에서 사용할 수 없음 | 포털의 <strong>모델</strong> 페이지에서 다른 모델이나 음성을 선택하거나 다른 지역을 선택하세요 |
| `needs 24 kHz, 16-bit, mono PCM` | 잘못된 WAV 형식 | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| 에이전트가 오디오 없이 종료됨 | 오디오 출력 모달리티가 제거됨 | 다음을 기본값으로 유지하거나 포함하세요 `outputModalities` 을 기본값으로 유지하거나 포함하세요 `audio` |
| 말한 내용의 대본이 없음 | 음성 인식이 비활성화됨 | 다음을 설정하세요 `audio.input.transcription.model` 으로 `azure-speech` |
| 에이전트가 계속 자기 자신에게 응답함 | 스피커 소리가 마이크에 입력됨 | 헤드셋을 착용하세요 |
| `Timed out waiting for the agent` | 도구 또는 용량이 느림 | 다음을 늘리고 `--timeout`을 확인하세요 |

## 검증된 내용

다음 환경에서 실시간 확인 `azure-ai-projects` 2.11.0 및 관리형 모델 `gpt-realtime-2.1` (모델
자체 배포는 필요하지 않았습니다):

- **`azd ai agent init`** 다음으로 `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  여기서 사용한 매니페스트 형식을 생성했습니다 (`modelType: managed`, `model.id`, 최상위 `voice`). 다음에 기록합니다
  실제 프로젝트 엔드포인트를 생성된 `azure.yaml`에 넣으므로 해당 파일을 커밋하지 마세요.
- **`azd deploy`** 매니페스트를 수락하고 "음성 에이전트 배포 중" 단계에 도달했지만 테스트 장비에서는
  세 번 실패했습니다 `AzureDeveloperCLICredential: exit status 1`: 느린 `az` 토큰 요청이
  azd의 짧은 로그인 제한 시간을 초과했습니다. 대신 Python SDK로 동일한 에이전트 버전을 만들었습니다
  (`agents.create_version` 동일한 모델, 지침, 인사말 및 도구를 사용해). 이 오류가 발생하면
  다음으로 예열한 `az account get-access-token`후 다시 시도하세요. 이 과정에서는 azd를 사용한 배포가 문제없이 완료되는 것을 확인하지 못했습니다.
- **`--text "What should I do on day two?"`**: 인사말이 오디오로 도착했고 (약 9초 후에)에이전트가 다음을 호출했습니다
  `get_onboarding_checklist` 다음을 사용해 `{"day": 2}`세 가지 항목을 다시 읽고 약 14초 분량의 오디오를 스트리밍했습니다
  대본도 함께 제공되었습니다. 도구 호출을 포함한 첫 오디오까지 걸린 시간은 0.78초였습니다. 약 120개의 이벤트가 있었으며 대부분
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` 및 `response.output_item.added`였습니다. 서비스에서 보고한 비용은 약
  해당 대화에 0.013 USD (의 추정치였습니다).
- **`--wav`** 실시간으로 스트리밍한 24 kHz 모노 파일에서는 에이전트가 응답하고 도구를 호출했습니다
  (첫 오디오는 1.5초 후에 도착했지만)클라이언트가 출력한 것은 `Heard: (nothing)`뿐이어서 입력 대본은 돌아오지 않았습니다
  해당 실행에서는요. 자신이 말한 내용의 대본은 검증되지 않은 것으로 취급하세요.
- 정리: 에이전트를 강제 삭제한 뒤 목록을 확인했으며, 남아 있는 에이전트는 없었습니다.

## 출처

- [빠른 시작: 음성 기반 프롬프트 에이전트 만들기](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [음성 에이전트 구성](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry의 에이전트 (음성 에이전트, GA 및 미리 보기 기능)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [호스팅된 음성 에이전트 배포](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [음성 기반 에이전트 가격](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [지원되는 지역 및 제한](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [모델 사용 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 다음 단계

- 돌아가기: [2강: 에이전트 빌드](../lesson-2-agent-development/README.md).
- 다음: [12강: 프로덕션 환경에서 에이전트 모니터링](../lesson-12-production-monitoring/README.md). 음성
  연결 지연 시간과 같은 차트에는 Application Insights가 필요합니다.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->