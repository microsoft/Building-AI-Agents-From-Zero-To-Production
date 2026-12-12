# レッスン7：マルチエージェントのオーケストレーションとエージェント間連携 (A2A)

作成者： [レッスン6](../lesson-6-toolbox/README.md) では、ガバナンスが適用されたツールとホスト型エージェントを構築できます。
しかし、実際のシステムで **1つの** エージェントだけを使うことはほとんどありません。規模を拡大するにつれて、 <strong>複数の</strong> エージェントを組み合わせます。その中には、自分が
所有するものも、ほかのチームが所有するものも、まったく別の組織で稼働するものもあります。このレッスンでは、エージェントがどのように
連携する **かを学びます。**.

マルチエージェント設計の形態の1つは、すでに
[レッスン2 `agent-orchestration.py`](../lesson-2-agent-development/README.md)で学びました。それは、 <strong>ハンドオフ</strong>
パターンです。トリアージエージェントが、単一プロセス内の専門エージェントに処理を振り分けます。 <strong>単一プロセス内</strong>. このレッスンでは、さらに
一段階上の **エージェント間連携（Agent-to-Agent） (A2A)**, 独立して稼働するエージェント向けのオープンプロトコルについて学びます。
<strong>ネットワークサービス</strong> として動作し、プロセス、チーム、組織の境界を越えて相互に呼び出します。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- 次の違いを説明する <strong>プロセス内オーケストレーション</strong> (ハンドオフ/ワークフロー) と
  **エージェント間連携（Agent-to-Agent） (A2A)** 通信を理解し、適切な方式を選択する。
- A2Aの構成要素を説明する： **Agent Card**, <strong>スキル</strong>, <strong>タスク</strong>, および <strong>ディスカバリー</strong>.
- <strong>公開する</strong> Microsoft Agent FrameworkのエージェントをA2Aサービスとして `A2AExecutor`.
- <strong>利用する</strong> ネットワーク上のピアとしてのリモートエージェントを `A2AAgent`.
- A2Aにエンタープライズの観点を適用する： **セキュリティ、ID、ガバナンス、可観測性、コスト**.

---

## 前提条件

1. 完了済みの [レッスン2](../lesson-2-agent-development/README.md) (エージェント開発とオーケストレーション).
2. サーバーには <strong>サーバー</strong>, 次の **Microsoft Foundry** プロジェクトと `gpt-5-codex` デプロイメントが必要です。また、
   **Azure CLI** で認証しておく必要があります `az login`。ローカルクライアントにはAzureの認証情報は必要ありません。
3. **Python 3.12+** と、コースの依存関係をインストールした環境 (`python -m pip install -r requirements.txt`
   リポジトリのルートから)を使用します。 `agent-framework-a2a` <strong>アダプター</strong> はプレリリース版です。このサンプルでは、
   extraとUvicornを含む1.x A2A Python SDKを使って、 `http-server` HTTPサーバーを起動します。
4. ルートに `FOUNDRY_PROJECT_ENDPOINT` を設定してください `.env`。コーディング用デプロイメントにカスタム
   名がある場合は、 `FOUNDRY_CODING_MODEL` にその名前を設定します。デフォルトは `gpt-5-codex`.

---

## 1. エージェントが連携する2つの方法

「マルチエージェント」に唯一のパターンはありません。適切なものを選ぶには、 <strong>境界</strong>:

| パターン | エージェントの実行場所 | 接続方法 | 適した用途 |
|---------|------------------|------------------|----------|
| **ハンドオフ / ワークフロー** (レッスン2) | 1つのプロセス、1つのコードベース | インメモリのグラフ (`HandoffBuilder`, `WorkflowBuilder`) | すべてのエージェントを自分で所有し、一緒にデプロイする場合。 |
| **エージェント間連携（Agent-to-Agent） (A2A)** (このレッスン) | 別々のサービス、別々のライフサイクル | オープンな **A2Aプロトコル** HTTP経由で、 **Agent Card** | エージェントを異なるチームや/組織が所有する場合、独立してスケーリングする場合、または異なるフレームワークで開発されている場合。 |

ハンドオフは、 <strong>アプリケーション内でのルーティング</strong>. を指します。一方、A2Aは、 **エージェントを
独立したサービスとして** 組み合わせることを指します。つまり、関数呼び出しからマイクロサービスへ移行するのと同じことです。

ここで構築するカスタムのマルチエージェントオーケストレーションとネットワーク接続されたA2Aピアは、Foundryの
<strong>ホスト型エージェント</strong> パスに対応します。Microsoft 365 Copilotの <strong>カスタムエンジンエージェント</strong> も
エージェント間連携のシナリオに対応しています。
Microsoft Copilotハーネスの **(プレビュー版)** は、Foundry内蔵のサブエージェントに処理を委任できますが、
これは、独立してデプロイされたネットワーク接続型A2Aピアと同じ境界ではありません。
Foundryの [マネージドA2Aツール](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
は、リモートエージェントを <strong>呼び出す</strong> ための別の方法です。 `a2a` プロトコル1.0向けは一般提供されています。
`a2a_preview` プロトコル0.3向けはプレビューのままです。ここでは、 <strong>サーバーとクライアントを自分で実行します</strong>;
このサンプルでは、どちらもデプロイされません。

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **これらを組み合わせる.** で構築するオーケストレーターには、 `HandoffBuilder` 次のような **リモートA2Aエージェントを**
> 参加エージェントとして含めることができます。プロセス内のルーティング先となるサービス自体は、どこで稼働していてもかまいません。

---

## 2. A2Aの構成要素

A2Aは <strong>オープンプロトコル</strong> (であり、Microsoft独自のものでは)ありません。そのため、A2AエージェントはMicrosoft
Agent Framework、LangGraph、カスタムコード、または他社の技術スタックから利用できます。重要な概念は4つあります。

- **Agent Card** — エージェントの情報を公開する小さなJSONドキュメントです。
  `/.well-known/agent-card.json`に公開され、エージェントの **名前、説明、URL、バージョン、
  スキル、機能を記載します。<strong>. これによってクライアントは、リモートエージェントに何ができるかを </strong>確認** できます。
- <strong>スキル</strong> — エージェントができることとして宣言される項目です。 (`id`, `name`, `description`, `tags`,
  `examples`)。クライアント (やモデルは、) これを使って呼び出すかどうかを判断します。
- <strong>タスク</strong> — サービスはメッセージを直接返すことも、リクエストを <strong>タスク</strong> (として追跡することもできます。送信済み →
  処理中 → 完了/失敗)。このサーバーはタスクをメモリ上で追跡し、エージェントの
  ストリーミングテキストを <strong>アーティファクト</strong>: として公開します。これは、完了したタスクからクライアントが読み取る出力です。
- <strong>ディスカバリー</strong> — URLだけを受け取ったクライアントはAgent Cardを取得し、エージェントの呼び出し方法を把握します。

---

## 3. エージェントをA2Aサービスとして公開する — `a2a_server.py`

の **構築・/提供** 側では、コーディングアシスタントをラップして `A2AExecutor`います。
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Agent Cardは、2つのことを
宣言 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`します。クライアントは、メッセージの送信先とエンコード方法の両方を
把握します。さらに、サーバーには2つのルートが登録されます。

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

エージェントのコードは <strong>変更されていない</strong> — `A2AExecutor` ことに注目してください。これにより、既存のエージェントをプロトコルに適合させています。
このサンプルの `FoundryTextExecutor` は、Responsesストリームのある特性を保ちます。最後の
テキストのスナップショットが <strong>置き換える</strong> ため、ストリーミングされた断片に回答が二重に追加されることはありません。
Agent Cardによって、エージェントが **検出可能になり、** あらゆるA2Aクライアントから利用できます。

---

## 4. リモートエージェントを利用する — `a2a_client.py`

の <strong>利用</strong> 側は、リモートエージェントに接続し、 **URLで**, Agent Cardを取得して、ローカルエージェントと
まったく同じように呼び出します。 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

こちらを参照してください。 `url` ここでは、信頼済みサーバーのベースURLを指定しています。 `url` だけを渡すと `A2AAgent` 公開済みのカードを取得せず、
最小限のカードを構築します。

これがA2Aの要点です。呼び出し元から見ると、リモートエージェントはほかの
`agent_framework` エージェントと同じように動作するため、ワークフローに組み込んだり、処理を引き継がせたりできます。たとえ
別のチームが所有する別のマシン上で、別のプロセスとして稼働していても同じです。

### 最初から最後まで実行する

次のコマンドは、 <strong>リポジトリのルート</strong>, から、両方のターミナルでコース用環境を使って実行してください。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

A2Aプロトコル経由でコーディングアシスタントの応答が届きます。公開されたAgent Cardを確認するには、ブラウザーで
`http://localhost:9000/.well-known/agent-card.json` を開きます。
ポート9000が使用中の場合は、両方の `A2A_PORT` と `A2A_SERVER_URL` を `.env`で変更してください。 `A2A_HOST`
はループバックに限定してください。このデモには **認証がありません。**. Ctrl+Cでサーバーを停止します。

**Azureを使わずに:** 実行するには、 `python -m unittest discover -s tests -p test_toolbox_a2a.py`A2Aテストで、利用可能なループバックポート上にサーバーを起動し、Agent Cardを検出して、実際の
JSON-RPCリクエストを
経由で送信します。 `A2AAgent`モデルを利用するエージェントのみ、決定論的なエージェントに置き換えています。

---

## 5. エンタープライズで考慮すべきこと

エージェントをネットワークサービス化すると、あらゆる分散システムと同様の課題が生じます。
さらに、AI特有の課題もいくつかあります。

- **IDと認証.** Agent Cardの `security_schemes` と `security_requirements`
  **は、認証について記述していますが、**, 強制するものではありません。デプロイ前に認証を強制し、各呼び出し元のタスクIDとコンテキストIDを認可してください。クライアントは
  を使って認証情報を付与できます。ネットワーク上のピアにはHTTPSと信頼できるエージェントURLを使用してください。
  `auth_interceptor`を使用してください。
- **ガバナンス.** A2Aを [レッスン6のToolbox](../lesson-6-toolbox/README.md)と組み合わせます。リモート
  エージェントを **A2Aツール** としてガバナンスが適用されたツールボックスに公開すれば、RBAC、認証情報の注入、
  ガードレールポリシーを一元的に適用できます。
- **可観測性.** リクエストがプロセス境界を越えるようになるため、呼び出しを通じてトレース情報を伝播させます。
  有効にする [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) を <strong>両方の</strong> 側、つまり
  オーケストレーターと各リモートエージェントで有効にすると、エンドツーエンドのトレースを1つにまとめられます。
- **バージョン管理.** Agent Cardには `version`があります。APIと同様に扱ってください。追加的な変更は安全ですが、
  スキルの契約を破壊的に変更する場合は、新しいバージョンと、利用側の移行期間が必要です。
- **信頼性.** リモートエージェントはそれぞれ独立して障害が発生します。タイムアウトを設定し、 (`A2AAgent(timeout=...)`) 部分的な障害を
  処理してください。 `InMemoryTaskStore` 再起動するとタスクが失われます。本番環境のレプリカには、
  所有権を確認できる、共有された永続ストアが必要です。
- **コスト.** リモートエージェントがモデル呼び出しを行わない場合も、1回の場合も、複数回の場合もあります。ファンアウトするとトークン
  コストが膨らむ可能性があります。多数にブロードキャストするより、 **1つの** 適切なエージェントにルーティングする方を優先してください。

ピアをすぐに呼び出すのではなく、スケジュールやイベントに基づいて後から実行するエージェントについては、
[レッスン10：ルーチン](../lesson-10-routines/README.md) (プレビュー).

---

## 実践演習

1. **2つ目のサービスを追加する.** をコピーして、 `a2a_server.py` employee-search <strong>エージェントをポート</strong> で
   公開し、独自のAgent Cardとスキルを設定します。両方を起動して、クライアントからそれぞれを呼び出します。
2. **リモートピアをオーケストレーションする.** 小規模な `HandoffBuilder` (または単純なルーターを構築し、参加エージェントに) を
   2つの `A2AAgent`を含めます。それぞれのサービスを指すものです。クエリを適切なエージェントにルーティングします。
3. **セキュリティを追加する.** クライアントに `auth_interceptor` を追加し、サーバーでベアラートークンを必須にします。
   トークンがない場合、何が起きるでしょうか。本番環境では、トークンをどこに保存しますか。
4. **ハンドオフとA2A.** 短い段落を2つ書きます。レッスン2のプロセス内
   ハンドオフを使い続けるのはどのような場合でしょうか。また、A2Aの複雑さを加える価値があるのはどのような場合でしょうか。それぞれ具体例を挙げてください。

---

## リソース

- [A2Aエージェントのセルフホスト — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [ワークフロー機能とマルチエージェントオーケストレーション — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2Aプロトコル仕様](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent ServiceからA2Aエンドポイントに接続する](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Serviceの概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceのプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilotハーネスをプロンプトエージェントとともに使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilotハーネスの発表とホスト型エージェントのレジリエンス](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot StudioのMicrosoft Copilotハーネスを利用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot向けの宣言型エージェントとカスタムエンジンエージェントの比較](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent FrameworkとFoundry Agent Serviceの統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent FrameworkでリモートA2Aエージェントに接続する](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**前へ:** [レッスン6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->