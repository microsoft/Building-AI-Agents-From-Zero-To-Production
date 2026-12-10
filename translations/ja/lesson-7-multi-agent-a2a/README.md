# レッスン7：マルチエージェントのオーケストレーションとエージェント間連携 (A2A)

〜によって [レッスン6](../lesson-6-toolbox/README.md) ガバナンスが適用されたツールとホスト型エージェントを構築できます。
しかし、実際のシステムで **1体の** エージェントだけが使われることはほとんどありません。規模が大きくなるにつれて、 <strong>複数の</strong> エージェントを組み合わせます。自分たちが
管理するものもあれば、別のチームが管理するものや、別の組織で動作するものもあります。このレッスンでは、エージェントがどのように
連携して動作 **するのかを学びます。**.

マルチエージェント設計の一形態は、すでに
[レッスン2の `agent-orchestration.py`](../lesson-2-agent-development/README.md)で学びました。それは <strong>ハンドオフ</strong>
パターンです。トリアージエージェントが、専門エージェントに処理を引き継ぎます。 <strong>単一プロセス内</strong>. での話でした。このレッスンでは、さらに
一段階上の **エージェント間連携 (A2A)**, へ進みます。これは、独立した
<strong>ネットワークサービス</strong> として動作し、プロセス、チーム、組織の境界を越えて互いを呼び出すエージェントのためのオープンプロトコルです。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- 次の違いを説明する <strong>プロセス内オーケストレーション</strong> (のハンドオフ/ワークフロー) と
  **エージェント間連携 (A2A)** 通信の違いを説明し、適切な方式を選択する。
- A2Aの構成要素を説明する： **Agent Card**, <strong>スキル</strong>, <strong>タスク</strong>, および <strong>ディスカバリー</strong>.
- <strong>公開する</strong> Microsoft Agent FrameworkのエージェントをA2Aサービスとして `A2AExecutor`.
- <strong>利用する</strong> リモートエージェントをネットワーク上のピアとして `A2AAgent`.
- A2Aに関するエンタープライズ上の考慮事項に対応する： **セキュリティ、ID、ガバナンス、可観測性、コスト**.

---

## 前提条件

1. 完了済みの [レッスン2](../lesson-2-agent-development/README.md) (エージェントの開発とオーケストレーション).
2. 最新のモデルデプロイを含む **Microsoft Foundry** プロジェクト (たとえば `gpt-5.1`、および
   `gpt-5-codex` コードサンプル用の)。廃止されたGPT-4oは使用しないでください。 / GPT-4.1。
3. **Azure CLIで** 認証済みであること： `az login`.
4. **Python 3.12+** と、このコースの依存関係がインストールされていること (`pip install -r ../requirements.txt`).
   レッスン7ではプレビュー版の `agent-framework-a2a`, `a2a-sdk`と `uvicorn` パッケージが追加されます。
5. `FOUNDRY_PROJECT_ENDPOINT` および `FOUNDRY_MODEL` を設定する方法については、 `.env` (コースのREADMEを参照してください。).

---

## 1. エージェントが連携する2つの方法

「マルチエージェント」に唯一のパターンはありません。適切なものを選ぶには、 <strong>境界</strong>:

| パターン | エージェントの実行場所 | 接続方法 | 適用場面 |
|---------|------------------|------------------|----------|
| **ハンドオフ / ワークフロー** (レッスン2) | 1つのプロセス、1つのコードベース | メモリ内グラフ (`HandoffBuilder`, `WorkflowBuilder`) | すべてのエージェントを自分たちで管理し、まとめてデプロイする場合。 |
| **エージェント間連携 (A2A)** (このレッスン) | 別々のサービス、別々のライフサイクル | オープンな **A2Aプロトコル** HTTP経由で通信し、次を通じて検出される **Agent Card** | エージェントが異なるチームによって管理されている場合、/組織が異なる場合、独立してスケールする場合、または異なるフレームワークで実装されている場合。 |

ハンドオフは、アプリケーション内での <strong>ルーティング</strong>. を指します。一方、A2Aは、エージェントを **独立した
サービスとして** 組み合わせることを指します。つまり、関数呼び出しからマイクロサービスへ移行するのと同じ考え方です。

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

> **組み合わせられます.** を使って構築したオーケストレーターには、 `HandoffBuilder` 次のようなものを参加させることができます： **リモートA2Aエージェント**
> 。インプロセスのルーティング先として、どこでも実行できるサービスを指定できます。

---

## 2. A2Aの構成要素

A2Aは <strong>オープンプロトコル</strong> (であり、Microsoft固有のものではありません)。そのため、A2AエージェントはMicrosoft
Agent Framework、LangGraph、独自コード、または他社のスタックから利用できます。重要な概念は4つあります。

- **Agent Card** — エージェントの情報を公開する小さなJSONドキュメントで、
  `/.well-known/agent-card.json`に公開され、エージェントの **名前、説明、URL、バージョン、
  スキル、機能が記載されています。<strong>. これにより、クライアントは </strong>検出** して、リモートエージェントが何をできるかを把握します。
- <strong>スキル</strong> — エージェントが実行できると宣言された処理 (`id`, `name`, `description`, `tags`,
  `examples`)。クライアント (やモデルは、) これを使って呼び出すべきかどうかを判断します。
- <strong>タスク</strong> — A2Aエージェントへの呼び出しは、 <strong>タスク</strong> であり、ライフサイクルを持ちます。 (送信済み → 処理中 →
  完了/または失敗)。サーバーはタスクを <strong>タスクストア</strong>; で追跡し、ストリーミングによる更新もサポートします。
- <strong>ディスカバリー</strong> — URLだけを受け取ったクライアントはAgent Cardを取得し、エージェントの呼び出し方法を把握します。

---

## 3. エージェントをA2Aサービスとして公開する — `a2a_server.py`

の **構築/と提供** 側では、Microsoft Agent Frameworkの任意のエージェントを `A2AExecutor` でラップし、マウントします。
A2A HTTPアプリケーション上に配置します。 [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py)要点となる接続部分は次のとおりです。

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

エージェントのコードが <strong>変更されていない</strong> — `A2AExecutor` ことに注目してください。既存のエージェントをプロトコルに適合させます。
Agent Cardによってエージェントは <strong>検出可能になり</strong> 、あらゆるA2Aクライアントから利用できるようになります。

---

## 4. リモートエージェントを利用する — `a2a_client.py`

の <strong>利用</strong> 側は、リモートエージェントに接続し、 **URLを使って**, そのAgent Cardを取得して呼び出します。
ローカルエージェントとまったく同じように利用できます。 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

これがA2Aの要点です。呼び出し側から見ると、リモートエージェントは他のどの
`agent_framework` エージェントとも同じように扱えるため、ワークフローに組み込んだり、処理を引き継いだりできます。実際には、
別のプロセス、別のマシンで、別のチームが管理しています。

### 最初から最後まで実行する

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

コーディングアシスタントの応答がA2Aプロトコル経由で届くことを確認できます。ブラウザーで
`http://localhost:9000/.well-known/agent-card.json` を開くと、公開されたAgent Cardを確認できます。

---

## 5. エンタープライズ上の考慮事項

エージェントをネットワークサービスにすると、あらゆる分散システムと同じ考慮事項が生じます。
さらに、AI固有の考慮事項もいくつかあります。

- **IDと認証.** A2Aエージェントを認証なしで公開してはいけません。Agent Cardには
  `security` / `security_schemes`が含まれ、 `A2AAgent` は `auth_interceptor` を受け付けます。そのため、呼び出し側は
  認証情報 (（OAuthベアラートークン、APIキー）)を付与します。Entra IDの / マネージドIDを、本番環境での
  サービス間認証に使用し、サービスをゲートウェイの背後に配置してください。
- **ガバナンス.** A2Aを次のものと組み合わせます。 [レッスン6のToolbox](../lesson-6-toolbox/README.md)：リモート
  エージェントを **A2Aツール** としてガバナンスが適用されたツールボックス内に公開すれば、RBAC、認証情報の注入、
  ガードレールポリシーを一元的に適用できます。
- **可観測性.** リクエストがプロセス境界を越えるため、呼び出し全体にわたってトレースを伝播させます。
  有効にする [Foundry Observability / と](../lesson-3-agent-evals/README.md) を使用し、 <strong>両方の</strong> オーケストレーターと各リモートエージェントで、
  エンドツーエンドのトレースを1つ取得できるようにします。
- **バージョン管理.** Agent Cardには `version`があります。APIと同じように扱い、後方互換性のある変更は安全ですが、
  スキルの契約を破壊的に変更する場合は、新しいバージョンと利用側の移行期間が必要です。
- **信頼性.** リモートエージェントはそれぞれ独立して障害が発生します。タイムアウトを設定し、 (`A2AAgent(timeout=...)`)部分的な障害に対処し、
  応答の遅いピアによってオーケストレーション全体がブロックされないようにしてください。
- **コスト.** リモートエージェントの呼び出しはそれぞれ独立したモデル呼び出しです。呼び出し先を増やすとトークン費用も増えるため、
  予算を確保し、複数のエージェントに一斉送信するより、最適な **1体の** エージェントにルーティングする方法を優先してください。

---

## 実践演習

1. **2つ目のサービスを追加する.** をコピーして、 `a2a_server.py` ポート **上でemployee-searchエージェントを公開し、専用のAgent Cardとスキルを設定します。** を使用します。
   両方を実行し、クライアントからそれぞれを呼び出します。
2. **リモートピアをオーケストレーションする.** 小規模な `HandoffBuilder` (または単純なルーターを構築し、) その参加者に
   2つの `A2AAgent`を含めて、2つのサービスを指定します。クエリを適切な方にルーティングします。
3. **セキュリティを確保する.** クライアントに `auth_interceptor` を追加し、サーバーでベアラートークンを必須にします。
   トークンがない場合、何が起こるでしょうか。本番環境ではトークンをどこに保存しますか。
4. **ハンドオフとA2A.** 次の2点について、それぞれ短い段落を書きます。レッスン2のインプロセス
   ハンドオフを使い続けるのはどのような場合で、A2Aの複雑さを追加する価値があるのはどのような場合でしょうか。それぞれ具体例を挙げてください。

---

## リソース

- [エージェント間連携 (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [マルチエージェントのオーケストレーション — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [A2Aプロトコル仕様](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service — マルチエージェントパターン](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**前へ:** [レッスン6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->