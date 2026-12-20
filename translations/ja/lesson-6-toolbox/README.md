# レッスン 6: Microsoft Toolbox — エージェント向けのガバナンスされたツール

執筆者: [レッスン 5](../lesson-5-hosted-agents-production/README.md) でホストされたエージェントは、組織が必要とするストレージとガバナンスの態勢を備えて
本番環境で実行されています。しかし、
レッスン 4のエージェントを振り返ると、すべてのツールが <strong>ハードコード</strong> されていました。 `main.py` — Microsoft Learn MCP URL、
ファイル検索ベクトルストアなどです。これは1つのエージェントには適していますが、 <strong>拡張</strong> できません。
多数のエージェントやチームを抱える組織には対応できません。

このレッスンでは、 **Microsoft Toolbox**: という、Foundryで厳選したツールセットを定義する方法を紹介します。
ツールを <strong>一度</strong>, 管理し、 <strong>一元的に</strong>, 管理して、任意のエージェントに **単一の
ガバナンスされたエンドポイントを通じて公開します。**. 「 [Toolbox サービスは一般提供されています](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
個々のツールやクライアント統合のリリース状況は異なる場合があります。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- Toolboxが解決するツール乱立の問題を説明する。
- Toolboxツールの構築、検出、利用、ガバナンスの方法を説明する。
- <strong>構築する</strong> Foundry SDKでtoolboxのバージョンを作成する。
- <strong>利用する</strong> 単一のMCPエンドポイントを介して、ローカルのMicrosoft Agent Frameworkエージェントからtoolboxを利用する。
- 活用する <strong>バージョン管理</strong> エージェントのコード変更や再デプロイなしに、ツールの変更をリリースする。
- 適用する <strong>ガバナンス</strong>: RBAC、資格情報の挿入、ガードレール (RAI) ポリシーを適用する。

---

## 前提条件

1. 完了済みの [レッスン 4](../lesson-4-agentdeployment/README.md) および、できれば
   [レッスン 5](../lesson-5-hosted-agents-production/README.md).
2. アクセス許可があり、リソースを作成・管理できる **Microsoft Foundry** プロジェクト。
3. **認証済みのAzure CLI** : `az login`このサンプルは、次のトークンを要求します。
   `https://ai.azure.com/.default` 開発者のIDを使用します。
4. **Python 3.12+** と、コースの依存関係がインストールされていること (`python -m pip install -r requirements.txt`
   リポジトリのルートから).
5. モデルのデプロイ (たとえば `gpt-5.1`)。ルートにある `.env`で、 `FOUNDRY_PROJECT_ENDPOINT`
   をプロジェクトのエンドポイントに設定し、 `FOUNDRY_MODEL` を <strong>デプロイ名に設定します</strong>.

---

## 1. 問題: ツールの乱立

単一のエージェントが、REST API、MCPサーバー、コネクタ、フローなど多数のツールに依存することがあります。それぞれに
独自の認証方式と担当チームがあります。組織全体に規模を拡大すると、次の問題が発生します。

- チームが <strong>同じツールを再実装し</strong> ます。
- <strong>資格情報が</strong> エージェントやリポジトリ間で重複します。
- <strong>ガバナンスに一貫性がなくなり</strong> 、各エージェントが個別にポリシーを (適用するか、) 適用し忘れます。
- さらに、ツールの存在や利用者を把握する <strong>手段がほとんど</strong> ありません。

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

企業にはすでに、ゲートウェイ、資格情報の保管庫、ポリシー、可観測性などのインフラストラクチャがあります。
不足していたのは、それらをまとめて **再利用可能で、
検出でき、既定でガバナンスされるものにする開発者向けの仕組みです。**. それがToolboxです。

---

## 2. Toolboxとは

「 **Toolbox** 」とは、 **管理対象のFoundryリソース**. です。厳選したツールセットを一度定義し、
Foundryで一元管理して、 **単一のMCP互換エンドポイントを通じて公開します。** 任意の
エージェントが利用できます。実行時には、プラットフォームが **資格情報の挿入、トークンの更新、
エンタープライズポリシーの適用を処理します。**.

toolboxは管理対象のリソースであるため、ツールを追加、削除、再構成しても、 **エージェントの
コードを変更する必要はありません。** — エージェントは常に同じエンドポイントに接続します。

「 [Toolboxの概要](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
」では、ツールの利用方法を4つ紹介しています。

| 柱 | 可能になること |
|--------|-----------------|
| <strong>構築</strong> | ツールを選択し、接続を構成して、バージョンを公開します。 |
| <strong>検出</strong> | ツール検索を使って、モデルリクエストごとにすべての定義を列挙せずに、関連するツールを見つけます。 |
| <strong>利用</strong> | エージェントを単一のMCP互換エンドポイントに接続し、ツールを検出して呼び出します。 |
| <strong>ガバナンス</strong> | アクセス、ポリシー、バージョンの昇格を一元管理します。 |

利用インターフェイスは <strong>オープンです</strong>: — MCP互換のランタイムやクライアントであれば、
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio、または
カスタムコードなど、どれでもtoolboxを利用できます。

Toolboxはエージェントの種類を問わず共有でき、ホスト型エージェント専用ではありません。
Microsoft Copilotハーネスを使用するプロンプトエージェント **(プレビュー)** からtoolboxを呼び出すことができますが、エージェント自身の
インスタンスIDには、ユーザーのロールとは別に、プロジェクトで **Foundry User** ロールが必要です。
このロールはエージェントの作成後にのみ割り当ててください。詳細は
[ハーネスIDの前提条件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### を参照してください。

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **エージェント間通信
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill参照 (プレビュー)に加え、
**ガードレール (RAI) ポリシー** をtoolboxレイヤーで適用できます。

> **ヒント:** 似たツールをモデルが区別できるように、異なる名前とわかりやすい説明を付けてください。
> 対応するツール、リージョン、モデル、クライアントについては、 [toolboxガイド](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> を確認してください。

---

## 3. Toolboxを構築する

このコースの `azure-ai-projects` パッケージを使い、 `project.toolboxes.create_version` と
toolbox専用のツールクラスを使用します。次の例では、読み取り専用の
Microsoft Learnドキュメント検索を含むバージョンを公開します。 **これを実行すると、Foundryプロジェクトに書き込みが行われます。**. すでにtoolboxを
お持ちの場合は、この手順を省略し、その利用エンドポイントを使用してください。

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

公開されているLearn MCPサーバーでは、下流の資格情報は不要です。保護されたサーバーの場合は、Foundryの
接続を構成し、 <strong>接続</strong> を参照してください。 `project_connection_id`にAPI
キーをエージェントに含めないでください。REST APIやFoundry Toolkitを使ってtoolboxを管理することもできます。 `azd`, またはFoundry Toolkitを使用します。

---

## 4. エージェントからtoolboxを利用する

Toolboxは **MCPエンドポイント**. を公開します。利用パターンは2つあります。

| ロール | エンドポイント | 用途 |
|------|----------|-------------|
| **Toolbox利用者** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | エージェントを接続します。常に **既定のバージョンを提供します。**. |
| **Toolbox開発者** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 昇格前に特定のバージョンをテストします。 |

> **エージェントを <em>利用者</em> エンドポイントに接続します。.** 常に既定のバージョンが提供されるため、
> 新しいバージョンを昇格しても、 **エージェントのコード変更や再デプロイは不要です。**.

### ローカルエージェントを接続する

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) には、 `FoundryToolbox`で提供される
プレリリース `agent-framework-foundry-hosting` パッケージを使用します。モデルサービスが呼び出すホスト型MCPツールとは異なり、
このアダプターはエージェントのプロセス内で実行されます。 <strong>ツールの検出とツールの呼び出しの</strong> 両方を認証し、
toolboxのツールごとの承認設定をAgent Frameworkの承認リクエストにマッピングします。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

ルートに次の環境変数を設定します。 `.env`独自のtoolboxの、信頼できるHTTPSエンドポイントを使用してください。
アダプターはFoundryのベアラートークンをそのURLに送信します。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **まず確認する.** 認証済みのMCPクライアントを、 <strong>バージョン固有の</strong> エンドポイントと
> `tools/list` ともに使用して、ツール名を確認します。一覧表示で確認できるのは検出までで、下流へのアクセスではありません。バージョンを昇格する前に、
> 読み取り専用ツールの呼び出しをテストしてください。

### 利用サンプルを実行する

リポジトリのルートから、次を実行します。

```bash
python lesson-6-toolbox/toolbox_agent.py
```

ポート8096用に表示されたローカルDevUI URLを開きます。 **8096**. 求められた場合は、
ターミナルに表示されたDevUIトークンを使用してください。このトークンはこのローカルセッション専用です。上記の例では、「Microsoft LearnでFoundry toolboxの前提条件を検索して」と依頼します。
検索を承認する前に、ツール名と引数を確認してください。
検出または呼び出しで次の結果が返された場合は、 `401` または `403`、どのIDがtoolboxにアクセスしているか、さらに下流サービスへのアクセスにどの接続が使われているかを、それぞれ確認してください。
toolboxへのアクセスと、その下流サービスへのアクセスを行うIDを別々に確認してください。

サンプルの接続を **Azureを使わずに**, 確認するには、 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Foundryプロジェクトではなく、ループバックMCPサーバーと合成トークンを使用します。

---

## 5. バージョン管理: ツールの変更を安全にリリースする

Toolboxのバージョン管理により、変更の適用時期を明示的に制御できます。

1. <strong>作成する</strong> 更新したツールセットを含むtoolboxの新しいバージョンを作成します。
2. <strong>テストする</strong> バージョン固有の (開発者用) エンドポイントでテストします。
3. <strong>昇格する</strong> 準備ができたら、 `default_version` に昇格します。

「 <strong>利用者</strong> 」エンドポイントを参照するすべてのエージェントが、昇格されたバージョンを自動的に取得します。 **コードの
変更も再デプロイも必要ありません。**. (最初に作成したバージョンは、既定として自動的に昇格されます。)

これはツールガバナンスにおけるブルー/グリーンデプロイに相当します。変更を分離して検証し、
その後、すべての利用者に対して既定のバージョンを一度に切り替えます。

---

## 6. ガバナンス: Toolboxによる管理の強化

Toolboxは <strong>既定でガバナンスされます</strong>. 知っておくべきガバナンスの手段は次のとおりです。

- **RBAC.** toolboxのプロジェクトで **Foundry User** ロールを、バージョンを管理する <strong>開発者</strong> に付与します。OAuthフローでは、IDがプロキシされる各
  エンドユーザー **にも付与します。** そのIDがプロキシされます。
  プロンプトエージェントには、独自のインスタンスIDへの割り当ても必要です。ホスト型エージェントでは、
  開発者のアクセス許可がランタイムにも引き継がれると思い込まず、呼び出し元IDと接続の認証要件を
  確認してください。
- **資格情報の一元管理.** ツールの資格情報はFoundryの <strong>接続</strong>, に保存され、エージェントのコード
  や `.env` ファイルには保存されません。プラットフォームが実行時に資格情報を挿入し、トークンを更新します。
- **ガードレール (RAIポリシー).** 名前付きの責任あるAIポリシーを、次を介してtoolboxのバージョンに関連付けます。
  `policies.rai_config.rai_policy_name`。このポリシーは **toolboxレイヤー**, で適用され、
  モデルレベルのコンテンツフィルターとは独立して、ツールの入力と出力を審査します。
- **MCPの承認.** `tools/list` ではツールごとのポリシーが報告されます。toolboxエンドポイントは、 <strong>呼び出しを</strong>
  ブロック `tools/call` しません。 `require_approval="always"`そのため、 <strong>エージェントのランタイム</strong> が各呼び出しの前に一時停止し、
  ユーザーの判断を待つ必要があります。アダプターのメタデータポリシーを「決して要求しない」という一律の設定で上書きしないでください。
  詳細は [ツール承認の適用](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **プライベートネットワーク.** Toolboxは、
  ネットワーク内にトラフィックを留める
- **必要がある企業向けに、仮想ネットワーク構成をサポートします。.** 可視性
  ツールが一元的にカタログ化されるため、存在するツールとその利用者をようやく一覧で把握できます。

---

## 実践演習

1. **レッスン 4をリファクタリングする.** レッスン 4のエージェントは、Microsoft Learn MCPツールをハードコードしています。このツールを
   toolboxに移行し、 `agent-tools` をtoolbox利用者の `main.py` エンドポイントに向け直す方法を考えてください。
   では何を変更しますか？ `main.py`そこから何がなくなりますか？
2. **バージョンを更新する計画を立てる.** 5つのエージェントが利用している稼働中のtoolboxに、Web Searchツールを追加する必要があります。
   作成→テスト→昇格の手順を説明し、5つのエージェントすべてで再デプロイが不要な理由を説明してください。
   再デプロイする必要がありますか？
3. **認証IDを選ぶ.** OAuthベースのMCPツールをtoolbox経由で呼び出すホスト型エージェントについて、
   どのIDに **Foundry User** ロールが必要か、その理由とともに挙げてください。
4. **ガードレールの配置.** モデルレベルのコンテンツフィルターと
   toolboxのガードレールの違いを説明し、特にtoolboxのガードレールが必要となる状況を1つ挙げてください。

---

## 関連項目: スキル

toolboxは、エージェントが呼び出せる **ツール（** (エージェントが呼び出せるもの）)を共有します。一方、 <strong>スキル</strong> は **指示（** (エージェントが従う、バージョン管理されたノウハウのパッケージ）). [を共有します。](../lesson-14-memory-and-skills/README.md) (レッスン 14) では、両者を比較し、スキルの作成とバージョン管理の方法を紹介します。

---

## リソース

- [Foundryでtoolboxを作成、テスト、デプロイする](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ツールカタログ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundryプロバイダー (ツール)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [ガードレールの概要](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS CodeでFoundryを使い始める (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Serviceの概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceのプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [プロンプトエージェントでMicrosoft Copilotハーネスを使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilotハーネスのお知らせとホスト型エージェントの回復性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot StudioのMicrosoft Copilotハーネスを利用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot 向けの宣言型エージェントとカスタム エンジン エージェントを比較する](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework と Foundry Agent Service の統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**前へ:** [レッスン 5 — 本番環境のホステッド エージェント](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **次へ:** [レッスン 7 — マルチエージェントと A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->