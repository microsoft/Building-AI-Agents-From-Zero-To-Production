# 移行ガイド — Microsoft Foundry Agent Framework (2026年7月)

このガイドでは、コースのサンプルが当初対象としていた SDK の API 範囲を
Microsoft Agent Framework のパッケージに対応付けます。移行時期は **2026年7月**. 以下の対応関係と
シグネチャは、インストール済みパッケージを調べ、いずれも当時確認したものです
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK のスナップショットであり、最新の API リファレンスではありません.** ルートの `requirements.txt` では、より新しい
> パッケージバージョンが選択されています。この記録にある移行内容より新しいバージョンです。コースの環境ではこれを使用し、SDK 呼び出しを更新する前に
> 以下を参照してください： [現在の Foundry 統合リファレンス](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> および [モデルプロバイダーのリファレンス](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK 呼び出しを更新する前に。以下の変更前・変更後の/スニペットは、過去の移行例です。

現在のコースでは、次のコンポーネントパッケージをインストールしてください： [requirements.txt](../../requirements.txt).
特に、以下の表にある古い `client.get_toolbox()` 呼び出しを移植するのではなく、
こちらを [実行可能な Toolbox コンシューマー](../../lesson-6-toolbox/toolbox_agent.py).
ローカルのフレームワークエージェントではなく、バージョン管理されたエージェントリソースを使う場合は、
[保存済みプロンプトとマネージドハーネスの例](./lesson-2-agent-development/saved-agents/README.md)
と [ホステッドランタイム](./lesson-4-agentdeployment/README.md).

> **重要な理由:** へのブランド変更に伴い、 **Microsoft Foundry**, クライアントの API が
> から `agent_framework.azure` (従来の `AzureAI*` クラス) へ移行しました **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)。従来のトップレベルのホステッドツールクラスは
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) 削除され、ホステッド
> ツールは現在、 <strong>クライアントから</strong> ファクトリーメソッドを介して `get_*_tool(...)` 作成されます。

---

## 1. インポートとクライアントの対応関係

| 旧 (コースのサンプル) | 新 (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → を返す `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (クライアント側 MCP) | 変更なし — 引き続き `from agent_framework import MCPStreamableHTTPTool` |

**認証情報パラメーターの名称変更:** 従来のクライアントでは `async_credential=...`;
`FoundryChatClient` では `credential=...`.

---

## 2. 検証済みシグネチャ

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

## 3. 変更前 / ・変更後 — ホステッド MCP ツールを使う単一エージェント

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

## 4. 変更前 / ・変更後 — ホステッドファイル検索 (ベクターストア)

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

`asyncio.get_event_loop()` は非推奨です。ホステッド `client.get_mcp_tool(...)`
(手動接続なし)、またはクライアント側の `MCPStreamableHTTPTool`を使う必要がある場合は、それを
で `asyncio.run(...)` または `async with` コンテキストでラップしてください。

---

## 6. 移行時点での高度な機能

| 機能 | インポート |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **オブザーバビリティ / 評価** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| <strong>ホステッドエージェントランタイム</strong> | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **注.** これらのスニペットは、上記の2026年7月のパッケージに対して、インポートとシグネチャを検証済みです。
> エンドツーエンドの実行には、Microsoft Foundry プロジェクト、デプロイ済みのチャット
> モデル、および (ファイル検索の場合は) データが登録されたベクターストアも必要です。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->