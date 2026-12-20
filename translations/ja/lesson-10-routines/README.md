# レッスン 10：ルーティンを使ってエージェントをスケジュールまたはイベントに応じて実行する (プレビュー)

> **プレビュー.** ルーティンと `azd ai routine` 拡張機能はプレビュー段階にあり、変更される可能性があります。このレッスンは、2026年12月10日に Microsoft Learn と稼働中のサービスを基に確認しました (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

これまでは、エージェントの実行を毎回自分で開始していました。 <strong>ルーティン</strong> を使うと、トリガーが発生したとき、つまり指定時刻、cron スケジュール、またはイベントの到着時に、Microsoft Foundry がエージェントを呼び出すように設定できます。このレッスンでは、小さな「スタンドアップダイジェスト」エージェントを作成し、1回限りのルーティンと cron ルーティンから実行して、実行履歴を確認し、すべてを削除します。

## 検証済みの内容

| 項目 | 状態 |
|------|--------|
| オフラインテスト (`tests/test_routines.py`)：YAML スキーマ、cron の最小間隔、ヘルパーロジック、README のコマンド、識別子なし | ローカルで合格。CI ではすべての pull request で実行 |
| Python SDK を使ったエージェントとルーティンの作成。1回限りのルーティンと `*/5` cron ルーティンはそれぞれ起動して完了 `enable`, `disable`, `dispatch`, `list`, `delete` | 2026年12月10日にライブ実行 |
| `azd ai routine create --file`, `show`, `delete` | ライブ実行では `list` ルーティンが存在しているのに「No routines found」が返されました。SDK を使って `list` (「 [トラブルシューティング](#troubleshooting)) |
| ルーティン実行に対するエージェントの応答を読む | **未検証.** 実行レコードには `response_id`が含まれますが、テストでは Responses API から取得すると 404 が返されました |
| イベントトリガー (`github_issue`Teams `custom`) | **未実行.** GitHub または Teams への接続が必要です。Learn の情報に基づいて説明しています |
| `azd ai routine update`、および `create` 次のフラグを指定して `--trigger/--at/--time-zone` 実行 | <strong>ライブでは未実行</strong> |

## 学習目標

- ルーティンとは何か、また何ではないかを説明する。
- トリガー（ (1回限り、繰り返し、イベント) ）を選択し、その制限を守る。
- YAML ファイルとしてルーティンを記述するか、コマンドラインまたは Python から作成する。
- 実行履歴を確認し、ルーティンを一時停止し、 <strong>削除</strong> して、トークンの消費を止める。

## 前提条件

- レッスン 1～2： (プロンプトエージェント) と、ホスト型のケースでは、 [レッスン 4](../lesson-4-agentdeployment/README.md) および [レッスン 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry プロジェクトと、 `gpt-5.1` デプロイ。 [サポートされているリージョン](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (（英国西部、スイス西部、日本西部、UAE 北部、ノルウェー東部を除く）).
- プロジェクトで **Foundry ユーザー** ロール (以上) が必要です。
- Python 3.12 以降、Azure CLI (`az login`) および Azure Developer CLI (`azd`) （routines 拡張機能付き）： `azd ext install azure.ai.routines`.

> **コスト.** ルーティンを削除するまで実行が繰り返され、そのたびにモデルが実行されます。作成したルーティンはすべて削除してください。 [クリーンアップ](#clean-up) セクションを最後ではなく、最初から念頭に置いてください。

## 1. ルーティンとは

ルーティンとは、保存されたルールです。 **1つのトリガー** と **1つのアクション**. トリガーが発生すると、Foundry は保存された入力を使ってエージェントを呼び出します。ルーティンは次のものではありません。

| ルーティンではないもの | 理由 |
|-----------|-----|
| エージェント間の [A2A](../lesson-7-multi-agent-a2a/README.md) 呼び出し | A2A は、待機している間に1つのエージェントが別のエージェントを呼び出すものです。ルーティンには呼び出し元はありません。後でプラットフォームが呼び出し元になります。 |
| CI ジョブや、自分のマシン上の cron | エージェントの ID を使って Foundry 上で実行されるため、ノート PC の電源が切れていても動作します。 |
| ホスト型エージェント自身のループ | ホスト型エージェントは呼び出されるとコードを実行します。ルーティンは、 <em>いつ</em> 呼び出すかを決めます。ホスト型エージェント専用のリマインダーツールを使えば、エージェント自身がスケジュールを設定できます。 |

### トリガー

| トリガー `type` | 発生タイミング | 制限 |
|----------------|-------|--------|
| `schedule` | 5フィールドの cron 式に基づく | 実行間隔は最低5分 (サービスによって拒否されます `*/2 * * * *`); `time_zone` 必須 (IANA または Windows のタイムゾーン名) |
| `timer` | UTC オフセットを含む ISO 8601 形式の日時に1回実行 | 1回限り。繰り返しません |
| `github_issue` | issue が開かれたとき、または閉じられたとき | GitHub 接続、オーナー、リポジトリが必要です。また、 `issue_event` |
| `custom` (Teams 接続) | 新しいチャネルメッセージが届いたとき | Teams 接続とチャネルの詳細が必要です |

### アクション、入力、ID

- アクションは `invoke_agent_responses_api` (Responses プロトコル) または `invoke_agent_invocations_api`です。ターゲットの指定には、次のいずれか1つだけを使います。 `agent_name` または `agent_endpoint_id`。プロンプトエージェントとホスト型エージェントは動作しますが、ワークフローエージェントは動作しません。
- `input` がエージェントに渡される内容です。イベントトリガーでは、イベントのペイロードがこれに置き換わります。
- 既定ではルーティンは **エージェントの ID**. `authorization.identity: creator` で実行されます。自分の ID を使うように設定できるのは、ルーティンの作成時のみです。
- ディスパッチに失敗すると、 (最大5回)再試行されます。エージェントが作業を完了したときではなく、エージェントのエンドポイントが 2xx ステータスで呼び出しを受け付けたときに、実行は完了としてマークされます。

### YAML ファイルとコマンドライン、どちらを使う？

| 使用対象 | 使用する場面 |
|-----|------|
| YAML ファイル (`--file`または `manage_routines.py create FILE`) | レビューしやすく、繰り返し使え、ソース管理に追加できる |
| フラグ (`azd ai routine create --trigger ...`) | 手早い実験 |

**フィールド名はツールによって異なる.** 次のファイルでは [`routines/`](../../../lesson-10-routines/routines) camelCase の名前を `azd` 使いますが、 (`cronExpression`, `timeZone`, `agentName`). `azd` 拒否されます snake_case （ `--file` テストでは snake_case が使われました。REST API と Python SDK では snake_case (`cron_expression`)を使うため、 `manage_routines.py` が変換してくれます。

## 2. 対象のエージェントを作成する

サンプルエージェントは指示のみで動作します。いくつかのメモを3つの箇条書きによるスタンドアップダイジェストにまとめます。エンドポイントを設定してから作成してください。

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

## 3. 送信せずにルーティンをプレビューする

`--dry-run` ファイルを検証し (、cron の最小間隔、タイムゾーン、トリガー1つ、エージェントフィールド1つを確認して) SDK の本文を出力します。何も作成されません。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 5分後に1回実行する

`--run-in-minutes` ファイル内の仮の日付を、UTC で「現在時刻から N 分後」に置き換えます。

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

作成直後から `runs` 実行が1件表示され、 `Running` フェーズは `queued`です。時刻が過ぎてから再度確認すると、 `Finished` / `completed`に変わり、 `attempt_source` `timer_delivery`、 `response_id` 、 `task_id`が表示されます。テストでは、実行はトリガー時刻のおよそ1秒後に終了しました。

次を使うと、ルーティンをオンデマンドで起動できます。 `dispatch`。入力はこの実行にのみ適用されます。

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. スケジュールに沿って実行し、その後一時停止する

平日のルーティンを作成して一覧表示し、その後無効化してから再度有効にします。無効化されたルーティンは実行されません。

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

2つの `*.disabled.yaml` ファイルは、次を使って作成したルーティンを示しています。 `enabled: false`：金曜日のまとめと、次を使うものです。 `authorization.identity: creator`。無効状態で作成し、次を使って内容を確認してから、 `show`必要な場合にのみ有効化してください。

## 6. 同じ操作を `azd`

`azd` でも行う (`-p`。コマンドにはプロジェクトのエンドポイントが必要です。 `azd ai project set`) また、サインイン済みの `az` セッションも必要です。マシンの動作が遅い場合、Azure CLI のトークンがキャッシュされるまでは、初回の呼び出しがサインインエラーになることがあります。まず `az account get-access-token` を実行してから再試行してください。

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

フラグは、たとえば `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`のように手早い実験に使えます。トリガーの種類、アクションの種類、ディスパッチ ID は作成時にのみ設定できます。 `update` で、その他の項目を変更します。詳細な一覧は `azd ai routine create --help` を実行してください。

## クリーンアップ

まず **ルーティンを削除し、次にエージェントを削除する**. ルーティンを残しておくと、存在しなくなったエージェントに対して実行され続けたり、エージェントが存在する場合にはトークンを消費し続けたりします。作成されなかった名前は「not found」と表示されるだけです。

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

`list` エージェントを削除する前に、自分のものが何も表示されないことを確認してください。

## オフライン部分をテストする

リポジトリのルートから実行します。 `python -m unittest discover -v -s tests -p test_routines.py`Azure へのアクセスは不要です。

## トラブルシューティング

| 症状 | 原因と対処法 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | cron の間隔が5分未満です。 `*/5` これ以上遅い間隔を使ってください。 |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 作成コマンドに `azd` を指定しています。 snake_case ファイルを指定してください。camelCase を使うか、次を使って作成してください。 `manage_routines.py`. |
| `azd` 次のエラーで失敗する： `AzureDeveloperCLICredential: exit status 1` | トークン取得が `az` 遅い。 `az account get-access-token` を一度実行してから再試行してください。 |
| `azd ai routine list` 「No routines found」と表示される | サービスにルーティンがあった状態で、バージョン 1.0.0 にて確認されました。次を使ってください。 `python manage_routines.py list`. |
| 1回限りのルーティンが実行されない | `at` が過去の日時である、UTC オフセットがない、またはルーティンが無効になっています。 |
| 実行の `response_id` | 取得時に 404 が発生する `runs` テストで確認されました。代わりに、実行レコードを次から読み取ってください。 |
| アクセス許可エラー | プロジェクトで Foundry ユーザー以上のロールが必要です。 |

## 次のステップ

- ルーティンの実行、コスト、失敗を次で監視する： [レッスン 12：本番環境の監視](../lesson-12-production-monitoring/README.md).
- エージェント間呼び出しと比較する： [レッスン 7：A2A](../lesson-7-multi-agent-a2a/README.md).

## ソース

- [ルーティンを使ってエージェントを実行する (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ホスト型エージェント向けリマインダーツール (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->