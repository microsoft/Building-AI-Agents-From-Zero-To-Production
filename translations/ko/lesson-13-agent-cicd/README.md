# 레슨 13: CI/CD

레슨 4와 5에서는 개발자 온보딩 에이전트를 수동으로 배포했습니다 `azd deploy`.

이번 레슨에서는 동일한 에이전트를 위한 파이프라인을 구축합니다. 모든 풀 리퀘스트를 평가합니다. 모든 병합은 빌드, 테스트, 스테이징 배포, 스모크 테스트를 거치며, 담당자가 승인한 후에만 프로덕션으로 승격됩니다. 복사해 바로 사용할 수 있는 GitHub Actions 워크플로 2개, 노트북에서 다시 실행할 수 있는 스모크 테스트 파일, 간단한 평가, 롤백 런북을 제공합니다.

> **상태:** 2026년 12월 10일 기준으로 확인했습니다. 해당 `azd ai eval` 명령 (확장 프로그램 `azure.ai.evaluations` 1.0.0-beta.2) 및 `microsoft/ai-agent-evals` GitHub Action은 <strong>베타</strong>, Learn CI/CD 호스팅 에이전트 가이드의 일부는 **(미리 보기)**. 명령과 출력은 변경될 수 있습니다. Learn 페이지는 다음에 나열되어 있습니다. [출처](#sources).

> **검증된 항목:** 오프라인 테스트에서 `tests/test_agent_cicd.py` 및 `actionlint` 두 워크플로 템플릿을 모두 확인했습니다. 워크플로에서 실행하는 명령은 azd 1.40.2 및 `azure.ai.agents` 1.3.1. **를 사용해 임시 Microsoft Foundry 프로젝트에서 직접 다시 실행했습니다. GitHub 호스팅 워크플로 실행은 하지 않았으며, `azd pipeline config` 실행하지 않았습니다.** 전체 목록은 다음에 있습니다. [검증된 항목](#what-is-validated).

## 학습 목표

이 레슨을 마치면 다음을 할 수 있습니다.

- 에이전트 제공이 일반 앱 제공과 어떻게 다른지 설명합니다.
- 비밀번호 없이 GitHub에서 Azure로 로그인하도록 설정합니다 (OIDC)을 사용하고, 정확히 무엇을 `azd pipeline config` 생성하는지 파악합니다.
- 평가 통과율을 기준으로 풀 리퀘스트를 차단합니다 `azd ai eval`.
- 테스트하지 않은 버전으로 트래픽을 보내지 않고, 스테이징에 배포하고 스모크 테스트를 수행한 다음 승인 절차를 거쳐 프로덕션으로 승격합니다.
- 엔드포인트를 정상 작동이 확인된 버전으로 전환해 롤백합니다.
- 파이프라인 비용을 낮게 유지하고, 포크 풀 리퀘스트에서도 안전하게 운영하며, 공급망 공격으로부터 강화합니다.

## 사전 요구 사항

| 다음이 필요합니다. | 이유 |
| --- | --- |
| 최소 한 번 배포된 레슨 4의 호스팅 에이전트 | 파이프라인에서 배포합니다 `lesson-4-agentdeployment/hosted-agent`. |
| [레슨 3](../lesson-3-agent-evals/README.md) (평가) | 이 게이트는 심사자 점수 기반 평가자의 개념을 재사용합니다. |
| 관리 권한이 있는 GitHub 리포지토리와 환경 | 환경에는 승인 설정과 단계별 변수가 저장됩니다. GitHub Free 요금제에서는 공개 리포지토리에서만 환경을 사용할 수 있습니다. |
| Azure Developer CLI (`azd`) 1.40.2 이상 | 템플릿은 1.40.2를 고정해 사용합니다. |
| 해당 `azure.ai.agents` 확장 프로그램 (1.3.1) | 다음 명령으로 설치합니다 `azd extension install azure.ai.agents --version 1.3.1`. |
| 해당 `azure.ai.evaluations` 확장 프로그램 (<strong>베타</strong>, 1.0.0-beta.2) | 다음 명령으로 설치합니다 `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. 해당 `microsoft.foundry` 확장 프로그램 패키지에는 포함되어 있지 않으므로 명시적으로 설치하세요. |
| Python 3.13 | 레슨 4 에이전트의 테스트는 CI에서 3.13으로 실행됩니다. |
| GitHub CLI (`gh`) | 변수를 설정하고 Action의 고정 버전을 확인합니다. |
| `jq` 및 `yq` (선택 사항) | 워크플로 단계를 컴퓨터에서 다시 실행합니다. 템플릿은 GitHub 호스팅 러너에 이미 있는 복사본을 사용합니다. |
| Microsoft Entra 앱 등록을 만들고 Foundry 프로젝트에 역할을 할당할 권한 | OIDC에는 파이프라인용 ID가 필요합니다. 권한이 없다면 관리자에게 요청하세요. |

템플릿은 모델 배포 이름을 다음 변수에서 읽으며, 과정에서는 `MODEL_DEPLOYMENT` 을 채팅에, 평가 심사자에 사용합니다. 모델은 공지된 일정에 따라 지원이 종료되므로, 여러 달 동안 실행될 파이프라인에 배포를 선택하기 전에 `gpt-5.1` 모델 지원 종료 일정 [을 확인하세요.](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 을 확인하세요.

## 에이전트 제공과 앱 제공의 차이

에이전트 파이프라인도 다른 파이프라인과 마찬가지로 빌드, 테스트, 배포, 릴리스 단계를 거칩니다. 달라지는 점은 각 단계에서 보장할 수 있는 내용입니다.

| 고려 사항 | 일반 앱 파이프라인 | 에이전트 파이프라인 |
| --- | --- | --- |
| 테스트 통과의 의미 | 같은 입력이면 같은 출력. 동등성을 단언합니다. | 같은 프롬프트에도 매번 다른 표현이 나옵니다. **스모크 사례** 는 에이전트가 작동하고 범위 내에서 응답하는지 확인하기 위해 대소문자를 구분하지 않는 느슨한 부분 문자열을 단언합니다. 반면 <strong>평가</strong> 는 품질을 점수화합니다. 심사자 모델이 데이터 세트의 답변을 평가하며, 게이트는 "모두 성공"이 아니라 통과율을 기준으로 합니다. |
| 커밋 없이 바뀌는 사항 | 거의 없습니다. 종속성이 고정되어 있습니다. | 모델 배포 (버전은 지원이 종료되고, 할당량은 변경되며), 도구 엔드포인트와 벡터 저장소 내용도 바뀝니다. 같은 커밋도 다음 주에는 다르게 동작할 수 있으므로 일정에 따라 검사도 실행하세요 ([레슨 12](../lesson-12-production-monitoring/README.md)). |
| 배포와 릴리스 | 배포가 곧 릴리스입니다. | `azd deploy` 새로운 불변 에이전트 <strong>버전</strong>. 을 만듭니다. 특정 버전을 고정하지 않으면 에이전트 엔드포인트는 최신 버전을 제공합니다. 따라서 릴리스는 라우팅 변경이므로 먼저 프로덕션 버전을 고정합니다. |
| 롤백 | 이전 빌드를 다시 배포합니다. | 엔드포인트가 이전 버전을 가리키도록 합니다. 버전은 삭제할 때까지 유지되며, 버전 번호는 재사용되지 않습니다. |
| ID | 배포 ID 하나. | 파이프라인 ID는 배포를 담당합니다. 각 에이전트의 고유 ID는 런타임에 모델과 도구를 호출합니다. 각 ID에는 필요한 역할만 부여하세요. |
| 환경 | 대개 여러 슬롯을 둔 앱 하나. | Learn은 환경마다 Foundry 프로젝트를 하나씩 사용할 것을 권장합니다. |
| 테스트 실행 비용 | CPU 사용 시간. | 모델 토큰도 포함됩니다. 이 레슨의 다시 실행에서는 5행 평가에 심사자 토큰 약 1만~1만 2천 개가 사용되었고, 약 1분이 걸렸습니다. |

## 이 레슨의 구성

| 경로 | 내용 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 다음으로 푸시 `main`: 빌드 및 테스트, 스테이징 배포, 스모크 테스트 후 승인 절차를 거쳐 프로덕션으로 승격합니다. |
| `workflows/evaluate-agent.yml` | 풀 리퀘스트 게이트: 모든 사용자에게 오프라인 검사를 수행하고, 동일 리포지토리의 풀 리퀘스트에는 실시간 평가를 수행합니다. |
| `smoke-cases.json` | 과정의 스모크 워크플로에서 사용하는 형식으로 다시 실행할 수 있는 스모크 사례 5개입니다. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 평가 정의와 5행 데이터 세트입니다. |
| `evals/evidence.jq` | 허용 목록에서 증거 아티팩트를 빌드하므로 에이전트 답변은 실행 환경 밖으로 나가지 않습니다. |
| `rollback.md` | 롤백 런북입니다. |

워크플로는 이 폴더에 있으며 `.github/workflows/`에 있지 않으므로 과정 리포지토리에서 실행되지 않습니다. 사용하려면 자신의 리포지토리에 복사하세요 ([5단계](#step-5-copy-and-adapt-the-templates)).

## 파이프라인 한눈에 보기

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 게이트 | 위치 | 다음 경우 파이프라인을 중단 |
| --- | --- | --- |
| 단위 테스트 | `build-test`, `offline-checks` | 에이전트 테스트 하나라도 실패하거나 에이전트에 테스트가 없습니다. |
| `azd ai agent doctor --local-only` | `build-test` | 프로젝트 정의 또는 패키징 파일에 오류가 있습니다. Azure 로그인은 필요하지 않습니다. |
| 스모크 사례 | `deploy-staging`, `promote-production` | 배포된 버전이 응답하지 않거나 역할 범위를 벗어납니다. |
| 평가 통과율 | `live-eval` | 행의 80% 미만이 통과합니다. |
| 환경 승인 | `evaluation`, `production` | 필수 검토자가 승인하지 않았습니다. |
| 제공 버전 확인 | `promote-production` | 엔드포인트에서 방금 승격한 버전을 제공하지 않습니다. |

## 1단계: 컴퓨터에서 검사 실행

다음 `build-test` 작업에서 실행하는 검사를 실행하면 파이프라인 실패에 당황할 일이 없습니다.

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

그런 다음 오프라인 프로젝트 검사를 실행합니다. 로그인은 필요 없습니다. 자리 표시자 값이 Foundry 프로젝트를 대신합니다.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

명령은 검사 하나 이상이 통과하고 실패한 검사가 없으면 0, 검사 하나라도 실패하면 1, 모든 검사를 건너뛰면 2로 종료됩니다. `azd env new` 을 실행하면 새 환경이 기본 환경이 되므로, 완료한 후에는 `.azure/offline` 폴더를 삭제하고 `azd env select <your-environment>` 를 실행해 원래 환경으로 돌아가세요.

## 2단계: 스모크 사례 다시 실행

`smoke-cases.json` 은 과정의 스모크 워크플로에서 사용하는 파일과 형식이 같습니다. 각 사례는 에이전트의 Responses 엔드포인트에 프롬프트를 보내고 응답을 확인합니다.

| 어설션 | 의미 |
| --- | --- |
| `status` | HTTP 상태 코드가 일치해야 합니다. |
| `contains_any` | 단어 중 하나 이상이 포함되어야 합니다. |
| `contains_all` | 모든 단어가 포함되어야 합니다. |
| `contains_none` | 어떤 단어도 포함되면 안 됩니다. |

대소문자를 구분하지 않고 일치 여부를 확인하므로 에이전트가 표현을 바꾸어도 문제없습니다. `save_response_id_as` 및 `use_previous_response_id` 두 차례의 대화를 연결합니다. 이는 `threading-turn-2` 에서 에이전트가 앞서 한 말을 기억하는지 확인하는 방식입니다.

스모크 사례는 적고 비용이 낮게 유지하세요. 에이전트가 작동하고 범위 내에 있는지 확인하는 용도입니다. 품질은 평가에서 심사합니다.

파이프라인은 이 사례를 다음 `JFolberth/ai-smoketest` Action으로 실행합니다. 동일한 커밋에 고정된 같은 실행기 스크립트를 노트북에서도 실행할 수 있습니다. 먼저 에이전트를 배포하고 생성된 버전을 확인하세요.

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

해당 `show` 출력에는 ID가 포함되므로 필요한 필드만 읽으세요. `name`, `version` 및 `status`.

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

을 `--agent-version 1` 보고된 버전 `show` 으로 바꾸세요. 플래그를 생략하면 엔드포인트에서 제공하는 버전을 테스트합니다. 설정하려면 `FOUNDRY_PROJECT_ENDPOINT` 을 다음으로 설정하세요 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. 작업이 끝나면 `smoke-tests.py` 을 삭제하세요. 다운로드한 복사본이며 레슨의 일부가 아닙니다.

## 3단계: GitHub가 비밀 키 없이 Azure에 로그인하도록 설정

OpenID Connect (OIDC) 를 사용하면 워크플로가 수명이 짧은 GitHub 토큰을 Azure 토큰으로 교환할 수 있습니다. 비밀번호를 저장하지 않습니다. Azure는 다음을 명시하는 **페더레이션 자격 증명** 을 신뢰합니다. 이 리포지토리에서 지정된 주체를 사용해 발급한 토큰은 이 앱으로 작동할 수 있습니다. 다음 `azure/login` Action이 토큰을 교환합니다. `azd config set auth.useAzCliAuth true` 그런 다음 azd에서 해당 Azure CLI 세션을 재사용하도록 합니다.

ID를 만드는 방법은 두 가지입니다.

| | `azd pipeline config` | 수동 (포털 또는 `az`) |
| --- | --- | --- |
| 작업량 | 대화형 명령 한 번. | 단계가 더 많습니다. |
| 역할 | 기본적으로 Contributor 및 User Access Administrator를 부여합니다. `--principal-role` 에서 역할을 변경합니다. | Learn에 명시된 역할을 부여합니다. **Foundry User** 및 **Contributor** 를 Foundry 프로젝트에 부여합니다. |
| 페더레이션 자격 증명 | 브랜치 및 풀 리퀘스트 주체만 해당합니다. | 환경을 포함해 사용하는 주체마다 하나씩 만듭니다. |
| 변수 | 리포지토리 변수를 기록합니다. | 직접 기록합니다. |
| 적합한 경우 | 샌드박스 구독에서 학습할 때. | 공유 구독 및 프로덕션 구독. |

### 무엇을 `azd pipeline config` 수행하는가

`azd pipeline config` 는 대화형입니다. 따라서 `--no-prompt`로는 실행할 수 없으며, CI에서 azd가 자체적으로 프롬프트 없이 실행되도록 설정하더라도 마찬가지입니다. 테넌트를 변경하는 명령이므로 이 레슨에서는 <strong>실행하지</strong> 않았습니다. 아래 설명은 명령 도움말과 azd 1.40.2 소스 코드에서 가져왔습니다.

```bash
azd pipeline config
```

이 명령은 다음을 수행합니다.

1. 다음을 생성하거나 재사용합니다. (`--principal-id`, `--principal-name`)Microsoft Entra 앱 등록 및 서비스 주체.
2. 여기에 역할을 할당합니다. 기본값은 구독에 대한 Contributor 및 User Access Administrator이며, 배포 파이프라인에 필요한 것보다 훨씬 많은 권한입니다.
3. 발급자가 `https://token.actions.githubusercontent.com` 이고 대상이 `api://AzureADTokenExchange`인 페더레이션 자격 증명을 추가합니다. 주체는 `repo:<owner>/<repo>:pull_request`, 현재 브랜치, 그리고 `main`.
4. 리포지토리 **변수를 설정합니다**, (비밀이 아님): `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 및 `AZURE_CLIENT_ID`. 이 ID는 자격 증명이 아닙니다. 비밀은 다음 위치에서만 가져옵니다. `pipeline.secrets` 의 `azure.yaml`.
5. 기본 `.github/workflows/azure-dev.yml` 을 추가합니다 `id-token: write`리포지토리에 파일이 없는 경우. 이 파일은 버전이 고정되지 않고 최상위 수준의

그렇지 <strong>않으며</strong> GitHub 환경용 페더레이션 자격 증명을 만들지 않습니다. 이전 azd를 사용했고 Bicep 또는 Terraform 매개변수에 따옴표, 백슬래시 또는 줄 바꿈이 포함되어 있다면, 해당 값을 저장하는 방식이 릴리스에서 변경되었으므로 azd 1.40.2로 업그레이드한 뒤 다시 실행하세요 (릴리스 노트는 [출처](#sources)).

사용하지 마세요 `--auth-type client-credentials` 이 파이프라인에 사용하지 마세요. 장기간 유효한 비밀을 생성하는데, 이는 OIDC가 없애려는 바로 그 문제입니다.

### 환경 자격 증명 추가

다음을 선언하는 작업 `environment:` OIDC 주체를 가져옵니다 `repo:<owner>/<repo>:environment:<name>`. 템플릿의 세 환경에는 각각 별도의 페더레이션 자격 증명이 필요합니다:

| 작업 | 환경 | 주체 |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

다음 이름으로 저장하세요 `credential-production.json`, 그런 다음 각각 고유한 이름과 주체를 사용해 나머지 두 환경에도 반복하세요. 이 단계는 레슨에서 실행하지 않았습니다:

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

그런 다음 코드 배포를 위해 Learn에 나열된 역할을 ID에 부여하세요. **Foundry 사용자** 및 <strong>기여자</strong>, 대상 Foundry 프로젝트에 할당합니다. 구독이 아니라 프로젝트 범위에 할당하세요. 컨테이너를 배포하려면 Azure Container Registry 역할이 추가로 필요합니다. 프로덕션에는 별도의 Foundry 프로젝트를 사용하고, 가능하면 별도의 ID도 사용하세요.

## 4단계: 환경 및 변수 만들기

다음에서 환경을 만드세요 <strong>설정</strong> > <strong>환경</strong>:

| 환경 | 사용 위치 | 보호 |
| --- | --- | --- |
| `evaluation` | 풀 리퀘스트의 라이브 평가 | 필수 검토자. 같은 저장소의 풀 리퀘스트는 워크플로 파일을 수정할 수 있으므로, 이 승인을 통해 검토되지 않은 코드가 Azure에 접근하지 못하도록 합니다. |
| `staging` | 스테이징에 배포 | 배포 브랜치: `main` 만. |
| `production` | 프로덕션으로 승격 | 필수 검토자 (최대 6명), **자기 검토 방지**, 배포 브랜치: `main` 만. |

작업의 `environment:` 은 읽을 환경의 변수와 비밀을 결정하며, 환경 비밀은 승인 절차를 통과한 뒤에만 작업에 전달됩니다. 따라서 템플릿은 각 환경에서 Foundry 값을 읽습니다. 예외는 하나입니다 `AGENT_EVAL_ENABLED`: `live-eval` 작업의 `if:` 은 환경이 정해지기 전에 평가되므로 이 설정은 <strong>저장소</strong> 변수여야 합니다.

다음에 변수를 추가하세요 <strong>각</strong> 환경에 해당 환경의 값을 설정하세요. 다음을 사용하세요 `gh variable set` 또는 설정 페이지를 사용하세요:

| 이름 | 값 |
| --- | --- |
| `AZURE_CLIENT_ID` | 앱 등록의 애플리케이션 (클라이언트) ID. |
| `AZURE_TENANT_ID` | Entra 테넌트 ID. |
| `AZURE_SUBSCRIPTION_ID` | Foundry 프로젝트가 포함된 구독. |
| `AZURE_LOCATION` | 프로젝트의 지역. 예: `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 프로젝트의 Azure 리소스 ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 해당 프로젝트의 모델 배포 이름. 예: `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 에이전트가 검색하는 벡터 저장소. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

그런 다음 라이브 평가를 켜세요. 이 저장소 변수를 설정하기 전까지는 꺼져 있습니다:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 비밀인가요, 변수인가요?

| 값 | 저장 위치 | 이유 |
| --- | --- | --- |
| 클라이언트, 테넌트 및 구독 ID | 변수 (또는 조직에서 선호하는 경우 환경 비밀) | 이 값은 ID를 식별합니다. 자격 증명은 아닙니다. 로그인할 수 있는 대상을 결정하는 것은 페더레이션 자격 증명의 주체입니다. 템플릿은 다음을 읽으므로 `secrets.X || vars.X`, 둘 중 어느 쪽을 사용해도 됩니다. |
| Foundry 엔드포인트, 프로젝트 ID, 모델 이름 | 변수 | 구성입니다. |
| 암호, 키, 클라이언트 비밀 | 저장하지 않습니다. | OIDC를 사용하면 필요하지 않습니다. 추가하는 경우 환경 비밀로 저장하고 절대 출력하지 마세요. |

## 5단계: 템플릿 복사 및 조정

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

| 위치 | 내용 |
| --- | --- |
| `env:` 각 파일의 맨 위 | `AGENT_DIR`, `SERVICE` (서비스 이름은 `azure.yaml`), `SMOKE_CASES`에, 고정된 버전은 해당 위치에 지정합니다. |
| `paths:` 필터 | 필터는 읽을 수 없으므로 `env`, 실제 경로도 변경하세요. |
| `PASS_RATE`, `MAX_ROWS` | 게이트 임계값과 데이터 세트 크기 상한은 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 및 직접 만든 데이터 세트에 있습니다. |

템플릿의 모든 작업은 전체 커밋 SHA로 고정되어 있으며, 버전은 뒤에 주석으로 표시됩니다. 각 고정값을 직접 확인하세요. 이 명령은 태그가 가리키는 커밋을 출력합니다:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

의 경우 `actions/checkout` 에서 `v7.0.1` 다음을 출력합니다 `3d3c42e5aac5ba805825da76410c181273ba90b1`, 즉 템플릿에 있는 값입니다.

## 배포 워크플로 작동 방식

`deploy-hosted-agent.yml` 은 에이전트, 스모크 테스트 사례 또는 워크플로가 변경되는 푸시와 수동 실행 시 실행됩니다. 최상위 `main` 은 비어 있습니다. 각 작업은 필요한 권한만 요청하며, 두 배포 작업만 `permissions` 을 받습니다. `id-token: write`.

### 빌드 및 테스트

`build-test` 에는 Azure 접근 권한이 없습니다. 에이전트의 종속성을 설치하고 단위 테스트를 실행합니다 (또한 테스트가 하나도 없으면 실패합니다. 테스트가 없는 파이프라인은 아무것도 검증하지 못하기 때문입니다)를 검증하고 `smoke-cases.json` 을 사용해 `jq`을 실행한 다음 `azd ai agent doctor --local-only` 자리표시자 값으로 실행합니다.

### 스테이징에 배포

`deploy-staging` 에서 실행되며 `staging` 환경에서 한 번에 하나씩 실행됩니다 (`cancel-in-progress: false`. 따라서 새 실행은 배포 중간에 끼어들지 않고 대기합니다). OIDC로 로그인한 다음:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 새 러너에서 실행되므로 워크플로는 에이전트의 `azure.yaml` 에 필요한 모든 값을 설정합니다. 테넌트, 프로젝트 엔드포인트와 ID, 모델 배포, 벡터 저장소가 여기에 포함됩니다. 워크플로는 다음의 `show` 출력을 `$RUNNER_TEMP` 아래 파일에 기록하고 버전과 상태만 출력합니다. 상태는 반드시 `active`여야 합니다. 그런 다음 스모크 테스트 사례를 정확히 해당 버전에 대해 실행합니다.

배포 전에 워크플로는 `azure.yaml` 가 에이전트의 `.agentignore`에 나열되어 있는지 확인합니다. azd는 `azure.yaml` 를 제외하지 않으면 코드와 함께 패키징하며, 프로덕션 작업은 러너의 작업 디렉터리에서 `azure.yaml` 을 수정합니다. 제외하지 않으면 라우팅 변경으로 패키지가 바뀌어 새 버전이 생성됩니다.

### 프로덕션으로 승격

`promote-production` 은 검토자를 기다립니다. 검토자는 푸시 후 몇 시간 뒤에 승인할 수도 있으므로, 작업은 보호 장치부터 시작합니다. 즉 `main` 에 이 실행에서 빌드한 커밋보다 최신 커밋이 있으면 중단합니다. 대신 최신 실행을 승인하세요. 그다음:

1. **현재 프로덕션에서 제공 중인 버전 확인.** 새 러너에는 에이전트의 azd 상태가 없으므로, 작업은 Foundry REST API에 엔드포인트가 제공하는 버전을 묻습니다. 404는 첫 번째 릴리스임을 의미합니다.
2. **프로덕션을 해당 버전에 고정.** 버전 선택기를 지정하지 않으면 엔드포인트는 최신 버전을 따르며 `azd deploy` 은 다음 위치에 선택기를 적용합니다 `azure.yaml`. 따라서 작업은 현재 버전에 대한 100% 규칙을 `azure.yaml`에 기록한 다음 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 을 실행하고 결과를 `azd ai agent endpoint show "$SERVICE" -o json`로 확인합니다. 새 버전은 생성되지 않습니다.
3. **후보 버전 배포.** `azd deploy --no-prompt` 는 새 버전을 생성합니다. 프로덕션은 계속 고정된 버전을 제공합니다.
4. **후보 버전 스모크 테스트** 버전이 고정된 세션을 통해 테스트합니다. 고정 세션은 컴퓨팅이 실행되는 동안 후보 버전을 계속 사용합니다. 유휴 시간 제한 후 (기본값은 15분입니다) 엔드포인트의 버전을 사용해 다시 시작합니다.
5. **승격.** 후보 버전에 대한 100% 규칙을 기록하고 `endpoint update` 을 다시 실행합니다.
6. **확인.** 세션 없이 보낸 새 요청은 승격된 버전에서 응답해야 합니다. 응답에는 해당 버전이 다음 위치에 표시됩니다 `agent_reference.version`.
7. **클라이언트가 보는 방식으로 다시 스모크 테스트**, 버전 지정 없이 테스트합니다.
8. **실패 시 되돌리기.** 승격 이후 단계가 하나라도 실패하면 작업은 이전 버전을 다시 고정합니다. 후보 버전을 삭제하지는 않습니다. 자세한 내용은 다음을 참조하세요 [rollback.md](rollback.md).

세 가지 세부 사항이 중요하며, 이 레슨의 재실행에서도 각각 확인했습니다:

- 선택기는 리터럴입니다. azd는 다음을 확장하지 않습니다 `${VAR}` 안의 `agentEndpoint`이므로 작업은 러너 작업 디렉터리의 파일을 수정합니다. 수정 내용은 커밋되지 않습니다.
- 선택기는 100% 규칙 하나만 허용합니다. 두 규칙으로 나누는 방식은 HTTP 400 오류로 거부되었으므로 템플릿은 모든 트래픽을 하나의 버전으로 라우팅합니다.
- 첫 릴리스는 게이트로 보호할 수 없습니다. 고정할 대상이 없고 기본 선택기는 최신 버전을 제공합니다. 그래도 승인과 스테이징 스모크 테스트는 이를 보호합니다.

## 6단계: 평가를 기준으로 풀 리퀘스트 게이트 설정

`evaluate-agent.yml` 에는 두 개의 작업이 있습니다.

**`offline-checks`** 은 포크를 포함한 모든 풀 리퀘스트에서 실행됩니다. 에이전트 테스트를 실행하고 스모크 테스트 사례를 검증하며, 평가 정의에 에이전트 대상이 하나 이상이 아닌 정확히 하나 있고 평가자가 하나 이상 있는지 확인합니다. 또한 데이터 세트가 비어 있거나, 다음이 없는 행이 있거나 `query`개보다 많은 행이 있으면 실패합니다. 토큰을 사용하지 않습니다. `MAX_ROWS` 은 다음 조건이 모두 참일 때만 실행됩니다. 저장소 변수

**`live-eval`** 가 `AGENT_EVAL_ENABLED` 이고, 풀 리퀘스트가 같은 저장소에서 생성되었으며, 초안이 아니고, 작성자가 Dependabot이 아닌 경우입니다. 포크 및 Dependabot 풀 리퀘스트에는 비밀이나 OIDC 토큰이 제공되지 않으므로 해당 작업에 도달하지 않습니다. 작업은 다음을 수행합니다: `true`풀 리퀘스트의 코드를

1. 임시 에이전트로 배포합니다 <strong>이름은</strong> 이며, 러너의 `<agent>-pr<number>-<run id>`복사본에서 서비스에 새 이름을 지정합니다. 각 풀 리퀘스트는 자체 코드를 테스트하며 실제 에이전트에는 영향을 주지 않습니다. `azure.yaml`임시 에이전트의 스모크 테스트를 실행합니다. 비용이 적은 요청 다섯 번으로 평가에 심사 토큰을 사용하기 전에 배포가 제대로 작동하는지 확인합니다.
2. 실행마다 고유한 이름으로 평가를 등록하고 시작한 뒤 완료될 때까지 기다립니다:
3. 다음이 포함된

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 증거 **아티팩트를 만들고** 를 사용해 작업에 요약 표를 작성하며, 게이트가 실패하면 검사를 실패 처리합니다. `evals/evidence.jq`실패 또는 취소 시에도 항상 평가와 임시 에이전트를 삭제합니다:
5. 합격률 계산 방식

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 은 합격한 행의 수를 전체 행 수로 나눕니다. 실패, 오류, 건너뛴 행은 모두 실행 결과에 불리하게 반영되므로, 행 하나가 망가지면 오답 하나와 동일한 영향을 줍니다.

`--fail-on "pass-rate=0.8"` 의 정의는 내장된

평가자를 사용하며, 각 답변을 1~5점으로 평가합니다. 점수가 평가자의 임계값 이상이면 해당 행은 합격합니다. 임계값은 따로 설정하지 않으면 3입니다 `evals/azure.eval.yaml` . 재실행 결과, 평가자별 임계값이 적용됨을 확인했습니다. 심사 모델은 다음에서 가져오므로 `builtin.relevance` , 다른 배포는 필요하지 않습니다. `initializationParameters.threshold`재실행 중 두 가지 세부 사항에 시간이 들었습니다: `MODEL_DEPLOYMENT`응답을 다음에 매핑

기본 매핑은

- **을 보내므로 에이전트가 호스팅된 MCP 도구를 호출한 행에서 오류가 발생합니다. 오류가 난 행은 합격률에 불리하게 반영됩니다. `{{sample.output_text}}`.** 첫 실행에는 ID가 아니라 평가 이름 사용 `sample.output_items`에는 다음이 필요합니다
- **및.** `azd ai eval run start` . 새 러너의 `--eval <name>` 는 항상 새 평가 그룹을 만들므로 각 실행마다 고유한 이름을 사용하고 그룹을 삭제합니다. `--path`종료 코드 `create` Learn에 따르면 품질 기준 미달과 운영상 실패 모두 명령이 종료 코드 1을 반환합니다. 재실행에서는 azd 1.40.2와

### 1.0.0-beta.2를 사용했을 때 품질 기준 미달은 다음 코드로

종료했고 `azure.ai.evaluations` 운영 오류는 다음 코드로 종료했습니다. 워크플로는 0이 아닌 종료 코드를 모두 실패로 처리하므로 이 차이에 의존하지 않습니다. 직접 작성하는 스크립트도 동일하게 처리해야 합니다. **2** 증거에 포함되는 내용 **1** 는

### 에

원시 내보내기에는 에이전트의 전체 답변, 보고서 링크, 사용자 이름이 포함되므로 워크플로에서 이를 업로드하지 않습니다. `evals/evidence.jq` 허용 목록에 있는 항목만 복사합니다. 게이트 설정, 실행 상태와 횟수, 토큰 사용량, 각 행의 쿼리, 에이전트 버전, 평가자, 점수, 임계값, 레이블, 그리고 300자로 잘라낸 판정 이유입니다. 이유에 답변의 몇 단어가 인용될 수 있으므로 이 아티팩트는 민감한 정보로 취급하세요. 14일 동안 보관됩니다. 정리 단계에서 원시 파일이 삭제됩니다.

### 게이트 직접 실행

CI를 신뢰하기 전에 배포된 에이전트에서 게이트를 실행하세요. `evals/azure.eval.yaml` 대상을 지정합니다 `dev-onboarding`.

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

다음에서 `<run-id>` 출력의 `run start` 가져옵니다. 게이트의 종료 코드를 `--arg gate_exit`. `export.json` 전체 답변과 보고서 링크가 포함되어 있으므로 Git에서 제외됩니다. 작업을 마치면 삭제하세요. PowerShell에서는 `"$FOUNDRY_PROJECT_ENDPOINT"` 로 바꾸고 `$env:FOUNDRY_PROJECT_ENDPOINT` 를 사용하세요. `cd lesson-13-agent-cicd\evals`.

### 대안 (베타)

Learn에는 다음도 설명되어 있습니다. `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)은 에이전트 ID를 `name:version`로 받습니다. 이는 <strong>베타</strong>, 태그가 이동 가능하며, 이 강의에서는 실행해 보지 않았습니다. 사용하려면 여기의 다른 모든 액션과 마찬가지로 검토한 커밋에 고정하세요.

### Evals API 참고 사항

OpenAI Python SDK는 OpenAI 플랫폼의 Evals API가 더 이상 사용되지 않으며 2026년 11월 30일에 종료된다는 알림을 출력합니다. 이 강의의 평가 실행은 2026년 12월 10일에도 성공했고, 그날 확인한 Learn 페이지의 `azd ai eval` 및 GitHub Action에는 지원 중단에 대한 언급이 없습니다. 이 강의에서는 `azd ai eval`을 사용합니다. 이는 Learn에서 파이프라인용으로 안내하는 경로입니다. 이를 바탕으로 작업을 구축하기 전에 [소스](#sources) 의 Learn 페이지를 다시 확인하고 변경 사항에 유의하세요.

## 브랜치 보호

의 `main` 에서 <strong>설정</strong> > <strong>브랜치</strong> (또는 규칙 집합에서):

- 병합 전에 풀 리퀘스트를 요구하고, Code Owners의 승인을 요구하도록 설정하세요. 다음 항목을 추가하여 `CODEOWNERS` 에 `.github/workflows/` 을 지정하면 워크플로 변경을 파이프라인 담당자가 검토해야 합니다.
- 상태 확인을 필수로 설정하세요 **오프라인 검사** 및 **풀 리퀘스트의 에이전트 평가**.
- 병합 전에 브랜치를 최신 상태로 유지하도록 요구하세요.
- 강제 푸시와 삭제를 차단하세요.

필수 작업이 <strong>건너뛰면</strong> 으로 표시되며 `Success` 병합을 차단하지 않습니다. 따라서 포크 풀 리퀘스트, 초안 풀 리퀘스트, 설정되지 않은 `AGENT_EVAL_ENABLED` 이 실시간 게이트를 통과합니다. 포크 기여의 경우 변경 사항을 검토한 다음 브랜치를 저장소에 푸시하여 동일한 저장소에서 풀 리퀘스트를 생성하고 게이트를 실행하세요. 누락된 `AGENT_EVAL_ENABLED` 은 통과가 아니라 꺼진 게이트로 취급하세요.

## 비용 제어

| 수단 | 템플릿에서의 사용 방식 |
| --- | --- |
| 경로 필터 | 두 워크플로 모두 에이전트, 평가, 스모크 테스트 사례 또는 워크플로 파일이 변경될 때만 실행됩니다. |
| 동시성 | 평가에서는 같은 풀 리퀘스트의 이전 실행을 취소합니다. 배포 작업은 대기열에 들어가므로 배포가 중간에 끊기지 않습니다. |
| 건너뛰기 규칙 | 초안 풀 리퀘스트, 포크 풀 리퀘스트, Dependabot 풀 리퀘스트는 실시간 작업을 시작하지 않습니다. |
| 스위치 | 실시간 작업은 다음이 `AGENT_EVAL_ENABLED` 되기 전까지 비활성 상태입니다 `true`. |
| 행 수 제한 | `MAX_ROWS` (25) 토큰을 사용하기 전에 오프라인 작업을 실패 처리합니다. |
| 소규모 데이터 세트 | 5개 행으로 평가했을 때 판정 토큰은 약 1만~1만 2천 개 사용되었고 50~75초가 걸렸습니다. |

판정 호출은 배포의 분당 토큰 할당량에 포함되므로, 두 개의 풀 리퀘스트가 동시에 평가를 수행하면 소규모 배포에서 HTTP 429가 발생할 수 있습니다. 그런 경우 CI에는 별도의 배포를 사용하세요. 정리 단계 전에 실행기가 중단되면 임시 에이전트와 평가가 남습니다. 가끔 남은 항목을 정리하세요. 에이전트 이름은 `<agent>-pr<number>-<run id>`이고, 평가 이름은 `pr<number>-<run id>-<attempt>`입니다. 평가를 삭제해도 읽어 온 데이터 세트는 삭제되지 않습니다. 이 강의의 명령을 다시 실행한 뒤에도 `eval-data-<timestamp>` 와 일치하는 `evals/dataset.jsonl` 라는 이름의 데이터 세트가 프로젝트에 남아 있었으므로 이 데이터 세트도 정리하세요 (자세한 내용은 [정리](#clean-up))를 참조하세요. 풀 리퀘스트 게이트를 일정에 따라 다시 실행하지 마세요. 프로덕션의 지속적 평가는 [강의 12](../lesson-12-production-monitoring/README.md).

## 롤백

`rollback.md` 은 런북입니다. 요약하면 롤백은 재배포가 아니라 라우팅 변경입니다. 다음을 사용해 엔드포인트를 마지막으로 정상 작동한 버전에 고정한 다음 `azd ai agent endpoint update`어떤 버전이 응답하는지 확인하세요. 서둘러 문제가 있는 버전을 삭제하지 마세요. Learn에는 삭제가 롤백이 아니라고 명시되어 있습니다.

## 파이프라인 강화

| 실행 방법 | 이유 |
| --- | --- |
| 모든 액션을 전체 커밋 SHA로 고정하고, 뒤에 주석으로 버전을 표시합니다 | 태그는 바뀔 수 있습니다. 손상된 태그는 사용자의 권한으로 파이프라인에서 실행됩니다. |
| Dependabot이 고정 값을 업데이트하도록 하세요 | 아래 스니펫을 참조하세요. SHA와 주석을 함께 업데이트합니다. |
| 액션에 전체 길이의 커밋 SHA를 요구하는 저장소 정책을 활성화하세요 | 그러면 검토에만 의존하지 않고 플랫폼이 고정되지 않은 액션을 거부합니다. |
| `permissions: {}` 맨 위에 설정하고, 작업마다 설정합니다 | 작업은 요청하지 않은 권한을 받지 않습니다. `id-token: write` 은 Azure에 로그인하는 작업에만 나타납니다. |
| `persist-credentials: false` 체크아웃 시 | 작업의 토큰이 체크아웃된 저장소에 남지 않습니다. |
| 절대로 사용하지 마세요 `pull_request_target` 풀 리퀘스트의 코드와 함께 | 이 코드는 비밀 정보가 있는 상태에서 실행됩니다. 이 템플릿에서는 `pull_request`. |
| 절대로 넣지 마세요 `${{ github.event.* }}` 텍스트를 `run:` | 신뢰할 수 없는 제목과 브랜치 이름은 셸 코드가 될 수 있습니다. 이를 `env:`. |
| 출력하지 마세요 `azd env get-values` 또는 원시 `azd ai agent show` 출력 | 에는 ID와 엔드포인트가 포함됩니다. 필요한 두 필드만 출력하세요. |
| 단계의 `env:` 숨길 수 없는 블록에서 ID를 제외하세요 | GitHub는 단계의 `env:` 값을 로그 맨 위에 출력하므로, 템플릿은 실행 ID를 `$RUNNER_TEMP`. |
| 에 저장된 파일을 통해 전달합니다 `.github/workflows/` 변경 사항을 Code Owners가 검토하도록 하세요 | 동일한 저장소의 풀 리퀘스트는 Azure 액세스 권한이 부여된 워크플로를 수정할 수 있습니다. 환경 `evaluation` 의 승인은 두 번째 제어 장치입니다. |

Dependabot은 `.github/workflows/`아래의 워크플로만 읽으므로 템플릿을 먼저 복사하세요. 다음 이름으로 저장합니다 `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## 문제 해결

| 증상 | 원인 | 해결 방법 |
| --- | --- | --- |
| `azure/login` 에서 실패하고 `AADSTS70021`일치하는 페더레이션 ID 레코드가 없습니다 | 작업의 OIDC 주체에 페더레이션 자격 증명이 없습니다. 다음을 사용하는 작업은 `environment:` 환경 주체를 사용하며, `azd pipeline config` 은 이러한 항목을 만들지 않습니다. | 다음에 대한 자격 증명을 추가하세요 `repo:<owner>/<repo>:environment:<name>` ([3단계](#add-the-environment-credentials)). |
| `azure/login` 에서 ID 토큰을 가져올 수 없습니다 | 작업에 다음 권한이 없습니다 `id-token: write`. | 해당 작업에만 권한을 추가하세요. |
| `azd deploy` 또는 `azd ai agent delete` 권한 부여 오류로 실패합니다 (일반적으로 HTTP 403) | ID에 프로젝트의 Foundry User 또는 Contributor 역할이 없습니다. | 프로젝트 범위에서 두 역할을 모두 할당하세요. |
| `azd ai agent show` 새 azd 환경에서 실패합니다 | `show` 에서 읽는 값은 `azd deploy` azd 환경에 기록되며, 새 실행기에는 아직 해당 값이 없습니다. | 다음을 실행하세요 `show` 이후 `azd deploy` 동일한 작업에서 실행하세요. `azd ai agent endpoint show` 은 새 환경에서 작동합니다. |
| `azd ai agent doctor` (없이 `--local-only`) 에서 실패합니다 **호스팅된 에이전트가 활성 상태입니다** | 아직 해당 프로젝트에 에이전트가 배포되지 않았습니다. | 다음을 실행하세요 `azd deploy`. 파이프라인은 배포 전에만 `--local-only` 을 사용합니다. |
| “최신 커밋이 도착하면 중지” | 이전 실행을 승인했거나 다시 실행했습니다. | 최신 실행을 승인하세요. 롤백은 다시 실행하는 것이 아니라 다시 고정하는 것입니다 ([rollback.md](rollback.md)). |
| 스모크 테스트 사례가 다음에서 실패합니다 `contains_any` | 실제 회귀이거나 표현이 달라졌습니다. | 작업 로그에서 응답을 확인하고, 노트북에서 동일한 사례를 실행하세요 ([2단계](#step-2-replay-the-smoke-cases)), 그런 다음 지침을 수정하거나 일치하는 표현의 범위를 넓히세요. |
| 평가에 `errored` 행이 있습니다 | 기본 응답 매핑은 도구 호출 행에서 오류가 발생합니다. | 다음을 매핑하세요 `response` 을 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 이 실패합니다 | 첫 실행에는 평가 이름과 `--path`. | 이 필요합니다. 워크플로처럼 이름을 전달하세요. |
| 게이트 단계가 종료 코드 2로 끝납니다 | 품질 기준 위반입니다 (자세한 내용은 [종료 코드](#exit-codes)). | 를 참조하세요. 작업 요약 표를 확인한 다음 에이전트 또는 임계값을 수정하세요. |
| `azd ai eval` 확장 상태를 읽을 수 없다는 경고가 표시됩니다 | `delete` azd 프로젝트 외부에서 실행되었습니다. 이 경고는 무해합니다. | 무시하세요. 평가가 삭제되었는지 확인하세요. |
| 평가에서 HTTP 429가 발생합니다 | 판정 배포의 할당량이 소진되었습니다. | 기다렸다가 다시 실행하거나, 할당량을 늘리거나, CI에 별도의 배포를 사용하세요. |
| “테스트 없음/test_*.py” 오류 | 에이전트에 단위 테스트가 없습니다. | 테스트를 추가하세요. 테스트가 없는 파이프라인은 아무것도 게이트하지 않습니다. |
| 이름이 다음과 같은 에이전트가 남아 있습니다 `<agent>-pr<number>-<run id>` | 정리 단계가 실행되지 않았습니다. | Foundry 포털에서 삭제하세요. |

## 정리

연습을 위해 실제 파이프라인을 구축했다면 생성한 항목을 삭제하세요:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

첫 번째 명령은 다음이 설명하는 `dev-onboarding` 서비스의 에이전트를 `azure.yaml` 삭제하며 모든 버전도 함께 삭제합니다. 에이전트 폴더에서 실행하세요. azd는 서비스 이름을 `azure.yaml`에서 조회하므로, 에이전트 이름이 서비스 이름과 다르면 거부됩니다. 하나의 버전을 삭제하려면 `--version <number>` 를 추가하세요. `azd ai eval delete` 는 평가와 그 실행 기록을 삭제하지만, 읽어 온 데이터 세트는 삭제하지 않습니다. 다음 이름의 데이터 세트는 `eval-data-<timestamp>` 행이 사용자의 `evals/dataset.jsonl` 와 일치할 때 프로젝트에 남아 있으므로, 목록을 확인하고 해당 데이터 세트도 삭제하세요. 데이터 세트 명령은 별도의 베타 `azure.ai.dataset` 확장에 포함되며, [강의 9](../lesson-9-agent-optimizer/README.md#clean-up) 에서는 설치 방법과 명령, 접두사를 기준으로 삭제하기 전에 데이터 세트의 행을 확인해야 하는 이유를 설명합니다. 그런 다음 <strong>설정</strong> > <strong>환경</strong> 에서 환경을 삭제하고 `AGENT_EVAL_ENABLED` 변수를 제거한 다음 복사한 워크플로를 삭제하세요. 앱 등록을 삭제하면 페더레이션 자격 증명도 제거됩니다.

## 검증 내용

2026년 12월 10일, azd 1.40.2, `azure.ai.agents` 1.3.1 및 `azure.ai.evaluations` 1.0.0-beta.2로 확인했습니다 (<strong>베타</strong>).

**실시간 실행** 임시 Microsoft Foundry 프로젝트에서 개발자 ID로 워크플로 명령을 직접 실행하여 다음을 확인했습니다:

- 강의 4의 `azure.yaml` 를 임시 폴더에 적용하고 `azd ai agent init --template`를 실행한 다음, `azd deploy --no-prompt`.
- 5개의 스모크 테스트 사례가 (5개 중 5개 통과했습니다), [2단계](#step-2-replay-the-smoke-cases) 의 실행기 스크립트와 [`rollback.md`](rollback.md)의 일반 요청을 bash와 PowerShell에서 각각 실행했습니다.
- 엔드포인트를 한 버전에 고정하고, 새 버전을 배포한 다음 승격하고, `agent_reference.version`을 통해 제공 중인 버전을 확인하고, 롤백한 뒤 `azd ai agent delete --version`.
- 를 수행했습니다. `.agentignore` 변경: 강의 4의 자체 `.agentignore`, `azd package` 는 `azure.yaml` 코드 패키지에 포함합니다. 여기서 `azure.yaml` 를 제외한 상태로 버전 선택기를 변경하고 다시 실행했을 때 `azd deploy --no-prompt` 새 버전이 생성되지 않았습니다.
- 평가 게이트: `create`, `run start`, `run show --wait --fail-on`, `run output export`와 `delete`를 확인했습니다. 증거 필터, 평가자별 임계값, 종료 코드도 포함됩니다.
- 정리 기능을 포함한 풀 리퀘스트별 임시 에이전트 흐름.
- `azd ai agent doctor --local-only` (7개 통과, 0개 실패, 8개 건너뜀).

**오프라인에서 확인함:** `tests/test_agent_cicd.py` 두 워크플로를 모두 파싱하고, 고정된 버전, 권한, 트리거, 스모크 테스트, 평가 파일, 증거 필터, 그리고 이 README의 명령과 플래그를 확인합니다. `actionlint` ShellCheck 1.7.12는 두 템플릿 모두에서 문제를 보고하지 않았습니다.

**실행하지 않음:**

- GitHub 호스팅 워크플로 실행은 테스트하지 않았으므로, 환경 승인, 러너에서의 OIDC 로그인, 작업이 승인을 기다리는 동안의 동시성 동작, 아티팩트 업로드는 검증되지 않았습니다.
- `azd pipeline config` 및 `az ad app federated-credential create`. 설명은 도움말 텍스트와 azd 소스에서 가져왔습니다.
- 해당 `microsoft/ai-agent-evals` 작업.
- 필요한 Azure 역할의 최소 집합입니다. 재실행에는 개발자 ID를 사용했습니다.
- 에이전트를 삭제하면 Entra 에이전트 ID도 제거되는지 여부입니다.
- 스테이징 프로젝트와 프로덕션 프로젝트를 별도로 사용하는 것입니다. 재실행에는 두 단계 모두에 하나의 프로젝트를 사용했습니다.

## 출처

- [CI 설정/Azure Developer CLI를 사용한 호스트 에이전트용 CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (미리 보기)
- [CI 설정/호스트 에이전트용 CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action에서 평가를 실행하는 방법](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (미리 보기)
- [azd CLI로 에이전트 평가 실행](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (미리 보기)
- [Microsoft Foundry 평가 확장 개요](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI로 호스트 에이전트를 프로덕션으로 승격](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [호스트 에이전트 관리](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry의 에이전트 개발 수명 주기](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service의 호스트 에이전트](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [모델 사용 중단 일정](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect를 사용하여 GitHub Actions에서 Azure에 인증](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI를 위한 Azure Developer CLI 지원 살펴보기/CD 파이프라인](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 릴리스 정보](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect를 통한 보안 강화 정보](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [배포 환경 관리](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [보안 사용 참고 자료](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot으로 액션을 최신 상태로 유지](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [작업 실행을 제어하는 조건 사용](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 및 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 다음 단계

- 릴리스 후 에이전트 모니터링: [강의 12: 프로덕션 모니터링](../lesson-12-production-monitoring/README.md).
- 다음 릴리스 전에 추적 데이터를 바탕으로 에이전트를 개선하세요: [강의 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- 에이전트에 예약된 작업 실행: [강의 10: 루틴](../lesson-10-routines/README.md).
- 에이전트에 메모리와 기술 추가: [강의 14: 메모리와 기술](../lesson-14-memory-and-skills/README.md).
- 배포 자체 다시 살펴보기: [강의 4](../lesson-4-agentdeployment/README.md) 및 [강의 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->