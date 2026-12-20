# レッスン5：本番環境のホステッド エージェント — ストレージ、メモリ、ガバナンス

レッスン [レッスン4](../lesson-4-agentdeployment/README.md) では、Developer Onboarding
エージェントを **Microsoft Foundry ホステッド エージェント** としてデプロイし、その前段に ChatKit フロントエンドを配置しました。この
レッスンでは *"エージェントをどう出荷するか?"*. について扱いました。今回のレッスンでは、その次に出てくる企業での疑問に答えます。
データはどこに保存されるのか。誰が管理するのか。コンプライアンス、 **ネットワーク、ガバナンスの要件をどう満たすのか
。?**

このレッスンで最も重要な考え方は、 **ホステッド エージェント** と
**Capability Host** の違いです。この2つは混同しやすいものの、まったく異なる
問題を解決します。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- ホステッド エージェントで **ホステッド エージェント** 何が得られるか (Microsoft 管理の実行環境) と、その <strong>対象ではない</strong>.
- オーケストレーションの所有者を選択する：プロンプト エージェント、Foundry の Microsoft Copilot ハーネス **(プレビュー)** 、または
  ホステッド エージェントのコード。
- Capability Host とは何か、また **Capability Host** が必要になるのは具体的にどのような場合かを説明する。
- 次のいずれかを選択する。 <strong>基本的なエージェントのセットアップ</strong> (Microsoft 管理のストレージ) と <strong>標準的なエージェントのセットアップ</strong>
  (Azure リソースの持ち込み).
- 会話履歴、ファイルのアップロード、ベクター ストアが **どのように永続化されるかを理解し、** それらを独自の Azure Cosmos DB、Azure Storage、Azure AI Search にリダイレクトする方法を把握する。
  。
- データ主権、プライベート ネットワーク、 **ホステッド MCP ツールの承認**.

---

## 前提条件

1. 完了済みの [レッスン4](../lesson-4-agentdeployment/README.md) — ホステッド エージェントをデプロイ済みであること。
2. Azure リソースを作成する権限を持つ **Microsoft Foundry** プロジェクトと Azure アカウント
   (Cosmos DB、Storage、Azure AI Search) があり、サブスクリプション/のリソース グループにロールを割り当てられること。
3. **Azure CLI** で認証済みであること： `az login` (また `az account set --subscription <id>` サブスクリプションが複数ある
   場合は).
4. 省略可能なプロビジョニング手順に従う場合は、 **Bicep 対応の Azure CLI** と、選択したモデル、SKU、リージョンに対応するクォータが必要です。今回のレッスンでは Python パッケージをインストールする必要はありません。
   。

> このレッスンは主に概念とコントロール プレーンを扱います。何もプロビジョニングせずに最初から最後まで読み進め、
> 構成を行う準備ができたら、実践演習に取り組むことができます。
> 標準的なセットアップ。

---

## 1. ホステッド エージェント：Foundry が管理する内容

ホステッド エージェントとは、 **ホステッド エージェント** その <em>実行環境</em> が Microsoft によって完全に管理されるエージェントです。
Foundry Agent Service。レッスン4で行ったように、ホステッド エージェントをデプロイすると、 (レッスン4のように)Foundry が次を提供します。

- <strong>コンピューティング</strong> — エージェントのコードとツールを実行するランタイム。
- <strong>コンピューティングのサイズ設定</strong> — Foundry がサンドボックスの割り当てを管理します。レッスン4の `azure.yaml` 設定
  では、各サンドボックスの CPU とメモリを要求します。
- **ID** — エージェントにマネージド ID を付与するため、シークレットを使わずに Azure に対して認証できます。
- <strong>可観測性</strong> — トレースとテレメトリ (レッスン3の可観測性のセクションを参照).
- <strong>セッション管理</strong> — プラットフォームがホステッド セッションを管理します。呼び出し元は引き続き、
  会話を識別し、応答を連結するか、次のターンに必要な履歴を送信する必要があります。

> **重要なポイント:** Capability Host を構成しなくても、 <strong>ホステッド</strong> エージェントを <em>実行</em> できます。
> ホステッド エージェントは、Microsoft 管理のインフラストラクチャ上ですぐに動作します。

> **ホスティング オプション (プレビュー).** 既定では Foundry もコンピューティングを運用します。組織でエージェントのワークロードを独自の Kubernetes 境界内で実行する必要がある場合、Foundry は
> 同じコンテナー エージェントを、所有する
> AKS クラスター上でホストできます。 **これによりクラスターの運用はお客様の責任となり、**. 機能にも違いがあります。
> 詳しくは [レッスン8](../lesson-8-hosted-agents-on-aks/README.md).

### デプロイ済みのホステッド エージェントを運用する

レッスン4の **初期化済みデプロイ ディレクトリ** から、バージョンと呼び出し可能な
エンドポイントを確認します。 `show` は、バージョンがアクティブかどうかを報告します。 `endpoint show` は、クライアントがどのように
アクセスできるかを報告します。どちらのコマンドもモデル リクエストを送信しません。

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

次のコマンドで返された `agent_session_id` を `create` 以下の `SESSION_ID` で使用します (Bash)。このセッションは
VM から分離されたサンドボックスであり、 **トランスクリプトではありません。通常、最初の呼び出しで作成されますが、** 最初のリクエストの前にファイルを配置する必要がある場合は、
明示的に作成してください。

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` は実行中のコンピューティングを解放し、通常のセッションのファイルを保持します。 `delete` は
セッションとそのファイルを完全に削除します。どちらも Responses の会話を削除する代わりにはなりません。
Foundry は **レプリカ単位ではなく、セッション単位で**, スケーリングします。レッスン4の CPU と RAM の割り当ては、
サスペンドされるまでのアイドル時間も含め、アクティブな各サンドボックスに対して課金されます。選択するデプロイ リージョンの [ホステッド エージェントのリージョン別
提供状況と料金](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
を事前に確認してください。この演習ではプレビュー用の切り替え設定は必要ありません。
タイマーまたはイベントでエージェントを自動的に呼び出す方法については、 [レッスン10：ルーティン](../lesson-10-routines/README.md) (プレビュー).
プル リクエストの評価ゲート、スモーク テスト、段階的なデプロイと昇格については、
[レッスン13：エージェントの CI/／CD](../lesson-13-agent-cicd/README.md).

---

## 2. ホステッド エージェント、プロンプト エージェント、Copilot ハーネスのどれを選ぶか？

レッスン [1](../lesson-1-agent-design/README.md#choosing-an-agent-type)では、デプロイの詳細を決める前にエージェントの種類を選択しました。
ホステッド エージェント **とは、** エージェントを実行する場所 *に関するものですが、*, 一方で、
種類とランタイムの選択によって、 **オーケストレーションを誰が所有するかも決まります。**. Foundry でホストすることと、
コードの制御フローを Foundry が決めることは同じではありません。

| Foundry での選択肢 | オーケストレーションの所有者 | お客様が保守するもの | 選択する状況 |
|---|---|---|---|
| **プロンプト エージェント** | Foundry が構成済みのモデルとサポート対象ツールを調整 | バージョン管理された定義：モデル、指示、ツール | タスクを構成で処理できる |
| **Microsoft Copilot ハーネスを使用するプロンプト エージェント (プレビュー)** | Microsoft がマネージド ループ、ツール、スキル、サンドボックス ワークスペース、組み込みのサブエージェント委任を運用 | プロンプト エージェントの定義と、レビュー済みのツールおよびスキル | ランタイムを運用せずに、複数ステップのツール、スキル、ファイル、コマンドの処理が必要 |
| **ホステッド エージェント** | お客様がフレームワークとアプリケーションの制御フローを所有し、Foundry がホスティングを管理 | コード、コンテナー、依存関係、ミドルウェア、復旧動作 | カスタム状態、分岐、人による承認、引き継ぎ、またはマルチエージェントのオーケストレーションが必要 |

ハーネスは、 **プロンプト エージェントのランタイムの選択肢であり、**, 別のエージェントの種類ではありません。プロンプト エージェントは、
ハーネスの有無にかかわらず、Responses API を通じて呼び出します。
マネージド ループを構成するのではなく、フレームワーク、依存関係、プロセス モデルを変更する必要がある場合は、
ホステッド エージェントを選択してください。ホステッド エージェントの長時間実行に対する回復性は、
**2026年10月28日**; に一般提供が開始されました。アプリケーションには、引き続きチェックポイントと重複アクションへの対策が必要です。
会話を保持するだけで有効になるものではありません。

> **重要なポイント:** Foundry の Microsoft Copilot ハーネスは **(プレビューです。)**. エージェントの作成時にのみ選択してください。既存のエージェントへの切り替えはサポートされていません。Bring-your-own-model は
> サポートされておらず、Microsoft はこのプレビュー ランタイムを本番ワークロードに使用することを推奨していません。
> 。

データに関する判断は分けて考えてください。 **Capability Host は、選択したエージェントの種類にかかわらず、サポート対象の Agent Service** データの保存先を引き続き決定します。オーケストレーション エンジンを選択するものではありません。
。
ハーネスの会話ワークスペースは永続的な出力ストレージの代替ではなく、
Capability Host は、すべてのサンドボックス ファイルや外部ツールのデータをリダイレクトする切り替え設定でもありません。
接続されている各サービスのストレージと承認の境界を確認してください。

Copilot Studio でも、標準ハーネスに加えて Microsoft Copilot ハーネスを利用できます。
自然言語による作成機能、 **(プレビューの)**, スキル、フック、ネイティブの Code Interpreter、メモリ、
**(プレビュー機能)** には、それぞれ独自のサポートと、使用量に応じた Copilot クレジットの課金があります。
Studio のアップグレード **(プレビューでは、標準エージェントから新しいハーネス エージェントが作成されます。)** 既存のエージェントをその場で切り替えるものではありません。
。
Foundry のプレビューに関する制約や課金の前提を、別のプラットフォームに当てはめないでください。

---

## 3. ホステッド エージェントと Capability Host

**ホステッド エージェントと Capability Host は、異なる問題を解決します。.**

**ホステッド エージェントは、** コンピューティング、スケーリング、
ID、可観測性、セッション管理など、Microsoft 管理の実行環境を提供します。 **Capability Host がなくても** ホステッド エージェントを実行できます。
。

**Capability Host が必要なのは、Agent Service で** お客様が所有する **リソースを
使用する場合のみです。Microsoft 管理のストレージ、ベクター検索、会話の永続化で問題ない場合は、** Microsoft 管理のストレージ、ベクター検索、会話の永続化を使用でき、
Capability Host **の構成は必要ありません。
。.**

組織で **データ主権、コンプライアンス管理、または独自の
Azure Cosmos DB、Azure Storage アカウント、Azure AI Search リソースへのデータ保存が求められる場合は、**, 、
Capability Host を構成して Agent Service をそれらのリソースに接続します。
ネットワークは別途選択してください。基本と標準のどちらのセットアップでもプライベート ネットワークがサポートされますが、
次の [ネットワーク要件](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

を満たす必要があります。

> ホステッド エージェントは、 **ホステッド エージェント** エージェントを実行する *場所に関するものです。*. Capability Host は、 **Capability Host** エージェントの *データの保存
> 場所に関するものです。*.

| 懸念事項 | ホステッド エージェント | Capability Host |
|---------|--------------|-----------------|
| コンピューティング / スケーリング / ID | ✅ 提供 | — |
| 可観測性 / トレース | ✅ 提供 | — |
| 会話とスレッドのセッション管理 | ✅ 提供 | 保存先の <em>変更</em> |
| 会話履歴の保存先 | 既定では Microsoft 管理 | お客様の Azure Cosmos DB |
| アップロードしたファイルの保存先 | 既定では Microsoft 管理 | お客様の Azure Storage アカウント |
| ベクター埋め込みの保存先 | 既定では Microsoft 管理 | お客様の Azure AI Search |
| エージェントの実行に必要？ | ホステッド エージェントの種類を選択した場合のみ | ❌ いいえ — 省略可能 |
| データ主権に必要？ / ストレージを持ち込み？ | ❌ これだけでは不十分 | ✅ はい |

---

## 4. 基本と標準のエージェント セットアップ

Foundry では、データ構成を <strong>基本</strong> と <strong>標準</strong> のエージェント セットアップとして説明しています。

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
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

### 基本セットアップを使い続ける場合 (Capability Host なし)

- 開発、プロトタイピング、テスト。
- Microsoft 管理のストレージがデータ処理ポリシーを満たす内部ツール。
- 必要なインフラストラクチャを最小限に抑え、最も簡単にエージェントを動作させたい場合。

### 標準セットアップが必要な場合 (Capability Host)

- <strong>データ主権</strong> — サポート対象の Agent Service データを、お客様の Azure サブスクリプションの/リージョン内に保持する必要がある。
- <strong>セキュリティ管理</strong> — 独自のストレージ アカウント、データベース、検索サービスを使用する必要がある。
- <strong>コンプライアンス</strong> — データの保存場所に関する規制上または組織上の要件がある。

プライベート ネットワークのみを理由に標準セットアップが必要になるわけではありません。基本と標準のどちらも
BYO 仮想ネットワークをサポートします。標準セットアップでは、さらにサポート対象のエージェント データをお客様のリソースに配置します。

> **Microsoft からの推奨:** 標準セットアップ用と基本セットアップ用で、 *別々の* Foundry アカウント/プロジェクトを
> 使用してください。ストレージを切り替えても、既存のエージェント定義、ファイル、会話、ベクター ストアは **移行
> されません。** 稼働中のレッスン4のプロジェクトで試さないでください。

---

## 5. Capability Host の仕組み

Capability Host は、 **Foundry の** 次の **2つのスコープ**: で構成するサブリソースです。 <strong>アカウント</strong>
と Foundry <strong>プロジェクト</strong>. Agent Service にエージェント データの保存先と処理場所を指定します。
会話履歴、ファイルのアップロード、ベクター ストアが対象です。

特に重要なルールが2つあります。

1. **アカウントを先に設定.** アカウント レベルの Capability Host がすでに存在しないと、
   プロジェクトの Capability Host は作成できません。
2. **構成は継承されない.** Agent Service が **実際に参照するのは、** プロジェクトの
   Capability Host であり、そこから使用するストレージ、会話、/ベクター リソースを/決定します。アカウント レベルの
   接続は <em>自動的には</em> プロジェクトで使用されません。プロジェクトの Capability Host から
   明示的に参照する必要があります。

### 標準セットアップに必要な接続

Capability Host は、Foundry アカウント **／** (プロジェクトで作成され、/お客様の Azure リソースを指す) 接続を参照します。
：

| Capability Host のプロパティ | 保存するもの | お客様の Azure リソース |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | エージェント定義と会話履歴 | Azure Cosmos DB |
| `storageConnections` | ファイルのアップロード / Blob ストレージ | Azure Storage アカウント |
| `vectorStoreConnections` | 検索用のベクター埋め込み/検索 | Azure AI Search |
| `aiServicesConnections` *(省略可能)* | お客様独自のモデル デプロイ | Azure OpenAI |

各接続には、サービスの `authType`, `category`, `target` (エンドポイント URL **が必要です。**, リソース ID ではなく、
完全な Azure リソース ID)が設定されていないと、 `metadata.ResourceId` (Agent Service は) 実行時にリソースを解決できません。
。

### Capability Host の構成 (コントロール プレーン)

新しいテスト環境には、Microsoft の [標準セットアップ用 Bicep テンプレート](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
を使用してください。ストレージ サービスをプロビジョニングまたは接続し、接続とロールの割り当てを構成して、
必要な順序で Capability Host を作成します。デプロイする <strong>前に</strong>
テンプレートのパラメーターを確認し、サポートされている `gpt-5.1` モデルのバージョンとリージョンの容量を選択してください。既定のモデルをそのまま使わず、
省略可能なテレメトリ リソースも確認してください。エージェントが誰にも呼び出されなくても料金が発生する場合があります。必要に応じて、パブリック ネットワーク用テンプレートではなく、
次の [プライベート ネットワーク用セットアップ](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
を使用してください。

以下の **Azure Resource Manager** 要求では、2種類の capability host リソースのみを示します。
リソースは、 <strong>作成しません</strong> 。これらは、基盤となるサービス、アクセス許可、接続を作成するものではありません。まず
次の <strong>アカウント</strong> capability host を作成し、プロビジョニングが成功するまで待ちます。

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

次に、接続を参照する <strong>プロジェクト</strong> capability host を作成します。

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
> - **スコープごとに capability host は1つ.** 同じスコープに2つ目を作成すると、次のエラーが返されます `409 Conflict`.
> - **更新は不可.** 構成を変更するには、 **capability host を削除して再作成** する必要があります。
> - **削除は破壊的.** capability host を削除すると、エージェントは、そのホストが参照していたファイル、
>   会話、ベクターストアにアクセスできなくなります。

### 動作を確認する

構成後、テスト会話を実行し、次を確認します。

- 会話が **Azure Cosmos DB**.
- に表示される <strong>アップロードしたファイルが</strong>.
- Azure Storage アカウント <strong>に表示される</strong>.

---

## 6. メモリとコンテキストの管理

「セッション管理」 (は Hosted Agent の機能であり、) 「スレッドの保存先」 (は
Capability Host) に関するものです。これらを組み合わせることで、エージェントに <strong>メモリ</strong>:

- Foundry の <strong>会話</strong> には、順序付けられたチャット項目が保存されます。また、Responses API では
  呼び出しを連鎖させる `previous_response_id`ことができ、Lesson 4 のスモークテストでも使用しています。これは、任意のプロセス状態を保存したり、過去のすべてのチャットを記憶したりするのとは
  異なります。
- では **basic 構成**, の場合、スレッドの/会話状態は Microsoft 管理のストレージに保存されます。
- では **standard 構成**, の場合、同じ状態が **Azure Cosmos DB** を介して
  `threadStorageConnections` に永続化され、耐久性があり、クエリ可能で、データ主権を保った会話履歴が得られます。

Lesson 4 の **ChatKit スレッド** は、バックエンドの SQLite データベース内にある別個のレコードです。その
最新の項目は次回のリクエストで再生されます。Capability Host は、 <strong>この</strong> データベース、トレース、MCP トラフィック、外部ツールのデータを Cosmos DB に
移しません。保持、アクセス、削除のポリシーを設計する際には、それらのコピーを
別途考慮してください。

**長期メモリ (プレビュー).** 会話で記憶できるのは1つのチャットです。別々の会話をまたいでユーザーの情報を記憶するには、
Lesson 14 で取り上げる Foundry メモリストアを使用します。
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. ガバナンスとセキュリティのチェックリスト

ホスト型エージェントをプロトタイプから本番環境に移行する際は、このチェックリストを使用してください。

- [ ] **エージェントの種類とランタイムの選択を文書化する;** Foundry では、
      Microsoft Copilot harness **(プレビュー)** などのプレビューランタイムを本番環境に導入しないでください。
- [ ] **basic 構成と standard 構成のどちらにするか決める** §4 の質問に基づいて判断し、その決定を文書化してください。
- [ ] **データ主権:** 必要な場合は、会話履歴を保存するように Capability Host を構成し、
      (Cosmos DB)、ファイルは (Storage)、ベクターデータは (AI Search) がサブスクリプションの/リージョン内にとどまるようにしてください。
- [ ] **プライベートネットワーク:** basic 構成または
      standard 構成でサポートされている BYO 仮想ネットワーク構成を選択し、すべてのツールトラフィックがネットワーク内にとどまると決めつけずに、送信先の依存関係を確認してください。
      ネットワーク内にとどまると決めつけないでください。
- [ ] **RBAC:** 最小権限を付与してください。capability host の作成には、Foundry アカウントで **Contributor** ロールが必要です。Azure リソースへのアクセス権の割り当てには、
      Foundry アカウントでの **User Access Administrator**
      または **Owner**.
- [ ] **Hosted MCP ツールのガバナンス:** エージェントが呼び出せるすべての MCP サーバーを確認し、
      <strong>承認モード</strong> (§8 を参照)を設定してください。未確認の外部ツールを本番エージェントに公開しないでください。
- [ ] **可観測性:** トレースを確認する/テレメトリが有効であることを (Lesson 3) で確認し、ツール呼び出しを監査できるようにします。
- [ ] **コスト:** BYO リソース (Cosmos DB、AI Search、Storage) の料金は、 <em>お使いの</em> サブスクリプションに請求されます。
      適切な規模を選び、監視してください。basic 構成ではストレージがマネージドサービスに含まれます。

---

## 8. ホスト型 MCP ツールと承認ワークフロー

Lesson 4 の Developer Onboarding Agent は、すでに **Hosted MCP ツール** を使用しています。これは
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) で、次のように追加します。

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

「 **Model Context Protocol (（MCP）)** は、エージェントが統一されたインターフェイスを通じて検出し、呼び出せるようにするオープン標準です。
外部ツールを統一されたインターフェイスで呼び出せるようにします。 **ホスト型 MCP ツール** を使うと、Foundry はエージェントに代わって MCP サーバーを呼び出せます。
本番環境では、2つのガバナンス手段が重要です。

- **`approval_mode`** — 人間の/呼び出し元がツール呼び出しごとに承認する必要があるかどうかを制御します。
  - `never_require` は、Microsoft Learn のような信頼できる読み取り専用サーバーに便利です。
  - 書き込み可能な、または <strong>書き込み</strong> や機密システムへのアクセスが可能なサーバーでは、呼び出しの実行前に確認できるよう、承認を必須にしてください。これが
    確認してから実行するための <strong>承認ワークフロー</strong>.
- <strong>サーバーの許可リスト</strong> — 確認済みで信頼できる MCP サーバーだけに接続します。MCP の
  URL も、他の本番環境の依存関係と同様に扱ってください。

> **設計演習:** ポリシーを `always_require`に変更する場合を紙上で検討してください。
> ツール名と引数をどこに表示し、レビュー担当者をどう認証し、承認または拒否をどのようにエージェントに返しますか。
> Lesson 4 のテキスト専用 ChatKit アダプターは、その往復処理を <strong>実装して</strong> いません。
> フラグを変更するだけでは、確認用 UI は作成されません。

---

## 検証内容

2026年12月10日に、 `azd` 1.40.2 と `azure.ai.agents` 1.3.1 を使い、使い捨ての
Microsoft Foundry プロジェクトで Lesson 4 のエージェントを使用して確認しました。

- **実行して確認済み:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` および `delete --force`.
- **CLI ではなく SDK を使って実行して確認済み:** セッションの作成、一覧表示、表示。テストマシンではサインインに時間がかかったため、同等の
  操作を行う `azd ai agent sessions create`, `list` および `show` 呼び出しは断続的に失敗しました。そのため、
  次の「 [デプロイ済みホスト型エージェントの運用](#operate-a-deployed-hosted-agent) 」に記載されている
  3つのサブコマンドについては (実行による検証ができていません（CLI ヘルプには存在します）。).
- **未実施:** Capability Host を使用する standard 構成。 (セクション3～5)、独自ストレージの使用、および
  ガバナンスのチェックリスト。これらのセクションは設計ガイダンスとして扱い、実行前に各コマンドをリンク先の
  Learn ページで確認してください。

---

## 実習

1. **シナリオを分類する.** 以下のそれぞれについて、 *basic* か *standard* かを決め、理由を説明してください。
   (a) ハッカソンのデモ、 (b) 個人識別情報（PII）を扱う医療機関のオンボーディングアシスタント、 (c) 社内の
   FAQ ボット、 (d) すべてのデータをリージョン内に保持する必要がある銀行のエージェント。
2. **ストレージを対応付ける.** Lesson 4 のエージェントについて、各 capability-host プロパティに何を保存するか列挙してください。
   その (a) チャット履歴、 (b) アップロードされた従業員ファイル、 (c) ベクトル埋め込み。
3. **承認ワークフローを設計する.** エージェントに仮想の「Jira チケットを作成」MCP ツールを追加します。
   何を `approval_mode` 使いますか。その理由も説明してください。
4. **コストのトレードオフ.** トラフィックの多いエージェントを basic 構成から
   standard 構成に移行する際のコスト面の影響を、2～3文で書いてください。
5. **シナリオを分類する：prompt agent、prompt agent + Copilot harness、または hosted agent.**
   次のケースに適したものを選んでください。 (a) サポート対象の検索ツールを使う FAQ、 (b) スキルとシェルコマンドを使ってファイルを調査する、プレビュー限定の実験、
   そして、 (c) カスタムのミドルウェア、承認、専門担当への引き継ぎを伴う本番のオンボーディングワークフロー。
   オーケストレーションの責任者は誰か、その理由と、
   Microsoft Copilot harness **(のプレビュー)** が Foundry の本番環境向けの選択肢ではない理由を説明してください。

---

## リソース

- [standard 構成の Bicep テンプレートと前提条件](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [standard エージェントの設定 (エンタープライズ対応機能を標準搭載)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [独自のリソースを使用する](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [エージェント環境を設定する (basic と standard の比較)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service のプライベートネットワークを設定する](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [プロジェクトに接続を追加する](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service の概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service の prompt agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt agent で Microsoft Copilot harness を使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness の発表とホスト型エージェントのレジリエンス](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio の Microsoft Copilot harness を活用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot の宣言型エージェントとカスタムエンジンエージェントを比較する](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework と Foundry Agent Service の統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [長時間実行されるホスト型エージェントのレジリエンス](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service のネットワークオプション](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [独自の AKS クラスター上のホスト型エージェント (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — 詳しくは [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio のハーネス](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Copilot Studio で Microsoft Copilot harness にアップグレードする (プレビュー)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**クリーンアップ:** 専用のラボをプロビジョニングした場合は、リソースを確認し、ラボの
リソースグループを終了時に削除してください。エージェントだけを削除しても、BYO の
検索、データベース、ストレージ、監視リソースの課金は停止しません。共有リソースは削除しないでください。

**前へ:** [Lesson 4 — エージェントのデプロイ](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **次へ:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->