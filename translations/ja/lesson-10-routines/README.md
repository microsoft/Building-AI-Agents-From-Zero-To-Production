# レッスン10：ルーチンでエージェントをスケジュールまたはイベントに応じて実行する (プレビュー)

> **プレビュー.** Routines と `azd ai routine` 拡張機能はプレビュー段階であり、変更される可能性があります。このレッスンは、2026年12月10日に Microsoft Learn および稼働中のサービスに照らして確認しました (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

これまでは、エージェントの実行を毎回自分で開始していました。 <strong>ルーチン</strong> は、トリガーが発生したときに Microsoft Foundry がエージェントを呼び出すように指示します。指定時刻、cron スケジュール、またはイベントの受信時に実行できます。このレッスンでは、小さな「スタンドアップダイジェスト」エージェントを作成し、1回限りのルーチンと cron ルーチンから実行して、実行内容を確認し、すべて削除します。

## 検証済みの内容

| 項目 | ステータス |
|------|--------|
| オフラインテスト (`tests/test_routines.py`)：YAML スキーマ、cron の最小間隔、ヘルパーロジック、README のコマンド、識別子なし | ローカルで合格。CI ではすべてのプルリクエストで実行 |
| Python SDK を使用したエージェントとルーチンの作成。1回限りのルーチンと `*/5` cron ルーチンがそれぞれ起動し、完了 `enable`, `disable`, `dispatch`, `list`, `delete` | 2026年12月10日の実環境での実行 |
| `azd ai routine create --file`, `show`, `delete` | 実環境での実行。 `list` ルーチンが存在していたにもかかわらず「No routines found」を返しました。SDK を使用して `list` (「トラブルシューティング」を [参照](#troubleshooting)) |
| ルーチン実行に対するエージェントの応答の読み取り | **未検証.** 実行レコードには `response_id`が含まれますが、テストでは Responses API から取得しようとすると 404 が返されました |
| イベントトリガー (`github_issue`Teams `custom`) | **未実行.** GitHub または Teams との接続が必要です。Learn の情報のみをもとに説明しています |
| `azd ai routine update`と `create` を使った `--trigger/--at/--time-zone` フラグ | <strong>実環境では未実行</strong> |

## 学習目標

- ルーチンとは何か、また何ではないかを説明する。
- トリガー（ (1回限り、定期実行、イベント) ）を選び、その制限を守る。
- ルーチンを YAML ファイルとして記述するか、コマンドラインまたは Python から作成する。
- 実行履歴を読み取り、ルーチンを一時停止し、 <strong>削除して</strong> トークンの消費を止める。

## 前提条件

- レッスン1～2 (プロンプトエージェント) および、ホスト型のケースでは [レッスン4](../lesson-4-agentdeployment/README.md) と [レッスン5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry プロジェクトと `gpt-5.1` デプロイ。 [サポート対象リージョン](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (（UK West、Switzerland West、Japan West、UAE North、Norway East を除く）).
- プロジェクトで **Foundry User** ロール (以上) が必要です。
- Python 3.12 以降、Azure CLI (`az login`) および Azure Developer CLI (`azd`) （routines 拡張機能付き）： `azd ext install azure.ai.routines`.

> **コスト.** ルーチンは削除するまで起動し続け、起動のたびにモデルが実行されます。作成したルーチンはすべて削除してください。 [クリーンアップ](#clean-up) は最後ではなく、最初に意識しておきましょう。

## 1. ルーチンとは

ルーチンは、次のルールを保存したものです。 **1つのトリガー** と **1つのアクション**. トリガーが発生すると、Foundry は保存された入力を使ってエージェントを呼び出します。ルーチンは次のものではありません。

| ルーチンではないもの | 理由 |
|-----------|-----|
| A2A [A2A](../lesson-7-multi-agent-a2a/README.md) 呼び出し | A2A は、待機中にあるエージェントが別のエージェントを呼び出す仕組みです。ルーチンには呼び出し元がありません。後で呼び出すのはプラットフォームです。 |
| CI ジョブや自分のマシン上の cron | Foundry 上でエージェントの ID を使って実行されるため、ノート PC の電源が切れていても動作します。 |
| ホスト型エージェント自身のループ | ホスト型エージェントは呼び出されたときにコードを実行します。ルーチンが決めるのは、 <em>いつ</em> 呼び出すかです。エージェントが自分自身をスケジュールするには、ホスト型エージェント専用のリマインダーツールを使います。 |

### トリガー

| トリガー `type` | 発生条件 | 制限 |
|----------------|-------|--------|
| `schedule` | 5フィールドの cron 式で指定 | 実行間隔は5分以上 (サービスによって拒否される `*/2 * * * *`); `time_zone` 必須 (IANA または Windows のタイムゾーン名) |
| `timer` | UTC オフセット付き ISO 8601 時刻で1回実行 | 1回限り。繰り返しません |
| `github_issue` | 課題がオープンまたはクローズされたとき | GitHub 接続、オーナー、リポジトリ、および `issue_event` |
| `custom` (Teams) | 新しいチャネルメッセージが届いたとき | Teams 接続とチャネルの詳細が必要 |

### アクション、入力、ID

- アクションは `invoke_agent_responses_api` (Responses プロトコル) または `invoke_agent_invocations_api`です。ターゲットは、次のいずれか1つを指定して名前を付けます。 `agent_name` または `agent_endpoint_id`。プロンプトエージェントとホスト型エージェントは動作しますが、ワークフローエージェントは動作しません。
- `input` はエージェントが受け取る内容です。イベントトリガーでは、イベントペイロードがこれに置き換わります。
- 既定では、ルーチンは **エージェントの ID**. `authorization.identity: creator` で実行されますが、設定できるのはルーチン作成時のみです。
- ディスパッチに失敗すると、最大 (5回)再試行されます。エージェントが作業を完了したときではなく、エージェントのエンドポイントが 2xx ステータスで呼び出しを受け付けたときに、実行は完了とマークされます。

### YAML ファイルとコマンドラインのどちらを使うか

| 使用方法 | 用途 |
|-----|------|
| YAML ファイル (`--file`または `manage_routines.py create FILE`) | レビュー可能で、繰り返し利用でき、ソース管理に追加できる |
| フラグ (`azd ai routine create --trigger ...`) | 手早く試す場合 |

**フィールド名はツールによって異なる.** のファイルでは [`routines/`](../../../lesson-10-routines/routines) camelCase の名前を使用します。 `azd` で要求される形式は (`cronExpression`, `timeZone`, `agentName`). `azd` 拒否されました snake_case の `--file` ファイルです。REST API と Python SDK では snake_case (`cron_expression`)を使用するため、 `manage_routines.py` が変換してくれます。

## 2. ターゲットエージェントを作成する

サンプルエージェントは指示のみで動作します。いくつかのメモを3つの箇条書きからなるスタンドアップダイジェストにまとめます。エンドポイントを設定し、エージェントを作成します。

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. 送信せずにルーチンをプレビューする

`--dry-run` ファイルを検証し、 (cron の最小間隔、タイムゾーン、トリガーが1つであること、エージェントフィールドが1つであること) を確認して SDK の本文を表示します。何も作成されません。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 5分後に1回実行する

`--run-in-minutes` ファイル内の仮の日付を「現在から N 分後」の UTC 時刻に置き換えます。

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

作成直後には、 `runs` すでに1回の実行が表示され、 `Running` フェーズは `queued`です。指定時刻が過ぎてからもう一度実行すると、 `Finished` / `completed`に変わり、 `attempt_source` `timer_delivery`、 `response_id` 、 `task_id`が表示されます。テストでは、実行はトリガー時刻の約1秒後に終了しました。

ルーチンをオンデマンドで起動するには、 `dispatch`を使います。入力が適用されるのはこの実行のみです。

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. スケジュールに従って実行し、一時停止する

平日のルーチンを作成して一覧表示し、その後、無効化してから再度有効にします。無効化されたルーチンは起動しません。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

2つの `*.disabled.yaml` ファイルは、次の方法で作成したルーチンを示します。 `enabled: false`：金曜日のまとめと、 `authorization.identity: creator`を使うルーチンです。無効状態で作成し、 `show`で内容を確認してから、意図した場合にのみ有効にしてください。

## 6. 同じ操作を `azd`

`azd` でも同じファイルを読み取れます。コマンドにはプロジェクトのエンドポイント (`-p`または `azd ai project set`) と、サインイン済みの `az` セッションが必要です。低速なマシンでは、Azure CLI のトークンがキャッシュされるまで、最初の呼び出しがサインインエラーで失敗することがあります。 `az account get-access-token` を一度実行してから、再試行してください。

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

フラグは、たとえば `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`のような手早い実験に使います。トリガーの種類、アクションの種類、ディスパッチ ID を設定できるのは作成時のみです。 `update` で残りの設定を変更します。全項目の一覧は `azd ai routine create --help` を実行してください。

## クリーンアップ

削除 **まずルーチンを削除し、その後エージェントを削除します**. ルーチンを残すと、存在しなくなったエージェントを呼び出し続けたり、エージェントが存在する場合はトークンを消費し続けたりします。作成されなかった名前を指定した場合は、単に「not found」と表示されます。

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` エージェントを削除する前に、自分のリソースが何も表示されないことを確認してください。

## オフライン部分をテストする

リポジトリのルートから次を実行します。 `python -m unittest discover -v -s tests -p test_routines.py`。Azure へのアクセスは不要です。

## トラブルシューティング

| 症状 | 原因と対処法 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | cron の間隔が5分未満です。 `*/5` 以上の間隔を指定してください。 |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | を `azd` 作成コマンドに渡しましたが、 snake_case ファイルです。camelCase を使用するか、 `manage_routines.py`. |
| `azd` で作成してください。 `AzureDeveloperCLICredential: exit status 1` | 遅い `az` トークン取得が原因です。 `az account get-access-token` を一度実行してから、再試行してください。 |
| `azd ai routine list` に「No routines found」と表示される | サービスにルーチンが存在していたにもかかわらず、バージョン1.0.0で確認されました。 `python manage_routines.py list`. |
| 1回限りのルーチンが起動しない | `at` が過去の時刻である、UTC オフセットがない、またはルーチンが無効になっています。 |
| 実行の `response_id` | を取得すると404になる `runs` テストで確認されました。代わりに、実行レコードを |
| から読み取ってください。 | アクセス許可エラー |

## プロジェクトで Foundry User 以上のロールが必要です。

- 次の場所でルーチンの実行、コスト、失敗を確認してください。 [レッスン12：本番環境の監視](../lesson-12-production-monitoring/README.md).
- エージェント間の呼び出しとの比較は、 [レッスン7：A2A](../lesson-7-multi-agent-a2a/README.md).

## 次のステップ

- [ルーチンを使ってエージェントを実行する (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ホスト型エージェント向けリマインダーツール (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->