# 移行ガイド — Microsoft Foundry Agent Framework (2026年7月)

このガイドでは、コースのサンプルが当初対象としていた SDK の API を
移行先として使用する Microsoft Agent Framework パッケージに対応付けています。対象となるのは **2026年7月の移行時点です**. すべての対応関係と
以下のシグネチャは、その時点でインストール済みパッケージを調査して検証したものです
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK スナップショットであり、現在の API リファレンスではありません.** ルートのパッケージは `requirements.txt` より新しい
> パッケージバージョンを選択します。このガイドはコース環境で使用し、更新する前に
> 次の [現在の Foundry 統合リファレンス](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> と [モデルプロバイダーのリファレンス](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK 呼び出しを更新する前に確認してください。以下の変更前/変更後のスニペットは、過去の移行例です。

現在のコースでは、次の場所にあるコンポーネントパッケージをインストールしてください [requirements.txt](../../requirements.txt).
特に、古い `client.get_toolbox()` 呼び出しを以下の表から移植しないでください。
代わりに [実行可能な Toolbox コンシューマー](../../lesson-6-toolbox/toolbox_agent.py).
ローカルのフレームワークエージェントではなく、バージョン管理されたエージェントリソースを使う場合は、次の例と比較してください。
[保存済みプロンプトとマネージドハーネスの例](./lesson-2-agent-development/saved-agents/README.md)
および [ホステッドランタイム](./lesson-4-agentdeployment/README.md).

> **これが重要な理由:** ブランド名が変更されて **Microsoft Foundry**, クライアントのインターフェイスが移行しました
> から `agent_framework.azure` (従来の `AzureAI*` クラス) へ **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)。従来のトップレベルのホステッドツールクラスは
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) 削除され、ホステッド
> ツールは現在、 <strong>クライアントから</strong> 経由で `get_*_tool(...)` ファクトリーメソッドを使って作成されます。

---

## 1. インポートとクライアントの対応関係

| 旧 (コースサンプル) | 新 (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → を返す `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (クライアント側 MCP) | 変更なし — 引き続き `from agent_framework import MCPStreamableHTTPTool` |

**認証情報パラメーターの名称変更:** 旧クライアントでは受け取っていた引数 `async_credential=...`;
`FoundryChatClient` では受け取る引数 `credential=...`.

---

## 2. 検証済みのシグネチャ

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## 3. 変更前 / 変更後 — ホステッド MCP ツールを持つ単一のエージェント

<strong>変更前</strong> (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

<strong>変更後</strong> (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## 4. 変更前 / 変更後 — ホステッドファイル検索 (ベクトルストア)

<strong>変更前</strong> (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

<strong>変更後</strong>:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. 非推奨の非同期パターン

<strong>変更前</strong> (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` は非推奨です。ホステッドの `client.get_mcp_tool(...)`
(手動接続は不要)、またはクライアント側のものを使う必要がある場合は `MCPStreamableHTTPTool`、それを次の中でラップします
で `asyncio.run(...)` または `async with` コンテキスト。

---

## 6. 移行時点での高度な機能

| 機能 | インポート |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **可観測性 / 評価** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| <strong>ホステッドエージェントのランタイム</strong> | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **注.** これらのスニペットは、上記の2026年7月のパッケージに対して、インポートとシグネチャの両方を検証済みです。
> エンドツーエンドで実行するには、Microsoft Foundry プロジェクトとデプロイ済みのチャット
> モデルに加えて、 (ファイル検索用の) データが格納されたベクトルストアが必要です。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->