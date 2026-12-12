# レッスン14：Foundry エージェント向けの長期メモリと再利用可能なスキル (プレビュー)

> **ステータス：プレビュー。2026年12月10日に Learn を確認.** メモリストア、メモリ検索ツール、Foundry
> スキル、Microsoft Copilot ハーネスはいずれもプレビュー機能です。名称、制限、リージョンは
> 変更される可能性があります。 [Microsoft Azure プレビューの追加使用条件](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## 学習内容

- 会話をまたいでユーザーに関する事実を保持する <strong>メモリストア</strong> の仕組みと、
  の会話ストレージとの違い [レッスン5](../lesson-5-hosted-agents-production/README.md).
- ユーザーごとにメモリのスコープを設定し、メモリ検索ツールを使ってエージェントに接続する方法と、
  ユーザーのメモリを削除する方法。
- バージョン管理された <strong>スキル</strong> (バージョン付き `SKILL.md` パッケージ)を作成し、バージョン2を公開して、固定した
  バージョンをエージェントに接続する方法。
- レッスン6で管理したツールや MCP サーバーとスキルがどう異なるか [レッスン6](../lesson-6-toolbox/README.md).

## 前提条件

| 必要なもの | 詳細 |
|------|--------|
| Foundry プロジェクト | メモリをサポートするリージョンの Microsoft Foundry プロジェクト (およびスキル接続手順で使う Copilot ハーネス)。Learn のページで [ソース](#sources). |
| ロール | プロジェクトの Foundry ユーザー |
| チャットモデル | チャットモデルの `gpt-5.1` デプロイ (`FOUNDRY_MODEL`) |
| 埋め込みモデル | 同じプロジェクト内の埋め込みデプロイ (`MEMORY_EMBEDDING_MODEL`)。Learn の例では `text-embedding-3-small`を使用します。選択前にモデルの廃止スケジュールを確認してください。 |
| ツール | Python 3.12 以降、サインイン済みの Azure CLI (`az login`), `azd` 1.40.2 以降と `azure.ai.skills` 1.0.1 拡張機能 |
| パッケージ | `pip install -r requirements.txt` (が必要 `azure-ai-projects` 2.11.0) |
| コスト | 埋め込みデプロイ、モデル呼び出し、メモリ抽出には料金がかかります。容量を小さく保ち、最後にリソースをクリーンアップしてください。 |

## 1. 概念

### メモリと会話履歴の違い

| | 会話ストレージ (レッスン5) | メモリストア (このレッスン、プレビュー) | 自分で保存する履歴 |
|---|---|---|---|
| 保持するもの | 1つの会話のすべてのターン | 要約されたユーザーの事実、要約、学習された指示 | 設計した内容 |
| 存続期間 | 1つの会話 | ユーザーごとにキー設定され、会話をまたいで保持 `scope` | 削除するまで |
| 抽出 | なし (再生) | チャットモデルが自動で行い、その後、検索用に埋め込み化 | 自分で記述 |
| 必要なもの | 会話 ID | チャットモデル、埋め込みモデル、ユーザーごとのスコープ | データベースと取得コード |
| 削除 | 会話を削除 | `delete_scope` 1人のユーザーのメモリを削除するか、ストアを削除 | 自分のコード |

エージェントがその人について <em>学習した</em> 事実にはメモリを使用します。厳選された
社内ナレッジには Foundry IQ または AI Search を、ユーザー自身のドキュメントにはファイル検索を使用してください。

### スキル、ツール、MCP の違い

| | ツールまたは MCP サーバー ([レッスン6](../lesson-6-toolbox/README.md)) | スキル (このレッスン、プレビュー) |
|---|---|---|
| 内容 | 呼び出し可能なエンドポイントで、 <em>実行</em> すること | モデルに `SKILL.md` 指示する <em>方法</em> が記述されたフォルダー |
| バージョン管理 | ツールボックスのバージョン | 変更不可のスキルバージョンと、切り替え可能な既定バージョン |
| コードを実行する | はい、サーバー上で | いいえ、指示のみ (およびオプションの参照ファイル) |

スキルは、Microsoft Copilot ハーネスを使用するプロンプトエージェントに固定して設定できます (プレビュー)、または
ツールボックスに接続するか、エージェントプロジェクトにダウンロードできます。

## 2. メモリ

### 埋め込みデプロイを作成する

メモリストアには埋め込みデプロイが必要です。Foundry アカウントで作成してください (デプロイは
サブスクリプションではなくアカウントに属します)。このレッスンでは容量1で十分です。 `Standard` が提供されていない場合は
お使いのリージョンで、 `GlobalStandard`.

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

コピーして `.env.example`値を入力し、エクスポートします。1回のセッションで使う例：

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

`setup` メモリストアを作成します (`MemoryStoreDefaultDefinition` チャットモデルと埋め込みモデルを指定し、
ユーザープロファイルとチャット要約を有効にします) また、プロンプトエージェントに `MemorySearchPreviewTool`を設定します。ツールの
スコープは `{{$userId}}`で、Foundry は各呼び出しで送信する `x-memory-user-id` ヘッダーから値を設定します。

`demo` 次の3つの会話を実行します。

1. Alice はベジタリアンで、深煎りコーヒーが好きで、Python を使って仕事をしていると話します。
2. スクリプトは **1回** (（既定では70秒）) 待機します。これは抽出が非同期で、デバウンス処理されるためです。
   `update_delay`.
3. Alice とのまったく新しい会話で、何を注文すべきか尋ねます。エージェントは彼女の事実を思い出します。
4. Bob との新しい会話で同じ質問をします。エージェントは彼について何も知りません。

実行結果 (一部省略):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ユーザーのメモリを確認して削除する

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

5つの項目には、プロファイルの事実、チャット要約、および2つの <em>手順的</em> 項目が含まれていました (学習された
指示)。手順的メモリは既定で有効なので、入力した事実以外も保存されることがあります。

### プライバシーと安全性

- メモリストアには個人データが保存されます。保存する内容をユーザーに知らせ、削除できる方法を提供してください
  (`delete_scope` ユーザーごとに削除できます。ストアの削除は取り消せません).
- を使用して `user_profile_details` 機密データを除外し、 `default_ttl_seconds` (作成時に設定した)
  有効期限で自動的に期限切れにしてください。
- プロンプトインジェクションによってメモリが汚染される可能性があります。Content Safety を使用し、敵対的な入力でテストしてください。
- 制限：ストアあたり100スコープ、スコープあたり10,000件のメモリ。VNet ではサポートされません。

## 3. スキル

このフォルダーにある2つのスキルバージョンは、 `skills/dev-onboarding/v1` と `v2`です。バージョン2では
必須のセキュリティトレーニング手順が追加されています。各フォルダーには `SKILL.md` があり、 `name` と `description` の
フロントマター (はいずれも引用符で囲まずに記述します。名前は小文字、数字、ハイフンで構成し、最大64文字です).

### azd を使用する場合

コマンドグループ名は `azd ai skill` (単数形)です。フロントマターの `name` 値はスキル名と一致する必要があるため、
作成するスキルと `name` が一致するフォルダーのコピーを使用してください。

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

`update` は既存のバージョンを変更せず、次のバージョンを作成します。 `--set-default-version` は
ロールバック時の既定バージョンを切り替えます。

### SDK を使用する場合

`manage_skill.py` を使用します `project.beta.skills`。フォルダーを圧縮し、 (を `SKILL.md` アーカイブの
ルート)に配置して、名前を確認してからアップロードします。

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

バージョンをアップロードすると、それが既定バージョンにもなるため、ロールバックするには `default` を実行します。

### エージェントに接続して質問する

接続には、Microsoft Copilot ハーネスをサポートするリージョンとプロジェクトが必要です (プレビュー)。エージェントの既定バージョンが切り替わっても変わらないように、
バージョンを固定します。

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

応答は、バージョン2のセキュリティ手順も含め、スキルのチェックリストに従っていました。ハーネスエージェントに
は、それぞれ専用のエージェントエンドポイント経由でのみアクセスでき、呼び出しのたびに会話が必要です。これを
`ask` 処理します。

## 4. クリーンアップ

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API を使用してスキルエージェントを削除し (`force`)、次に埋め込みデプロイを削除します。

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
| `SKU 'Standard' ... not supported in this region` | を使用してください `--sku-name GlobalStandard`. |
| Alice の2回目のセッションで情報を思い出せない | 抽出は非同期です。 `MEMORY_UPDATE_DELAY`より長く待つか、 `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` 認証エラーで失敗する | azd は独自のサインイン状態を保持します。次を実行してください `azd auth login`。SDK スクリプトでは `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | を使用してください `get_openai_client(agent_name=...)` として `manage_skill.py ask` も使用します。 |
| `conversation parameter is required` | 先に会話を作成し、その ID を渡します。 |
| スキルのアップロードが拒否される | 引用符なしの `name` と `description`を使用し、名前をスキル名と一致させます。ファイル数は最大512です。 |

## 検証内容

**実環境で確認済み (2026年12月10日、一時プロジェクト、米国中北部):** 埋め込みデプロイ、
メモリストア、エージェントの作成、1人のユーザーについての会話間での情報想起と、別のユーザーとの分離、
`search_memories`, `delete_scope`の実行、ストアとエージェントの削除、SDK によるスキル作成、2つ目のバージョン作成、一覧表示、
バージョンの切り替え、Copilot ハーネスエージェントへの接続、1回の `ask`実行、
埋め込みデプロイの削除。

**実環境では未検証:** の `azd ai skill` コマンド (テスト
環境で azd の認証に失敗したため、CLI ヘルプとのオフライン照合のみ実施), `azd ai skill download`。また、
スキルをツールボックスに接続する操作。

**オフライン:** `tests/test_memory_and_skills.py` では、スキルのフロントマターとバージョン、README の
コマンド、サンプルヘルパーをネットワークなしで確認します。

## ソース

- [Foundry Agent Service のメモリ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [メモリの作成と使用](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [スキル](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ハーネスでツールとスキルを使用する](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills 形式](https://agentskills.io)

## 次のステップ

戻る： [レッスン5](../lesson-5-hosted-agents-production/README.md) （会話ストレージ）または
進む： [レッスン6](../lesson-6-toolbox/README.md) （ツールの管理と、ツールボックスへのスキルの接続）。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->