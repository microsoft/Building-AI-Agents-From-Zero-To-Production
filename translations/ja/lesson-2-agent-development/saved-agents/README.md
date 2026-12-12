# 同じオンボーディングタスクを2つのFoundryプロンプトランタイムで実行する

1つの [保存済みプロンプトエージェント](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) は、Foundryプロジェクト内で名前とバージョンを持ちます。Foundryがその指示を実行します。これは、Pythonがモデル呼び出しを制御するLesson 2のDevUIサンプルや、 [Lesson 4のホステッドエージェント](../../lesson-4-agentdeployment/README.md)とは異なります。この場合、Foundryが <strong>あなたのコードを実行します</strong>.

| 試してみる | 確認するポイント |
| --- | --- |
| [既定のプロンプトランタイム](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | バージョン管理されたエージェントがチェックリストの質問に回答します。コンテナー、独自のオーケストレーション、ハーネスツールは不要です。 |
| [Microsoft Copilotハーネス (プレビュー)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | 引き続きプロンプトエージェントです。管理対象ワークスペースにチェックリストを書き込み、次のターンで読み取ることができます。実行するDockerイメージやローカルハーネスは不要です。 |

## 1. 既定のプロンプトエージェントを作成する

ルートの [依存関係をインストールし](../../../../requirements.txt)でサインインし `az login`、次のファイルを [`.env.example`](../../../../.env.example) に `.env` リポジトリのルートでコピーします。次を設定します。 `FOUNDRY_PROJECT_ENDPOINT` と `FOUNDRY_MODEL` を、次の <strong>プロジェクトの</strong> エンドポイントと <strong>デプロイ名</strong>. そのプロジェクトへのアクセス権として、IDに **Foundry User** が必要です。

リポジトリのルートから実行します。

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

次の出力を確認します。 `Created onboarding-…, version …` の後に、空でないチェックリストが続きます。このスクリプトは一意の名前を持つエージェントを作成し、会話を開始して、エージェントのResponsesエンドポイントを呼び出し、終了時に会話とサンプルエージェントを削除します。SDKの `allow_preview=True` によって <strong>エージェントスコープのクライアントが有効になります</strong>; が、Copilotハーネスは有効になりません。この呼び出しではモデル使用量が発生します。クリーンアップ前にプロセスを中断した場合は、Foundryで表示されたサンプルエージェントのみを削除してください。

## 2. 管理対象のCopilotハーネスを試す (パブリックプレビュー)

既存の <strong>エージェント名</strong>: を使用してください。このプレビュー期間中は、既存のエージェントバージョンを変更してハーネスを追加または削除することはできません。まず、 [サポートされているリージョンとモデル](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) を確認してください。デプロイメントは推論とツール呼び出しをサポートしている必要があります。独自モデルのデプロイメントはサポートされていません。このプレビューには本番環境向けのSLAはありません。

既存の <strong>学習用プロジェクト</strong> とモデルデプロイメントを使用します。 [azdとFoundry拡張機能をインストールし](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)でサインインし `azd auth login`をターミナルで開きます。シェルでプレビューを有効にします。 `managed-harness` 次を実行します。

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bashでは、次を使用します。 `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`。azd環境を明示的に設定してください。これはリポジトリのPython環境とは別です。 `.env`以下のプレースホルダーを既存の値に置き換えてください。 `onboarding-checklist` がすでに使用されている場合は、デプロイ前にサービスの `name` を `azure.yaml` で新しい名前に変更してください。

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

公開済みバージョンを確認してください。定義には次の設定があるはずです。 `kind: prompt`, `harness.type: microsoft_copilot_preview`。ハーネスツールセットで有効にするのはファイルの読み取りと/書き込みのみです。この例では、シェル、ウェブアクセス、サブエージェント、ツール接続は必要ありません。

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ファイルを書き込んだという説明だけでなく、応答トレースでファイル操作を確認してください。SDKの出力では、 `function_call` などのアイテムが `create` や `view`として表示され、それぞれの後に `function_call_output`が続きます。2回目のターンでは <strong>同じ会話</strong>. を使用する必要があります。新しい会話には別のワークスペースが割り当てられ、ファイルを参照できません。このワークスペースは永続的なドキュメントストレージではありません。SDKコードでは、 <strong>エージェントの</strong> Responsesエンドポイントを使用し、リクエストごとに明示的に会話を指定してください。ここではプロジェクトレベルのResponsesエンドポイントは代用できません。

チェックリストをテキストとして読み返すことと、ダウンロード可能なファイルを返すことは異なります。生成ファイルを返したりToolboxを使用したりするには、 **エージェントのID** にもプロジェクトのFoundry Userが必要です。開発者にのみ付与しても不十分です。このラボでは、これらの機能はどちらも必要ありません。

完了したら、この例のディレクトリで `azd ai agent delete` を実行します。確認プロンプトで対象の名前を確認してください。共有プロジェクトやリソースグループは <strong>削除しないでください</strong> 。スクリプトでは、 `--no-prompt` にも `--force` を明示的な同意として指定する必要があります。詳しくは、 [Copilotハーネスの使用](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) をご覧ください。現在のツール、ファイル、ID、プレビューの制限について説明しています。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->