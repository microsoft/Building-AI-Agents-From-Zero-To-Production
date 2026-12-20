# 호스팅 에이전트 롤백

호스팅 에이전트 버전은 변경할 수 없고 버전 번호는 재사용되지 않습니다. 따라서 롤백은 **라우팅 변경입니다**: 에이전트의 엔드포인트가 마지막으로 정상 작동한 버전을 가리키도록 합니다. 아무것도 다시 빌드하거나 재배포하지 않으며, 문제가 있는 버전은 진단을 위해 계속 사용할 수 있습니다.

> **상태:** 2026년 12월 10일에 azd 1.40.2 및 `azure.ai.agents` 확장 프로그램 1.3.1을 기준으로 확인했습니다. 호스팅 에이전트 CI/CD에 관한 Learn 지침 중 일부는 **(미리 보기)**, 상태이므로 명령과 출력이 변경될 수 있습니다. 이 런북은 [강의 13](README.md).

## 시작하기 전에

다음 세 가지가 필요합니다.

- 서비스의 **에이전트 이름** (서비스의 `name` 이 정의된 `azure.yaml`) 및 **서비스 이름** (아래에 있는 키인 `services:`). 강의에서는 두 이름 모두 `dev-onboarding` 같은 값입니다. 명령은 `azd ai agent` 서비스 이름을 사용합니다. 에이전트 이름이 서비스 이름과 다르면 azd는 `no azure.ai.agent service named '<agent-name>' found in azure.yaml` 오류를 표시하며 중지됩니다. 아래 요청 URL에는 에이전트 이름을 사용합니다.
- 마지막으로 **정상 작동한 버전 번호**. 실패한 실행의 작업 요약에 해당 번호가 `Previous version`로 표시됩니다. Foundry 포털에서도 확인할 수 있습니다.
- 수정하려는 단계의 azd 환경. 이 환경은 `azd env new` 을 사용해 만들거나 `azd env select <environment>`로 선택해야 하며, 프로젝트에 로그인할 수 있는 자격 증명도 필요합니다.

## 1. 엔드포인트를 정상 버전에 고정하기

버전 선택기가 지정되지 않으면 엔드포인트는 최신 버전을 제공합니다. 서비스에 선택기를 추가합니다. `azure.yaml`. 버전 번호는 실제 값으로 지정하고, 규칙은 하나만 두며, 트래픽의 100%를 해당 버전으로 보냅니다. azd는 이 블록 안의 `${VAR}` 참조를 확장하지 않습니다.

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

적용합니다. 새 버전은 생성되지 않습니다:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

파이프라인의 **이전 버전 복원** 단계는 승격 후 단계가 실패할 때 같은 작업을 자동으로 수행하고 경고를 보고합니다. 이 단계는 이전 버전만 복원하며 후보 버전은 삭제하지 않습니다.

## 2. 엔드포인트가 제공하는 버전 확인하기

선택기 설정을 다시 확인합니다. 출력에 정상 버전에 대한 규칙 하나가 표시되고 트래픽의 100%가 해당 버전으로 지정되어야 합니다:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

그런 다음 실제 요청으로 확인합니다. 세션 없이 한 번 <strong>전송합니다</strong> . 버전에 고정된 세션은 컴퓨팅이 실행되는 동안 해당 버전을 계속 사용하기 때문입니다. 응답에서 요청에 응답한 버전을 확인할 수 있습니다: `agent_reference.version`:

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

마지막으로 파이프라인과 같은 방식으로 스모크 테스트 사례를 다시 실행합니다 ([강의 2단계](README.md#step-2-replay-the-smoke-cases)). 이 테스트는 버전을 지정하지 않으므로 클라이언트가 사용하는 경로를 테스트합니다.

## 3. 아직 문제가 있는 버전을 사용하는 대상 파악하기

- **새 요청은** 엔드포인트를 따르므로 업데이트가 성공하면 정상 버전으로 전달됩니다.
- **버전에 고정된 세션은** 해당 버전에서 계속 실행됩니다. 유휴 시간 제한이 지나면 (기본값은 15분) 해당 세션은 엔드포인트의 버전을 사용해 다시 시작됩니다.

## 4. 문제를 완전히 해결하기

버전을 다시 고정하는 것은 임시 조치입니다. 원인을 파악한 후 파이프라인을 통해 수정 사항을 배포합니다:

1. 변경 사항을 되돌리거나 수정합니다: `main`에서. 그러면 파이프라인이 <strong>새</strong> 버전을 배포하고, 현재 활성 버전을 프로덕션에 고정한 다음, 후보 버전을 스모크 테스트하고 승인 후 승격합니다.
2. 이전 커밋의 워크플로 실행을 다시 실행하지 마세요. 첫 단계에서 `main` 최신 커밋이 있는지 확인하고, 최신 커밋이 있으면 의도적으로 중지하므로 오래된 실행이 최신 릴리스를 덮어쓸 수 없습니다.
3. 버전 번호와 사유를 릴리스 기록에 남깁니다 (풀 리퀘스트나 이슈에). 수동으로 버전을 다시 고정한 사항은 Git에 저장되지 않습니다. 파이프라인이 `azure.yaml` 러너의 복사본에서만 수정하기 때문입니다.

## 문제가 있는 버전은 정리 목적으로만 삭제하기

버전을 삭제해도 엔드포인트가 제공하는 버전은 바뀌지 않으므로 삭제는 롤백이 아닙니다. 엔드포인트가 안전하게 고정되고 해당 버전이 더 이상 필요하지 않을 때 그 버전만 삭제합니다:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

다음 옵션 없이 `--version`명령을 실행하면 에이전트와 모든 버전이 삭제됩니다. `--force` 활성 세션을 종료하며, `--no-prompt`.

## 경로가 전환되지 않는 경우

| 증상 | 가능한 원인 | 조치 |
| --- | --- | --- |
| `endpoint update` 변경 확인을 요청함 | azd가 호환성이 손상되는 변경에 대한 동의를 요청합니다. `--force` 확인 절차를 건너뜁니다. | 메시지를 확인한 다음 `--force` 의도한 변경인 경우에 전달합니다. |
| `endpoint show` 문제가 있는 버전이 계속 표시됨 | 규칙이 azd가 읽은 `azure.yaml` 에 저장되지 않았습니다. | 에이전트 폴더에 있는지, 서비스 이름이 일치하는지 확인한 다음 다시 업데이트합니다. |
| 요청이 여전히 문제가 있는 버전에서 처리됨 | 호출자가 해당 버전에 고정된 세션을 사용하고 있습니다. | 새 세션을 시작하거나 유휴 시간 제한이 지날 때까지 기다립니다. |
| `azd ai agent show` 실패함 | 다음 값들을 읽지만, `azd deploy` azd 환경에 값을 기록하는데 이 환경에는 아직 아무 값도 없습니다. | 을 사용합니다 `azd ai agent endpoint show`. 새 환경에서도 작동합니다. |
| 파이프라인에서 버전을 복원하지 않음 | 승격 전에 실패가 발생했으므로 프로덕션 버전은 변경되지 않았습니다. | 할 일은 없습니다. 확인을 위해 엔드포인트를 점검하세요. |

## 관련 자료

- [강의 13: CI/CD로 에이전트 배포하기](README.md)
- [호스팅 에이전트 관리](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Azure Developer CLI를 사용해 호스팅 에이전트를 프로덕션으로 승격하기](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**면책 조항**:
이 문서는 AI 번역 서비스 [Co-op Translator](https://github.com/Azure/co-op-translator)를 사용하여 번역되었습니다. 정확성을 기하기 위해 노력하고 있으나, 자동 번역은 오류나 부정확한 부분이 있을 수 있음을 유의하시기 바랍니다. 원본 문서의 원어본이 권위 있는 자료로 간주되어야 합니다. 중요한 정보의 경우, 전문가의 인간 번역을 권장합니다. 이 번역 사용으로 인해 발생하는 오해나 잘못된 해석에 대해 당사는 책임을 지지 않습니다.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->