# レッスン 12：本番環境のエージェントを監視する (トレース、KQL、継続的評価)

> **ステータス:** 2026年12月10日に確認済み。サーバー側トレースは一般提供中。クライアント側
> トレース、継続的評価、評価アラートは **(プレビュー)**. 実行した手順
> ライブの Microsoft Foundry プロジェクトに対して実行した <strong>検証内容</strong>.

[レッスン 3](../lesson-3-agent-evals/README.md) では、リリース前にエージェントを評価する方法を学び、
可観測性についても紹介しました。このレッスンでは <strong>リリース後</strong>: 実際のユーザーが何を
体験しているか、処理速度やコスト、品質のドリフトの有無を、ログを手作業で読むことなく把握します。

## 学習内容

- ワークスペースベースの **Application Insights** リソースを Foundry プロジェクトに接続し、すべてのエージェント実行のトレースを生成する。
- 追加する <strong>クライアント側トレース</strong> (プレビュー) これにより、独自のコードとエージェント実行が同じトレース ID を共有する。
- 次を使ってテレメトリをクエリする **KQL**: 最近の実行、レイテンシのパーセンタイル、エラー率、トークン使用量、コスト。
- 次を関連付ける <strong>継続的評価ルール</strong> (プレビュー) これにより、ライブ応答のサンプルが自動的にスコアリングされ、スコアを確認する。
- 次の内容を把握する `azd ai agent monitor` が行うこと (ホステッド エージェントのみ) と、アラートの位置付け。

## 前提条件

- レッスン 1～3 を完了していること。次を備えた Microsoft Foundry プロジェクトがあること： `gpt-5.1` デプロイメント。 `az login` 完了していること。
- Python 3.12 以降と `pip install -r requirements.txt` リポジトリのルートにあること。さらに
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights リソースと Log Analytics ワークスペースを作成する権限、 **Log Analytics Reader**
  クエリを実行するためのそれらへのロール、および **Foundry User** プロジェクトのマネージド ID に対するロール (評価ルールで必要).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` プレースホルダーを入力する。

## 1. Application Insights をプロジェクトに接続する

Log Analytics ワークスペースとワークスペースベースの Application Insights リソースを作成し、接続します。
Foundry ポータルで **運用 > 管理** (または **構築 > エージェント > トレース**) を選び、 <strong>接続</strong> します。
Application Insights リソースを接続します。プロンプト エージェントとホステッド エージェントのサーバー側トレースは、その後自動的に送信されます。
コードの追加は不要です。

ポータルでは、これをワンクリックで行えます。スクリプトで行う場合は、リソースを次のコマンドで作成し、 `az`を使って、プロジェクト
カテゴリの接続を追加します。 `AppInsights` (この接続は ARM 上でプロジェクトの子リソースです):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

接続文字列を `.env` に `APPLICATIONINSIGHTS_CONNECTION_STRING` コンポーネントの ARM ID を
`APPINSIGHTS_RESOURCE_ID`として設定します。App Insights リソースを作成すると、リソース グループに *Failure Anomalies* スマート検出器の
アラート ルールも作成されます。後で [クリーンアップ](#clean-up).

## 2. エージェントを作成してトレースを出力する

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (クライアント側トレースの <strong>プレビュー</strong>) では、Azure Monitor エクスポーターを構成し、3 つの
質問をプロジェクトの Responses エンドポイント経由で送信して、 **トレース ID**. を出力します。リクエストは必ず
プロジェクト エンドポイントを通す必要があります。そうしないと、継続的評価でリクエストを確認できません。 `agent_reference`を使用してください。
プロンプトと回答は <strong>記録</strong> されません。記録するには、 `--record-content`を渡す必要があります。これは開発時のみ使用してください。
`--entra-auth` 接続文字列キーの代わりに、Entra ID の ID でエクスポートする (ライブ検証済みではない).

テレメトリが Application Insights に表示されるまで数分かかります。一度待ってからクエリしてください。
Application Insights を接続した直後は、サービスがサーバー側スパンをそこにルーティングし始めるまで数分かかる場合があります。
ライブ確認では、接続直後に送信した最初の 3 回の実行ではクライアント側スパンのみが送信され、
後から送信した実行では両方が送信されました。サーバー側スパンが見つからない場合は、少し待ってから質問をさらに送信してください。

## 3. KQL でテレメトリをクエリする

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

上記の価格はプレースホルダーです。Foundry の価格ページに掲載されている最新の数値を使用してください。
エージェントのスパンは `dependencies` テーブルに格納されます。クエリで使用するフィールドは、すべてライブ実行で確認済みです。

| フィールド `customDimensions` | 意味 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | どのエージェントとバージョンがスパンを生成したか |
| `gen_ai.request.model`, `gen_ai.response.model` | 要求したモデルと応答したモデル (応答には日付のサフィックスが付く) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | モデル呼び出しごとのトークン数。対象は `chat` スパン |
| `gen_ai.conversation.id`, `gen_ai.response.id` | トレースを会話または応答に関連付ける |

意外に思われる点が 2 つあります。

- **各実行は 2 回表示される.** サービスは `invoke_agent <name>:<version>` を出力し、クライアント側トレースが有効な場合は
  プロセスも `invoke_agent <name>`を出力します。サービス スパンには `gen_ai.agent.version`があります。実行数、量、
  エラーのクエリでは、実行が 1 回だけカウントされるよう、そのスパンのみを対象にします。
- <strong>モデル名には日付のサフィックスが付く</strong> (たとえば `gpt-5.1-2025-11-13`)のようになります。そのため、デプロイ名ではなくモデルごとにグループ化してください。

ライブ実行で確認した内容 (3 つの質問): `chat` p50 は約 1.7 秒、サービス側の `invoke_agent` p50 は約 2.5 秒、そして
入力 266 トークン、出力 505 トークンでした。失敗がなかったため、エラー クエリは行を返しませんでした。ツール呼び出しの
失敗クエリ (`execute_tool`) も同様に記述されていますが、 <strong>ライブ検証済みではない</strong>: デモ エージェントにはツールがありません。

## 4. 継続的評価でライブ トラフィックをスコアリングする (プレビュー)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

このルールは `responseCompleted`で実行され、応答を一定の割合でサンプリングし、 (`--sampling-rate`) でコストを制限します。
`--max-hourly-runs` (サービスの既定値は 1 時間あたり 100 回の実行です)。サンプリングされた応答ごとに、評価
実行が 1 件作成され、評価器によってスコアリングされます (既定：関連性、タスクへの準拠、暴力性)。実際の
トラフィックでは低いサンプリング率を使用してください。 `scheduled` バリアントは (`--interval-hours`, `--max-traces`) 最近のトレースをタイマーでスコアリングします。これは
<strong>プレビュー</strong> であり、 <strong>ライブ検証済みではありません</strong>.

ライブの結果：3 つの応答から、完了した実行が 3 件生成されました。エージェントが正しく
拒否した的外れなリクエストは、関連性が 1.0 と評価され、そのしきい値を満たしませんでした。失敗への対処前に内容を確認する必要があることを示しています。
拒否が適切な動作である場合もあります。

**どの API を使うか?** このコースでは `openai_client.evals.create` と `project_client.evaluation_rules.create_or_update`
を使用します。これは、Learn の継続的評価ページで現時点で説明されている方法だからです。OpenAI SDK は
`DeprecationWarning` を出力し、Evals API が非推奨であることを示しますが、Learn にはその記載がありません。ページを再確認してください。
これを基に構築する前に確認してください。このレッスンでは代替手段を推測しません。

## 5. 次を使ってライブ ログを監視する `azd ai agent monitor`

次の種類の <strong>ホステッド</strong> エージェントでは、 (レッスン 4、5、8) コンテナー ログをストリーミングできます。

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

このレッスンのプロンプト エージェントでは機能しません。フラグは `azd ai agent monitor
--help` (azd agents 1.3.1) で確認しましたが、コマンドは <strong>ライブ検証済みではありません</strong>.

## 6. アラートとダッシュボード (次のステップ)

ライブ検証されていません。ただし、Application Insights を作成すると *Failure Anomalies* アラート ルールも作成されることは確認済みです。
Foundry の **構築 > エージェント > 監視** タブには、定期的な評価、スケジュールされたレッド チーミング (プレビュー)
、評価アラート (プレビュー)が表示されます。独自の KQL による Azure Monitor アラート ルール、 (たとえばエラー率が
しきい値) を超えた場合のルールは次のステップです。 `kql_queries.py`.

## 検証内容

2026年12月10日、azd agents 1.3.1、azure-ai-projects 2.11.0、
azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0、openai 3.63.0 を使用し、ライブ プロジェクトで検証しました。
リソースとプロジェクト接続の作成、 `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` および `errors` に対する最終フィルターを `gen_ai.agent.version`使って確認しました。
生データでは両方の種類のスパンをカウントし、 `trace`, `latency` および `tokens` は以前の実行で確認しました。),
`create_evaluation_rule.py` (評価器、継続的評価、一覧表示、結果、停止、一時停止解除、削除) およびクリーンアップ。
の `errors` クエリは失敗がなかったため行を返さず、失敗時の経路はライブでテストされていません。
**ライブ検証済みではない:** スケジュールされたルール、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ツール呼び出し失敗クエリ、アラート ルール、ポータル ビュー。
`tests/test_production_monitoring.py` のオフライン テストにはネットワーク接続は不要です。

## クリーンアップ

次の順に削除します。課金を止めるため、最初にスケジュールされたルールを削除してください。

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## トラブルシューティング

| 症状 | 対処方法 |
|---|---|
| クエリが行を返さない | 実行後、数分待ちます。時間範囲と `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | を確認します。マシンの動作が遅い場合は、 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 評価実行が失敗として終了する | エージェントには、 `agent_reference`. |
| プロジェクトの Responses エンドポイント経由で呼び出してください。 | 評価ルールが拒否される **プロジェクトのマネージド ID に** Foundry リソースの Foundry User ロールを付与します。 |
| クエリが禁止される | 次を追加します。 **Log Analytics Reader** (および、保護されたテーブル用の Privileged Monitoring Data Reader). |
| クエリ API から HTTP 429 が返る | ヘルパーはバックオフして再試行します。範囲を短くしてください。 |
| カウントが倍になる | クライアント側スパンとサービス側スパンの両方をカウントしています。次の条件でフィルターしてください。 `gen_ai.agent.version`. |

## 情報源

- [Foundry エージェントのトレースを設定する](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [クライアント側トレース (プレビュー)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [継続的評価とスケジュール評価 (プレビュー)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [エージェント監視ダッシュボード](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 次のステップ

- これらのシグナルを使って、次のレッスンでエージェントを改善しましょう。 [レッスン 9](../../../lesson-9-agent-optimizer).
- 評価でリリースをゲートし、安全にデプロイする方法は [レッスン 13](../../../lesson-13-agent-cicd).
- 次を使って定期実行またはイベント駆動の実行をスケジュールする [レッスン 10：ルーティン](../lesson-10-routines/README.md) (プレビュー).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->