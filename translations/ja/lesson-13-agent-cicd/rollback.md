# ホステッド エージェントをロールバックする

ホステッド エージェントのバージョンは不変で、バージョン番号が再利用されることはありません。そのため、ロールバックとは <strong>ルーティングの変更</strong>: エージェントのエンドポイントを最後に正常だったバージョンに向けることです。再ビルドや再デプロイは行われず、問題のあるバージョンは診断用に引き続き利用できます。

> **ステータス:** 2026年12月10日に azd 1.40.2 と `azure.ai.agents` extension 1.3.1 を使用して確認しました。ホステッド エージェントの CI/CD に関する Learn ガイダンスの一部は **(プレビュー)**, 扱いのため、コマンドや出力が変更される場合があります。この手順書は [レッスン13](README.md).

## 開始前に

次の3つが必要です:

- エージェントの <strong>エージェント名</strong> (サービスの `name` に記載された `azure.yaml`) および <strong>サービス名</strong> (の下にあるキー `services:`)。レッスンでは、両方とも `dev-onboarding` に指定されています。 `azd ai agent` コマンドにはサービス名を指定します。エージェント名がサービス名と異なる場合、azd は `no azure.ai.agent service named '<agent-name>' found in azure.yaml` というエラーで停止します。以下のリクエスト URL ではエージェント名を使用します。
- 最後に正常だったバージョン番号は <strong>最後に正常だったバージョン番号</strong>. 失敗した実行のジョブ概要に `Previous version`として記載されています。Foundry ポータルでも確認できます。
- 修正対象のステージ用 azd 環境。 `azd env new` で作成するか、 `azd env select <environment>`で選択します。また、プロジェクトの認証情報でサインインしている必要があります。

## 1. エンドポイントを正常なバージョンに固定する

バージョンセレクターで指定しない限り、エンドポイントは最新バージョンを提供します。 `azure.yaml`のサービスにセレクターを追加します。バージョン番号はリテラルで指定し、ルールは1つ、トラフィックは100パーセントにします。azd は `${VAR}` このブロック内の参照を展開しません。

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

適用します。新しいバージョンは作成されません:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

パイプラインの <strong>前のバージョンに戻す</strong> ステップも、昇格後のステップが失敗した場合に同じ処理を自動的に行い、警告を報告します。このステップで復元されるのは前のバージョンだけです。候補バージョンが削除されることはありません。

## 2. エンドポイントが提供するバージョンを確認する

セレクターの設定を読み戻します。出力には、正常なバージョンを指定するルールが1つだけあり、トラフィックが100パーセントであることが示されている必要があります:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

次に、実際のリクエストで確認します。 <strong>セッションを指定せずに</strong> 1回送信します。バージョンに固定されたセッションは、そのコンピューティングが稼働している間、同じバージョンを使い続けるためです。応答では、どのバージョンが応答したかが `agent_reference.version`:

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

最後に、パイプラインと同じ方法でスモークテストのケースを再実行します ([レッスンのステップ2](README.md#step-2-replay-the-smoke-cases))。バージョンを指定せずに送信するため、クライアントが使用するルートをテストできます。

## 3. 問題のあるバージョンを引き続き使用している対象を把握する

- <strong>新しいリクエスト</strong> はエンドポイントに従うため、更新が成功するとすぐに正常なバージョンに到達します。
- <strong>バージョンに固定されたセッション</strong> はそのバージョンで引き続き実行されます。アイドルタイムアウト後 (（既定では15分）) に、そのセッションはエンドポイントのバージョンで再開されます。

## 4. 恒久的に修正する

再度バージョンを固定するのは一時しのぎです。原因が分かったら、パイプラインを通じて修正をリリースします:

1. 変更を元に戻すか修正します。対象は `main`です。その後、パイプラインは <strong>新しい</strong> バージョンをデプロイし、現在稼働中のバージョンに本番環境を固定してから、候補をスモークテストし、承認後に昇格します。
2. 古いコミットのワークフロー実行を再実行しないでください。最初のステップは、 `main` より新しいコミットがある場合、意図的に停止するため、古い実行が新しいリリースを上書きすることはありません。
3. リリース記録にバージョン番号と理由を記録します。記録先は (プルリクエストまたは issue)です。手動での再固定は git に保存されません。パイプラインが編集するのは `azure.yaml` ランナーのコピー内だけだからです。

## 問題のあるバージョンの削除は後片付けとしてのみ行う

バージョンを削除してもエンドポイントが提供するバージョンは変わらないため、ロールバックにはなりません。エンドポイントが安全なバージョンに固定され、そのバージョンが不要になったら、そのバージョンだけを削除します:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

指定しないと、 `--version`このコマンドはエージェント全体とそのすべてのバージョンを削除します。 `--force` はアクティブなセッションを終了させます。また、 `--no-prompt`.

## ルートが切り替わらない場合

| 症状 | 考えられる原因 | 対処方法 |
| --- | --- | --- |
| `endpoint update` 変更の確認を求める | azd が破壊的変更への同意を求めています。 `--force` 確認を省略します。 | メッセージを確認してから、 `--force` 意図した変更であれば指定します。 |
| `endpoint show` 問題のあるバージョンが引き続き表示される | ルールが、azd が読み取った `azure.yaml` に保存されていません。 | エージェントのフォルダー内にいることと、サービス名が一致していることを確認してから、再度更新してください。 |
| リクエストが引き続き問題のあるバージョンから返される | 呼び出し元が、そのバージョンに固定されたセッションを使用しています。 | 新しいセッションを開始するか、アイドルタイムアウトまで待ちます。 |
| `azd ai agent show` 失敗する | これは、 `azd deploy` が azd 環境に書き込む値を読み取りますが、この環境にはまだ値がありません。 | を使用します。 `azd ai agent endpoint show`新しい環境でも動作します。 |
| パイプラインがバージョンを復元しなかった | 失敗は昇格前に発生したため、本番環境のバージョンは切り替わっていません。 | 対応は不要です。念のためエンドポイントを確認してください。 |

## 関連項目

- [レッスン13: CI/CD でエージェントをリリースする](README.md)
- [ホステッド エージェントを管理する](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Azure Developer CLI でホステッド エージェントを本番環境に昇格する](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->