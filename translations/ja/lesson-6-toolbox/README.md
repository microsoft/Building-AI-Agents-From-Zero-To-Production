# レッスン6：Microsoft Toolbox — エージェント向けのガバナンスされたツール

第 [レッスン5](../lesson-5-hosted-agents-production/README.md) までに、ホスト型エージェントは
ストレージと、組織に必要なガバナンス体制を備えて本番環境で稼働しています。しかし、
レッスン4のエージェントを振り返ると、すべてのツールが <strong>ハードコード</strong> されていました。たとえば `main.py` Microsoft Learn MCP URL、
ファイル検索のベクトルストアなどです。エージェントが1つなら問題ありません。しかし、 <strong>それでは</strong> 規模を拡大でき
ません。数十のエージェントやチームを抱える組織ではなおさらです。

このレッスンでは **Microsoft Toolbox**: について紹介します。これは、Foundryで厳選した一連の
ツールを **一度定義し、**, 一元的に管理 **して、**, 単一の **ガバナンスされたエンドポイント
を通じて、あらゆるエージェントに公開できる仕組みです。**. なお、 [Toolbox サービスは一般提供されています](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
が、個々のツールやクライアント統合は異なるリリース状況の場合があります。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- Toolboxが解決するツールの乱立問題を説明する。
- Toolboxツールの構築、検出、利用、ガバナンスの方法を説明する。
- <strong>構築</strong> Foundry SDKを使用してToolboxのバージョンを作成する。
- <strong>利用</strong> 1つのMCPエンドポイント経由で、ローカルのMicrosoft Agent FrameworkエージェントからToolboxを利用する。
- 使用 <strong>バージョン管理</strong> を活用して、エージェントのコード変更や再デプロイなしにツールの変更を反映する。
- 適用 <strong>ガバナンス</strong>: RBAC、資格情報の注入、ガードレール (RAI) ポリシーを適用する。

---

## 前提条件

1. 完了済みの [レッスン4](../lesson-4-agentdeployment/README.md) および、できれば
   [レッスン5](../lesson-5-hosted-agents-production/README.md).
2. アクセス許可を持つ **Microsoft Foundry** プロジェクト。Toolboxリソースを作成および管理できる必要があります。
3. **Azure CLI** で認証済みであること。 `az login`サンプルではトークンを要求します。
   `https://ai.azure.com/.default` 開発者のIDを使用します。
4. **Python 3.12+** コースの依存関係がインストールされていること。 (`python -m pip install -r requirements.txt`
   リポジトリのルートから).
5. モデルのデプロイ (（例： `gpt-5.1`)ルートにある `.env`を設定し、 `FOUNDRY_PROJECT_ENDPOINT`
   プロジェクトのエンドポイントを指定し、 `FOUNDRY_MODEL` には <strong>デプロイ名を指定します</strong>.

---

## 1. 問題：ツールの乱立

1つのエージェントが、REST API、MCPサーバー、コネクタ、フローなど、多数のツールに依存することがあります。それぞれが
独自の認証方式と担当チームを持っています。組織全体に拡大すると、次のような問題が発生します。

- チームは <strong>同じツールを再実装</strong> します。
- <strong>資格情報がエージェントやリポジトリ間で</strong> 重複します。
- <strong>ガバナンスに一貫性がなくなり</strong> 、各エージェントが独自にポリシーを適用するか、 (適用し忘れる) ようになります。
- また、 <strong>可視性も乏しく</strong> 、どのツールが存在し、誰が使っているのか把握できません。

開発者の作業が滞るのは、モデルの能力不足ではなく、 **ツール統合が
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

企業には、ゲートウェイ、資格情報の保管庫、ポリシー、可観測性といったインフラストラクチャがすでにあります。
不足していたのは、それらを **再利用可能で、
検出可能かつ既定でガバナンスされるものとしてまとめる開発者エクスペリエンスです。**. それがToolboxです。

---

## 2. Toolboxとは

「 **Toolbox** 」は、 **Foundryのマネージドリソース**. です。厳選した一連のツールを一度定義し、
Foundryで一元管理して、 **単一のMCP互換エンドポイント** を通じて、あらゆる
エージェントから利用できます。実行時には、プラットフォームが **資格情報の注入、トークンの更新、
企業ポリシーの適用を処理します。**.

Toolboxはマネージドリソースなので、ツールの追加、削除、再構成を行っても、 **エージェントのコードを
変更する必要はありません。** エージェントは常に同じエンドポイントに接続します。

「 [Toolboxの概要](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
」では、ツールを扱う4つの方法を説明しています。

| 柱 | 可能になること |
|--------|-----------------|
| <strong>構築</strong> | ツールを選択し、接続を構成して、バージョンを公開する。 |
| <strong>検出</strong> | ツール検索を使い、各モデルリクエストにすべての定義を列挙せずに、関連するツールを見つける。 |
| <strong>利用</strong> | エージェントを1つのMCP互換エンドポイントに接続して、ツールを検出し呼び出す。 |
| <strong>ガバナンス</strong> | アクセス、ポリシー、バージョンの昇格を一元管理する。 |

利用するインターフェイスは **オープンです。**: MCP互換のランタイムやクライアントなら、どれでもToolboxを利用できます。例：
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio、または
カスタムコード。

Toolboxはホスト型エージェント専用ではなく、さまざまな種類のエージェントで共有できます。
Microsoft Copilotハーネスを使用するプロンプトエージェント **(（プレビュー）)** からToolboxを呼び出せますが、そのエージェント自身の
インスタンスIDには、ユーザーのロールとは別に、プロジェクトで **Foundry User** ロールが必要です。
このロールはエージェントの作成後に割り当ててください。
[ハーネスIDの前提条件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### を参照してください。

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(（A2A）)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill参照 (（プレビュー）)に加え、Toolboxレイヤーで適用される
**ガードレール (（RAI）) ポリシー** も含められます。

> **ヒント:** モデルが似たツールを区別できるよう、名前を使い分け、説明を明確にしてください。
> サポート対象のツール、リージョン、モデル、クライアントについては、 [Toolboxガイド](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> を確認してください。

---

## 3. Toolboxを構築する

コースの `azure-ai-projects` パッケージを使い、 `project.toolboxes.create_version` と
Toolbox専用のツールクラスを利用します。次の例では、読み取り専用の
Microsoft Learnドキュメント検索を含むバージョンを公開します。 **このスクリプトを実行すると、Foundryプロジェクトに書き込みが行われます。**. すでに
Toolboxがある場合は、この手順を飛ばし、そのコンシューマーエンドポイントを使用してください。

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

公開されているLearn MCPサーバーでは、下流サービス用の資格情報は不要です。保護されたサーバーの場合は、
Foundryの **接続を構成し、** その接続を参照してください。 `project_connection_id`。API
キーをエージェントに記述してはいけません。REST APIやFoundry Toolkitを使ってToolboxを管理することもできます。 `azd`。

---

## 4. エージェントからToolboxを利用する

Toolboxは **MCPエンドポイント**. を公開します。利用方法は2通りあります。

| ロール | エンドポイント | 用途 |
|------|----------|-------------|
| **Toolboxコンシューマー** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | エージェントを接続します。常に <strong>既定のバージョン</strong>. |
| **Toolbox開発者** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 昇格前に特定のバージョンをテストします。 |

> **エージェントは <em>コンシューマー</em> エンドポイント.** に接続します。常に既定のバージョンが提供されるため、
> 新しいバージョンを昇格 **しても、エージェントのコード変更や再デプロイは不要です。**.

### ローカルエージェントを接続するコードは、

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) を使用します。 `FoundryToolbox`これは、
プレリリース `agent-framework-foundry-hosting` パッケージによって提供されます。モデルサービスが呼び出すホスト型MCPツールとは異なり、
このアダプターはエージェントのプロセス内で実行されます。 <strong>ツールの検出とツール呼び出しの</strong> 両方を認証し、
Toolboxのツールごとの承認設定をAgent Frameworkの承認リクエストにマッピングします。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

ルートにあるこれらの環境変数を設定してください。 `.env`独自のToolboxの、信頼できるHTTPSエンドポイントを使用します。
アダプターはそのURLにFoundryのBearerトークンを送信します。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **まず検証する.** 認証済みMCPクライアントを使って、 <strong>バージョン固有の</strong> エンドポイントに接続し、ツール名を確認します。
> `tools/list` ツール一覧で確認できるのは検出までです。バージョンを昇格する前に、
> 読み取り専用のツール呼び出しをテストしてください。

### 利用サンプルを実行する

リポジトリのルートから実行します。

```bash
python lesson-6-toolbox/toolbox_agent.py
```

ポート **8096**. 用に出力されたローカルDevUIのURLを開きます。
求められた場合は、
ターミナルに出力されたDevUIトークンを使用してください。このトークンはこのローカルセッション専用です。上の例では、「Microsoft
Learnで、Foundry Toolboxの前提条件を検索して」と入力します。検索を承認する前に、ツール名と引数を確認してください。検出または呼び出しで `401` または `403`が返された場合は、どのIDが
Toolboxにアクセスしているのか、また下流サービスにアクセスする接続がどれなのかを、それぞれ確認してください。

サンプルの配線を **Azureを使わずに**, 確認するには、 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
これを実行します。Foundryプロジェクトではなく、ループバックMCPサーバーと合成トークンを使用します。

---

## 5. バージョン管理：ツールの変更を安全に反映する

Toolboxのバージョン管理を使うと、変更をいつ有効にするか明示的に制御できます。

1. <strong>作成</strong> 更新したツールセットを含む新しいToolboxバージョンを作成します。
2. <strong>テスト</strong> バージョン固有の (開発者用) エンドポイントでテストします。
3. <strong>昇格</strong> 準備ができたら、 `default_version` に昇格します。

「 <strong>コンシューマー</strong> 」エンドポイントを指定しているすべてのエージェントが、昇格したバージョンを自動的に取得します。つまり、 **コード変更も
再デプロイも不要です。**. (最初に作成したバージョンは、自動的に既定のバージョンに昇格されます。)

これは、ツールガバナンスにおけるブルー/グリーンデプロイに相当します。変更を独立して検証し、
その後、すべての利用者の既定バージョンを一度に切り替えます。

---

## 6. ガバナンス：Toolboxによる制御の強化

Toolboxは **既定でガバナンスされています。**. 知っておくべきガバナンスの仕組みは次のとおりです。

- **RBAC.** Toolboxのプロジェクトで **Foundry User** ロールを、Toolboxのバージョンを管理する <strong>開発者</strong> に付与します。また、OAuthフローでは、IDが代理利用される各
  エンドユーザー **にも付与します。** 。
  プロンプトエージェントでは、それぞれのインスタンスIDにもロールの割り当てが必要です。ホスト型エージェントの場合は、
  開発者のアクセス許可がランタイムにも引き継がれると思い込まず、呼び出し元のIDと接続に必要な認証要件を
  確認してください。
- **資格情報の一元管理.** ツールの資格情報は、Foundryの <strong>接続</strong>, に保存され、エージェントのコード
  や `.env` ファイルには保存されません。プラットフォームが資格情報を注入し、実行時にトークンを更新します。
- **ガードレール (RAIポリシー).** 名前付きの責任あるAIポリシーを、
  `policies.rai_config.rai_policy_name`を使ってToolboxのバージョンに関連付けます。このポリシーは **Toolboxレイヤー**, で適用され、
  モデルレベルのコンテンツフィルターとは独立して、ツールの入力と出力を審査します。
- **MCP承認.** `tools/list` ではツールごとのポリシーが報告されます。Toolboxエンドポイントは、 <strong>各呼び出しを</strong>
  ブロック `tools/call` しません。 `require_approval="always"`そのため、 <strong>エージェントのランタイム</strong> は各呼び出しの前に処理を一時停止し、ユーザーの判断を待つ必要があります。アダプターのメタデータポリシーを、
  一律に「承認不要」に上書きしないでください。
  「 [ツールの承認を適用する](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **」を参照してください。.** Toolboxは、企業が
  ネットワーク内にトラフィックを留めるための
- **仮想ネットワーク構成をサポートします。.** 可視性
  ツールが一元的にカタログ化されるため、何が存在し、誰が利用しているかをようやく把握できます。

---

## 実践演習

1. **レッスン4をリファクタリングする.** レッスン4のエージェントは、Microsoft Learn MCPツールをハードコードしています。このツールを
   Toolboxに移行し、 `agent-tools` をToolboxコンシューマー `main.py` エンドポイントに接続し直す方法を考えてください。
   のどこを変更する必要がありますか。 `main.py`そこから削除できるものは何ですか。
2. **バージョンを更新する設計.** 5つのエージェントが使用している稼働中のToolboxに、Web Searchツールを追加する必要があります。
   作成 → テスト → 昇格の手順を説明し、5つのエージェントすべてで
   再デプロイが不要な理由を説明してください。
3. **認証IDを選ぶ.** OAuthベースのMCPツールをToolbox経由で呼び出すホスト型エージェントについて、
   どのIDに **Foundry User** ロールが必要か、またその理由を挙げてください。
4. **ガードレールの適用場所.** モデルレベルのコンテンツフィルターと
   Toolboxのガードレールの違いを説明し、Toolboxのガードレールが特に必要となる状況を1つ挙げてください。

---

## 関連項目：スキル

Toolboxは、エージェントが呼び出せる **ツール（** (エージェントが呼び出せる機能）)を共有します。一方、 <strong>スキル</strong> は <strong>指示</strong> (（エージェントが従う、バージョン管理されたノウハウのパッケージ）). [を共有します。](../lesson-14-memory-and-skills/README.md) (プレビューの) レッスン14では、この2つを比較し、スキルの作成とバージョン管理の方法を説明します。

---

## リソース

- [FoundryでToolboxを作成、テスト、デプロイする](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ツールカタログ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundryプロバイダー (ツール)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [ガードレールの概要](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS CodeでFoundryを使い始める (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Serviceの概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceのプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [プロンプトエージェントでMicrosoft Copilotハーネスを使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilotハーネスのお知らせとホスト型エージェントの回復性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot StudioのMicrosoft Copilotハーネスを利用するエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot の宣言型エージェントとカスタム エンジン エージェントを比較する](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework と Foundry Agent Service の統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**前へ:** [レッスン 5 — 本番環境のホスト型エージェント](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **次へ:** [レッスン 7 — マルチエージェントと A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->