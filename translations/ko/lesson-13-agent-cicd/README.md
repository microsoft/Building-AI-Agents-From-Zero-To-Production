# 레슨 13: CI/CD로 에이전트 배포/CI/CD

레슨 4와 5에서는 다음을 사용해 개발자 온보딩 에이전트를 직접 배포했습니다 `azd deploy`. 첫 번째 릴리스에는 괜찮습니다. 하지만 열 번째 릴리스에는 통하지 않습니다. 어떤 버전이 운영 중인지 기억하는 사람이 없고, 검사를 다시 실행하는 사람도 없으며, 잘못된 프롬프트 변경이 누구도 확인하기 전에 사용자에게 전달됩니다.

이번 레슨에서는 동일한 에이전트를 위한 파이프라인을 구성합니다. 모든 풀 리퀘스트를 평가합니다. 모든 병합은 빌드, 테스트, 스테이징 배포, 스모크 테스트를 거치며, 담당자가 승인한 후에만 프로덕션으로 승격됩니다. 바로 복사해 사용할 수 있는 GitHub Actions 워크플로 2개, 노트북에서 재실행할 수 있는 스모크 테스트 파일, 간단한 평가, 롤백 런북을 제공합니다.

> **상태:** 2026년 12월 10일 확인. `azd ai eval` 명령 (확장 기능 `azure.ai.evaluations` 1.0.0-beta.2) 및 `microsoft/ai-agent-evals` GitHub Action은 <strong>베타</strong>, 이며 Learn CI/CD 가이드 중 호스팅 에이전트 관련 부분은 **(미리 보기)**. 로 표시되어 있습니다. 명령과 출력은 변경될 수 있습니다. Learn 페이지 목록은 [출처](#sources).

> **검증 내용:** 의 오프라인 테스트가 `tests/test_agent_cicd.py` 및 `actionlint` 두 워크플로 템플릿을 모두 검사합니다. 워크플로에서 실행하는 명령은 azd 1.40.2와 함께 임시 Microsoft Foundry 프로젝트에서 직접 재생해 확인했습니다. `azure.ai.agents` 1.3.1. **GitHub 호스팅 워크플로 실행은 하지 않았으며, `azd pipeline config` 은 실행하지 않았습니다.** 전체 목록은 [검증 내용](#what-is-validated).

## 학습 목표

이 레슨을 마치면 다음을 할 수 있습니다.

- 에이전트 배포와 일반 앱 배포의 차이를 설명합니다.
- 비밀번호 없이 GitHub에서 Azure로 로그인하도록 (OIDC)를 설정하고, `azd pipeline config` 이 생성하는 항목을 정확히 파악합니다.
- 평가 통과율을 기준으로 풀 리퀘스트를 차단합니다. `azd ai eval`.
- 테스트하지 않은 버전으로 트래픽을 보내지 않고 스테이징에 배포해 스모크 테스트를 수행한 다음, 승인 후 프로덕션으로 승격합니다.
- 엔드포인트가 정상 버전을 가리키도록 변경해 롤백합니다.
- 파이프라인 비용을 낮게 유지하고, 포크 풀 리퀘스트에도 안전하게 적용하며, 공급망 공격에 대비해 보안을 강화합니다.

## 사전 요구 사항

| 필요한 항목 | 이유 |
| --- | --- |
| 한 번 이상 배포한 레슨 4의 호스팅 에이전트 | 파이프라인에서 `lesson-4-agentdeployment/hosted-agent`. |
| [레슨 3](../lesson-3-agent-evals/README.md) (평가) | 게이트는 심사자가 점수를 매기는 평가자의 개념을 재사용합니다. |
| 관리 권한이 있고 환경이 설정된 GitHub 저장소 | 환경에는 승인과 단계별 변수가 저장됩니다. GitHub Free 플랜에서는 공개 저장소에만 환경을 사용할 수 있습니다. |
| Azure Developer CLI (`azd`) 1.40.2 이상 | 템플릿은 1.40.2를 고정해 사용합니다. |
| 이 `azure.ai.agents` 확장 기능 (1.3.1) | 은 다음 명령으로 설치합니다. `azd extension install azure.ai.agents --version 1.3.1`. |
| 이 `azure.ai.evaluations` 확장 기능 (**은 베타**, 1.0.0-beta.2입니다.) | 다음 명령으로 설치합니다. `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. `microsoft.foundry` 확장 기능 패키지에는 포함되어 있지 않으므로 명시적으로 설치하세요. |
| Python 3.13 | 레슨 4 에이전트의 테스트는 CI에서 3.13으로 실행됩니다. |
| GitHub CLI (`gh`) | 변수를 설정하고 Action의 고정 버전을 확인합니다. |
| `jq` 및 `yq` (선택 사항) | 워크플로 단계를 컴퓨터에서 재생합니다. 템플릿은 GitHub 호스팅 러너에 이미 설치된 복사본을 사용합니다. |
| Microsoft Entra 앱 등록을 만들고 Foundry 프로젝트에 역할을 할당할 권한 | OIDC에는 파이프라인의 ID가 필요합니다. 권한이 없다면 관리자에게 요청하세요. |

템플릿은 모델 배포 이름을 `MODEL_DEPLOYMENT` 변수에서 읽으며, 이 과정에서는 채팅에 `gpt-5.1` 를, 평가 심사자에 다른 모델을 사용합니다. 모델은 공지된 일정에 따라 지원 종료되므로, 수개월 동안 실행할 파이프라인의 배포를 선택하기 전에 [모델 지원 종료 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 을 확인하세요.

## 에이전트 배포와 앱 배포의 차이

에이전트 파이프라인도 빌드, 테스트, 배포, 릴리스 등 다른 파이프라인과 같은 단계를 거칩니다. 달라지는 것은 각 단계에서 보장할 수 있는 내용입니다.

| 고려 사항 | 일반적인 앱 파이프라인 | 에이전트 파이프라인 |
| --- | --- | --- |
| 테스트 통과의 의미 | 같은 입력에는 같은 출력. 동일성을 검증합니다. | 같은 프롬프트도 매번 다른 표현으로 답합니다. **스모크 테스트 사례** 는 에이전트가 작동하며 범위 내에서 응답하는지 확인하기 위해 대소문자를 구분하지 않는 느슨한 부분 문자열을 검증합니다. <strong>평가</strong> 는 품질을 점수화합니다. 심사자 모델이 데이터세트의 답변을 평가하며, 게이트 기준은 "모두 통과"가 아니라 통과율입니다. |
| 커밋 없이 변경되는 항목 | 거의 없습니다. 종속성이 고정되어 있습니다. | 모델 배포 (버전 지원 종료, 할당량 변경), 도구 엔드포인트, 벡터 저장소 콘텐츠가 달라질 수 있습니다. 같은 커밋도 다음 주에는 다르게 작동할 수 있으므로 정기적으로도 검사를 실행하세요 ([레슨 12](../lesson-12-production-monitoring/README.md)). |
| 배포와 릴리스 | 배포가 곧 릴리스입니다. | `azd deploy` 새로운 변경 불가능한 에이전트 <strong>버전</strong>. 을 만듭니다. 에이전트 엔드포인트는 특정 버전을 고정하지 않으면 최신 버전을 제공합니다. 릴리스는 라우팅 변경이므로 프로덕션 버전을 먼저 고정합니다. |
| 롤백 | 이전 빌드를 다시 배포합니다. | 엔드포인트가 이전 버전을 가리키도록 합니다. 버전은 삭제하기 전까지 유지되며, 버전 번호는 재사용되지 않습니다. |
| ID | 배포 ID 하나를 사용합니다. | 파이프라인 ID는 배포에 사용됩니다. 각 에이전트의 고유 ID는 런타임에 모델과 도구를 호출합니다. 각 ID에는 필요한 역할만 부여하세요. |
| 환경 | 대개 여러 슬롯이 있는 앱 하나입니다. | Learn에서는 환경마다 Foundry 프로젝트 하나를 사용할 것을 권장합니다. |
| 테스트 실행 비용 | CPU 시간(분)입니다. | 모델 토큰 비용도 발생합니다. 이 레슨에서 5개 행으로 평가를 실행했을 때 심사자 토큰은 약 1만~1만 2천 개를 사용했고, 재생하는 데 약 1분이 걸렸습니다. |

## 이 레슨의 내용

| 경로 | 내용 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 다음으로 푸시 `main`: 빌드 및 테스트, 스테이징 배포, 스모크 테스트를 거친 후 승인되면 프로덕션으로 승격합니다. |
| `workflows/evaluate-agent.yml` | 풀 리퀘스트 게이트: 모두에게 오프라인 검사를 실행하고, 같은 저장소에서 발생한 풀 리퀘스트에는 실시간 평가를 실행합니다. |
| `smoke-cases.json` | 과정의 스모크 워크플로에서 사용하는 형식의 재생 가능한 스모크 테스트 사례 5개입니다. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 평가 정의와 5개 행으로 구성된 데이터세트입니다. |
| `evals/evidence.jq` | 허용 목록에서 증거 아티팩트를 빌드하므로 에이전트 답변은 실행 환경 밖으로 나가지 않습니다. |
| `rollback.md` | 롤백 런북입니다. |

워크플로는 이 폴더에 있으며 `.github/workflows/`에 있지 않으므로 과정 저장소에서 실행되지 않습니다. 사용하려면 자신의 저장소에 복사하세요 ([5단계](#step-5-copy-and-adapt-the-templates)).

## 파이프라인 한눈에 보기

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 게이트 | 위치 | 파이프라인 중단 조건 |
| --- | --- | --- |
| 단위 테스트 | `build-test`, `offline-checks` | 에이전트 테스트가 하나라도 실패하거나 에이전트에 테스트가 없는 경우입니다. |
| `azd ai agent doctor --local-only` | `build-test` | 프로젝트 정의 또는 패키징 파일에 문제가 있는 경우입니다. Azure 로그인은 필요하지 않습니다. |
| 스모크 테스트 사례 | `deploy-staging`, `promote-production` | 배포된 버전이 응답하지 않거나 역할 범위를 벗어나는 경우입니다. |
| 평가 통과율 | `live-eval` | 통과한 행이 80% 미만인 경우입니다. |
| 환경 승인 | `evaluation`, `production` | 필수 검토자가 승인하지 않은 경우입니다. |
| 제공 버전 확인 | `promote-production` | 엔드포인트가 방금 승격한 버전을 제공하지 않는 경우입니다. |

## 1단계: 컴퓨터에서 검사 실행

의 `build-test` 작업에서 실행하는 항목을 미리 실행해 빨간색 파이프라인이 갑자기 나타나지 않도록 합니다.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

그런 다음 오프라인 프로젝트 검사를 실행합니다. 로그인은 필요 없습니다. 자리 표시자 값으로 Foundry 프로젝트를 대체합니다.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

명령은 검사를 하나 이상 통과하고 실패한 검사가 없으면 0, 검사 하나라도 실패하면 1, 모든 검사가 건너뛰어지면 2로 종료됩니다. `azd env new` 를 실행하면 새 환경이 기본 환경이 됩니다. 작업을 마치면 `.azure/offline` 폴더를 삭제하고 `azd env select <your-environment>` 를 실행해 원래 환경으로 돌아가세요.

## 2단계: 스모크 테스트 사례 재생

`smoke-cases.json` 는 과정의 스모크 워크플로에서 사용하는 파일과 형식이 같습니다. 각 사례는 프롬프트를 에이전트의 Responses 엔드포인트에 보내고 응답을 검사합니다.

| 검증 조건 | 의미 |
| --- | --- |
| `status` | HTTP 상태가 일치해야 합니다. |
| `contains_any` | 단어 중 하나 이상이 포함되어야 합니다. |
| `contains_all` | 모든 단어가 포함되어야 합니다. |
| `contains_none` | 어떤 단어도 포함되면 안 됩니다. |

대소문자를 구분하지 않고 일치 여부를 확인하므로 에이전트가 답변을 다르게 표현해도 허용됩니다. `save_response_id_as` 및 `use_previous_response_id` 두 차례의 대화를 연결합니다. `threading-turn-2` 는 에이전트가 사용자가 한 말을 기억하는지 확인합니다.

스모크 테스트 사례는 적고 비용이 낮게 유지하세요. 에이전트가 작동하며 범위 내에서 응답하는지 확인하는 용도입니다. 품질은 평가가 판정합니다.

파이프라인은 다음을 사용해 이 사례를 실행합니다. `JFolberth/ai-smoketest` Action입니다. 노트북에서도 동일한 커밋으로 고정한 같은 실행기 스크립트를 실행할 수 있습니다. 먼저 에이전트를 배포하고 생성된 버전을 확인하세요.

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

이 `show` 출력에는 ID가 포함되므로 필요한 필드만 읽으세요. `name`, `version` 및 `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

를 `--agent-version 1` 버전으로 `show` 바꾸세요. 플래그를 생략하면 엔드포인트가 제공하는 버전을 테스트합니다. `FOUNDRY_PROJECT_ENDPOINT` 를 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`로 설정하세요. 작업이 끝나면 `smoke-tests.py` 을 삭제하세요. 다운로드한 복사본이며 레슨의 일부가 아닙니다.

## 3단계: 비밀 없이 GitHub에서 Azure에 로그인

OpenID Connect (OIDC) 를 사용하면 워크플로가 수명이 짧은 GitHub 토큰을 Azure 토큰으로 교환할 수 있습니다. 비밀번호를 저장하지 않습니다. Azure는 다음과 같은 내용을 지정하는 **페더레이션 자격 증명** 을 신뢰합니다. 이 저장소에서 해당 주체를 사용해 발급된 토큰은 이 앱으로 작동할 수 있습니다. `azure/login` Action이 토큰을 교환합니다. `azd config set auth.useAzCliAuth true` 그런 다음 azd가 해당 Azure CLI 세션을 재사용하도록 합니다.

ID를 만드는 방법은 두 가지입니다.

| | `azd pipeline config` | 수동 (포털 또는 `az`) |
| --- | --- | --- |
| 수고 | 대화형 명령 한 번. | 단계가 더 많습니다. |
| 역할 | 기본적으로 구독에 Contributor와 User Access Administrator를 부여합니다. `--principal-role` 에서 역할을 변경합니다. | Learn에 나열된 다음 역할을 부여합니다. **Foundry User** 및 **Contributor** 를 Foundry 프로젝트에 부여합니다. |
| 페더레이션 자격 증명 | 브랜치 및 풀 리퀘스트 주체만 지원합니다. | 환경을 포함해 사용할 각 주체마다 하나씩 설정합니다. |
| 변수 | 저장소 변수를 기록합니다. | 직접 작성합니다. |
| 적합한 경우 | 샌드박스 구독에서 학습할 때. | 공유 및 프로덕션 구독. |

### 가 `azd pipeline config` 하는 작업은

`azd pipeline config` 대화형입니다. `--no-prompt`를 사용해 실행할 수 없으며, CI에서 azd가 자체적으로 프롬프트 표시 안 함 모드를 켜더라도 마찬가지입니다. 테넌트가 변경되므로 이 레슨에서는 <strong>실행</strong> 하지 않았습니다. 아래 설명은 명령 도움말과 azd 1.40.2 소스에 기반합니다.

```bash
azd pipeline config
```

이 명령은 다음 작업을 수행합니다.

1. Microsoft Entra 앱 등록과 서비스 주체를 만들거나 기존 항목을 재사용합니다( (`--principal-id`, `--principal-name`)).
2. 역할을 할당합니다. 기본값은 구독에 Contributor와 User Access Administrator를 부여하는 것이며, 배포 파이프라인에 필요한 수준보다 훨씬 많은 권한입니다.
3. 발급자가 다음인 페더레이션 자격 증명을 추가합니다. `https://token.actions.githubusercontent.com` 대상은 `api://AzureADTokenExchange`입니다. 주체는 `repo:<owner>/<repo>:pull_request`, 현재 브랜치, `main`.
4. 저장소 **변수를 설정**, 합니다. 시크릿이 아닙니다. `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 및 `AZURE_CLIENT_ID`입니다. 이 ID는 자격 증명이 아닙니다. 시크릿은 `pipeline.secrets` 의 `azure.yaml`.
5. 시작용 `.github/workflows/azure-dev.yml` 을 저장소에 아직 파일이 없는 경우 추가합니다. 이 파일은 버전이 고정되어 있지 않고 최상위 수준에 `id-token: write`가 있으므로 이 레슨의 템플릿을 대신 사용하세요.

GitHub 환경용 페더레이션 자격 증명은 <strong>생성되지</strong> 않습니다. 이전 버전의 azd를 사용했고 Bicep 또는 Terraform 매개변수에 따옴표, 백슬래시 또는 줄바꿈이 포함되어 있다면, azd 1.40.2로 업그레이드한 후 다시 실행하세요. 이번 릴리스에서 이러한 값을 저장하는 방식이 변경되었기 때문입니다 (릴리스 노트는 [출처](#sources)).

사용하지 마세요 `--auth-type client-credentials` 이 파이프라인에는 해당 방식을 사용하지 마세요. 수명이 긴 비밀을 생성하는데, 이는 OIDC를 사용하는 이유와 정반대입니다.

### 환경 자격 증명 추가

를 선언하는 작업은 `environment:` OIDC 주체를 가져옵니다 `repo:<owner>/<repo>:environment:<name>`. 템플릿의 세 환경 각각에 자체 페더레이션 자격 증명이 필요합니다:

| 작업 | 환경 | 주체 |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

이 파일을 `credential-production.json`로 저장한 다음, 각 환경의 이름과 주체를 사용해 나머지 두 개도 반복합니다. 이 단계는 실습에서 실행하지 않았습니다:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

그런 다음 코드 배포를 위해 Learn에 나열된 역할을 ID에 부여합니다. **Foundry User** 및 **Contributor**, 를 대상 Foundry 프로젝트에 부여합니다. 할당 범위는 구독이 아니라 프로젝트로 지정하세요. 컨테이너를 배포하려면 Azure Container Registry 역할이 추가로 필요합니다. 프로덕션에는 별도의 Foundry 프로젝트를 사용하고, 가능하면 별도의 ID도 사용하세요.

## 4단계: 환경 및 변수 만들기

에서 환경을 만듭니다 <strong>설정</strong> > <strong>환경</strong>:

| 환경 | 사용처 | 보호 |
| --- | --- | --- |
| `evaluation` | 풀 리퀘스트의 라이브 평가 | 필수 검토자. 같은 저장소의 풀 리퀘스트는 워크플로 파일을 수정할 수 있으므로, 이 승인이 검토되지 않은 코드가 Azure에 접근하지 못하게 하는 제어 장치입니다. |
| `staging` | 스테이징에 배포 | 배포 브랜치: `main` 만 허용합니다. |
| `production` | 프로덕션으로 승격 | 필수 검토자 (최대 6명), **자기 검토 방지**, 배포 브랜치: `main` 만 허용합니다. |

작업의 `environment:` 은 해당 작업이 읽는 환경의 변수와 비밀을 결정하며, 환경 비밀은 승인이 통과된 후에만 작업에 전달됩니다. 따라서 템플릿은 각 환경에서 Foundry 값을 읽습니다. 예외는 하나입니다 `AGENT_EVAL_ENABLED`: `live-eval` 작업의 `if:` 은 환경이 결정되기 전에 평가되므로, 해당 스위치는 <strong>저장소</strong> 변수여야 합니다.

다음 변수를 <strong>각</strong> 환경에 해당 환경의 값으로 추가합니다. 다음을 사용하세요 `gh variable set` 또는 설정 페이지를 사용하세요:

| 이름 | 값 |
| --- | --- |
| `AZURE_CLIENT_ID` | 앱 등록의 애플리케이션 (클라이언트) ID입니다. |
| `AZURE_TENANT_ID` | Entra 테넌트 ID입니다. |
| `AZURE_SUBSCRIPTION_ID` | Foundry 프로젝트가 있는 구독입니다. |
| `AZURE_LOCATION` | 프로젝트의 리전입니다. 예: `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 프로젝트의 Azure 리소스 ID입니다. `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 해당 프로젝트의 모델 배포 이름입니다. 예: `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 에이전트가 검색하는 벡터 저장소입니다. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

그런 다음 라이브 평가를 켭니다. 이 저장소 변수를 설정하기 전까지는 꺼져 있습니다:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 비밀 또는 변수?

| 값 | 저장 위치 | 이유 |
| --- | --- | --- |
| 클라이언트, 테넌트 및 구독 ID | 변수 (또는 조직의 선호에 따라 환경 비밀) | 이 값은 ID를 식별합니다. 자격 증명은 아닙니다. 로그인할 수 있는 사용자는 페더레이션 자격 증명의 주체가 결정합니다. 템플릿은 `secrets.X || vars.X`을 읽으므로 어느 쪽을 사용해도 됩니다. |
| Foundry 엔드포인트, 프로젝트 ID, 모델 이름 | 변수 | 구성입니다. |
| 암호, 키, 클라이언트 비밀 | 어디에도 저장하지 않습니다. | OIDC를 사용하면 필요하지 않습니다. 추가하는 경우 환경 비밀로 저장하고 절대 출력하지 마세요. |

## 5단계: 템플릿 복사 및 수정

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

푸시하기 전에 다음을 변경하세요:

| 위치 | 수정할 내용 |
| --- | --- |
| `env:` 각 파일 맨 위의 | `AGENT_DIR`, `SERVICE` (의 서비스 이름과 `azure.yaml`), `SMOKE_CASES`의 고정 버전입니다. |
| `paths:` 필터는 | 을 읽을 수 없으므로, 리터럴 경로도 변경하세요. `env`을 읽을 수 없으므로, 리터럴 경로도 변경하세요. |
| `PASS_RATE`, `MAX_ROWS` | 의 게이트 임계값과 데이터 세트 크기 제한입니다. `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 및 자체 데이터 세트입니다. |

템플릿의 모든 작업은 전체 커밋 SHA로 고정되어 있으며, 뒤에 버전 주석이 붙습니다. 각 고정값은 직접 확인하세요. 다음 명령은 태그가 가리키는 커밋을 출력합니다:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

의 경우 `actions/checkout` 에서 `v7.0.1` 가 출력됩니다 `3d3c42e5aac5ba805825da76410c181273ba90b1`, 템플릿에 있는 값입니다.

## 배포 워크플로의 작동 방식

`deploy-hosted-agent.yml` 는 에이전트, 스모크 테스트 사례 또는 워크플로가 변경되는 푸시와 수동 실행 시에 실행됩니다. 최상위 `main` 은 비어 있습니다. 각 작업은 필요한 권한만 요청하며, 두 배포 작업만 `permissions` 을 받습니다. `id-token: write`.

### 빌드 및 테스트

`build-test` 에는 Azure 접근 권한이 없습니다. 에이전트의 종속 항목을 설치하고 단위 테스트를 실행합니다 (테스트가 없으면 실패합니다. 테스트가 없는 파이프라인은 아무것도 검증하지 않기 때문입니다)을 검증하고 `smoke-cases.json` 을 사용해 `jq`를 실행한 다음 `azd ai agent doctor --local-only` 자리표시자 값을 사용해 실행합니다.

### 스테이징에 배포

`deploy-staging` 환경에서 한 번에 하나씩 `staging` 실행됩니다 (`cancel-in-progress: false`. 따라서 새 실행은 배포 도중 작업을 끊는 대신 대기합니다). OIDC로 로그인한 다음 다음을 수행합니다:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 은 새 러너에서 실행되므로 워크플로는 에이전트의 `azure.yaml` 에 필요한 모든 값, 즉 테넌트, 프로젝트 엔드포인트와 ID, 모델 배포 및 벡터 저장소를 설정합니다. 워크플로는 `show` 출력을 `$RUNNER_TEMP` 아래 파일에 기록하고 버전과 상태만 출력합니다. 상태는 `active`여야 합니다. 그런 다음 스모크 테스트 사례가 정확히 해당 버전을 대상으로 실행됩니다.

배포 전에 워크플로는 `azure.yaml` 이 에이전트의 `.agentignore`에 나열되어 있는지 확인합니다. azd는 `azure.yaml` 를 제외하지 않으면 코드와 함께 패키징하며, 프로덕션 작업은 러너의 작업 공간에서 `azure.yaml` 을 수정합니다. 제외하지 않으면 라우팅 변경으로 패키지가 바뀌고 새 버전이 생성됩니다.

### 프로덕션으로 승격

`promote-production` 은 검토자를 기다립니다. 검토자는 푸시 후 몇 시간 뒤에 승인할 수도 있으므로, 작업은 보호 장치로 시작합니다. 이번 실행에서 빌드한 커밋보다 `main` 에 더 최신 커밋이 있으면 작업이 중단됩니다. 대신 더 최신 실행을 승인하세요. 그런 다음:

1. **현재 프로덕션에서 제공 중인 버전 찾기.** 새 러너에는 에이전트의 azd 상태가 없으므로, 작업은 Foundry REST API에 엔드포인트가 제공하는 버전을 요청합니다. 404는 첫 릴리스임을 의미합니다.
2. **프로덕션을 해당 버전으로 고정.** 버전 선택기가 지정되지 않으면 엔드포인트는 최신 버전을 따르며, `azd deploy` 은 선택기를 `azure.yaml`에 적용합니다. 따라서 작업은 현재 버전에 대한 100% 규칙을 `azure.yaml`에 기록한 다음 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 을 실행하고 `azd ai agent endpoint show "$SERVICE" -o json`으로 결과를 확인합니다. 새 버전은 생성되지 않습니다.
3. **후보 배포.** `azd deploy --no-prompt` 는 새 버전을 생성합니다. 프로덕션은 계속 고정된 버전을 제공합니다.
4. **후보 스모크 테스트** 를 버전이 고정된 세션으로 실행합니다. 고정 세션은 컴퓨팅이 실행되는 동안 후보 버전을 유지합니다. 유휴 시간 제한 후 (기본값은 15분입니다) 엔드포인트 버전으로 다시 시작됩니다.
5. **승격.** 후보 버전에 대한 100% 규칙을 기록하고 `endpoint update` 을 다시 실행합니다.
6. **검증.** 세션이 없는 새 요청은 승격된 버전에서 반환되어야 합니다. 응답의 `agent_reference.version`.
7. **에는 버전이 표시됩니다.**, 클라이언트가 보는 방식대로 버전 없이 다시 스모크 테스트
8. **실패 시 되돌리기.** 승격 후 단계 중 하나라도 실패하면 작업은 이전 버전을 다시 고정합니다. 후보를 삭제하지는 않습니다. 자세한 내용은 [rollback.md](rollback.md).

세 가지 세부 사항이 중요하며, 이 실습의 재실행에서도 각각 확인되었습니다:

- 선택기는 리터럴입니다. azd는 `${VAR}` 내부의 `agentEndpoint`를 확장하지 않으므로, 작업은 러너 작업 공간의 파일을 수정합니다. 수정 사항은 커밋되지 않습니다.
- 선택기는 100% 트래픽을 하나의 규칙에만 할당할 수 있습니다. 두 규칙으로 나누는 방식은 HTTP 400 오류로 거부되므로, 템플릿은 모든 트래픽을 하나의 버전으로 전달합니다.
- 첫 릴리스에는 게이트를 적용할 수 없습니다. 고정할 버전이 없고 기본 선택기는 최신 버전을 제공합니다. 그래도 승인과 스테이징 스모크 테스트가 이를 보호합니다.

## 6단계: 평가를 기준으로 풀 리퀘스트 차단

`evaluate-agent.yml` 에는 두 작업이 있습니다.

**`offline-checks`** 는 포크를 포함한 모든 풀 리퀘스트에서 실행됩니다. 에이전트 테스트를 실행하고, 스모크 테스트 사례를 검증하며, 평가 정의에 에이전트 대상이 하나 이상이 아니라 하나만 있고 평가기가 하나 이상 있는지 확인합니다. 데이터 세트가 비어 있거나, 행에 `query`이 없거나, 행이 `MAX_ROWS` 개를 초과하면 실패합니다. 토큰은 사용하지 않습니다.

**`live-eval`** 는 다음 조건을 모두 충족할 때만 실행됩니다. 저장소 변수 `AGENT_EVAL_ENABLED` 의 값이 `true`이고, 풀 리퀘스트가 같은 저장소에서 왔으며, 초안이 아니고, 작성자가 Dependabot이 아닙니다. 포크 및 Dependabot 풀 리퀘스트에는 비밀과 OIDC 토큰이 제공되지 않으므로 이 작업에 도달하지 않습니다. 작업은 다음을 수행합니다:

1. 풀 리퀘스트의 코드를 **임시 에이전트로** 배포하고, `<agent>-pr<number>-<run id>`에 있는 러너 복사본에서 서비스에 새 이름을 지정합니다 `azure.yaml`. 각 풀 리퀘스트는 자체 코드를 테스트하며 실제 에이전트는 건드리지 않습니다.
2. 임시 에이전트를 스모크 테스트합니다. 비용이 적은 요청 5개로 배포가 제대로 작동하는지 확인한 후 평가에서 판정 토큰을 사용합니다.
3. 실행마다 고유한 이름으로 평가를 등록하고 시작한 다음 완료될 때까지 기다립니다:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 를 빌드합니다 <strong>증거</strong> 아티팩트를 `evals/evidence.jq`로 생성하고, 작업에 요약 테이블을 작성하며, 게이트가 실패하면 검사를 실패 처리합니다.
5. 실패 또는 취소된 경우에도 항상 평가와 임시 에이전트를 삭제합니다:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 통과율 계산 방식

`--fail-on "pass-rate=0.8"` 통과한 행의 수를 전체 행 수로 나눕니다. 실패, 오류, 건너뛴 행은 모두 실행 결과에 불리하게 반영되므로, 행 하나가 잘못되면 오답 하나와 동일한 영향을 줍니다.

의 정의는 `evals/azure.eval.yaml` 기본 제공 `builtin.relevance` 평가기를 사용하며, 각 답변을 1~5점으로 평가합니다. 점수가 평가기의 임계값 이상이면 해당 행은 통과합니다. 별도로 `initializationParameters.threshold`를 설정하지 않으면 임계값은 3입니다. 재실행 결과, 평가기별 임계값이 적용되는 것을 확인했습니다. 판정 모델은 `MODEL_DEPLOYMENT`에서 가져오므로 다른 배포는 필요하지 않습니다.

재실행에서 두 가지 세부 사항 때문에 시간이 걸렸습니다:

- **응답을 다음에 매핑 `{{sample.output_text}}`.** 기본 매핑은 `sample.output_items`을 보내므로, 에이전트가 호스팅된 MCP 도구를 호출한 행에서는 오류가 발생합니다. 오류가 발생한 행은 통과율에 불리하게 반영됩니다.
- **첫 실행에는 ID가 아닌 평가 이름을 사용.** `azd ai eval run start` 에는 `--eval <name>` 및 `--path`이 필요합니다. 새 러너의 `create` 는 항상 새 평가 그룹을 만들기 때문에, 실행마다 고유한 이름을 지정하고 해당 그룹을 삭제합니다.

### 종료 코드

Learn에 따르면 품질 기준 미달 및 운영 오류가 발생하면 명령은 1을 반환합니다. 재실행에서는 azd 1.40.2와 `azure.ai.evaluations` 1.0.0-beta.2가 품질 기준 미달 시 **2** 를, **1** 운영 오류 시 반환했습니다. 워크플로는 0이 아닌 종료 코드를 모두 실패로 처리하므로, 두 경우의 차이에 의존하지 않습니다. 자체 스크립트도 같은 방식으로 처리해야 합니다.

### 증거에 포함되는 내용

원시 내보내기에는 에이전트의 전체 답변, 보고서 링크 및 사용자 이름이 포함되므로 워크플로에서 업로드하지 않습니다. `evals/evidence.jq` 허용 목록에 있는 항목만 복사합니다. 게이트 설정, 실행 상태 및 개수, 토큰 사용량, 그리고 각 행의 쿼리, 에이전트 버전, 평가자, 점수, 임계값, 레이블 및 300자로 자른 심사 사유입니다. 사유에 답변에서 몇 단어를 인용할 수 있으므로 아티팩트를 민감한 정보로 취급하세요. 14일 동안 보관됩니다. 원시 파일은 정리 단계에서 삭제됩니다.

### 직접 게이트 실행하기

CI를 신뢰하기 전에 배포된 에이전트에서 게이트를 실행하세요. `evals/azure.eval.yaml` 대상 `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

가져와서 `<run-id>` 출력에서 `run start` 게이트의 종료 코드를 `--arg gate_exit`. `export.json` 전체 답변과 보고서 링크가 포함되어 있으므로 Git에서 무시하도록 설정되어 있습니다. 작업을 마치면 삭제하세요. PowerShell에서는 `"$FOUNDRY_PROJECT_ENDPOINT"` 로 바꾸고 `$env:FOUNDRY_PROJECT_ENDPOINT` 을 사용하세요. `cd lesson-13-agent-cicd\evals`.

### 대안 (베타)

Learn에서는 또한 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)도 설명합니다. 이 Action은 에이전트 ID를 `name:version`로 받습니다. 이는 <strong>베타</strong>, 이며, 계속 변경되는 태그이고 이 강의에서는 실행하지 않았습니다. 이를 채택한다면 여기의 다른 모든 Action과 마찬가지로 검토된 커밋에 고정하세요.

### Evals API에 대한 참고 사항

OpenAI Python SDK는 OpenAI 플랫폼의 Evals API가 더 이상 사용되지 않으며 2026년 11월 30일에 종료된다는 알림을 표시합니다. 이 강의의 평가 실행은 2026년 12월 10일에도 성공했으며, 그날 확인한 `azd ai eval` 및 GitHub Action용 Learn 페이지에는 지원 중단에 대한 언급이 없습니다. 이 강의에서는 `azd ai eval`을 사용합니다. 이는 Learn에서 파이프라인에 대해 문서화한 경로입니다. 이를 기반으로 작업하기 전에 [출처](#sources) 의 Learn 페이지를 다시 확인하고 변경 사항이 있는지 살펴보세요.

## 브랜치 보호

의 `main` 에서 <strong>설정</strong> > <strong>브랜치</strong> (또는 규칙 집합을 보호하세요):

- 병합 전에 풀 리퀘스트를 요구하고, Code Owners의 승인을 요구하세요. 다음 항목을 추가하여 `CODEOWNERS` 항목에 대해 `.github/workflows/` 파이프라인 담당자의 검토를 거쳐야 워크플로 변경 사항을 적용할 수 있도록 하세요.
- 상태 검사를 요구하세요 **오프라인 검사** 및 **풀 리퀘스트의 에이전트 평가**.
- 병합 전에 브랜치가 최신 상태여야 합니다.
- 강제 푸시와 삭제를 차단하세요.

필수 작업이 <strong>건너뛰기</strong> 상태를 보고하면 `Success` 병합을 차단하지 않습니다. 이것이 포크 풀 리퀘스트, 초안 풀 리퀘스트 및 설정되지 않은 `AGENT_EVAL_ENABLED` 상태가 실시간 게이트를 통과하는 방식입니다. 포크에서 기여한 경우 변경 사항을 검토한 다음, 브랜치를 자신의 저장소에 푸시하여 같은 저장소에서 풀 리퀘스트를 생성하고 게이트를 실행하세요. 누락된 `AGENT_EVAL_ENABLED` 상태는 게이트 통과가 아니라 게이트가 꺼져 있는 것으로 취급하세요.

## 비용 관리

| 방법 | 템플릿에서 사용하는 방식 |
| --- | --- |
| 경로 필터 | 두 워크플로 모두 에이전트, 평가, 스모크 테스트 사례 또는 워크플로 파일이 변경될 때만 실행됩니다. |
| 동시성 | 평가는 동일한 풀 리퀘스트의 이전 실행을 취소합니다. 배포 작업은 대기열에 들어가므로 배포가 중간에 중단되지 않습니다. |
| 건너뛰기 규칙 | 초안 풀 리퀘스트, 포크 풀 리퀘스트 및 Dependabot 풀 리퀘스트는 실시간 작업을 시작하지 않습니다. |
| 스위치 | 실시간 작업은 다음과 같은 경우까지 꺼져 있습니다. `AGENT_EVAL_ENABLED` 설정됨 `true`. |
| 행 제한 | `MAX_ROWS` (25) 토큰을 사용하기 전에 오프라인 작업을 실패 처리합니다. |
| 소규모 데이터 세트 | 5행 평가에는 심사 토큰 약 1만~1만 2천 개가 사용되었으며, 50~75초가 걸렸습니다. |

심사 호출은 배포의 분당 토큰 할당량을 사용하므로, 두 개의 풀 리퀘스트가 동시에 평가를 수행하면 소규모 배포에서 HTTP 429가 발생할 수 있습니다. 이런 경우 CI용으로 별도 배포를 사용하세요. 정리 단계 전에 실행기가 종료되면 임시 에이전트와 평가가 남습니다. 간혹 남은 항목을 정리하세요. 에이전트 이름은 `<agent>-pr<number>-<run id>`이고, 평가는 `pr<number>-<run id>-<attempt>`입니다. 평가를 삭제해도 평가에서 읽은 데이터 세트는 삭제되지 않습니다. 이 강의의 명령을 다시 실행한 뒤에도 `eval-data-<timestamp>` 과 일치하는 행이 있는 `evals/dataset.jsonl` 이 프로젝트에 남아 있었습니다. 따라서 이것도 정리하세요. (참조: [정리](#clean-up))풀 리퀘스트 게이트를 일정에 따라 다시 실행하지 마세요. 프로덕션에 대한 지속적인 평가는 [강의 12](../lesson-12-production-monitoring/README.md).

## 롤백

`rollback.md` 은 런북입니다. 요약하면 롤백은 재배포가 아니라 라우팅 변경입니다. 다음을 사용해 엔드포인트를 마지막 정상 버전에 고정한 다음 `azd ai agent endpoint update`어떤 버전이 응답하는지 확인하세요. 서둘러 문제가 있는 버전을 삭제하지 마세요. Learn에서는 삭제가 롤백이 아니라고 명시합니다.

## 파이프라인 강화

| 실습 | 이유 |
| --- | --- |
| 모든 Action을 전체 커밋 SHA에 고정하고, 뒤에 주석으로 버전을 표시하세요 | 태그는 변경될 수 있습니다. 손상된 태그는 파이프라인에서 사용자의 권한으로 실행됩니다. |
| Dependabot이 고정된 버전을 업데이트하도록 하세요 | 아래 스니펫을 참조하세요. SHA와 주석을 함께 업데이트합니다. |
| Action에 전체 길이의 커밋 SHA를 요구하는 저장소 정책을 활성화하세요 | 그러면 플랫폼은 검토에 의존하는 대신 고정되지 않은 Action을 거부합니다. |
| `permissions: {}` 을 맨 위에 설정한 다음 작업별로 설정하세요 | 작업은 요청하지 않은 권한을 받지 않습니다. `id-token: write` 은 Azure에 로그인하는 작업에만 나타납니다. |
| `persist-credentials: false` 체크아웃 시 | 작업의 토큰이 체크아웃한 저장소에 남지 않습니다. |
| 절대 사용하지 마세요 `pull_request_target` 풀 리퀘스트의 코드를 사용하는 작업에서는 | 비밀에 접근할 수 있습니다. 이 템플릿에서는 `pull_request`. |
| 텍스트를 `${{ github.event.* }}` 안에 절대 넣지 마세요 `run:` | 신뢰할 수 없는 제목과 브랜치 이름은 셸 코드가 될 수 있습니다. 다음을 통해 전달하세요. `env:`. |
| 출력하지 마세요 `azd env get-values` 또는 원시 `azd ai agent show` 출력을 | 여기에는 ID와 엔드포인트가 포함됩니다. 필요한 두 필드만 출력하세요. |
| 단계 `env:` 블록에서 숨길 수 없는 ID는 제외하세요 | GitHub는 단계의 `env:` 값을 로그 맨 위에 출력하므로 템플릿에서는 실행 ID를 `$RUNNER_TEMP`. |
| 에 대한 변경 사항을 `.github/workflows/` Code Owners를 통해 검토하세요 | 같은 저장소의 풀 리퀘스트는 Azure에 접근하는 워크플로를 편집할 수 있습니다. 환경 `evaluation` 의 승인이 두 번째 보호 장치입니다. |

Dependabot은 `.github/workflows/`아래의 워크플로만 읽으므로 먼저 템플릿을 복사하세요. 다음을 `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## 로 저장하세요.

| 증상 | 원인 | 해결 방법 |
| --- | --- | --- |
| `azure/login` 실패하며 `AADSTS70021`일치하는 페더레이션 ID 레코드가 없다는 메시지가 표시됨 | 작업의 OIDC 주체에 해당하는 페더레이션 자격 증명이 없습니다. `environment:` 을 사용하는 작업은 환경 주체를 사용하며, `azd pipeline config` 은 이를 생성하지 않습니다. | 에 대한 자격 증명을 추가하세요. `repo:<owner>/<repo>:environment:<name>` ([3단계](#add-the-environment-credentials)). |
| `azure/login` ID 토큰을 가져올 수 없음 | 작업에 `id-token: write`. | 이 없습니다. 해당 작업에만 권한을 추가하세요. |
| `azd deploy` 또는 `azd ai agent delete` 권한 부여 오류와 함께 실패함 (일반적으로 HTTP 403) | ID에 프로젝트의 Foundry User 또는 Contributor 역할이 없습니다. | 프로젝트 범위에서 두 역할을 모두 할당하세요. |
| `azd ai agent show` 새 azd 환경에서 실패함 | `show` 이 읽는 값은 `azd deploy` 이 azd 환경에 기록하지만, 새 실행기에는 아직 아무 값도 없습니다. | 을 실행하세요 `show` 다음에 `azd deploy` 을 같은 작업에서 실행하세요. `azd ai agent endpoint show` 새 환경에서도 작동함. |
| `azd ai agent doctor` (없이 `--local-only`) 에서 실패함 **호스팅된 에이전트가 활성 상태임** | 아직 해당 프로젝트에 에이전트가 배포되지 않았습니다. | 을 실행하세요 `azd deploy`. 파이프라인에서는 배포 전에 `--local-only` 만 사용합니다. |
| “더 새로운 커밋이 들어오면 중단” | 이전 실행을 승인했거나 다시 실행했습니다. | 최신 실행을 승인하세요. 롤백은 다시 실행하는 것이 아니라 다시 고정하는 것입니다. ([rollback.md](rollback.md)). |
| 스모크 테스트 사례가 실패함: `contains_any` | 실제 회귀 문제이거나 표현이 달라졌을 수 있습니다. | 작업 로그에서 답변을 확인하고, 노트북에서 동일한 사례를 실행하세요. ([2단계](#step-2-replay-the-smoke-cases))그런 다음 지침을 수정하거나 일치하는 단어의 범위를 넓히세요. |
| 평가에 `errored` 개의 행이 있음 | 기본 응답 매핑은 도구 호출 행에서 오류가 발생합니다. | 매핑할 항목 `response` 을 다음으로 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 실패함 | 첫 실행에는 평가 이름과 `--path`. | 이 필요합니다. 워크플로처럼 이름을 전달하세요. |
| 게이트 단계가 종료 코드 2로 끝남 | 품질 기준 위반 (참조: [종료 코드](#exit-codes)). | 작업 요약 표를 확인한 다음 에이전트나 임계값을 수정하세요. |
| `azd ai eval` 확장 상태를 읽을 수 없다는 경고가 표시됨 | `delete` azd 프로젝트 외부에서 실행되었습니다. 이 경고는 무해합니다. | 무시하세요. 평가가 삭제되었는지 확인하세요. |
| 평가에서 HTTP 429가 발생함 | 심사 배포의 할당량이 소진되었습니다. | 기다렸다가 다시 실행하거나, 할당량을 늘리거나, CI용 별도 배포를 사용하세요. |
| “테스트 없음/test_*.py” 오류 | 에이전트에 단위 테스트가 없습니다. | 테스트를 추가하세요. 테스트가 없는 파이프라인은 아무것도 검증하지 않습니다. |
| 다음 이름의 에이전트가 남아 있음: `<agent>-pr<number>-<run id>` | 정리 단계가 실행되지 않았습니다. | Foundry 포털에서 삭제하세요. |

## 정리

실습을 위해 실제 파이프라인을 만들었다면 생성한 항목을 제거하세요.

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

첫 번째 명령은 `dev-onboarding` 서비스가 `azure.yaml` 설명하는 에이전트를 모든 버전과 함께 삭제합니다. 에이전트 폴더에서 실행하세요. azd는 서비스 이름을 `azure.yaml`에서 조회하므로, 에이전트 이름이 서비스 이름과 다르면 거부됩니다. 한 버전만 삭제하려면 `--version <number>` 을 추가하세요. `azd ai eval delete` 은 평가와 실행 기록을 삭제하지만 평가에서 읽은 데이터 세트는 삭제하지 않습니다. 행이 `eval-data-<timestamp>` 과 일치하는 데이터 세트는 `evals/dataset.jsonl` 프로젝트에 남으므로 목록을 확인하고 삭제하세요. 데이터 세트 명령은 별도의 베타 `azure.ai.dataset` 확장에서 제공되며, [강의 9](../lesson-9-agent-optimizer/README.md#clean-up) 에서 설치 방법, 명령 및 접두사로 데이터 세트를 삭제하기 전에 행을 확인해야 하는 이유를 설명합니다. 그런 다음 <strong>설정</strong> > <strong>환경</strong> 에서 환경을 삭제하고 `AGENT_EVAL_ENABLED` 변수와 복사한 워크플로를 제거하세요. 앱 등록을 삭제하면 페더레이션 자격 증명도 삭제됩니다.

## 검증 항목

2026년 12월 10일에 azd 1.40.2, `azure.ai.agents` 1.3.1 및 `azure.ai.evaluations` 1.0.0-beta.2 (<strong>베타</strong>).

**실시간 실행** 연습용 Microsoft Foundry 프로젝트에서 워크플로가 실행하는 명령을 개발자 ID로 직접 실행하여 확인한 항목:

- 강의 4의 `azure.yaml` 을 임시 폴더에 적용하고 `azd ai agent init --template`한 다음 `azd deploy --no-prompt`.
- 5개의 스모크 테스트 사례 (5개 중 5개 통과), [2단계](#step-2-replay-the-smoke-cases) 및 [`rollback.md`](rollback.md)의 일반 요청으로 실행했으며, bash와 PowerShell에서 모두 통과했습니다.
- 엔드포인트를 한 버전에 고정하고, 새 버전을 배포하고, 승격하고, 제공되는 버전을 `agent_reference.version`을 통해 확인하고, 롤백한 다음 `azd ai agent delete --version`.
- 평가 게이트: `.agentignore` 변경 사항: 강의 4의 자체 `.agentignore`, `azd package` 는 `azure.yaml` 코드 패키지에 포함합니다. `azure.yaml` 을 제외한 상태에서 버전 선택기를 변경하고 `azd deploy --no-prompt` 을 다시 실행했을 때 새 버전이 생성되지 않았습니다.
- 평가 게이트: `create`, `run start`, `run show --wait --fail-on`, `run output export`, 및 `delete`, 증거 필터, 평가자별 임계값 및 종료 코드를 포함합니다.
- 정리 단계가 포함된 풀 리퀘스트별 임시 에이전트 흐름.
- `azd ai agent doctor --local-only` (7개 통과, 0개 실패, 8개 건너뜀).

**오프라인에서 확인:** `tests/test_agent_cicd.py` 두 워크플로를 모두 구문 분석하고 고정 버전, 권한, 트리거, 스모크 테스트 사례, 평가 파일, 증거 필터, 그리고 이 README의 명령과 플래그를 확인합니다. `actionlint` ShellCheck 1.7.12에서는 두 템플릿 모두 문제가 보고되지 않았습니다.

**실행하지 않음:**

- GitHub 호스팅 워크플로 실행은 수행하지 않았으므로, 환경 승인, 실행기에서의 OIDC 로그인, 작업이 승인을 기다리는 동안의 동시성 동작, 아티팩트 업로드는 테스트하지 않았습니다.
- `azd pipeline config` 및 `az ad app federated-credential create`. 설명은 도움말 텍스트와 azd 소스에서 가져왔습니다.
- 해당 `microsoft/ai-agent-evals` 액션.
- 최소 Azure 역할 집합입니다. 재실행에는 개발자 ID를 사용했습니다.
- 에이전트를 삭제하면 해당 Entra 에이전트 ID도 삭제되는지 여부입니다.
- 스테이징과 프로덕션 프로젝트를 분리하는 것입니다. 재실행에는 두 단계 모두 동일한 프로젝트를 사용했습니다.

## 참고 자료

- [호스팅 에이전트용 CI/Azure Developer CLI를 사용한 CD 설정](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (미리 보기)
- [호스팅 에이전트용 CI/CD 설정](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action에서 평가를 실행하는 방법](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (미리 보기)
- [azd CLI로 에이전트 평가 실행](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (미리 보기)
- [Microsoft Foundry 평가 확장 개요](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI를 사용하여 호스팅 에이전트를 프로덕션으로 승격](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [호스팅 에이전트 관리](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry의 에이전트 개발 수명 주기](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service의 호스팅 에이전트](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [모델 사용 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect를 사용하여 GitHub Actions에서 Azure에 인증](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI용 Azure Developer CLI 지원 살펴보기/CD 파이프라인](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 릴리스 정보](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect를 통한 보안 강화 정보](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [배포 환경 관리](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [보안 사용 참고 자료](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot으로 작업을 최신 상태로 유지](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [조건을 사용하여 작업 실행 제어](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 및 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 다음 단계

- 릴리스 후 에이전트를 모니터링하세요: [레슨 12: 프로덕션 모니터링](../lesson-12-production-monitoring/README.md).
- 다음 릴리스 전에 추적 데이터를 바탕으로 에이전트를 개선하세요: [레슨 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- 에이전트에서 예약된 작업을 실행하세요: [레슨 10: 루틴](../lesson-10-routines/README.md).
- 에이전트에 메모리와 스킬을 추가하세요: [레슨 14: 메모리와 스킬](../lesson-14-memory-and-skills/README.md).
- 배포 자체를 다시 살펴보세요: [레슨 4](../lesson-4-agentdeployment/README.md) 및 [레슨 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->