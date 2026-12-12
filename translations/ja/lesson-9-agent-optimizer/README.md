# レッスン9：Agent Optimizerでエージェントを最適化する (プレビュー)

レッスン [3](../lesson-3-agent-evals/README.md) ではエージェントを評価しました。今度はMicrosoft
Foundryに <strong>改善させます</strong>. 「 <strong>エージェントオプティマイザー</strong> は小さなテストセットに対してエージェントを実行し、
回答を採点して、より良い構成を提案し、それらも採点して、最良のものを知らせます。
最良の構成を確認して適用し、再デプロイします。

> **プレビュー.** エージェントオプティマイザーと `azd ai agent optimize` コマンドは <strong>プレビュー</strong>
> (Microsoft Learnの確認日：2026年12月10日)。つまり、コマンド、フラグ、出力はリリースによって
> 変更される可能性があり、
> [Microsoft Azure プレビューの追加使用条件](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> が適用されます。また、利用するにはサブスクリプションが許可リストに登録されている必要がある場合があります (LearnではHTTP 400が
> `optimize` 「サブスクリプションが許可リストに登録されていない」として報告されています)。フラグを使う前に、ツールのバージョンを固定し、
> `azd ai agent optimize --help` の内容を再確認してください。実行のたびに **モデルと
> エージェントが呼び出されるため**, 、料金が発生します。

> **このリポジトリで検証した内容.** 2026年12月10日に `azd` 1.40.2および
> `azure.ai.agents` 1.3.1を使って実際に実行：初期化、デプロイ、呼び出し、 `optimize` (個別のフラグ、 `gpt-5.1` 両方の
> モデル、候補2件、), `status`, `status --candidate`, `list`, `download`, `apply`、
> 勝者の再デプロイと呼び出し、およびクリーンアップコマンド (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **実行による検証なし:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`、ならびに `cancel` 実行中のジョブに対する
> (完了済みジョブのキャンセルはエラーを返す)。オフラインテストでは、コマンド、フラグ、サンプルファイルを確認します。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- エージェントオプティマイザーが変更するものを説明する (指示、ツールの説明、モデル) と、変更しないものを説明する
  決して変更しないもの (コード、ツールのロジック、パラメーター型).
- ホスト型エージェントを <strong>オプティマイザー対応に</strong> するために `load_config()` と `.agent_configs/baseline/` フォルダーを使う。
- タスク単位の基準を含む小さな評価データセットを作成し、ループを実行する：ベースライン、データセット、
  評価器、目標、候補、状態、適用またはデプロイ、ダウンロード、キャンセル、一覧表示。
- 結果テーブルを読み、スコアの向上が実際のものか判断する。
- 次のどちらを選ぶか判断する： <strong>最適化する</strong>, <strong>指示を自分で編集する</strong> 、または **レッスン3の評価を実行する**.

---

## 前提条件

1. [レッスン3](../lesson-3-agent-evals/README.md) (での評価) および
   [レッスン4](../lesson-4-agentdeployment/README.md) (では、ソースからホスト型エージェントをデプロイしました).
2. ホスト型エージェントが利用可能なリージョンのMicrosoft Foundryプロジェクト
   [ホスト型エージェントは](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Hosted Agentの最適化は、Norway Eastを除く、ホスト型エージェントが利用可能なすべてのリージョンで利用できます。
3. ロール： **Foundry User** プロジェクトで (デプロイ、呼び出し、最適化の実行を行うため)プロジェクトまたはモデルのデプロイを作成するには、より強い権限が必要です。
   プロジェクトまたはモデルのデプロイには、さらに (Owner、またはContributorとロール割り当てロール).
4. プロジェクト内の **`gpt-5.1` デプロイ。** このレッスンではエージェントにこれを使用し、 <em>評価モデルが</em>
   (回答を採点し、) さらに <em>最適化モデルが</em> (候補を作成します)。3つすべてに `gpt-5.1` を使用してください。
   モデルを使う前に、 [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   を確認してください。
5. ツール：Azure CLI、 (`az login`), **Azure Developer CLI (`azd`) 1.40.2** および
   **`azure.ai.agents` 1.3.1** 拡張機能 (`azd extension install azure.ai.agents`)、Python 3.12以降。
6. **コスト.** タスク8件、評価器1つ、候補2件で1回実行すると、エージェントは次の回数評価されます。
   (ベースライン1件＋候補2件) ×8行で、判定モデルがすべての回答を採点します。Learnの見積もり計算式は
   に記載されています： [Agent optimizerのコストとトークン使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   見積もりもポータルの表示額も支出上限ではありません。作成したリソースは削除してください (「
   [クリーンアップ](#clean-up)).

> **まず安全を確保.** 実行中、オプティマイザーは <strong>エージェントのツールを実際に呼び出します</strong>, 。その際、
> エージェントの権限が使われます。実システムで何かを書き込む、送信する、または削除するツールを持つエージェントは、決して最適化しないでください。
> このレッスンのツールは、メモリ内の架空データを読み取るだけです。

---

## 1. オプティマイザーが行うこと (と行わないこと)

オプティマイザーに渡すのは、 **ベースライン、** (つまり現在エージェントが読み込む構成)、 **データセット、**
(チェック条件付きのタスク), **評価器、** (採点方法) 、そして **目標です。**. その後、次のループを実行します：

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
| <strong>指示</strong> (`instructions.md`) | Pythonコード、フレームワーク、ホスティングアダプター |
| <strong>ツールの説明</strong> およびパラメーターの説明 (`tools.json`) | ツールのロジック、パラメーター型、既定値、必須フィールド |
| <strong>スキル</strong> (ホスト型エージェントのみの `skills/` フォルダー。このレッスンでは使用しません) | データ、ナレッジソース、インフラストラクチャ |
| <strong>モデル</strong> (検索対象として他のデプロイを指定した場合に限る `--target-model`) | データセットと評価器 |

エージェントは起動時に `load_config()` を呼び出します。実行中のジョブがなければベースラインを返し、実行中は
サービスが <em>同じコード</em> に候補を適用するため、候補を試すためにコードを編集する必要はありません。

### どのエージェントの種類を使うか？

Learnの概要によると、 <strong>プロンプトエージェント</strong> はFoundryポータルから最適化し、 (一方、 <strong>最適化</strong>
タブを使います) 。そして <strong>ホスト型エージェント</strong> はAzure Developer CLIから最適化します。このレッスンではCLIを使うため、対象は
小規模な **ホスト型エージェントです。**. プロンプトエージェントはコード変更が不要で、ポータルには送信前にコスト見積もりが表示されます
。後でプロンプトエージェントにポータルを試すのがよい理由です
([クイックスタート：プロンプトエージェントを最適化する](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 最適化、手動編集、それとも評価？

| 状況 | 選ぶもの |
| --- | --- |
| エージェントの性能がまだ分からない | まず [レッスン3の](../lesson-3-agent-evals/README.md) 評価を行います。信頼できるベースラインなしで最適化しても、費用が無駄になります。 |
| 明確な不具合が1つある (口調が違う、ルールが欠けている) | 指示を自分で編集します。より速く、無料です。 |
| 複数のタスクに小さな弱点がある、または複数の書き換えやモデルを公平に試したい | オプティマイザー：すべての候補を同じデータセットでテストします。 |
| 弱点がツールのコード、データ、検索にある | コードまたはデータを修正します。オプティマイザーが変更するのはモデルが読む内容だけです。 |
| エージェントのスコアがすでに上限に近い | 改善の余地はありません。Learnでは0.03未満の改善を「ノイズ」としています。 |

---

## 2. サンプル：意図的に弱くしたオンボーディングエージェント

`onboarding-agent/` は架空の会社向けの小規模なホスト型エージェントです (Contoso)。読み取り専用のツールが3つあります
同僚を検索する、学習パスを検索する、チェックリストを取得する (。ベースラインの弱点は)目的：オプティマイザーが修正できるようにするためです。
：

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

ベースラインの指示に「10語以内」とあるため、エージェントはチェックリストを列挙したり、
動作するコードを返したりできず、各タスクの `ground_truth` に対する網羅性が低くなります。オプティマイザーが埋めるのはこのギャップです。

### データセット

データセットは、 **JSONL**: 形式で、1行に1タスクを記述します。各タスクには一意の `name`、 `query`、および任意のタスク単位の
`criteria` (があり、それぞれに `name` 具体的でテスト可能な `instruction`)が付属します。選択した評価器はすべての
タスクに対して実行され、基準によってタスクごとのチェックが追加されます。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

学習中はタスクを3～10件に絞ります。エッジケースも含めましょう。 (未知のトピック、範囲外の
リクエスト)などです。弱い指示はそうしたケースで問題になるためです。

---

## 3. 実践

すべての操作は `lesson-9-agent-optimizer`から実行します。 <strong>新しく一意なエージェント名を</strong>. Foundryエージェントでは
プロジェクト内で名前が一意であるため、同じ名前を再利用するとそのエージェントの新しいバージョンが作成されます。

### 手順1. azdプロジェクトを作成し、ベースラインをデプロイする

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

*確認結果：ベースラインは簡潔に、10語以内で回答します.*

> もし `init` が未ログインと表示する、またはGitHubからテンプレートを複製しようとする場合は、
> コースを複製した (Gitリポジトリ内で実行して) 再試行してください。 `--debug` を使うと、こちらの環境では成功しました
> 。通常の呼び出しが失敗した環境依存のサインイン問題であり、文書化された動作ではありません。

### 手順2. オプティマイザーを実行する

最も簡単な方法は、データセットと評価器を直接渡すことです。 `builtin.task_adherence` は
エージェントが要求されたことを実行したか判定し、 `builtin.response_completeness` は各回答を
行の `ground_truth`と比較します。これにより、簡潔すぎるベースラインが明らかになります。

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
| `--dataset` | ローカルのJSONLファイル、または次のような登録済みデータセット： `name:version`. |
| `--evaluator` | 組み込みまたはカスタム評価器。フラグを繰り返して追加できます。 |
| `--eval-model` | 回答を <strong>採点する</strong> モデル。 |
| `--optimize-model` | 候補を <strong>作成する</strong> モデル (`gpt-5.1` このコースでは)必須です。 |
| `--goal` | `improve_quality` (既定値) または `reduce_cost`. |
| `--max-candidates` | 生成する候補の数。Learnによると、2件で約5～10分かかります。既定値は5件です。 |
| `--target-model` | 配信モデルとして検索する他のデプロイ。 `--goal reduce_cost`と併用します。エージェントの現在のモデルと同じモデルは除外されます。 |
| `--no-wait` | 送信後、待機せずに操作IDを返します。 |

> `azd` 1.40.2では `azure.ai.agents` 1.3.1 **従来のエージェントを拒否します `eval.yaml`**. 古いメモに
> とあれば、次を使って評価を作成してください： `azd ai eval init` (「
> [評価データセットと評価器を作成する](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> 次に `--eval <name>`を渡すか、 `--config` 最適化リクエストファイルで実行してください。

### 手順3. 実行を監視する

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

タスク8件に対する候補2件の実行には、約8～16分かかります。検証の完了前に検索が停滞すると、候補の状態が `-`
になることがありますが、実行自体は成功します。

### 手順4. 候補を確認する

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 手順5. 勝者を適用し、差分を確認して再デプロイする

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 候補を `.agent_configs/<candidate-id>/` に書き込み、 `azd deploy` デプロイします。
`azd ai agent optimize deploy --candidate <candidate-id>` ファイルに触れずに、API経由で直接バージョンを作成します。Learnでは、
を推奨しています `apply` 。 `deploy` 手早い
テストを超える用途では、変更をレビューでき、ソース管理に含められるためです。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 手順6. ベースラインと最適化後を比較する

同じ質問をもう一度呼び出し、手順1の結果と比較します。

### 手順7. 実行を管理する

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` ジョブがキュー待ちまたは実行中の場合にのみ動作します。 `download` 候補が宣言したファイルを取得します
。 (たとえばトレース分析レポート)。パスは
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 結果を読む

検証で実行した実際の結果： (タスク8件、評価器2つ、 `--max-candidates 2`、約16分):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

読み取り方：

- スコアは0.0から1.0までの複合指標です。Learnでは0.03未満の改善はノイズとして扱います。この改善幅は
  (+0.28) 大きいものの、対象は **8件のタスク**, なので、証拠ではなくシグナルとして扱ってください。
- <strong>タスクあたりのコスト</strong> も重要です。勝者のタスクあたりのコストは、ベースラインの約2.7倍です。
- **デプロイする前に差分を確認してください.** 最良の指示は1行から約66行に増え
  、データセットから取得した名前や回答が引用されていました。これは <strong>テストセットへの過学習</strong>.
  適用したエージェントを、オプティマイザーが参照していないタスクで再テストしてください (保留ファイル、またはLesson 3の
  評価) を使ってから、リリースしてください。
- すべての候補のスコアがベースラインを下回る場合は、デプロイしないでください。それも妥当な結果です。
- ベースラインのスコアがすでに1.0の場合、処理は早期に終了します (候補はすべてすでに
  満点を獲得している)という結果です。2回の検証でこれが確認されました。ベースラインがすでに判定基準を満たしていると
  オプティマイザーには改善の余地がありません。そのため、データセットを難しくするか、最適化を見送ってください。

検証から得られた実践的な知見：

- `builtin.task_adherence` だけで簡潔なベースラインが1.0を獲得したのは、エージェントが自身の
  指示に従っていたからです。追加で `builtin.response_completeness` と `ground_truth` を各行に加えることで、弱点が
  明らかになりました。改善したい内容を測定する評価器を選んでください。
- ダウンロードしたタスクごとの結果では、判定理由にタスクレベルの
  `criteria`が記載されていませんでした。そのため、それだけに頼らず、 `ground_truth` と評価器を使ってください。
- ある実行では、ツールのみの候補のスコアがベースラインを下回りました。候補のほうが悪くなることもあります。
- `apply` が `.agent_configs/<candidate>/`を書き込み、バックアップフォルダーを作成し、 `baseline_opt_<job>` をサービス内の
  `OPTIMIZATION_CANDIDATE_ID` に設定します。これを使って `env` から `azure.yaml`、候補を選択します。
  `load_config()` が候補を選択します。 `azd deploy <service-name>`.
- CLIは `metadata.yaml` をキー `tool_file` (単数形).
- `azd ai agent init` を使って書き換えます。 `azure.yaml`。このファイルはソース管理に含めないでください。

---

## クリーンアップ

オプティマイザーの実行によって、プロジェクト内にリソースが残ります。完了したら削除してください。

```bash
azd ai agent delete <service-name> --force --no-prompt
```

azdプロジェクトのフォルダーから実行してください。 `<service-name>` は、 `services:` 内にあるキーで、 `azure.yaml`,
デプロイ済みエージェントのものとは異なる場合があります。azdでは、エージェント名が `name:`サービス名でもない場合、その名前は拒否されます。
は、エージェントを呼び出した後も保持してください。これがないと、セッションが削除を妨げ、サービスが `--force` HTTP 409を返すことがあります。
エージェント以外にも作成されるものがあります。各ジョブでは、

評価 <strong>も登録されます</strong>
(`agent_optimization_eval_...`)、1つの `opt-inline-...` <strong>データセット</strong>, と、評価実行ごとに1つの `eval-data-<timestamp>`
データセットも作成されます。このレッスンの検証では、3つのジョブによって評価が3件、
データセットが43件 (（評価実行40回分）)残りました。評価コマンドは `azure.ai.evaluations`
拡張機能から、データセットコマンドは別の `azure.ai.dataset` 拡張機能から提供されます。どちらも
<strong>ベータ版</strong>, であり、 `microsoft.foundry` パッケージには含まれていません。インストールしてから、
azdプロジェクトのフォルダーに残ったものを削除してください。

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

評価を削除すると実行は削除されますが、データセットは残るため、両方を削除してください。 `eval-data-`
プレフィックスは、ほかの `azd ai eval` ワークフローが残したデータセットにも使われます。たとえば
[Lesson 13](../lesson-13-agent-cicd/README.md)の場合です。そのため、プレフィックスで削除する前にデータセットを開き、行と作成
時刻を確認してください。 `optimize delete` 1.3.1にはコマンドがないため、ジョブは
`optimize list` 履歴に残ります。

---

## トラブルシューティング

| 症状 | 考えられる原因 | 対処方法 |
| --- | --- | --- |
| `optimize` がHTTP 400を返す | プレビューでサブスクリプションが許可されていない | Microsoftの担当者にアクセスを依頼してください (Learn). |
| `legacy optimization/eval configuration is not supported` | レガシーエージェント `eval.yaml` または、最上位に `--config` キーを持つ `agent` ファイル | フラグを使うか、 `--eval`現行の最適化リクエストファイルを使用してください。 |
| `a dataset is required` / `at least one evaluator is required` | がない `--dataset` または `--evaluator` | 両方を指定してください。 |
| `optimization_model ... required` | がない `--optimize-model` | デプロイ済みの `gpt-5.1` モデルを渡してください。 |
| 起動時に設定が見つからない | `.agent_configs/baseline` がデプロイされていない | フォルダーを `main.py` の隣に置き、 `.agentignore`. |
| ジョブが停止したまま | サービスの問題 | `azd ai agent optimize cancel <operation-id>` 再試行してください。 |
| HTTP 429 | 共有モデルのクォータ | 待ってから再試行してください。行数と候補数を減らしてください。 |

---

## 参考資料

- [エージェントオプティマイザーとは？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [エージェントオプティマイザーに対応できるようにエージェントを準備する](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [エージェントの指示、スキル、ツール、モデルを最適化する](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [評価データセットと評価器を作成する](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [エージェントオプティマイザーのコストとトークン使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [クイックスタート：ホストされたエージェントを最適化する](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 次のステップ

- 戻る： [Lesson 3：エージェントの評価](../lesson-3-agent-evals/README.md) より優れた評価器を構築するには、こちらをご覧ください。
- 次へ： [Lesson 12：本番環境の監視](../lesson-12-production-monitoring/README.md) 最適化されたエージェントを本番環境で監視します。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->