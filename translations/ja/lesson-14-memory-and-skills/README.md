# レッスン 14: Foundry エージェントの長期記憶と再利用可能なスキル (プレビュー)

> **ステータス: プレビュー。2026年12月10日に Learn を確認.** メモリストア、メモリ検索ツール、Foundry
> スキル、Microsoft Copilot ハーネスはすべてプレビュー機能です。名称、制限、リージョンは
> 変更される場合があります。詳細については、 [Microsoft Azure プレビューの補足使用条件](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## 学習内容

- 方法： <strong>メモリストア</strong> が会話をまたいでユーザーに関する情報を保持するか、また、それが
  会話ストレージとどう異なるか（ [レッスン 5](../lesson-5-hosted-agents-production/README.md).
- ユーザーごとにメモリのスコープを設定し、メモリ検索ツールを使ってエージェントに接続する方法と、
  ユーザーのメモリを削除する方法。
- 方法： <strong>スキル</strong> (バージョン管理された `SKILL.md` パッケージ)を作成して、バージョン 2 を発行し、固定した
  バージョンをエージェントに接続する方法。
- スキルが、 [レッスン 6](../lesson-6-toolbox/README.md).

## 前提条件

| 必要なもの | 詳細 |
|------|--------|
| Foundry プロジェクト | メモリをサポートするリージョンの Microsoft Foundry プロジェクト (およびスキル接続手順に使う Copilot ハーネス)。Learn のページで [ソース](#sources). |
| ロール | プロジェクトの Foundry User |
| チャットモデル | 1 つの `gpt-5.1` デプロイ (`FOUNDRY_MODEL`) |
| 埋め込みモデル | 同じプロジェクト内の埋め込みデプロイ (`MEMORY_EMBEDDING_MODEL`)。Learn の例では `text-embedding-3-small`を使用しています。選択する前に、モデルの廃止スケジュールを確認してください。 |
| ツール | Python 3.12 以降、Azure CLI にサインイン済み (`az login`), `azd` 1.40.2 以降と `azure.ai.skills` 1.0.1 拡張機能 |
| パッケージ | `pip install -r requirements.txt` (使用 `azure-ai-projects` 2.11.0) |
| コスト | 埋め込みデプロイ、モデル呼び出し、メモリ抽出には料金が発生します。容量を小さく保ち、最後にリソースをクリーンアップしてください。 |

## 1. 概念

### メモリと会話履歴の違い

| | 会話ストレージ (レッスン 5) | メモリストア (このレッスン、プレビュー) | 自分で保存する履歴 |
|---|---|---|---|
| 保持するもの | 1つの会話のすべてのターン | 要約されたユーザー情報、要約、学習した指示 | 自分で設計したもの |
| 有効期間 | 1つの会話 | 会話をまたいで保持。キーは `scope` | 削除するまで |
| 抽出 | なし (再生) | チャットモデルが自動で行い、その後検索用に埋め込みます | 自分で記述 |
| 必要なもの | 会話 ID | チャットモデル、埋め込みモデル、ユーザーごとのスコープ | データベースと検索コード |
| 削除 | 会話を削除 | `delete_scope` ユーザー単位で削除、またはストアを削除 | 自分のコード |

エージェントがその人物について <em>学習した</em> 情報にはメモリを使用します。厳選された
企業知識には Foundry IQ または AI Search を、ユーザー自身のドキュメントにはファイル検索を使用してください。

### スキル、ツール、MCP の違い

| | ツールまたは MCP サーバー ([レッスン 6](../lesson-6-toolbox/README.md)) | スキル (このレッスン、プレビュー) |
|---|---|---|
| 内容 | 呼び出し可能なエンドポイントで、 <em>実行</em> するもの | フォルダーで、次の内容を含む `SKILL.md` モデルに指示する <em>方法</em> 何かを実行するためのもの |
| バージョン管理 | ツールボックスのバージョン | 変更できないスキルのバージョンと、切り替え可能なデフォルト |
| コードを実行 | はい、サーバー上で | いいえ、指示です (およびオプションの参照ファイル) |

Microsoft Copilot ハーネスを使用するプロンプトエージェントにスキルを固定できます (プレビュー)、接続先は
ツールボックス、またはエージェントプロジェクトにダウンロードできます。

## 2. メモリ

### 埋め込みデプロイを作成する

メモリストアには埋め込みデプロイが必要です。Foundry アカウントに作成してください (デプロイは
サブスクリプションではなくアカウントに属します)。このレッスンでは容量 1 で十分です。もし `Standard` 選択肢に表示されない
場合は、 `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### 環境を設定する

コピー `.env.example`して値を入力し、エクスポートしてください。1 セッションでの例:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### ストアとエージェントを作成し、デモを実行する

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` メモリストアを作成します (`MemoryStoreDefaultDefinition` チャットモデルと埋め込みモデルを使って、
ユーザープロファイルとチャット要約を有効にし) 、さらにプロンプトエージェントを作成します。 `MemorySearchPreviewTool`。このツールの
スコープは `{{$userId}}`であり、Foundry は各呼び出しで送信する `x-memory-user-id` ヘッダーから値を設定します。

`demo` 次の3つの会話を実行します:

1. Alice は、自分がベジタリアンで、深煎りコーヒーが好きで、Python を使って仕事をしていると言います。
2. スクリプトは **1回** (（デフォルトでは 70 秒）) 抽出が非同期で、デバウンスされているため、待機します。
   `update_delay`.
3. Alice の新しい会話で何を注文するか尋ねます。エージェントは彼女の情報を思い出します。
4. Bob の新しい会話で同じ質問をします。エージェントは Bob について何も知りません。

確認された出力 (短縮版):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ユーザーのメモリを調べて削除する

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

含まれる 5 つの項目には、プロフィール情報、チャット要約、2つの <em>手続き的</em> 項目がありました (学習した
指示)。手続き的メモリは既定で有効なため、入力した情報以外の項目も含まれることがあります。

### プライバシーと安全性

- メモリストアには個人データが保存されます。何が保存されるかをユーザーに伝え、削除できる手段を用意してください
  (`delete_scope` ユーザーごとに削除できます。ストアを削除すると元に戻せません).
- 使用 `user_profile_details` して機密データを除外し、 `default_ttl_seconds` (作成時に設定して)
  自動的に期限切れになるようにします。
- プロンプトインジェクションによってメモリが汚染される可能性があります。Content Safety を使用し、敵対的な入力でテストしてください。
- 制限: 1 ストアあたり 100 スコープ、1 スコープあたり 10,000 件のメモリ。VNet ではサポートされません。

## 3. スキル

このフォルダーにある2つのスキルバージョンは、 `skills/dev-onboarding/v1` と `v2`です。バージョン 2 では
必須のセキュリティトレーニング手順が追加されています。各フォルダーには `SKILL.md` があり、 `name` と `description` front
matter (のどちらにも引用符を使わず、名前は小文字、数字、ハイフンのみで、最大 64 文字です).

### azd を使用する場合

コマンドグループ名は `azd ai skill` (単数形)です。front matter の `name` 値はスキル名と一致している必要があるため、
作成するスキル名に `name` が一致するフォルダーのコピーを使用します。

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` 既存のバージョンは変更せず、次のバージョンを作成します。 `--set-default-version` ロールバック用に
デフォルトを切り替えます。

### SDK を使用する場合

`manage_skill.py` 使用します `project.beta.skills`。フォルダーを ZIP 圧縮し、 (を `SKILL.md` アーカイブの
ルート)に配置して、名前を確認し、アップロードします。

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

バージョンをアップロードすると、それがデフォルトにもなるため、ロールバックするには `default` を実行します。

### エージェントに接続して質問する

接続には、Microsoft Copilot ハーネスをサポートするリージョンとプロジェクトが必要です (プレビュー)。デフォルトが変わってもエージェントが変わらないよう、
バージョンを固定します:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

応答は、バージョン 2 のセキュリティ手順を含め、スキルのチェックリストに従っていました。ハーネスエージェントには
専用のエージェントエンドポイント経由でのみアクセスでき、呼び出しのたびに会話が必要です。これを
`ask` 処理します。

## 4. クリーンアップ

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API を使ってスキルエージェントを削除し (`force`)、次に埋め込みデプロイを削除します:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## トラブルシューティング

| 症状 | 対処方法 |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | 使用 `--sku-name GlobalStandard`. |
| Alice の2回目のセッションで情報を思い出さない | 抽出は非同期です。 `MEMORY_UPDATE_DELAY`より長く待つか、 `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` 認証エラーで失敗する | azd は独自にサインイン状態を保持します。次を実行してください `azd auth login`。SDK スクリプトでは `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | 使用 `get_openai_client(agent_name=...)` を `manage_skill.py ask` 使用します。 |
| `conversation parameter is required` | 最初に会話を作成し、その ID を渡してください。 |
| スキルのアップロードが拒否される | 引用符なしの `name` と `description`を使い、名前をスキル名と一致させ、ファイル数を 512 以下にします。 |

## 検証内容

**実環境で検証済み (2026年12月10日、一時プロジェクト、米国中北部):** 埋め込みデプロイの作成、
メモリストアとエージェントの作成、1人のユーザーの会話をまたいだ想起と別ユーザーへの分離、
`search_memories`, `delete_scope`ストアとエージェントの削除、SDK によるスキルの作成、2番目のバージョン、一覧表示、
バージョン、デフォルトの切り替え、Copilot ハーネスエージェントへの接続、1つの `ask`、および削除。埋め込み
デプロイの削除。

**実環境で未検証:** の `azd ai skill` コマンド (azd の認証がテスト
環境で失敗したため、CLI のヘルプに照らしてオフラインでのみ確認済み), `azd ai skill download`であり、
スキルのツールボックスへの接続。

**オフライン検証:** `tests/test_memory_and_skills.py` では、スキルの front matter とバージョン、README の
コマンド、サンプルヘルパーをネットワーク接続なしで確認します。

## ソース

- [Foundry Agent Service のメモリ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [メモリの作成と使用](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [スキル](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ハーネスでツールとスキルを使用する](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills 形式](https://agentskills.io)

## 次のステップ

戻るには [レッスン 5](../lesson-5-hosted-agents-production/README.md) を参照して会話ストレージを確認するか、
次へ進んで [レッスン 6](../lesson-6-toolbox/README.md) ツールの管理とスキルのツールボックスへの接続を確認してください。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->