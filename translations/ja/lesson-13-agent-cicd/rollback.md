# ホスト型エージェントをロールバックする

ホスト型エージェントのバージョンは不変で、バージョン番号が再利用されることはありません。したがって、ロールバックは <strong>ルーティングの変更</strong>: であり、エージェントのエンドポイントを最後に正常だったバージョンに向けます。再ビルドや再デプロイは行われず、問題のあるバージョンは診断用にそのまま残ります。

> **ステータス:** 2026年12月10日に azd 1.40.2 と `azure.ai.agents` 拡張機能 1.3.1 で確認済みです。ホスト型エージェントの CI に関する Learn ガイダンスの一部は/CD が **(プレビュー)**, 扱いのため、コマンドや出力が変わる場合があります。このランブックは [レッスン 13](README.md).

## 始める前に

次の3つが必要です。

- エージェント名 <strong>エージェント名</strong> (サービスの `name` にある `azure.yaml`) および <strong>サービス名</strong> (以下のキー `services:`)です。レッスンでは、どちらも `dev-onboarding` 同じ値です。次の `azd ai agent` コマンドではサービス名を使います。エージェント名がサービス名と異なる場合、azd は `no azure.ai.agent service named '<agent-name>' found in azure.yaml` というエラーで停止します。以下のリクエスト URL ではエージェント名を使います。
- 最後に正常だった <strong>バージョン番号</strong>. 失敗した実行のジョブ概要に `Previous version`と記載されています。Foundry ポータルでも確認できます。
- 修正対象のステージ用の azd 環境。 `azd env new` で作成するか、 `azd env select <environment>`で選択し、プロジェクトの認証情報でサインインしていること。

## 1. エンドポイントを正常なバージョンに固定する

バージョンセレクターで指定しない限り、エンドポイントは最新バージョンを提供します。 `azure.yaml`内のサービスにセレクターを追加します。バージョン番号はリテラルで指定し、ルールは1つ、トラフィックは100%にします。azd はこのブロック内の `${VAR}` 参照を展開しません。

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

適用します。これによって新しいバージョンが作成されることはありません。

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

パイプラインの <strong>前のバージョンに戻す</strong> ステップも、昇格後のステップが失敗した場合に同じ操作を自動で行い、警告を報告します。このステップで復元されるのは前のバージョンだけです。候補バージョンが削除されることはありません。

## 2. エンドポイントが提供するバージョンを確認する

セレクターを読み戻します。出力には、正常なバージョンを指定するルールが1つだけあり、割合が100%になっている必要があります。

```bash
azd ai agent endpoint show dev-onboarding -o json
```

次に、実際にリクエストを送って確認します。 <strong>セッションを使わずに</strong> リクエストを1件送信してください。バージョンに固定されたセッションは、そのコンピューティングが稼働している間、同じバージョンを使い続けるためです。応答には、どのバージョンが応答したかが `agent_reference.version`:

**Bash**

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

最後に、パイプラインと同じ方法でスモークテストのケースを再実行します。 ([レッスンのステップ2](README.md#step-2-replay-the-smoke-cases))を参照してください。これらのリクエストではバージョンを指定しないため、クライアントが使うルートをテストできます。

## 3. まだ問題のあるバージョンを使っている対象を理解する

- <strong>新しいリクエスト</strong> はエンドポイントに従うため、更新が成功するとすぐに正常なバージョンに届きます。
- <strong>バージョンに固定されたセッション</strong> はそのバージョンで実行を続けます。アイドルタイムアウト後、 (デフォルトでは15分) そのようなセッションは、エンドポイントで指定されたバージョンを再開します。

## 4. 根本的に修正する

再固定は一時しのぎです。原因がわかったら、パイプラインを通じて修正をリリースします。

1. 変更を元に戻すか修正します。対象は `main`です。するとパイプラインは <strong>新しい</strong> バージョンをデプロイし、現在稼働中のバージョンに本番環境を固定してから、候補バージョンのスモークテストを行い、承認後に昇格します。
2. 古いコミットのワークフロー実行を再実行しないでください。最初のステップでは、 `main` に新しいコミットがある場合、意図的に停止するため、古い実行によって新しいリリースが上書きされることはありません。
3. バージョン番号と理由をリリース記録に記載してください。記録先は (プルリクエストまたは課題)です。手動で再固定した内容は git に保存されません。パイプラインが編集するのは、 `azure.yaml` ランナー上のコピーだけだからです。

## 問題のあるバージョンの削除は後片付けとしてのみ行う

バージョンを削除してもエンドポイントが提供するバージョンは変わらないため、ロールバックにはなりません。エンドポイントが安全なバージョンに固定され、そのバージョンが不要になったら、そのバージョンだけを削除します。

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

指定しないと `--version`コマンドはエージェントとそのすべてのバージョンを削除します。 `--force` はアクティブなセッションを終了します。また、 `--no-prompt`.

## ルートが切り替わらない場合

| 症状 | 考えられる原因 | 対処方法 |
| --- | --- | --- |
| `endpoint update` 変更の確認を求められる | azd が破壊的変更への同意を求めています。 `--force` 確認を省略します。 | メッセージを確認してから、意図した変更であれば `--force` を渡してください。 |
| `endpoint show` 問題のあるバージョンが引き続き表示される | ルールが、azd が読み取った `azure.yaml` に保存されていません。 | エージェントのフォルダーにいることと、サービス名が一致していることを確認してから、もう一度更新してください。 |
| リクエストが引き続き問題のあるバージョンから応答される | 呼び出し元が、そのバージョンに固定されたセッションを使用しています。 | 新しいセッションを開始するか、アイドルタイムアウトまで待ってください。 |
| `azd ai agent show` 失敗する | このコマンドは、 `azd deploy` が azd 環境に書き込む値を読み取りますが、この環境にはまだ値がありません。 | を使ってください `azd ai agent endpoint show`。新しい環境でも動作します。 |
| パイプラインがバージョンを復元しなかった | 昇格前に失敗したため、本番環境のバージョンは切り替わっていません。 | 対応は不要です。念のためエンドポイントを確認してください。 |

## 関連項目

- [レッスン 13: CI/CD でエージェントをリリースする/CD](README.md)
- [ホスト型エージェントを管理する](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Azure Developer CLI でホスト型エージェントを本番環境に昇格する](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->