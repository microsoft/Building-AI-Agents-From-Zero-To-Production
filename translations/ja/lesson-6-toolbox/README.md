# レッスン6：Microsoft Toolbox — エージェント向けのガバナンス付きツール

執筆： [レッスン5](../lesson-5-hosted-agents-production/README.md) でホストされるエージェントは、組織に必要なストレージとガバナンスの体制を備えて
本番環境で稼働します。しかし、
レッスン4のエージェントを振り返ると、すべてのツールが <strong>ハードコード</strong> されていました。 `main.py` — Microsoft Learn MCP URL、
ファイル検索ベクトルストアなどです。これは1つのエージェントなら機能します。しかし、 <strong>拡張</strong> できません。
数十ものエージェントやチームを抱える組織には対応できないのです。

このレッスンでは **Microsoft Toolbox**: を紹介します。これは、Foundryで厳選したツールセットを定義する方法です。
ツールを <strong>一度</strong>, 管理し、 <strong>一元的に</strong>, あらゆるエージェントに **単一の
ガバナンス付きエンドポイントを通じて公開できます。**.

## 学習目標

このレッスンを終えると、次のことができるようになります。

- Toolboxが解決するツールの乱立問題を説明する。
- 次の2つの柱である <strong>構築</strong> と <strong>利用</strong> 、およびツールボックスに含められるツールの種類を説明する。
- <strong>構築</strong> Foundry SDKを使ってツールボックスのバージョンを作成する。
- <strong>利用</strong> 単一のMCPエンドポイントを介して、Microsoft Agent Frameworkのホスト型エージェントからツールボックスを利用する。
- 使用する <strong>バージョン管理</strong> エージェントのコード変更や再デプロイなしで、ツールの変更をリリースする。
- 適用する <strong>ガバナンス</strong>: RBAC、資格情報の注入、ガードレール (RAI) ポリシーを適用する。

---

## 前提条件

1. 完了していること [レッスン4](../lesson-4-agentdeployment/README.md) できれば
   [レッスン5](../lesson-5-hosted-agents-production/README.md).
2. アクセス許可のある **Microsoft Foundry** ツールボックスのリソースを作成および管理するプロジェクト。
3. **Azure CLI** で認証済みであること： `az login`。FoundryのツールボックスAPIには、次の
   `https://ai.azure.com/.default` トークンスコープ (が必要です。).
4. **Python 3.12+** コースの依存関係をインストール済みであること。 (`pip install -r ../requirements.txt`).
5. 現行の、廃止されていないモデルデプロイ (たとえば `gpt-5.1`)。廃止されたGPT-4oは避けてください。 / GPT-4.1。

---

## 1. 問題：ツールの乱立

1つのエージェントが多数のツール（REST API、MCPサーバー、コネクタ、フローなど）に依存し、それぞれ
異なる認証方式と担当チームを持つことがあります。組織全体に規模を拡大すると、次の問題が生じます。

- チームが <strong>同じツールを再実装</strong> します。
- <strong>資格情報がエージェントやリポジトリ間で</strong> 重複します。
- <strong>ガバナンスに一貫性がなくなり</strong> 、各エージェントが個別にポリシーを (適用したり、忘れたり) します。
- また、 <strong>可視性がほとんどなく</strong> 、どのツールが存在し、誰が使っているのか把握できません。

開発者が行き詰まるのは、モデルの能力が足りないからではなく、 **ツールの統合が
ボトルネックになるためです。**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

企業には、ゲートウェイ、資格情報保管庫、ポリシー、可観測性といったインフラストラクチャがすでにあります。
不足していたのは、それらをひとまとめにして **再利用可能で、
見つけやすく、デフォルトでガバナンスが適用されるものにする開発者体験です。**. それがToolboxです。

---

## 2. Toolboxとは

「 **Toolbox** 」は、 **Foundryの管理対象リソース**. です。厳選したツールセットを一度定義し、
Foundryで一元的に管理して、 **単一のMCP互換エンドポイント** を通じて、あらゆる
エージェントが利用できるように公開します。実行時には、プラットフォームが **資格情報の注入、トークンの更新、
エンタープライズポリシーの適用**.

を処理します。ツールボックスは管理対象リソースなので、ツールを追加、削除、再構成しても、 **エージェントの
コードを変更する必要はありません** — エージェントは常に同じエンドポイントに接続します。

Toolboxは4つの柱を通じてツールのライフサイクルをカバーします。 <strong>構築</strong> と <strong>利用</strong> は
現在利用できます。

| 柱 | 状態 | できること |
|--------|--------|-----------------|
| <strong>構築</strong> | 現在利用可能 | ツールを選択し、認証を一元的に構成して、あらゆるチームが利用できる再利用可能なツールボックスを公開します。 |
| <strong>利用</strong> | 現在利用可能 | あらゆるエージェントを1つのMCP互換エンドポイントに接続し、ツールボックス内のすべてのツールを動的に検出して呼び出します。 |

利用先は **オープンです。**: MCP互換のランタイムやクライアントであれば、どれでもツールボックスを利用できます。—
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio、または
カスタムコードなどです。

### ツールボックスに含められるツールの種類

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **エージェント間
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill参照、および
**ガードレール (RAI) ポリシー** をツールボックスのレイヤーで適用できます。

> **ヒント:** 説明を `description` 各 <strong>ツールに</strong> 追加すると、モデルが適切なツールを選べるようになります。ツールボックスでは、
> 最大 **1種類につき名前のないツールを1つだけ使用できます。** — 同じ種類のインスタンスを追加する場合は、
> 一意の `name`名前を付けてください。そうしないと、 `invalid_payload` エラーが発生します。

---

## 3. ツールボックスを構築する

ツールボックスはFoundry SDKで管理します。 (Python/.NET/JavaScript)、REST API、 `azd`、および
**Visual Studio Code用Microsoft Foundry Toolkit**. 以下はPythonの (`azure-ai-projects`) パターンです。

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

ここで、 <strong>行って</strong> いない
**ことに注目してください。エージェントにシークレットは含めません。資格情報はFoundryの** (`project_connection_id`) 接続に保持され、呼び出し時にプラットフォームによって注入されます。

> **プレビューに関する注意.** ツールボックスの **管理（** (作成や/バージョンの更新）は、) プレビュー機能です。
> 上記の `project.toolboxes.*` 操作はプレビュー版SDKビルドとREST APIで提供されます。また、 `azd`,
> Foundry Toolkit for VS Codeでも利用でき、 **そこで利用できます。** ただし、 **コース内の他の箇所で使用する固定バージョンのSDKには** 含まれて `azure-ai-projects` いません。
> 上のコードはBuildステップの概要として扱ってください。画面操作で進めるには、
> Foundryポータル <strong>または</strong> Foundry Toolkit **でツールボックスを作成してください。**. 以下の
> <strong>利用</strong> ステップは、コースで固定されているSDKを使って現在実行できます。

---

## 4. エージェントからツールボックスを利用する

ツールボックスは **MCPエンドポイント**. を公開します。利用方法は2つあります。

| 役割 | エンドポイント | 用途 |
|------|----------|-------------|
| <strong>ツールボックス利用者</strong> | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | エージェントを接続します。常に **既定のバージョンを提供します。**. |
| <strong>ツールボックス開発者</strong> | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 昇格前に特定のバージョンをテストします。 |

> **エージェントは利用者用 <em>エンドポイント</em> に接続します。.** 常に既定のバージョンが提供されるため、
> 新しいバージョンを昇格 **しても、エージェントのコード変更や再デプロイは不要です。**.

### Microsoft Agent Frameworkのホスト型エージェントとの統合

レッスン4のエージェントには、単一のMCPツールがハードコードされていました。 `client.get_mcp_tool(...)`。Toolboxでは代わりに、
単一の **MCPツールを** `MCPStreamableHTTPTool` ツールボックスのエンドポイントに向けます。するとエージェントは
取得します。 <strong>ツールボックス内の</strong> すべてのツールを一元的なガバナンスのもとで利用できます。

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

対応する `.env` (注意： <strong>現行の</strong> モデル（たとえば `gpt-5.1`, <strong>では</strong> なく、廃止されたモデルではないもの）を使用してください。
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **まず確認する.** エージェント全体を接続する前に、MCPクライアントSDKを (`pip install mcp`) に接続し、
> ツールが想定どおり読み込まれることを確認するため、ツールの一覧を取得してください。 <strong>バージョン固有の</strong> エンドポイントへ接続します。

### 利用サンプルを実行する

このレッスンには、実行可能な利用側のサンプルが含まれています。 [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)。これは
レッスン2で学んだものと同じ `FoundryChatClient.get_mcp_tool(...)` パターンを使いますが、1つのMCPツールを
ツールボックスの **エンドポイントに接続します。これにより、エージェントはツールボックス内のガバナンス対象ツールをすべて利用できます。** ：

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

表示された `http://localhost:8096` URLを開き、ツールボックス内のツールを1つ使う質問をしてみてください。ツールボックスのツールを追加またはアップグレードして、もう一度質問します。
この **コード
を変更せずに** 、一元的なガバナンスとバージョン管理が動作することを確認できます。

---

## 5. バージョン管理：安全にツールの変更をリリースする

ツールボックスのバージョン管理を使うと、変更を有効にするタイミングを明示的に制御できます。

1. <strong>作成する</strong> 更新したツールセットで、新しいツールボックスのバージョンを作成します。
2. <strong>テストする</strong> 開発者用の (エンドポイントで) そのバージョンをテストします。
3. <strong>昇格する</strong> 準備ができたら、 `default_version` 既定のバージョンに昇格します。

すべてのエージェントは <strong>利用者用</strong> エンドポイントを通じて、昇格したバージョンを自動的に取得します。 **コード変更も
再デプロイも不要です。**. (最初に作成したバージョンは、自動的に既定のバージョンに昇格されます。)

これはツールガバナンスにおけるブルー/グリーンデプロイに相当します。変更を隔離して検証し、
その後、すべての利用者の既定バージョンを一度に切り替えます。

---

## 6. ガバナンス：Toolboxによる制御の向上

Toolboxは **デフォルトでガバナンスが適用されています。**. 把握しておくべきガバナンスの仕組みは次のとおりです。

- **RBAC.** 各IDに、プロジェクトの **Foundry User** ロールを付与します。対象となるのは、ツールボックスのバージョンを管理する **開発者、** ツールを実行時に呼び出すホスト型エージェントの
  マネージドID、 **、およびOAuthフローで、プロキシされるIDの本人である** (エンドユーザー
  です。)。 <strong>一元管理された資格情報</strong> ツールの資格情報はFoundryの
- **接続に保存し、.** エージェントのコードや **ファイルには保存しません。プラットフォームが実行時に資格情報を注入し、トークンを更新します。**, ガードレール
  RAIポリシー `.env` 名前付きの責任あるAIポリシーを、
- **を使ってツールボックスのバージョンに適用します。ポリシーは (ツールボックスのレイヤーで).** 実行され、
  `policies.rai_config.rai_policy_name`モデルレベルのコンテンツフィルターとは独立してツールの入出力を検査します。 **MCPの承認**, ツール単位の
  設定により、MCPツールの呼び出しに承認が必要かどうかを制御します。—
- **レッスン5の§7で学んだものと同じ承認ワークフローの考え方です。.** プライベートネットワーク `require_approval` Toolboxは、通信を自社ネットワーク内に
  留める必要のある企業向けに、仮想ネットワーク構成をサポートします。 [可視性](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **ツールが一元的にカタログ化されるため、.** どのツールが
  存在し、誰が利用しているかを、ようやく一覧で把握できます。
- **実践演習.** レッスン4のエージェントはMicrosoft Learn MCPツールをハードコードしています。これを
  ツールボックスに移し、エージェントをツールボックス利用者用エンドポイントに向ける方法を考えてください。何が

---

## 変わりますか？そこに置かれなくなるものは何ですか？

1. **バージョン更新を設計する.** 5つのエージェントが利用している稼働中のツールボックスに、Web Searchツールを追加する必要があります。作成→テスト→昇格の流れを説明し、5つのエージェントのどれも再デプロイする必要がない理由を説明してください。
   認証に使うIDを選ぶ `agent-tools` ホスト型エージェントがOAuthベースのMCPツールを `main.py` ツールボックス経由で呼び出す場合、どのIDに
   Foundry User `main.py`ロールが必要か、またその理由を列挙してください。
2. **ガードレールの配置.** モデルレベルのコンテンツフィルターと
   ツールボックスのガードレールの違いを説明し、特にツールボックスのガードレールが必要となる状況を1つ挙げてください。
   リソース
3. **Foundryでツールボックスを作成、テスト、デプロイする.** ツールカタログ — Foundry Agent Service
   Microsoft Agent Framework — Microsoft Foundryプロバイダー <strong>ツール</strong> ガードレールの概要
4. **VS CodeでFoundryを使い始める.** Foundry Toolkit
   Model Context Protocol

---

## 前へ

- [レッスン5 — 本番環境のホスト型エージェント](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [次へ](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [レッスン7 — マルチエージェントとA2A (レッスン5 — 本番環境のホスト型エージェント)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [レッスン7 — マルチエージェントとA2A](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [レッスン6：Microsoft Toolbox — エージェント向けのガバナンス付きツール (レッスン5)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Lesson 5 — Production Hosted Agents](https://modelcontextprotocol.io/)

---

**前へ:** [レッスン5 — 本番環境のホスト型エージェント](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **次へ:** [レッスン7 — マルチエージェントとA2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->