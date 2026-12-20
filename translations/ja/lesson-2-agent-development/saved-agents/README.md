# 2つのFoundryプロンプトランタイムで同じオンボーディングタスクを実行する

保存済みの [プロンプトエージェント](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) はFoundryプロジェクト内で名前とバージョンを持ちます。Foundryはその指示を実行します。これは、Pythonがモデル呼び出しをオーケストレーションするLesson 2 DevUIサンプルや、 [Lesson 4のホステッドエージェント](../../lesson-4-agentdeployment/README.md)では、Foundryが <strong>あなたのコード</strong>.

| 試してみること | 確認するポイント |
| --- | --- |
| [デフォルトのプロンプトランタイム](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | バージョン管理されたエージェントがチェックリストに関する質問に回答します。コンテナー、独自のオーケストレーション、ハーネスツールは不要です。 |
| [Microsoft Copilotハーネス (プレビュー)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | 引き続きプロンプトエージェントです。管理対象のワークスペースにチェックリストを書き込み、次のターンで読み取ることができます。実行するDockerイメージやローカルハーネスは不要です。 |

## 1. デフォルトのプロンプトエージェントを作成する

インストールし [ルートのrequirements](../../../../requirements.txt)を使ってサインインし、 `az login`、次をコピーします [`.env.example`](../../../../.env.example) を `.env` リポジトリのルートに置きます。次を設定します `FOUNDRY_PROJECT_ENDPOINT` と `FOUNDRY_MODEL` 自分の <strong>プロジェクト</strong> エンドポイントと <strong>デプロイ名</strong>. 自分のIDには、そのプロジェクトへの **Foundry User** アクセス権が必要です。

リポジトリのルートから実行します。

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

次の出力を確認します。 `Created onboarding-…, version …` の後に空でないチェックリストが表示されます。このスクリプトは一意の名前を持つエージェントを作成し、会話を開始してエージェントのResponsesエンドポイントを呼び出し、終了時に会話とサンプルエージェントを削除します。SDKの `allow_preview=True` によって <strong>エージェントスコープのクライアント</strong>; は有効になりますが、Copilotハーネスは有効になりません。この呼び出しではモデルの使用量が発生します。クリーンアップ前にプロセスを中断した場合は、Foundryで表示されたサンプルエージェントのみを削除してください。

## 2. 管理対象のCopilotハーネスを試す (パブリックプレビュー)

次を使用します。 <strong>新しいエージェント名</strong>: このプレビュー期間中は、既存のエージェントバージョンを変更してハーネスを追加または削除することはできません。まず [サポートされているリージョンとモデル](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) を確認してください。デプロイメントは推論とツール呼び出しに対応している必要があります。独自のモデルを持ち込むデプロイメントはサポートされていません。このプレビューには本番環境向けのSLAはありません。

次を使用します。 <strong>既存の学習用プロジェクト</strong> とモデルデプロイメントを使用します。 [azdとFoundry拡張機能](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)を使ってサインインし、 `azd auth login`を開きます `managed-harness` 。ターミナルで、次のようにそのシェルのプレビューを有効にします。

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bashでは、次を使用します。 `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`。azd環境を明示的に設定します。これはリポジトリのPython環境とは別です `.env`がすでに使用されている場合は、サービスの `onboarding-checklist` 名前 `name` を `azure.yaml` 新しい名前に変更してからデプロイします。

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

公開済みのバージョンを確認します。定義には `kind: prompt`, `harness.type: microsoft_copilot_preview`があり、ハーネスのツールセットではファイルの読み取りと/書き込みのみが有効になっているはずです。この例では、シェル、Webアクセス、サブエージェント、ツール接続は必要ありません。

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ファイルが書き込まれたという主張だけでなく、応答トレース内のファイル操作を確認してください。SDKの出力では、次のような `function_call` 項目があり、 `create` および `view`それぞれの後に `function_call_output`が続きます。2回目のターンでは <strong>同じ会話</strong>. を使用する必要があります。新しい会話には別のワークスペースが割り当てられ、ファイルを参照できません。これは永続的なドキュメントストレージではありません。SDKコードでは、 <strong>エージェントの</strong> Responsesエンドポイントと明示的な会話を、すべてのリクエストで使用してください。この場合、プロジェクトレベルのResponsesエンドポイントで代用することはできません。

チェックリストをテキストとして読み返すことと、ダウンロード可能なファイルを返すことは異なります。生成したファイルを返したり、Toolboxを使用したりするには、 **エージェントID** にもプロジェクトのFoundry User権限が必要です。開発者にのみ権限を付与しても不十分です。このラボでは、どちらの機能も必要ありません。

完了したら、この例のディレクトリで `azd ai agent delete` を実行します。確認プロンプトで対象名を確認し、 <strong>絶対に</strong> 共有プロジェクトやリソースグループを削除しないでください。スクリプトでは、 `--no-prompt` にも `--force` 明示的な同意として指定する必要があります。詳しくは [Copilotハーネスを使用する](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) をご覧ください。ツール、ファイル、ID、プレビューに関する最新の制限が記載されています。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->