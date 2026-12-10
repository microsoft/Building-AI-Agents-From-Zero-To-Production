# レッスン5：本番環境のホステッド エージェント — ストレージ、メモリ、ガバナンス

レッスン [レッスン4](../lesson-4-agentdeployment/README.md) では、Developer Onboarding
エージェント **Microsoft Foundry ホステッド エージェント** をデプロイし、その前段にChatKitフロントエンドを配置しました。この
レッスンでは *"エージェントをどう出荷するか?"*. という問いに答えました。このレッスンでは、次に生じる疑問に答えます
エンタープライズ環境での： **エージェントのデータはどこに保存されるのか？誰が管理するのか？コンプライアンス、
ネットワーク、ガバナンスの要件をどう満たすのか?**

このレッスンで最も重要な考え方は、次の違いを理解することです。 **ホステッド エージェント** と
**ケイパビリティ ホスト** という、混同しやすいものの、それぞれまったく異なる問題を解決する
2つの概念です。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- 次の内容を説明する： **ホステッド エージェント** が提供するもの (Microsoftが管理する実行環境) と、その機能が <strong>提供しないもの</strong>.
- 次の内容を説明する： **ケイパビリティ ホスト** とは何か、また必要となるのは正確にはどのような場合か。
- 次の間で選択する： <strong>基本的なエージェントのセットアップ</strong> (Microsoftが管理するストレージ) と <strong>標準的なエージェントのセットアップ</strong>
  (独自のAzureリソースを使用).
- 次の仕組みを理解する： **会話履歴、ファイルのアップロード、ベクトルストア** の永続化方法と、
  それらを独自のAzure Cosmos DB、Azure Storage、Azure AI Searchにリダイレクトする方法。
- データ主権、プライベートネットワーク、 **ホステッドMCPツールの承認**.

---

## 前提条件

1. 完了済みの [レッスン4](../lesson-4-agentdeployment/README.md) — ホステッド エージェントをデプロイ済みであること。
2. 次のもの： **Microsoft Foundry** プロジェクト、およびリソース作成の権限を持つAzureアカウント
   (Cosmos DB、Storage、Azure AI Search) と、サブスクリプション内でロールを割り当てる権限/リソースグループ。
3. **Azure CLI** で認証済みであること： `az login` (また、 `az account set --subscription <id>` 複数のサブスクリプションが
   ある場合).
4. **Azure Developer CLI** (`azd`) がインストール済みであること — 標準セットアップのプロビジョニングフローで使用します。
5. **Python 3.12+** と、コースの依存関係がインストール済みであること (`pip install -r ../requirements.txt`).
6. 現在利用可能で、廃止されていないモデルのデプロイ (たとえば `gpt-5.1`)です。廃止されたGPT-4oや / GPT-4.1は避けてください。

> このレッスンは主に概念とコントロールプレーンに焦点を当てています。何も
> プロビジョニングせずに最初から最後まで読んでから、準備ができた段階で実習を使って
> 標準セットアップを構成できます。

---

## 1. ホステッド エージェント：Foundryが管理する内容

「 **ホステッド エージェント** 」とは、 <em>実行環境</em> がMicrosoftによって完全に管理されるエージェントです。
Foundry Agent Serviceです。レッスン4で行ったように、ホステッド エージェントをデプロイすると、 (レッスン4で)Foundryは次のものを提供します。

- <strong>コンピューティング</strong> — エージェントのコードとツールを実行するランタイム。
- <strong>スケーリング</strong> — 負荷に応じてレプリカを増減 (します。 `agent.yaml` `scale` レッスン4を参照).
- **ID** — エージェント用のマネージドID。シークレットなしでAzureに認証できます。
- <strong>オブザーバビリティ</strong> — トレースとテレメトリ (— レッスン3のオブザーバビリティのセクションを参照).
- <strong>セッション管理</strong> — スレッドと/会話。複数ターンのチャットで、過去のターンを「記憶」します。

> **重要なポイント:** ケイパビリティ ホストを構成しなくても、 <strong>ホステッド</strong> エージェントを実行するためだけに <em>ホステッド</em> エージェントを
> 実行できます。ホステッド エージェントはMicrosoftが管理するインフラストラクチャ上ですぐに動作します。

---

## 2. ホステッド エージェントとケイパビリティ ホスト

**ホステッド エージェントとケイパビリティ ホストは、それぞれ異なる問題を解決します。.**

**ホステッド エージェント** は、コンピューティング、スケーリング、
ID、オブザーバビリティ、セッション管理を含む、Microsoftが管理する実行環境を提供します。 <strong>ホステッド</strong> エージェントの実行にケイパビリティ ホストは
必要ありません。

**ケイパビリティ ホスト** が必要なのは、Agent Serviceに **顧客所有の
リソースを使用させたい場合に限られます。** 既定の
Microsoft管理のストレージ、ベクトル検索、会話の永続化で問題なければ、 **ケイパビリティ ホストの
構成は必要ありません。.**

組織で次の要件がある場合、 **データ主権、プライベートネットワーク、コンプライアンス管理、または
独自のAzure Cosmos DB、Azure Storageアカウント、Azure AI Searchリソースへの保存が求められる場合は、**, その場合、
ケイパビリティ ホストを構成して、Agent Serviceをこれらのリソースに接続します。

一言で言うと：

> 「 **ホステッド エージェント** 」は、 <em>エージェントを実行する場所</em>. を指します。「 **ケイパビリティ ホスト** 」は、 *エージェントの
> データが保存される場所を指します。*.

| 項目 | ホステッド エージェント | ケイパビリティ ホスト |
|---------|--------------|-----------------|
| コンピューティング / スケーリング / ID | ✅ 提供 | — |
| オブザーバビリティ / トレース | ✅ 提供 | — |
| 会話とスレッドのセッション管理 | ✅ 提供 | 保存先の <em>リダイレクト</em> |
| 会話履歴の保存場所 | 既定ではMicrosoft管理 | 独自のAzure Cosmos DB |
| アップロードしたファイルの保存場所 | 既定ではMicrosoft管理 | 独自のAzure Storageアカウント |
| ベクトル埋め込みの保存場所 | 既定ではMicrosoft管理 | 独自のAzure AI Search |
| エージェントの実行に必要か | ✅ はい (これは <em>エージェント</em> ホストだからです) | ❌ いいえ — 任意 |
| データ主権に必要か / 独自ストレージの使用か | ❌ これだけでは不十分 | ✅ はい |

---

## 3. 基本と標準のエージェントセットアップ

Foundryでは、2種類のデータ構成を次のように呼んでいます。 <strong>基本</strong> と <strong>標準</strong> のエージェントセットアップです。

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### 基本セットアップを使い続ける場合 (ケイパビリティ ホストなし)

- 開発、プロトタイピング、テスト。
- Microsoft管理のストレージがデータ処理ポリシーを満たす内部ツール。
- 最小限のインフラストラクチャで、最速で動作するエージェントを用意したい場合。

### 標準セットアップが必要な場合 (ケイパビリティ ホスト)

- <strong>データ主権</strong> — エージェントのデータをすべてAzureサブスクリプション内に/とどめる必要がある。
- <strong>セキュリティ管理</strong> — 独自のストレージアカウント、データベース、検索サービスを使用する必要がある。
- <strong>コンプライアンス</strong> — データの保存場所について、規制上または組織上の要件がある。
- <strong>プライベートネットワーク</strong> — トラフィックを仮想ネットワーク内にとどめる必要がある (独自の仮想ネットワーク).

> **Microsoftからの推奨事項:** 標準セットアップ用と <em>基本セットアップ用に</em> 別々のFoundry/アカウントと
> プロジェクトを使用してください。同じFoundryアカウント内でセットアップの種類を混在させないでください。

---

## 4. ケイパビリティ ホストの仕組み

「 **ケイパビリティ ホスト** 」は、次の **2つのスコープ**: で構成するサブリソースです：Foundry <strong>アカウント</strong>
とFoundry **プロジェクト。**. Agent Serviceがエージェントデータをどこに保存し、処理するかを指定します。
会話履歴、ファイルのアップロード、ベクトルストアが対象です。

特に重要なルールは2つあります。

1. **アカウントを先に設定.** アカウントレベルのケイパビリティ ホストがすでに存在しないと、
   プロジェクトのケイパビリティ ホストは作成できません。
2. **構成は継承されない.** Agent Serviceが **実際に参照するのは、** プロジェクトのケイパビリティ ホストです。
   これにより、どのストレージ、/会話、/ベクトルリソースを使用するかが決まります。アカウントレベルの
   接続は <em>自動的には</em> プロジェクトで使用されません。プロジェクトのケイパビリティ ホストで、
   接続を明示的に参照する必要があります。

### 標準セットアップで必要な接続

ケイパビリティ ホストでは、次の接続を参照します。 <strong>接続</strong> (これらはFoundryアカウントまたは/プロジェクトで作成され、) 次の
Azureリソースを指します。

| ケイパビリティ ホストのプロパティ | 保存するもの | Azureリソース |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | エージェント定義と会話履歴 | Azure Cosmos DB |
| `storageConnections` | ファイルのアップロード / BLOBストレージ | Azure Storageアカウント |
| `vectorStoreConnections` | 検索用のベクトル埋め込み/検索 | Azure AI Search |
| `aiServicesConnections` *(任意)* | 独自のモデルデプロイ | Azure OpenAI |

各接続には次の値が必要です。 `authType`, `category`, `target` (サービスの **エンドポイントURL**, であり、
リソースIDではありません)。また、 `metadata.ResourceId` (AzureリソースID全体) が入力されていないと、Agent Serviceは実行時にリソースを
解決できません。

### ケイパビリティ ホストの構成 (コントロールプレーン)

ケイパビリティ ホストは現在、次の方法で管理します。 **Azure Resource Manager REST API** (ケイパビリティ ホストを管理する
SDKはまだありません)。最初に次を作成します。 <strong>アカウントの</strong> ケイパビリティ ホスト：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

次に、接続を参照する <strong>プロジェクトの</strong> ケイパビリティ ホストを作成します。

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **覚えておくべき制約:**
> - **スコープごとにケイパビリティ ホストは1つ.** 同じスコープに2つ目を作成すると、エラーが返されます。 `409 Conflict`.
> - **更新不可.** 構成を変更するには、ケイパビリティ ホストを <strong>削除して再作成する</strong> 必要があります。
> - **削除は破壊的な操作.** ケイパビリティ ホストを削除すると、エージェントは、ホストが参照していたファイル、
>   会話、ベクトルストアにアクセスできなくなります。

### 動作を確認する

構成後、テスト会話を実行し、次の点を確認します。

- 会話が次に表示されること： **Azure Cosmos DB**.
- アップロードしたファイルが次に表示されること： **Azure Storageアカウント**.
- ベクトルデータが次に表示されること： **Azure AI Searchインデックス**.

---

## 5. メモリとコンテキスト管理

「セッション管理」機能と (ホステッド エージェントの) 「スレッドの保存場所」への関心である (ケイパビリティ ホストの
機能が組み合わさり、エージェントに) メモリを **与えます。**:

- 「 <strong>スレッド</strong> (」という) 会話には、チャットのターンが順番に保存されます。Responses APIでは、スレッドの呼び出しを
  次を介してまとめます。 `previous_response_id` (これはレッスン4のスモークテストで確認しました。).
- 基本 **セットアップでは、**, スレッドの/会話状態はMicrosoft管理のストレージに保存されます。
- 標準 **セットアップでは、**, 同じ状態が **独自のAzure Cosmos DBに** 次を介して永続化されます：
  `threadStorageConnections` — 耐久性があり、クエリ可能で、データ主権を確保した会話履歴を実現できます。

これが、「セッション中に記憶する」エージェントと、すべての会話を独自のコンプライアンス境界内に保持する
エンタープライズシステムとの違いです。

---

## 6. ガバナンスとセキュリティのチェックリスト

ホステッド エージェントをプロトタイプから本番環境に移行するときは、このチェックリストを使用してください。

- [ ] <strong>基本か標準かを決める</strong> §3の質問に基づいて判断し、決定内容を記録します。
- [ ] **データ主権:** 必要な場合は、ケイパビリティ ホストを構成し、会話履歴が
      (Cosmos DBに、)ファイルが (Storageに、)ベクトルが (AI Searchに保存されるようにして、) サブスクリプションの/リージョン内にとどめます。
- [ ] **プライベートネットワーク:** 標準セットアップでは、独自の仮想
      ネットワークを使用してトラフィックを制限し、データがネットワーク外に出ないようにします。 (これにより、データの流出防止に役立ちます。).
- [ ] **RBAC:** 最小権限を付与します。ケイパビリティ ホストの作成には、 **Contributor** が
      Foundryアカウントに必要です。Azureリソースへのアクセス割り当てには、 **User Access Administrator**
      または **Owner**.
- [ ] **ホステッドMCPツールのガバナンス:** エージェントが呼び出せるすべてのMCPサーバーを確認し、
      <strong>承認モード</strong> (を設定します（§7を参照）。)未確認の外部ツールを本番エージェントに公開しないでください。
- [ ] **オブザーバビリティ:** トレースと/テレメトリが有効であることを確認します。 (レッスン3を参照) して、ツールの呼び出しを監査できるようにします。
- [ ] **コスト:** 独自リソースの使用では、 (Cosmos DB、AI Search、Storage) の料金は <em>お使いの</em> サブスクリプションに請求されます。
      適切なサイズを選び、監視してください。基本セットアップではストレージの料金がマネージドサービスに含まれます。

---

## 7. ホステッドMCPツールと承認ワークフロー

レッスン4のDeveloper Onboarding Agentは、すでに次の **ホステッドMCPツール** を使用しています。
[Microsoft Learn MCPサーバー](https://learn.microsoft.com/api/mcp) — 次の方法で追加しました。

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

「 **Model Context Protocol（ (MCP）)** 」は、エージェントが一貫したインターフェイスを通じて
外部ツールを検出し、呼び出せるようにするオープン標準です。 **ホステッドMCPツール** を使うと、Foundryはエージェントに代わって
MCPサーバーを呼び出せます。本番環境で重要となるガバナンスの制御手段は2つあります。

- **`approval_mode`** — 人間の/呼び出し元が、ツールを呼び出すたびに承認する必要があるかどうかを制御します。
  - `never_require` Microsoft Learnのような信頼できる読み取り専用サーバーでは便利です。
  - 書き込みを行ったり、 <strong>機密性の高いシステムに</strong> アクセスしたりするサーバーでは、呼び出しが実行前に
    確認されるよう、承認を必須にしてください。これが <strong>承認ワークフロー</strong>.
- <strong>サーバーの許可リスト</strong> — 確認済みで信頼できるMCPサーバーのみ接続します。MCPの
  URLも、他の本番環境の依存関係と同じように扱ってください。

> **試してみる:** レッスン4のエージェントで `approval_mode` を承認必須に変更して再デプロイし、
> 実行前にツールの呼び出しが一時停止して確認を求めることを確かめます。

---

## 実習

1. **シナリオを分類する.** 次の各ケースについて、 <em>基本</em> か <em>標準</em> のセットアップか判断し、その理由を説明してください。
   (a) ハッカソンのデモ、 (b) 個人情報を扱う医療機関のオンボーディングアシスタント、 (c) 社内
   FAQボット、 (d) すべてのデータをリージョン内に保持する必要がある銀行向けエージェント。
2. **ストレージを対応付ける.** レッスン4のエージェントについて、次のデータを保存するケイパビリティ ホストのプロパティを挙げてください。
   その (a) チャット履歴、 (b) アップロードされた従業員ファイル、 (c) ベクトル埋め込み。
3. **承認ワークフローを設計する.** エージェントに「Jiraチケットを作成する」という仮想的なMCPツールを追加します。
   何を `approval_mode` 使いますか？その理由も説明してください。
4. **コストのトレードオフ.** トラフィックの多いエージェントを基本セットアップから標準セットアップに移行する場合のコストへの影響を、
   2、3文で書いてください。

---

## リソース

- [ケイパビリティ ホスト — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準的なエージェントのセットアップ (組み込みのエンタープライズ対応機能)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [独自のリソースを使用する](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [エージェント環境を設定する (基本と標準)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service のプライベート ネットワークを設定する](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [プロジェクトに接続を追加する](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP サーバー](https://learn.microsoft.com/training/support/mcp)
- [モデル コンテキスト プロトコル](https://modelcontextprotocol.io/)

---

**前へ:** [レッスン 4 — エージェントのデプロイ](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **次へ:** [レッスン 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->