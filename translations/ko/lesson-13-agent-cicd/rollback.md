# 호스팅 에이전트 롤백

호스팅 에이전트 버전은 변경할 수 없고 버전 번호도 재사용되지 않습니다. 따라서 롤백은 **라우팅 변경**: 입니다. 에이전트의 엔드포인트가 마지막으로 정상 작동한 버전을 가리키도록 변경합니다. 다시 빌드하거나 재배포하지 않으며, 문제가 있는 버전은 진단을 위해 그대로 유지됩니다.

> **상태:** 2026년 12월 10일에 azd 1.40.2와 `azure.ai.agents` 확장 프로그램 1.3.1을 사용해 확인했습니다. 호스팅 에이전트 CI/CD 관련 Learn 안내의 일부는 **(미리 보기)**, 상태이므로 명령과 출력이 변경될 수 있습니다. 이 런북은 [레슨 13](README.md).

## 시작하기 전에

세 가지가 필요합니다:

- 서비스의 **에이전트 이름** (서비스의 `name` 에 있는 `azure.yaml`) 그리고 **서비스 이름** (아래의 키 `services:`)입니다. 레슨에서는 두 이름 모두 `dev-onboarding` 로 되어 있습니다. 명령은 `azd ai agent` 서비스 이름을 사용합니다. 에이전트 이름이 서비스 이름과 다르면 azd는 `no azure.ai.agent service named '<agent-name>' found in azure.yaml` 와 함께 중단됩니다. 아래 요청 URL에는 에이전트 이름을 사용합니다.
- 마지막으로 정상 작동한 **버전 번호**. 실패한 실행의 작업 요약에 다음과 같이 표시됩니다: `Previous version`Foundry 포털에서도 확인할 수 있습니다.
- 수정할 스테이지의 azd 환경. 이 환경은 `azd env new` 을 사용해 만들거나 `azd env select <environment>`로 선택해야 하며, 프로젝트에 로그인한 자격 증명도 필요합니다.

## 1. 엔드포인트를 정상 버전에 고정하기

버전 선택기를 지정하지 않으면 엔드포인트는 최신 버전을 제공합니다. 서비스 설정에 선택기를 추가합니다: `azure.yaml`입니다. 리터럴 버전 번호 하나와 단일 규칙을 사용하고 트래픽의 100%를 지정합니다. azd는 이 블록 안의 `${VAR}` 참조를 확장하지 않습니다.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

적용합니다. 이렇게 해도 새 버전은 생성되지 않습니다:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

파이프라인의 **이전 버전으로 되돌리기** 단계는 승격 후 단계가 실패할 때 동일한 작업을 자동으로 수행하고 경고를 표시합니다. 이 단계는 이전 버전만 복원하며 후보 버전을 삭제하지 않습니다.

## 2. 엔드포인트가 제공하는 버전 확인하기

선택기를 다시 읽어 확인합니다. 출력에는 정상 버전에 대한 규칙 하나가 트래픽 100%로 표시되어야 합니다:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

그런 다음 실제 요청을 보내 확인합니다. 세션 없이 <strong>요청을</strong> 보내세요. 컴퓨팅이 실행되는 동안 특정 버전에 고정된 세션은 계속 그 버전을 사용하기 때문입니다. 응답의 `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

에서 응답한 버전을 확인할 수 있습니다. 마지막으로 파이프라인과 동일한 방식으로 스모크 테스트 사례를 다시 실행합니다 ([레슨 2단계](README.md#step-2-replay-the-smoke-cases))에 나오는 테스트입니다. 이 테스트는 버전을 지정하지 않으므로 클라이언트가 사용하는 경로를 검증합니다.

## 3. 문제가 있는 버전을 계속 사용하는 대상 파악하기

- **새 요청은** 엔드포인트를 따르므로 업데이트가 성공하는 즉시 정상 버전으로 전달됩니다.
- **버전에 고정된 세션은** 해당 버전에서 계속 실행됩니다. 유휴 시간 제한이 지나면 (기본값은 15분) 그러한 세션은 엔드포인트의 버전에서 다시 시작됩니다.

## 4. 문제를 완전히 해결하기

다시 고정하는 것은 임시 조치입니다. 원인을 파악한 후에는 파이프라인을 통해 수정 사항을 배포하세요:

1. 의 변경 사항을 되돌리거나 수정합니다 `main`. 그러면 파이프라인이 <strong>새</strong> 버전을 배포하고, 현재 운영 중인 버전에 프로덕션을 고정한 다음, 후보 버전을 스모크 테스트하고 승인 후 승격합니다.
2. 이전 커밋의 워크플로 실행을 다시 실행하지 마세요. 첫 단계는 `main` 에 더 최신 커밋이 있으면 의도적으로 중단되므로 오래된 실행이 최신 릴리스를 덮어쓰는 일은 없습니다.
3. 릴리스 기록에 버전 번호와 이유를 기록합니다 (풀 리퀘스트 또는 이슈에)를 남기세요. 수동으로 다시 고정한 내용은 git에 저장되지 않습니다. 파이프라인은 러너의 작업 복사본에서만 `azure.yaml` 을 수정하기 때문입니다.

## 문제가 있는 버전은 정리 목적으로만 삭제하기

버전을 삭제해도 엔드포인트가 제공하는 버전은 바뀌지 않으므로 이는 롤백이 아닙니다. 엔드포인트가 안전하게 고정되고 해당 버전이 더 이상 필요하지 않게 되면 그 버전만 삭제합니다:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

없이 `--version`명령을 실행하면 에이전트 전체와 모든 버전이 삭제됩니다. `--force` 는 활성 세션을 종료하며, `--no-prompt`.

## 와 함께 실행할 때 동의를 표시하는 데 필요합니다.

| 증상 | 가능한 원인 | 조치 |
| --- | --- | --- |
| `endpoint update` 에서 변경 확인을 요청함 | azd가 호환성이 깨지는 변경에 대한 동의를 요청합니다. `--force` 는 확인 절차를 건너뜁니다. | 메시지를 확인한 다음, 의도한 변경인 경우 `--force` 를 전달하세요. |
| `endpoint show` 에 여전히 문제가 있는 버전이 표시됨 | azd가 읽은 `azure.yaml` 에 규칙이 저장되지 않았습니다. | 에이전트 폴더에서 작업 중인지, 서비스 이름이 일치하는지 확인한 다음 다시 업데이트하세요. |
| 요청이 여전히 문제가 있는 버전에서 응답함 | 호출자가 해당 버전에 고정된 세션을 사용하고 있습니다. | 새 세션을 시작하거나 유휴 시간 제한이 지날 때까지 기다리세요. |
| `azd ai agent show` 가 실패함 | 는 azd 환경에 값을 기록하는 `azd deploy` 에서 값을 읽는데, 이 환경에는 아직 값이 없습니다. | 를 사용하세요 `azd ai agent endpoint show`. 새 환경에서도 작동합니다. |
| 파이프라인이 버전을 복원하지 않음 | 승격 전에 실패했으므로 프로덕션 버전은 변경되지 않았습니다. | 할 일은 없습니다. 확인을 위해 엔드포인트를 확인하세요. |

## 관련 항목

- [레슨 13: CI/CD로 에이전트 배포하기](README.md)
- [호스팅 에이전트 관리](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Azure Developer CLI를 사용해 호스팅 에이전트를 프로덕션으로 승격하기](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->