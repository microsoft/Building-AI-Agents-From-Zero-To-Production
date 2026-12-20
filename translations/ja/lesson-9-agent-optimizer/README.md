# レッスン 9: Agent Optimizer でエージェントを最適化する (プレビュー)

「 [レッスン 3](../lesson-3-agent-evals/README.md) 」ではエージェントを評価しました。ここでは Microsoft
Foundry <strong>に改善してもらいます</strong>. 。「 **エージェント オプティマイザー** 」は小規模なテストセットに対してエージェントを実行し、
回答を採点して、より良い構成を提案し、それらも採点して、最良のものを知らせます。
最良のものを確認して適用し、再デプロイします。

> **プレビュー.** エージェント オプティマイザーと `azd ai agent optimize` コマンドは <strong>プレビュー</strong>
> (Microsoft Learn の確認日: 2026 年 12 月 10 日)です。つまり、コマンド、フラグ、出力はリリースごとに
> 変更される場合があります。また、
> [Microsoft Azure プレビューの追加使用条件](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> が適用され、サブスクリプションが利用許可の対象である必要がある場合があります。 (Learn には、HTTP 400 エラーとして
> `optimize` 「サブスクリプションが許可リストにありません」)と記載されています。フラグを使う前に、ツールのバージョンを固定し、
> `azd ai agent optimize --help` 利用条件を再確認してください。実行のたびに **モデルと
> エージェント**, が呼び出され、料金が発生します。

> **このリポジトリで検証した内容.** 2026 年 12 月 10 日に、 `azd` 1.40.2 と
> `azure.ai.agents` 1.3.1 を使って、init、deploy、invoke、 `optimize` (直接指定フラグ、 `gpt-5.1` 両方の
> モデル、候補 2 件、), `status`, `status --candidate`, `list`, `download`, `apply`を含め、
> 再デプロイ、最良の候補の invoke、クリーンアップ コマンド (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **は実際には検証していません:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`。また、実行中のジョブに対する `cancel` 処理
> (完了済みジョブの cancel はエラーを返します)。オフライン テストでは、コマンド、フラグ、サンプル ファイルを確認しています。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- エージェント オプティマイザーが何を変更するか説明する (指示、ツールの説明、モデル、) そして何を
  変更しないか (コード、ツールのロジック、パラメーターの型).
- ホスト型エージェントを <strong>オプティマイザーに対応させる</strong> ために `load_config()` と `.agent_configs/baseline/` フォルダーを使う。
- タスク単位の基準を含む小さな評価データセットを作成し、ベースライン、データセット、
  評価器、目標、候補、状態、適用またはデプロイ、ダウンロード、キャンセル、一覧表示の一連の処理を実行する。
- 結果の表を読み、スコアの向上が本物かどうか判断する。
- 「 <strong>最適化</strong>, <strong>自分で指示を編集する</strong> と **レッスン 3 の評価を実行する**.

---

## 前提条件

1. [レッスン 3](../lesson-3-agent-evals/README.md) (の評価) と
   [レッスン 4](../lesson-4-agentdeployment/README.md) (では、ソースからホスト型エージェントをデプロイしました。).
2. ホスト型エージェントが利用可能なリージョンの Microsoft Foundry プロジェクト
   [ホスト型エージェント](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   の最適化は、ホスト型エージェントが利用可能なすべての場所で使えます。ただし、ノルウェー東部は除きます。
3. ロール: **Foundry User** プロジェクトに対する (デプロイ、呼び出し、最適化の実行)プロジェクト
   の作成やモデル デプロイには、さらに強い権限が必要です。 (Owner、または Contributor とロール割り当てロール).
4. プロジェクト内の **`gpt-5.1` デプロイ** を使います。このレッスンでは、エージェントに <em>評価モデル</em>
   (が回答を採点し、) 最適化モデル <em>が候補を作成します</em> (。)3 つすべてに `gpt-5.1` を使います。
   モデルの [廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   を確認してから、モデルを前提に計画してください。
5. ツール: Azure CLI、 (`az login`), **Azure Developer CLI (`azd`) 1.40.2** と
   **`azure.ai.agents` 1.3.1** 拡張機能 (`azd extension install azure.ai.agents`)、Python 3.12 以降。
6. **コスト.** タスク 8 件、評価器 1 つ、候補 2 件で 1 回実行すると、エージェントは
   (ベースライン 1 件 + 候補 2 件) x 8 行で評価され、判定役がすべての回答を採点します。Learn の見積もり計算式は
   「 [エージェント オプティマイザーのコストとトークン使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   」に記載されています。見積もりもポータルの数値も支出上限ではありません。作成したリソースは削除してください。 (「
   [クリーンアップ](#clean-up)).

> **安全第一.** 実行中、オプティマイザーは <strong>エージェントのツールを実際に呼び出します</strong>, 。その際、
> エージェントの権限が使われます。実システム内で何かを書き込んだり、送信したり、削除したりするツールを持つエージェントは、絶対に最適化しないでください。
> このレッスンのツールは、架空のインメモリ データを読み取るだけです。

---

## 1. オプティマイザーが行うこと (と行わないこと)

オプティマイザーには、 <strong>ベースライン</strong> (（現在エージェントが読み込んでいる構成）)、 <strong>データセット</strong>
(（チェック項目付きのタスク）、), <strong>評価器</strong> (（採点方法）) 、および <strong>目標</strong>. を渡します。すると、次のループを実行します。

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| 変更するもの | 変更しないもの |
| --- | --- |
| <strong>指示</strong> (`instructions.md`) | Python コード、フレームワーク、ホスティング アダプター |
| <strong>ツールの説明</strong> とパラメーターの説明 (`tools.json`) | ツールのロジック、パラメーターの型、既定値、必須フィールド |
| <strong>スキル</strong> (（ `skills/` フォルダー。ホスト型エージェントのみ対象。このレッスンでは使用しません）) | データ、ナレッジ ソース、インフラストラクチャ |
| <strong>モデル</strong> (（検索対象となる他のデプロイを指定した場合のみ） `--target-model`) | データセットと評価器 |

エージェントは起動時に `load_config()` を呼び出します。実行中でなければベースラインが返されます。実行中は、サービスが
同じコードに *候補を適用するため、* 試すためにコードを編集する必要はありません。

### どの種類のエージェントを使うか

Learn の概要によると、 **プロンプト エージェント** は Foundry ポータルから最適化します。 (「 <strong>最適化</strong>
」タブを使います。) 一方、 <strong>ホスト型エージェント</strong> は Azure Developer CLI から最適化します。このレッスンでは CLI を使うため、対象は
小さな <strong>ホスト型エージェント</strong>. です。プロンプト エージェントはコードを変更する必要がなく、送信前にポータルでコスト見積もりを確認できます。
そのため、後でプロンプト エージェントを試す際は、まずポータルを使うとよいでしょう
([クイックスタート: プロンプト エージェントを最適化する](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 最適化、手動編集、それとも評価？

| 状況 | 使うもの |
| --- | --- |
| エージェントの性能がまだ分からない | まず [レッスン 3](../lesson-3-agent-evals/README.md) の評価を行います。信頼できるベースラインなしで最適化すると、費用が無駄になります。 |
| 明確なバグが 1 つある (口調が不適切、ルールが欠けている) | 自分で指示を編集します。より速く、無料です。 |
| タスク全体に小さな弱点が複数ある、またはいくつかの書き換えやモデルを公平に試したい | オプティマイザー。同じデータセットで各候補をテストします。 |
| 弱点がツールのコード、データ、または検索にある | コードまたはデータを修正します。オプティマイザーが変更するのは、モデルが読み取る内容だけです。 |
| エージェントのスコアがすでに上限に近い | 改善の余地はありません。Learn では 0.03 未満の改善を「ノイズ」としています。 |

---

## 2. サンプル: 意図的に弱くしたオンボーディング エージェント

`onboarding-agent/` は架空の企業向けの小さなホスト型エージェントです。 (Contoso)。エージェントには 3 つの
読み取り専用ツール (（同僚を検索、学習パスを検索、チェックリストを取得）)があります。ベースラインは、
最適化で改善できるよう、意図的に弱くしてあります。

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` が統合全体です。

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

ベースラインの指示には「10 語以内」とあるため、エージェントはチェックリストを列挙できず、
動作するコードも返せません。そのため、各タスクの `ground_truth` に対する網羅性が低くなります。これがオプティマイザーで埋めるギャップです。

### データセット

データセットは **JSONL**: 形式で、各行に一意の `name`と `query`、任意のタスク単位の
`criteria` (が含まれます。各 `name` には、具体的でテスト可能な `instruction`)を指定します。選択した評価器はすべての
タスクで実行され、基準によってタスクごとのチェックが追加されます。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

学習中は 3～10 件にします。エッジ ケースも含めてください。 (たとえば、未知のトピックや、対象範囲外の
リクエスト)などです。弱い指示では、こうしたケースで失敗するためです。

---

## 3. 実習

すべての操作を `lesson-9-agent-optimizer`から実行します。 <strong>新しく一意のエージェント名</strong>. を使ってください。Foundry エージェント
はプロジェクト内で名前が一意であるため、同じ名前を再利用すると、そのエージェントの新しいバージョンが作成されます。

### 手順 1. azd プロジェクトを作成し、ベースラインをデプロイする

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*実行結果: ベースラインは簡潔に、10 語以内で回答します。.*

> もし `init` でログインしていないと表示されたり、GitHub からテンプレートを複製しようとしたりする場合は、
> Git リポジトリ内で (（このコースのクローン）) 実行して再試行してください。 `--debug` を使った場合、こちらの環境では成功しました。
> 通常の呼び出しでは成功しませんでした。これは環境内での不安定なサインインによるもので、文書化された動作ではありません。

### 手順 2. オプティマイザーを実行する

最も簡単な方法は、データセットと評価器を直接渡すことです。 `builtin.task_adherence` は
エージェントが指示どおりに動作したかを判定し、 `builtin.response_completeness` は各回答を
行の `ground_truth`と比較します。これにより、ベースラインが簡潔すぎることが明らかになります。

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| フラグ | 意味 |
| --- | --- |
| `--dataset` | ローカル JSONL ファイル、または登録済みデータセットを `name:version`. |
| `--evaluator` | 組み込みまたはカスタムの評価器。複数追加するには、このフラグを繰り返します。 |
| `--eval-model` | 回答を <strong>採点する</strong> モデル。 |
| `--optimize-model` | 候補を <strong>作成する</strong> モデル (`gpt-5.1` （このコースでは）)必須です。 |
| `--goal` | `improve_quality` (既定値) または `reduce_cost`. |
| `--max-candidates` | 生成する候補の数。Learn によると、2 件の場合は約 5～10 分かかります。既定値は 5 件です。 |
| `--target-model` | 配信モデルとして検索する他のデプロイ。 `--goal reduce_cost`と一緒に使います。エージェントの現在のモデルと同じモデルは除外されます。 |
| `--no-wait` | 送信後、待機せずに操作 ID を返します。 |

> `azd` 1.40.2 では、 `azure.ai.agents` 1.3.1 **を使うと、従来のエージェントは拒否されます。 `eval.yaml`**. 以前の
> 資料に記載がある場合は、 `azd ai eval init` (を使って評価を作成します。
> [評価データセットと評価器を作成する](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> を渡すか、 `--eval <name>`を最適化リクエスト ファイルとともに使います。 `--config` 。

### 手順 3. 実行を確認する

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

タスク 8 件、候補 2 件の場合、実行には約 8～16 分かかります。検証が完了する前に検索が停滞すると、候補の状態が `-`
となる場合がありますが、実行自体は成功します。

### 手順 4. 候補を確認する

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 手順 5. 最良の候補を適用し、差分を確認して、再デプロイする

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` は候補を `.agent_configs/<candidate-id>/` に書き込み、 `azd deploy` それをデプロイします。
`azd ai agent optimize deploy --candidate <candidate-id>` はファイルに触れず、API を通じて直接バージョンを作成します。
Learn では、 `apply` その後に `deploy` を使うことを推奨しています。手早い
テスト以外では、変更を確認でき、ソース管理に含められるためです。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 手順 6. ベースラインと最適化後を比較する

同じ質問をもう一度実行し、手順 1 の結果と比較します。

### 手順 7. 実行を管理する

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` は、ジョブがキュー内または進行中の場合にのみ機能します。 `download` は、候補が宣言するファイルを
取得します。 (たとえば、トレース分析レポート)です。パスは
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 結果を読む

検証時の実際の実行結果 (タスク 8 件、評価器 2 つ、 `--max-candidates 2`、約 16 分):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

読み取り方:

- スコアは0.0から1.0までの複合指標です。Learnでは0.03未満の向上はノイズとして扱います。この向上幅
  (+0.28) は大きいものの、対象は **8個のタスク**, なので、証拠ではなくシグナルとして捉えてください。
- <strong>タスクあたりのコスト</strong> も重要です。勝者のタスクあたりのコストはベースラインの約2.7倍です。
- **デプロイする前に差分を確認する.** 勝者の指示は1行から約66行に増え、
  データセットから引用した名前や回答が含まれていました。これは <strong>テストセットへの過学習</strong>.
  です。適用後のエージェントを、オプティマイザーが一度も見ていないタスクで再テストしてください。 (保留したファイル、またはレッスン3の
  評価) を使ってからリリースしてください。
- すべての候補のスコアがベースラインを下回る場合は、デプロイしないでください。それも妥当な結果です。
- ベースラインのスコアがすでに1.0の場合、ジョブは早期に停止します。 (「すべての候補がすでに
  満点を達成している」)状態です。2回の検証実行でこの現象が確認されました。ベースラインがすでに評価基準を満たしていると、
  オプティマイザーには改善の余地がありません。データセットを難しくするか、最適化を見送ってください。

検証から得られた実用的な知見：

- `builtin.task_adherence` だけで簡潔なベースラインが1.0を獲得しました。エージェントは指示に従っていたためです。
  を追加し、 `builtin.response_completeness` と `ground_truth` を各行に加えることで、弱点が
  明らかになりました。改善したい対象を測定する評価器を選んでください。
- ダウンロードしたタスクごとの結果では、評価者の根拠にタスクレベルの
  `criteria`は記載されていませんでした。そのため、それだけに頼らず、 `ground_truth` と評価器を使用してください。
- ある実行では、ツールのみを使う候補のスコアがベースラインを下回りました。候補の性能が悪化することもあります。
- `apply` が `.agent_configs/<candidate>/`を作成し、 `baseline_opt_<job>` バックアップフォルダーを用意して、
  `OPTIMIZATION_CANDIDATE_ID` をサービスの下に設定します。 `env` にある `azure.yaml`ため、
  `load_config()` は `azd deploy <service-name>`.
- CLIは `metadata.yaml` をキー名として書き換えます。 `tool_file` (単数形).
- `azd ai agent init` はプロジェクトのエンドポイントを `azure.yaml`に書き込みました。このファイルはソース管理の対象外にしてください。

---

## 後片付け

オプティマイザーの実行によって、プロジェクト内にリソースが残ります。完了したら削除してください。

```bash
azd ai agent delete <service-name> --force --no-prompt
```

azdプロジェクトのフォルダーから実行してください。 `<service-name>` は、 `services:` 内にあるキーです。 `azure.yaml`,
これはデプロイ済みエージェントの `name:`とは異なる場合があります。azdでは、エージェント名がサービス名と異なる場合は拒否されます。
エージェントを呼び出した後は `--force` を保持してください。これがないとセッションによって削除がブロックされ、サービスがHTTP 409を返すことがあります。
HTTP 409を返すことがあります。

作成されるのはエージェントだけではありません。ジョブごとに <strong>評価</strong>
(`agent_optimization_eval_...`)が1つ、 `opt-inline-...` <strong>データセット</strong>, が1つ登録され、 `eval-data-<timestamp>`
評価実行ごとにデータセットが1つ作成されます。このレッスンの検証では、3つのジョブによって評価が3件、
データセットが43件 (評価実行が40回)残りました。評価コマンドは `azure.ai.evaluations`
拡張機能から、データセットのコマンドは別の `azure.ai.dataset` 拡張機能から提供されます。どちらも
<strong>ベータ版</strong>, であり、 `microsoft.foundry` パッケージには含まれていません。インストールしてから、azdプロジェクトのフォルダーに残った
リソースを削除してください。

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

評価を削除すると実行履歴は削除されますが、データセットは残ります。そのため、両方を削除してください。 `eval-data-`
プレフィックスは、他の `azd ai eval` ワークフローが残したデータセットにも使われます。たとえば
[レッスン13](../lesson-13-agent-cicd/README.md)などです。プレフィックスで削除する前にデータセットを開き、行と作成
時刻を確認してください。1.3.1には `optimize delete` コマンドがないため、ジョブは
`optimize list` 履歴に残ります。

---

## トラブルシューティング

| 症状 | 考えられる原因 | 対処方法 |
| --- | --- | --- |
| `optimize` がHTTP 400を返す | サブスクリプションがプレビューで許可されていない | Microsoftの担当者にアクセス権を依頼してください (Learn). |
| `legacy optimization/eval configuration is not supported` | レガシーエージェント `eval.yaml` または `--config` トップレベルに `agent` キーを持つファイル | フラグ、 `--eval`または現在の最適化リクエストファイルを使用してください。 |
| `a dataset is required` / `at least one evaluator is required` | がない `--dataset` または `--evaluator` | 両方を渡してください。 |
| `optimization_model ... required` | がない `--optimize-model` | デプロイ済みの `gpt-5.1` モデルを渡してください。 |
| 起動時に設定が見つからない | `.agent_configs/baseline` がデプロイされていない | フォルダーを `main.py` の隣に置き、 `.agentignore`. |
| ジョブが停止したまま | サービスの問題 | `azd ai agent optimize cancel <operation-id>` 再試行してください。 |
| HTTP 429 | 共有モデルのクォータ | 待ってから再試行してください。行数と候補数を減らしてください。 |

---

## 参考資料

- [エージェントオプティマイザーとは？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [エージェントをオプティマイザー対応にする](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [エージェントの指示、スキル、ツール、モデルを最適化する](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [評価データセットと評価器を作成する](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [エージェントオプティマイザーのコストとトークン使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [クイックスタート：ホストされたエージェントを最適化する](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 次のステップ

- 戻る： [レッスン3：エージェントの評価](../lesson-3-agent-evals/README.md) より強力な評価器を作成します。
- 次へ： [レッスン12：本番環境の監視](../lesson-12-production-monitoring/README.md) 最適化したエージェントを本番環境で監視します。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->