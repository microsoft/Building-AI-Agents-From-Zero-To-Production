# レッスン2：エージェント開発

「AIエージェントをゼロから本番環境まで構築するコース」の第2レッスンへようこそ!

このレッスンでは、次の内容を扱います。

- AIエージェントを作成するためのツール
  
- 開発環境のセットアップ手順

- AIエージェント開発のベストプラクティス
  
- AIエージェント作成のコード解説
  
まず、AIエージェントの作成に使用するツールを見ていきましょう。

## ツールとセットアップ手順

### Microsoft Foundry

大規模言語モデルへのアクセスには (LLM) を使用します [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry)Foundryの使用には費用がかかるため、まだアクセス権がない場合は、アカウントのセットアップ手順に従ってください。

### OpenAIモデル

このコースのエージェントのコードサンプルは、OpenAIモデルを次のサービス経由で使用するように設定されています。 [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Foundryを使用してモデルをデプロイする方法については、こちらのガイドをご覧ください。 [FoundryポータルでMicrosoft Foundryモデルをデプロイする](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

GPT-5シリーズのモデルを1つ選択してください (たとえば `gpt-5.1`) このコースではそのモデルを使用します。2026年にサポート終了となるGPT-4oやGPT-4.1など、廃止予定のモデルは避けてください。

### Microsoft Agent Framework

先述のとおり、ここでは [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) を使用して、AIエージェントの作成とオーケストレーションの両方を行います。

必要なものは **Python 3.12以降**. Microsoft Agent Frameworkやその他の必要なパッケージをインストールするには、このプロジェクトのルートディレクトリで次のコマンドを実行してください。

```bash
pip install -r requirements.txt
```

### Azureで認証する

エージェントはAzure CLIの認証情報を使用してMicrosoft Foundryに対して認証するため
(`AzureCliCredential`)、サンプルを実行する前にサインインする必要があります。

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

アカウントに次のロールが割り当てられていることを確認してください。 **Azure AI User** ロール (または同等のロール) Foundryの
プロジェクトでモデルとエージェントのAPIを呼び出せるようにします。

### .env変数を設定する

このコースのコードサンプルを実行するには、次のファイルを作成する必要があります。 `.env` このプロジェクトのルートディレクトリにある 

簡単に設定できるよう、用意されている `.env.example` ファイルをコピーできます。

```bash
cp .env.example .env
``` 

次に、エージェントが読み込む2つの変数を入力します (なお、 `FoundryChatClient` がこれらを
自動的に取得します):

| 変数 | 内容 | 確認場所 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundryの <strong>プロジェクト</strong> エンドポイント（末尾が `/api/projects/<project>` | Foundryポータル → プロジェクト → <strong>概要</strong> → <em>エンドポイント</em> |
| `FOUNDRY_MODEL` | エージェントが実行するモデルのデプロイ名 (たとえば `gpt-5.1`) | Foundryポータル → **モデル + エンドポイント** |

### 従業員ベクトルストアを作成する

サンプルの1つである <strong>従業員検索エージェント</strong> は、次の場所に保存されている従業員ディレクトリを検索します。
Microsoft Foundry <strong>ベクトルストア</strong>. 一度作成し、表示されたIDを次の場所にコピーします。 `.env`
次の変数として `VECTOR_STORE_ID` (リポジトリのルートから実行すると、指定した設定が読み込まれます。 `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### サンプルを実行する

各エージェントは独自のローカルDevUIを起動します。例：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

次に、表示された `http://localhost:<port>` URLをブラウザーで開くと、エージェントとチャットできます。

## このレッスンのエージェント

各サンプルは、Microsoft Agent Frameworkで構築されたスタンドアロンのエージェントです。これらを組み合わせて、次の内容を
設計したシナリオとして実装します。 [レッスン1](../lesson-1-agent-design/README.md):

| サンプル | レッスン1のシナリオ | 使用するツール | ポート |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | シナリオ1 — 従業員検索 | Foundryでホストされた <strong>ファイル検索</strong> ベクトルストアを使用 | 8090 |
| `task-recommendation-agent.py` | シナリオ2 — タスクのレコメンデーション | **GitHub MCP** サーバー (ホストされたMCPツール) | 8095 |
| `azure-learning-agent.py` | シナリオ3 — コードアシスタント (調査) | **Microsoft Learn MCP** サーバー (ホストされたMCPツール) | 8092 |
| `coding-agent.py` | シナリオ3 — コードアシスタント (コード) | <strong>コードインタープリター</strong> | 8093 |
| `learning-recommendation-agent.py` | サポートエージェント | Learn MCP + 推論 | 8091 |
| `agent-orchestration.py` | シナリオ全体をつなぐ | マルチエージェント <strong>ハンドオフ</strong> オーケストレーション | 8094 |

> **タスクのレコメンデーションエージェントに関する注意.** `task-recommendation-agent.py` 次のものが必要です。
> `GITHUB_PERSONAL_ACCESS_TOKEN` アカウントに `.env` (こちらで作成してください
> <https://github.com/settings/personal-access-tokens/new>)。エージェントは開発者の最近の
> GitHubのアクティビティを読み取り、一致する未解決のIssueを1～3件おすすめします。これはシナリオ2で設計した内容そのものです。
> GitHubを呼び出すサンプルはこれだけです。それ以外のサンプルに必要なのは、Foundryプロジェクトのみです。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->