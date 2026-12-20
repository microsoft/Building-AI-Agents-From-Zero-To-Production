# レッスン7：マルチエージェントオーケストレーションとエージェント間連携 (A2A)

前のレッスンでは [レッスン6](../lesson-6-toolbox/README.md) ガバナンスが適用されたツールとホスト型エージェントを構築できます。
しかし、実際のシステムで **1つの** エージェントだけを使うことはほとんどありません。規模が大きくなるにつれて、 <strong>複数の</strong> エージェントを組み合わせます。その中には、自分が
所有するものもあれば、他のチームが所有するもの、さらには別の組織で稼働するものもあります。このレッスンでは、エージェントがどのように連携するかを
学びます **。**.

マルチエージェント設計の一形態は、すでに
[レッスン2の `agent-orchestration.py`](../lesson-2-agent-development/README.md)で紹介しました。これは、トリアージエージェントが専門エージェントに処理を振り分ける <strong>ハンドオフ</strong>
パターンです。これは <strong>単一のプロセス内で</strong>. 実現されます。このレッスンでは、さらに
一段上のレベル、つまり **エージェント間連携 (A2A)**, に進みます。これは、独立して稼働するエージェント向けのオープンプロトコルで、
<strong>ネットワークサービスとして</strong> プロセス、チーム、組織の境界を越えて相互に呼び出します。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- 次の違いを説明する <strong>プロセス内オーケストレーション</strong> (ハンドオフ/ワークフロー) と
  **エージェント間連携 (A2A)** 通信について説明し、適切な方式を選択する。
- A2Aの構成要素を説明する： **Agent Card**, <strong>スキル</strong>, <strong>タスク</strong>, および <strong>ディスカバリー</strong>.
- <strong>公開する</strong> Microsoft Agent FrameworkのエージェントをA2Aサービスとして `A2AExecutor`.
- <strong>利用する</strong> リモートエージェントをネットワーク上のピアとして `A2AAgent`.
- A2Aに関するエンタープライズ上の考慮事項を適用する： **セキュリティ、ID、ガバナンス、可観測性、コスト**.

---

## 前提条件

1. 完了していること [レッスン2](../lesson-2-agent-development/README.md) (エージェントの開発とオーケストレーション).
2. サーバーには <strong>サーバー</strong>, を **Microsoft Foundry** プロジェクトと `gpt-5-codex` デプロイメントを用意し、
   **Azure CLI** で認証しておくこと `az login`。ローカルクライアントにはAzureの認証情報は不要です。
3. **Python 3.12+** コースの依存関係をインストール済みであること (`python -m pip install -r requirements.txt`
   リポジトリのルートから)。 `agent-framework-a2a` <strong>アダプター</strong> はプレリリースです。このサンプルでは
   1.x A2A Python SDKとその `http-server` 追加パッケージ、およびUvicornを使用してHTTPを提供します。
4. 設定する `FOUNDRY_PROJECT_ENDPOINT` ルートにある `.env`。コーディング用デプロイメントにカスタムの
   名前がある場合は、 `FOUNDRY_CODING_MODEL` にその名前を設定します。既定値は `gpt-5-codex`.

---

## 1. エージェントが連携する2つの方法

「マルチエージェント」に決まったパターンはありません。適切なものを選ぶには、 <strong>境界</strong>:

| パターン | エージェントの実行場所 | 接続方法 | 適した状況 |
|---------|------------------|------------------|----------|
| **ハンドオフ / ワークフロー** (レッスン2) | 1つのプロセス、1つのコードベース | インメモリグラフ (`HandoffBuilder`, `WorkflowBuilder`) | すべてのエージェントを自分で所有し、一緒にデプロイする場合。 |
| **エージェント間連携 (A2A)** (このレッスン) | 別々のサービス、別々のライフサイクル | オープンな **A2Aプロトコル** HTTP経由で、 **Agent Card** | エージェントを別々のチームが所有している場合、/組織をまたぐ場合、独立してスケーリングする場合、または異なるフレームワークで記述されている場合。 |

ハンドオフは、 <strong>アプリケーション内でのルーティング</strong>. を扱います。 **A2Aは、エージェントを
独立したサービスとして** 組み合わせることを扱います。つまり、エージェントにおいて関数呼び出しからマイクロサービスへ移行するようなものです。

ここで構築するカスタムのマルチエージェントオーケストレーションとネットワーク上のA2Aピアは、Foundryの
<strong>ホスト型エージェント</strong> の方式に適合します。Microsoft 365 Copilotの <strong>カスタムエンジンエージェント</strong> も
エージェント間シナリオをサポートしています。
Microsoft Copilotハーネスの **(プレビュー)** 版はFoundryで組み込みのサブエージェントに処理を委任できますが、
独立してデプロイされたネットワーク上のA2Aピアとは境界が異なります。
Foundryの [マネージドA2Aツール](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
は、リモートエージェントを <strong>呼び出す</strong> 別の方法です。 `a2a` プロトコル1.0向けは一般提供されており、
`a2a_preview` プロトコル0.3向けはプレビューのままです。ここでは、 <strong>サーバーとクライアントを自分で実行します</strong>;
。このサンプルではどちらもデプロイされません。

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

> **これらは組み合わせて使えます.** 次を使って構築するオーケストレーターでは、 `HandoffBuilder` 参加者として **リモートA2Aエージェントを**
> 含めることができます。プロセス内のルーティングから、どこでも稼働するサービスへ接続できます。

---

## 2. A2Aの構成要素

A2Aは <strong>オープンプロトコル</strong> (であり、Microsoft固有のものではありません)。そのため、A2AエージェントはMicrosoft
Agent Framework、LangGraph、カスタムコード、または他社のスタックから利用できます。重要な概念は4つあります。

- **Agent Card** —エージェントの情報を公開する、小さなJSONドキュメントです。
  `/.well-known/agent-card.json`には、エージェントの **名前、説明、URL、バージョン、
  スキル、機能が記載されています<strong>. 。これによってクライアントは、リモートエージェントが何をできるかを </strong>検出** できます。
- <strong>スキル</strong> —エージェントが実行できると宣言された機能です (`id`, `name`, `description`, `tags`,
  `examples`)。クライアント (とモデルは) これを使って、エージェントを呼び出すかどうかを判断します。
- <strong>タスク</strong> —サービスはメッセージを直接返すことも、リクエストを <strong>タスク</strong> (として追跡することもできます。状態は「送信済み」から「処理中」へ進み、最終的に「完了」または
  失敗/となります)。このサーバーはタスクをメモリ内で追跡し、エージェントの
  ストリーミングされたテキストを <strong>アーティファクト</strong>: として公開します。これは、クライアントが完了したタスクから読み取る出力です。
- <strong>ディスカバリー</strong> —URLだけを受け取ったクライアントがAgent Cardを取得し、エージェントの呼び出し方法を把握します。

---

## 3. エージェントをA2Aサービスとして公開する — `a2a_server.py`

この **公開/側は、コーディングアシスタントを** でラップします `A2AExecutor`。
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` のAgent Cardは2つの役割を果たします。まず、
を宣言します `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`。クライアントは
メッセージの送信先とそのエンコード方法の両方を把握します。次に、サーバーは2つのルートをマウントします。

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

エージェントのコードは <strong>変更されていません</strong> — `A2AExecutor` が、既存のエージェントをプロトコルに適合させます。
サンプルの `FoundryTextExecutor` は、Responsesストリームの詳細を1つ維持します。最終的な
テキストのスナップショットが **置き換えるのは、** ストリーミングされた断片です。回答をもう一度追加することはありません。
Agent Cardによって、エージェントは <strong>検出可能になり</strong> あらゆるA2Aクライアントから利用できます。

---

## 4. リモートエージェントを利用する — `a2a_client.py`

この <strong>利用</strong> 側は、URLを指定してリモートエージェントに接続し、 **Agent Cardを取得して、**, ローカルエージェントとまったく同じように呼び出します。詳細は
を参照してください。 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

ここ `url` には信頼されたサーバーのベースURLを指定します。 `url` だけを `A2AAgent` に渡すと、公開済みのカードを取得せず、
最小限のカードが構築されます。

これこそがA2Aの要点です。呼び出し側から見ると、リモートエージェントは他の
`agent_framework` エージェントと同じように振る舞うため、ワークフローに組み込んだり、処理を引き継がせたりできます。実際には、
異なるプロセス、異なるマシンで、別のチームが所有していてもです。

### 最初から最後まで実行する

次のコマンドを <strong>リポジトリのルート</strong>, から、両方のターミナルでコース環境を使って実行してください。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

A2Aプロトコルを介してコーディングアシスタントの応答が届くことを確認できます。ブラウザーで
`http://localhost:9000/.well-known/agent-card.json` を開くと、公開されているAgent Cardが表示されます。
ポート9000が使用中の場合は、 `A2A_PORT` と `A2A_SERVER_URL` の `.env`を両方変更してください。 `A2A_HOST`
はループバックに限定してください。このデモには <strong>認証がありません</strong>. Ctrl+Cでサーバーを停止します。

**Azureなしで:** 実行するには `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
テストでは、空いているループバックポートでサーバーを起動し、Agent Cardを検出して、実際の
JSON-RPCリクエストを `A2AAgent`経由で送信します。モデルを利用するエージェントだけが決定的なエージェントに置き換えられます。

---

## 5. エンタープライズ上の考慮事項

エージェントをネットワークサービスにすると、あらゆる分散システムと同じ考慮事項が生じます。
さらに、AI特有の項目もいくつかあります。

- **IDと認証.** Agent Cardの `security_schemes` と `security_requirements`
  <strong>は認証について記述します</strong>, が、強制はしません。デプロイ前に認証を強制し、
  各呼び出し元のタスクIDとコンテキストIDを認可してください。クライアントは
  `auth_interceptor`を使って認証情報を付与できます。ネットワーク上のピアにはHTTPSと信頼できるエージェントURLを使用してください。
- **ガバナンス.** A2Aを [レッスン6のToolbox](../lesson-6-toolbox/README.md)と組み合わせます。リモート
  エージェントは **A2Aツール** としてガバナンス適用済みのツールボックスに公開できます。これにより、RBAC、認証情報の注入、
  ガードレールポリシーを一元的に適用できます。
- **可観測性.** リクエストがプロセス境界を越えるため、呼び出し全体にわたってトレースを伝播させます。
  有効にする [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) を <strong>両方の</strong> オーケストレーターと各リモートエージェント
  で有効にすると、エンドツーエンドのトレースを1つにまとめられます。
- **バージョン管理.** Agent Cardには `version`があります
  。APIと同様に扱ってください。後方互換性のある変更は安全ですが、スキルの契約を破る変更には新しいバージョンと、利用側の移行期間が必要です。
- **信頼性.** リモートエージェントはそれぞれ独立して障害が発生します。タイムアウトを設定し、 (`A2AAgent(timeout=...)`) 部分的な障害を
  処理してください。 `InMemoryTaskStore` は再起動時にタスクを失います。本番環境のレプリカには、
  所有権チェック付きの共有永続ストアが必要です。
- **コスト.** リモートエージェントはモデル呼び出しを0回、1回、または複数回行う可能性があります。ファンアウトによってトークン
  のコストが増えるため、多数のエージェントにブロードキャストするより、適切な **1つの** エージェントにルーティングする方法を優先してください。

ピアをすぐに呼び出すのではなく、スケジュールやイベントに応じて後で実行するエージェントについては、
[レッスン10：ルーティン](../lesson-10-routines/README.md) (プレビュー).

---

## 実践演習

1. **2つ目のサービスを追加する.** をコピーして `a2a_server.py` employee-search <strong>エージェントを</strong> ポート
   9001で公開し、独自のAgent Cardとスキルを設定します。両方を実行し、クライアントからそれぞれを呼び出してください。
2. **リモートピアをオーケストレーションする.** 小規模な `HandoffBuilder` (またはプレーンなルーター) を構築し、その参加者に
   2つの `A2AAgent`を含めます。2つのサービスを指すものをそれぞれ用意し、クエリを適切な方にルーティングしてください。
3. **セキュリティを追加する.** クライアントに `auth_interceptor` を追加し、サーバーでベアラートークンを必須にしてください。
   トークンがないと何が起こるでしょうか。本番環境ではトークンをどこに保存しますか。
4. **ハンドオフとA2A.** 短い段落を2つ書いてください。レッスン2のプロセス内
   ハンドオフを使い続けるのはどのような場合ですか。また、A2Aの追加の複雑さが正当化されるのはどのような場合ですか。それぞれ具体例を挙げてください。

---

## リソース

- [A2Aエージェントをセルフホストする — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [ワークフロー機能とマルチエージェントオーケストレーション — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2Aプロトコル仕様](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent ServiceからA2Aエンドポイントに接続する](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Serviceの概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceのプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [プロンプトエージェントでMicrosoft Copilotハーネスを使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilotハーネスの発表とホスト型エージェントの回復性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot StudioのMicrosoft Copilotハーネスを利用するエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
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