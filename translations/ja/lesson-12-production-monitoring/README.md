# レッスン12：本番環境のエージェントを監視する (トレース、KQL、継続的評価)

> **状況:** 2026年12月10日時点で確認済み。サーバー側トレースは一般提供中。クライアント側
> トレース、継続的評価、Evaluation Alerts は **(プレビュー)**. 実施した手順
> ライブの Microsoft Foundry プロジェクトに対して <strong>検証内容</strong>.

[レッスン3](../lesson-3-agent-evals/README.md) では、リリース前にエージェントを評価する方法を学び、
可観測性についても紹介しました。このレッスンでは、リリース <strong>後</strong>: 実際のユーザーが何を
体験しているのか、処理速度やコスト、品質の変化を、ログを手作業で読むことなく把握する方法を説明します。

## 学習内容

- ワークスペースベースの **Application Insights** リソースを Foundry プロジェクトに接続し、すべてのエージェント実行のトレースを生成する。
- 追加する <strong>クライアント側トレース</strong> (プレビュー) 独自のコードとエージェント実行で同じトレース ID を共有する。
- テレメトリを **KQL**: でクエリし、最近の実行、レイテンシのパーセンタイル、エラー率、トークン使用量、コストを確認する。
- 次の項目を関連付ける <strong>継続的評価ルール</strong> (プレビュー) ライブ応答のサンプルを自動採点し、スコアを確認する。
- 次の内容を理解する `azd ai agent monitor` の役割 (ホステッドエージェントのみ) とアラートの位置付け。

## 前提条件

- レッスン1～3を完了し、次のものを備えた Microsoft Foundry プロジェクトがあること `gpt-5.1` デプロイ。 `az login` 完了。
- Python 3.12 以降、および `pip install -r requirements.txt` リポジトリのルートにあること。さらに
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights リソースと Log Analytics ワークスペースを作成する権限、 **Log Analytics Reader**
  クエリを実行するためのそれらへのロール、および **Foundry User** プロジェクトのマネージド ID に対するロール (評価ルールに必要).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` プレースホルダーを入力する。

## 1. Application Insights をプロジェクトに接続する

Log Analytics ワークスペースとワークスペースベースの Application Insights リソースを作成し、接続します。
Foundry ポータルで **運用 > 管理** (または **構築 > エージェント > トレース**) を選択し、 <strong>接続</strong> から
Application Insights リソースを指定します。プロンプトエージェントとホステッドエージェントのサーバー側トレースは、自動的に送信されます。
コードの追加は不要です。

ポータルではこれをワンクリックで実行できます。スクリプトで行う場合は、リソースを作成して `az`を実行し、次にプロジェクトの
カテゴリの接続を追加します。 `AppInsights` (この接続は ARM 上でプロジェクトの子リソースです。):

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

接続文字列を `.env` に `APPLICATIONINSIGHTS_CONNECTION_STRING` 、コンポーネントの ARM ID を
`APPINSIGHTS_RESOURCE_ID`として設定します。App Insights リソースを作成すると、リソース グループに <em>障害異常</em> スマート検出器の
アラート ルールも作成されます。クリーンアップ時にこれを忘れずに [削除してください](#clean-up).

## 2. エージェントを作成してトレースを出力する

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (クライアント側トレース <strong>プレビュー</strong>) では Azure Monitor エクスポーターを構成し、3つの
質問をプロジェクトの Responses エンドポイント経由で送信して、 **トレース ID**. を出力します。リクエストは
プロジェクトのエンドポイント経由で送信し、 `agent_reference`を指定する必要があります。そうしないと、継続的評価でリクエストを確認できません。
プロンプトと回答は、 <strong>記録</strong> に `--record-content`を渡さない限り記録されません。これは開発時のみ使用してください。
`--entra-auth` 接続文字列キーではなく、Entra ID の資格情報を使ってエクスポートする (ライブでの検証なし).

テレメトリが Application Insights に表示されるまで数分かかります。しばらく待ってからクエリを実行してください。Application Insights を
接続した直後は、サービスがサーバー側スパンの転送を開始するまで数分かかる場合があります。
ライブ確認では、接続直後に送信した最初の3回の実行ではクライアント側スパンのみが生成され、
後から送信した実行では両方が生成されました。サーバー側スパンが見つからない場合は、少し待ってから質問をさらに送信してください。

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

上記の価格はプレースホルダーです。Foundry の料金ページで最新の数値を確認してください。
エージェントのスパンは `dependencies` テーブルに記録されます。以下はクエリで使用するフィールドで、すべてライブ実行で確認されています。

| 内のフィールド `customDimensions` | 意味 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | どのエージェントとバージョンがスパンを生成したか |
| `gen_ai.request.model`, `gen_ai.response.model` | 要求したモデルと応答したモデル (応答には日付のサフィックスが付く) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | モデル呼び出しごとのトークン数。 `chat` スパン |
| `gen_ai.conversation.id`, `gen_ai.response.id` | トレースを会話または応答に関連付ける |

意外に思われる点が2つあります。

- **各実行は2回表示される.** サービスは `invoke_agent <name>:<version>` を出力し、クライアント側トレースを使う場合は
  プロセスも `invoke_agent <name>`を出力します。サービススパンには `gen_ai.agent.version`があります。実行数、ボリューム、
  エラーのクエリでは、各実行を1回だけ数えるためにサービス側のスパンだけを対象にします。
- <strong>モデル名には日付のサフィックスが付く</strong> (たとえば `gpt-5.1-2025-11-13`)のようになります。デプロイ名ではなく、モデルごとにグループ化してください。

ライブ実行で確認された内容 (3つの質問): `chat` p50 は約1.7秒、サービス側の `invoke_agent` p50 は約2.5秒、さらに
入力トークン266個、出力トークン505個でした。失敗がなかったため、エラーのクエリは行を返しませんでした。ツール呼び出しの
失敗クエリ (`execute_tool`) も同じ方法で記述しますが、 <strong>ライブでの検証は</strong>: されていません。デモエージェントにはツールがありません。

## 4. 継続的評価でライブ トラフィックを採点する (プレビュー)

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

このルールは `responseCompleted`をトリガーとして、応答の一定割合をサンプリングし、 (`--sampling-rate`) でコストに上限を設けます。
`--max-hourly-runs` (サービスの既定値は1時間あたり100回の実行です)。サンプリングされた各応答は、1つの評価
実行となり、評価器によって採点されます (既定値：関連性、タスクへの準拠、暴力性)。実際の
トラフィックでは低いサンプリング率を使用してください。 `scheduled` バリアントは (`--interval-hours`, `--max-traces`) 最近のトレースをタイマーに基づいて採点します。
<strong>プレビュー</strong> 機能であり、 <strong>ライブでの検証はされていません</strong>.

ライブの結果：3つの応答に対して3つの実行が完了しました。エージェントが適切に
拒否した、話題から外れたリクエストは、関連性のスコアが1.0となり、そのしきい値を下回りました。失敗に対処する前に内容を確認してください。
拒否が正しい振る舞いである場合もあります。

**どの API を使うのか？?** このコースでは `openai_client.evals.create` と `project_client.evaluation_rules.create_or_update`
を使用します。これは、現時点で Learn の継続的評価のページに記載されている方法だからです。OpenAI SDK は、Evals API が非推奨であることを示す
`DeprecationWarning` を出力しますが、Learn には記載がありません。これを基に構築する前に、ページを
再確認してください。このレッスンでは代替手段を推測しません。

## 5. 次を使ってライブ ログを監視する `azd ai agent monitor`

レッスン4、5、8の <strong>ホステッド</strong> エージェントでは、 (コンテナー ログをストリーミングできます。) 以下のようにします。

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

このレッスンのプロンプトエージェントでは動作しません。フラグは `azd ai agent monitor
--help` (azd agents 1.3.1) に照らして確認しましたが、コマンドは <strong>ライブでの検証はされていません</strong>.

## 6. アラートとダッシュボード (次のステップ)

ライブでの検証はありません。ただし、Application Insights を作成すると、 <em>障害異常</em> アラート ルールも作成されることは確認済みです。
Foundry の **構築 > エージェント > 監視** タブには、定期的な評価、スケジュールされたレッドチーミング (プレビュー)
および Evaluation Alerts (プレビュー)が表示されます。独自の KQL に基づく Azure Monitor アラート ルール、 (たとえばエラー率が
しきい値を超えた場合) などが次のステップです。 `kql_queries.py`.

## 「検証内容」のクエリを基に作成してください。

2026年12月10日、azd agents 1.3.1、azure-ai-projects 2.11.0、
azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0、openai 3.63.0 を使用し、ライブ プロジェクトで検証しました。
リソースとプロジェクト接続の作成、 `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` および `errors` を対象とした最終フィルターは `gen_ai.agent.version`を確認し、
両方の種類のスパンを含む生の件数と比較しました。 `trace`, `latency` および `tokens` は以前の実行で確認しました。),
`create_evaluation_rule.py` (評価器、continuous、list、results、pause、resume、delete) およびクリーンアップ。
この `errors` クエリは失敗がなかったため行を返さず、失敗時の処理はライブで検証されていません。
**ライブでの検証なし:** スケジュールされたルール、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ツール呼び出し失敗のクエリ、アラート ルール、ポータルの各ビュー。
`tests/test_production_monitoring.py` のオフライン テストにはネットワーク接続は不要です。

## クリーンアップ

以下の順番で削除します。課金を止めるため、最初にスケジュールされたルールを削除してください。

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
| `Failed to invoke the Azure CLI` | を確認し、動作が遅いマシンでは設定します。 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 評価実行が失敗として終了する | プロジェクトの Responses エンドポイントを使ってエージェントを呼び出し、 `agent_reference`. |
| 評価ルールが拒否される | プロジェクトのマネージド ID に **Foundry User** ロールを Foundry リソース上で付与します。 |
| クエリが禁止される | 追加する **Log Analytics Reader** (および、保護されたテーブルに対する Privileged Monitoring Data Reader). |
| クエリ API が HTTP 429 を返す | ヘルパーは待機して再試行します。時間範囲を短くしてください。 |
| 件数が2倍に見える | クライアントとサービスの両方のスパンを数えています。 `gen_ai.agent.version`. |

## 関連情報

- [Foundry エージェントのトレースを設定する](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [クライアント側トレース (プレビュー)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [継続的評価とスケジュールされた評価 (プレビュー)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [エージェント監視ダッシュボード](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 次のステップ

- これらのシグナルを使って、次のレッスンでエージェントを改善します。 [レッスン9](../../../lesson-9-agent-optimizer).
- 評価に基づいてリリースを判定し、安全にリリースする方法を学びます。 [レッスン13](../../../lesson-13-agent-cicd).
- 次を使って定期的またはイベント駆動型の実行をスケジュールします。 [レッスン10：ルーチン](../lesson-10-routines/README.md) (プレビュー).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->