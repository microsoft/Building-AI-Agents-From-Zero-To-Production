# レッスン5：本番環境のホステッドエージェント — ストレージ、メモリ、ガバナンス

「 [レッスン4](../lesson-4-agentdeployment/README.md) では、Developer Onboarding
Agentを **Microsoft Foundry Hosted Agent** としてデプロイし、その前面にChatKitフロントエンドを配置しました。この
レッスンでは *"エージェントをどうリリースするか?"*. という問いに答えました。このレッスンでは、その次に出てくる
エンタープライズでの問い、つまり **エージェントのデータはどこに保存されるのか、誰が管理するのか。コンプライアンス、
ネットワーク、ガバナンスの要件をどう満たすのか?**

このレッスンで最も重要なポイントは、 <strong>ホステッドエージェント</strong> と
**Capability Host** の違いです。混同しやすいものの、解決する問題はまったく異なる
2つの概念です。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- 次のことを説明する： <strong>ホステッドエージェント</strong> で得られるもの (Microsoftが管理する実行環境) と、得られ <strong>ない</strong>.
- もの **(プレビュー)** — オーケストレーションを誰が担うかを選択する：プロンプトエージェント、Microsoft Copilotハーネス
  Foundryの、またはホステッドエージェントのコード。
- 次のことを説明する： **Capability Host** とは何か、また、どのような場合に必要なのかを正確に説明する。
- 次のいずれかを選択する： <strong>基本的なエージェント設定</strong> (Microsoft管理のストレージ) または <strong>標準的なエージェント設定</strong>
  (独自のAzureリソースを使用).
- 次の情報がどのように保存されるかを理解する： **会話履歴、ファイルのアップロード、ベクトルストア** また、それらを独自のAzure Cosmos DB、Azure Storage、Azure AI Searchに
  リダイレクトする方法。
- データ主権、プライベートネットワーク、 **ホステッドMCPツールの承認といったガバナンス制御を適用する。**.

---

## 前提条件

1. 「 [レッスン4](../lesson-4-agentdeployment/README.md) 」を完了していること — ホステッドエージェントをデプロイ済みであること。
2. 「 **Microsoft Foundry** プロジェクト」と、リソースの作成権限を持つAzureアカウント
   (（Cosmos DB、Storage、Azure AI Search）) およびサブスクリプション内のロール割り当て権限/とリソースグループ。
3. **Azure CLI** で認証済みであること： `az login` (また `az account set --subscription <id>` 複数の
   サブスクリプションがある場合。).
4. 任意のプロビジョニング手順に従う場合は、 **Bicepを使用するAzure CLI** と、選択したモデル、SKU、リージョンに対する
   クォータが必要です。このレッスンではPythonパッケージのインストールは不要です。

> このレッスンは主に概念とコントロールプレーンに焦点を当てています。何もプロビジョニングせずに、最初から最後まで読むことができます。
> 構成を行う準備ができたら、実践演習を利用してください。
> 標準設定。

---

## 1. ホステッドエージェント：Foundryが管理する内容

「 <strong>ホステッドエージェント</strong> 」とは、 <em>実行環境</em> をMicrosoftが完全に管理するエージェントです。
Foundry Agent Serviceです。レッスン4で行ったようにホステッドエージェントをデプロイすると、 (レッスン4で行ったように)Foundryが次を提供します。

- <strong>コンピューティング</strong> — エージェントのコードとツールを実行するランタイム。
- <strong>コンピューティングのサイズ</strong> — Foundryがサンドボックスの割り当てを管理します。レッスン4の `azure.yaml` 要求は
  各サンドボックスのCPUとメモリを指定します。
- **ID** — エージェント用のマネージドIDにより、シークレットを使わずにAzureで認証できます。
- <strong>可観測性</strong> — トレースとテレメトリ (（レッスン3の可観測性のセクションを参照）).
- <strong>セッション管理</strong> — プラットフォームがホステッドセッションを管理します。呼び出し元は引き続き、
  会話を特定し、応答を連結するか、次のターンに必要な履歴を送信する必要があります。

> **重要なポイント:** ホステッドエージェントを <strong>実行する</strong> だけであれば、Capability Hostを構成する <em>必要は</em> ありません。ホステッド
> エージェントは、Microsoft管理のインフラストラクチャですぐに利用できます。

> **ホスティングの選択肢 (プレビュー).** 既定では、Foundryがコンピューティングも運用します。組織の
> Kubernetes環境内でエージェントのワークロードを実行する必要がある場合、Foundryは
> 同じコンテナーエージェントを、所有する **AKSクラスターでホストできます。**. その場合、クラスターの運用はユーザーの担当となり、
> 機能にも違いがあります。詳しくは [レッスン8](../lesson-8-hosted-agents-on-aks/README.md).

### デプロイ済みホステッドエージェントの運用

レッスン4の <strong>初期化済みのデプロイディレクトリから</strong> バージョンと呼び出し可能な
エンドポイントを確認します。 `show` はバージョンがアクティブかどうかを報告し、 `endpoint show` はクライアントがそのバージョンに
アクセスする方法を報告します。どちらのコマンドもモデルリクエストを送信しません。

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

次のコマンドで返された `agent_session_id` を `create` 以下の `SESSION_ID` に使用します (Bash)。このセッションは
VM分離されたサンドボックスであり、 <strong>トランスクリプトでは</strong> ありません。通常、最初の呼び出し時に自動作成されます。
最初のリクエストの前にファイルを配置する必要がある場合は、明示的に作成してください。

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` は実行中のコンピューティングを解放し、通常のセッションのファイルを保持します。 `delete` はセッションとそのファイルを
完全に削除します。どちらもResponsesの会話を削除する代わりにはなりません。
Foundryは <strong>セッション単位で</strong>, スケールし、レプリカ単位ではありません。レッスン4のCPUとRAMの割り当ては、
アイドル時間も含め、サンドボックスが一時停止するまで、アクティブなサンドボックスごとに課金されます。 [ホステッドエージェントのリージョン別
提供状況と料金を確認してから](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
デプロイリージョンを選択してください。この演習ではプレビューの切り替えは不要です。
タイマーまたはイベントでエージェントを自動的に呼び出すには、 [レッスン10：ルーチン](../lesson-10-routines/README.md) (（プレビュー）を参照してください。).
プルリクエストの評価ゲート、スモークテスト、段階的なデプロイと昇格については、
[レッスン13：エージェントの/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 2. ホステッドエージェント、プロンプトエージェント、それともCopilotハーネス？

「 [レッスン1](../lesson-1-agent-design/README.md#choosing-an-agent-type)」では、デプロイの詳細を選ぶ前にエージェントの種類を選びました。
「 <strong>ホステッドエージェント</strong> 」は、エージェントが <em>どこで実行されるか</em>, に関するものですが、
種類とランタイムの選択によって、 **オーケストレーションを誰が担うかも決まります。**. Foundryでホストすることと、
コードの制御フローをFoundryが定義することは別です。

| Foundryでの選択肢 | オーケストレーションを担うのは誰か | ユーザーが管理するもの | 選択する状況 |
|---|---|---|---|
| <strong>プロンプトエージェント</strong> | Foundryが、構成されたモデルとサポート対象のツールを連携させる | バージョン管理された定義：モデル、指示、ツール | 構成だけでタスクに対応できる |
| **Microsoft Copilotハーネスを使うプロンプトエージェント (プレビュー)** | Microsoftがマネージドループ、ツール、スキル、サンドボックスワークスペース、組み込みのサブエージェント委任を運用する | プロンプトエージェントの定義、およびレビュー済みのツールとスキル | ランタイムを運用せずに、複数ステップのツール、スキル、ファイル、コマンド処理が必要な場合 |
| <strong>ホステッドエージェント</strong> | ユーザーがフレームワークとアプリケーションの制御フローを所有し、Foundryがホスティングを管理する | コード、コンテナー、依存関係、ミドルウェア、復旧動作 | カスタム状態、分岐、人による承認、ハンドオフ、またはマルチエージェントのオーケストレーションが必要な場合 |

ハーネスは、 **プロンプトエージェント向けのランタイムの選択肢であり、**, 別のエージェントの種類ではありません。ハーネスの有無にかかわらず、プロンプトエージェントは
Responses APIを通じて呼び出されます。構成ではなく、
フレームワーク、依存関係、またはプロセスモデルを変更する必要がある場合は、
マネージドループではなくホステッドエージェントを選択してください。ホステッドエージェントの長時間実行時の回復性は、
**2026年10月28日**; に一般提供となりました。アプリケーションには引き続きチェックポイントと重複アクションの防止が必要です。
会話を保持するだけでは有効になりません。

> **重要なポイント:** FoundryのMicrosoft Copilotハーネスは **(プレビューです)**. エージェントの作成時にのみ選択してください。既存のエージェントの切り替えはサポートされていません。
> 独自モデルの使用は
> サポートされておらず、本番ワークロードでのこのプレビューランタイムの使用はMicrosoftも推奨していません。

データに関する判断は別に行ってください。 **Capability Hostは、** 選択したエージェントの種類にかかわらず、サポート対象のAgent Serviceデータの保存先を
決定します。オーケストレーションエンジンを選ぶものではありません。
ハーネスの会話ワークスペースは永続的な出力ストレージの代わりにはなりません。また、
Capability Hostは、すべてのサンドボックスファイルや外部ツールのデータをリダイレクトするスイッチではありません。
接続する各サービスのストレージと承認の境界を確認してください。

Copilot Studioでも、標準ハーネスと並んでMicrosoft Copilotハーネスを利用できます。
自然言語による作成機能、 **(プレビューの)**, スキル、フック、ネイティブのCode Interpreter、メモリ
**(プレビュー機能には、)** それぞれ独自のサポートと、使用量に応じたCopilotクレジットの課金があります。
Studioのアップグレード **(プレビューでは、)** 標準エージェントから新しいハーネスエージェントが作成されます。既存エージェントをその場で
切り替えるわけではありません。
Foundryのプレビューに関する制約や課金上の前提を、別のプラットフォームに当てはめないでください。

---

## 3. ホステッドエージェントとCapability Hostの違い

**ホステッドエージェントとCapability Hostは、別の問題を解決します。.**

**ホステッドエージェントは、** コンピューティング、スケーリング、
ID、可観測性、セッション管理を含む、Microsoftが管理する実行環境を提供します。ホステッドエージェントの実行に **Capability Hostは** 不要です。
ホステッドエージェントの実行にCapability Hostは必要ありません。

**Capability Hostが** 必要なのは、Agent Serviceに **顧客所有の
リソースを** Microsoft管理のストレージの代わりに使用させたい場合だけです。既定の
Microsoft管理のストレージ、ベクトル検索、会話の永続化で問題なければ、 **Capability Hostの
構成は不要です。.**

組織で **データ主権、コンプライアンス制御、または独自の
Azure Cosmos DB、Azure Storageアカウント、Azure AI Searchリソースへの保存が必要な**, 場合は、
Capability Hostを構成して、Agent Serviceをそれらのリソースに接続します。
ネットワークは別途選択してください。基本設定と標準設定のどちらでもプライベートネットワークがサポートされますが、
次の [ネットワーク要件が適用されます。](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

一言でいうと、

> 「 <strong>ホステッドエージェント</strong> 」は、エージェントが <em>どこで実行されるか</em>. に関するものです。 **「Capability Host** 」は、 *エージェントの
> データがどこに保存されるか*.

| 項目 | ホステッドエージェント | Capability Host |
|---------|--------------|-----------------|
| コンピューティング / スケーリング / ID | ✅ 提供 | — |
| 可観測性 / トレース | ✅ 提供 | — |
| 会話とスレッドのセッション管理 | ✅ 提供 | リダイレクト <em>保存場所</em> |
| 会話履歴の保存先 | 既定ではMicrosoft管理 | 独自のAzure Cosmos DB |
| アップロードファイルの保存先 | 既定ではMicrosoft管理 | 独自のAzure Storageアカウント |
| ベクトル埋め込みの保存先 | 既定ではMicrosoft管理 | 独自のAzure AI Search |
| エージェントの実行に必要か | ホステッドエージェントの種類を選択した場合のみ | ❌ いいえ — 任意 |
| データ主権に必要か / 独自ストレージを使用するか | ❌ これだけでは不十分 | ✅ はい |

---

## 4. 基本設定と標準設定のエージェント

Foundryでは、2つのデータ構成を <strong>基本</strong> と <strong>標準</strong> のエージェント設定と呼びます。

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

### 基本設定を使い続ける場合 (Capability Hostなし)

- 開発、プロトタイプ作成、テスト。
- Microsoft管理のストレージがデータ処理ポリシーを満たす内部ツール。
- 最小限のインフラストラクチャで、できるだけ早く動作するエージェントを用意したい場合。

### 標準設定が必要な場合 (Capability Host)

- <strong>データ主権</strong> — サポート対象のAgent ServiceデータをAzureサブスクリプションの/リージョン内に保持する必要がある。
- <strong>セキュリティ制御</strong> — 独自のストレージアカウント、データベース、検索サービスを使用する必要がある。
- <strong>コンプライアンス</strong> — データの保存場所について規制上または組織上の要件がある。

プライベートネットワークだけを理由に標準設定が必要になることはありません。基本設定と標準設定のどちらも
独自の仮想ネットワークをサポートします。標準設定ではさらに、サポート対象のエージェントデータを独自のリソースに配置します。

> **Microsoftからの推奨:** 標準設定と基本設定では、 *別々の* Foundryアカウント/プロジェクトを使用します。標準設定と
> 基本設定の間で切り替えても、既存のエージェント定義、ファイル、会話、ベクトルストアは **移行
> され** ません。稼働中のレッスン4のプロジェクトで試さないでください。

---

## 5. Capability Hostの仕組み

「 **Capability Host** 」は、次の **2つのスコープ**: で構成するサブリソースです。Foundry <strong>アカウント</strong>
とFoundry <strong>プロジェクト</strong>. これにより、Agent Serviceでエージェントデータを保存および処理する場所が指定されます。
対象は会話履歴、ファイルのアップロード、ベクトルストアです。

特に重要なルールは2つあります。

1. **アカウントをプロジェクトより先に設定する.** アカウントレベルのCapability Hostがすでに存在しないと、
   プロジェクトのCapability Hostは作成できません。
2. **構成は継承されない.** 「 <strong>プロジェクトの</strong> Capability HostをAgent Serviceが
   実際に参照して、使用するストレージ、/会話、/ベクトルリソースを決定します。アカウントレベルの
   接続は <em>自動的には</em> プロジェクトで使用されません。プロジェクトのCapability Hostで
   明示的に参照する必要があります。

### 標準設定に必要な接続

Capability Hostは、Foundryアカウント <strong>または</strong> (プロジェクトで作成された/接続を参照し、) ユーザーの
Azureリソースを指定します。

| Capability Hostのプロパティ | 保存対象 | Azureリソース |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | エージェント定義と会話履歴 | Azure Cosmos DB |
| `storageConnections` | ファイルのアップロード / BLOBストレージ | Azure Storageアカウント |
| `vectorStoreConnections` | 検索用のベクトル埋め込み/検索 | Azure AI Search |
| `aiServicesConnections` *(任意)* | 独自のモデルデプロイ | Azure OpenAI |

各接続には、 `authType`, `category`, `target` (サービスの **エンドポイントURL**, だけでなく、
リソースID)と `metadata.ResourceId` (完全なAzureリソースID) が設定されている必要があります。そうでない場合、Agent Serviceは実行時にリソースを解決
できません。

### Capability Hostの構成 (— コントロールプレーン)

新しいテスト環境には、Microsoftの [標準設定用Bicepテンプレート](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
を使用してください。ストレージサービスのプロビジョニングまたは接続、接続とロール割り当ての構成を行い、
必要な順序でCapability Hostを作成します。テンプレートのパラメーターを確認してから **デプロイしてください。**
サポート対象の `gpt-5.1` モデルのバージョンと容量をリージョンに合わせて選択し、
既定のモデルをそのまま受け入れないでください。また、任意のテレメトリリソースも確認してください。エージェントを誰も呼び出さなくても課金が発生する場合があります。
必要に応じて、 [パブリックネットワーク用テンプレートではなく、プライベートネットワーク用の設定を](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
使用してください。

以下の **Azure Resource Manager** リクエストは、2種類の機能ホストの
リソースを作成しますが、 <strong>作成</strong> するのはバックエンドサービス、権限、接続ではありません。まず
アカウント <strong>機能ホストを</strong> 作成し、プロビジョニングが正常に完了するまで待ちます。

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

次に、接続を参照する <strong>プロジェクト</strong> 機能ホストを作成します。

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
> - **スコープごとに機能ホストは1つ.** 同じスコープに2つ目を作成すると、次のエラーが返されます `409 Conflict`.
> - **更新不可.** 構成を変更するには、 <strong>機能ホストを削除して再作成</strong> する必要があります。
> - **削除は破壊的操作.** 機能ホストを削除すると、エージェントは、そのホストが参照していたファイル、
>   会話、ベクターストアにアクセスできなくなります。

### 動作を確認する

構成後、テスト会話を実行し、次のことを確認します。

- 会話が **Azure Cosmos DB**.
- に表示される <strong>アップロードしたファイルが</strong>.
- Azure Storage アカウント <strong>に表示される</strong>.

---

## 6. メモリとコンテキストの管理

「セッション管理」 (はHosted Agentの機能であり、) 「スレッドの保存場所」は (Capability Host
に関するもので、) これらを組み合わせることで、エージェントに <strong>メモリ</strong>:

- Foundryの <strong>会話</strong> には順序付けられたチャット項目が格納されます。また、Responses APIでは、
  を使って呼び出しを連結できます。 `previous_response_id`これはLesson 4のスモークテストと同様です。これは、
  任意のプロセス状態を保存したり、過去のすべてのチャットを記憶したりすることとは異なります。
- の <strong>基本セットアップ</strong>, では、スレッドの/会話状態はMicrosoftが管理するストレージに保存されます。
- の <strong>標準セットアップ</strong>, では、同じ状態が **Azure Cosmos DB** を介して
  `threadStorageConnections` 永続化され、クエリ可能でデータ主権を確保した会話履歴を利用できます。

Lesson 4の **ChatKitスレッド** は、バックエンドのSQLiteデータベースにある別個のレコードです。その
直近の項目は次のリクエストで再生されます。Capability Hostは、 <strong>この</strong> データベース、トレース、MCPトラフィック、外部ツールのデータをCosmos DBに移動しません。保持、アクセス、削除ポリシーを設計する際は、これらのコピーを
個別に考慮してください。
個別に考慮してください。

**長期メモリ (プレビュー).** 会話は1つのチャットを記憶します。別々の会話をまたいでユーザーの情報を記憶するには、
Foundryメモリストアを使用します。これは
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## で取り上げます。

ホスト型エージェントを試作から本番に移行する際は、このチェックリストを使用してください。

- [ ] **エージェントの種類とランタイムの選択を文書化する;** 本番環境では、
      Microsoft Copilot harness **(プレビュー)** などのプレビューランタイムをFoundryで使用しないでください。
- [ ] <strong>基本セットアップと標準セットアップのどちらにするか決める</strong> §4の質問を参考に判断し、その決定を文書化してください。
- [ ] **データ主権:** 必要な場合は、会話履歴が
      (Cosmos DB)、ファイルが (Storage)、ベクターが (AI Search) サブスクリプション内の/リージョンに保存されるよう、Capability Hostを構成してください。
- [ ] **プライベートネットワーク:** 基本または標準セットアップでサポートされているBYO仮想ネットワーク構成を選択し、
      すべてのツールトラフィックがネットワーク内にとどまると決めつけずに、送信先の依存関係を確認してください。
      ネットワーク内にとどまると決めつけないでください。
- [ ] **RBAC:** 最小限の特権を付与してください。機能ホストの作成には、 **Contributor** がFoundryアカウントに必要です。Azureリソースへのアクセス権の割り当てには、
      が必要です。 **User Access Administrator**
      または **Owner**.
- [ ] **ホスト型MCPツールのガバナンス:** エージェントが呼び出せるすべてのMCPサーバーを確認し、
      <strong>承認モード</strong> (§8を参照)を設定してください。未確認の外部ツールを本番エージェントに公開しないでください。
- [ ] **可観測性:** トレースと/テレメトリが有効になっていることを (Lesson 3) で確認し、ツール呼び出しを監査できるようにしてください。
- [ ] **コスト:** BYOリソースの (Cosmos DB、AI Search、Storage) の料金は、 <em>お客様の</em> サブスクリプションに請求されます。
      容量を適切に設定し、監視してください。基本セットアップでは、ストレージはマネージドサービスに含まれます。

---

## 8. ホスト型MCPツールと承認ワークフロー

Lesson 4のDeveloper Onboarding Agentは、すでに **ホスト型MCPツール** である
[Microsoft Learn MCPサーバー](https://learn.microsoft.com/en-us/training/support/mcp) を次のように追加して使用しています。

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

「 **Model Context Protocol (（MCP）)** は、エージェントが統一されたインターフェイスを通じて
外部ツールを検出し、呼び出すことを可能にするオープン標準です。 **ホスト型MCPツール** を使うと、Foundryはエージェントに代わってMCPサーバーを呼び出せます。本番環境では、2つのガバナンス手段が重要です。
本番環境では、2つのガバナンス手段が重要です。

- **`approval_mode`** — 人間の/呼び出し元が各ツール呼び出しを承認する必要があるかどうかを制御します。
  - `never_require` は、Microsoft Learnのような信頼できる読み取り専用サーバーに便利です。
  - 書き込みや、機密性の高いシステムへのアクセスが可能なサーバーでは、呼び出しが実行前に <strong>書き込みを行う</strong> 場合や機密システムにアクセスする場合は、呼び出しを承認制にして、実行前に
    確認できるようにしてください。これが <strong>承認ワークフロー</strong>.
- <strong>サーバーの許可リスト</strong> — 確認して信頼できるMCPサーバーにのみ接続してください。MCPの
  URLも、他の本番環境の依存関係と同様に扱ってください。

> **設計演習:** 方針を机上で変更して、 `always_require`にしてみましょう。どこに
> ツール名と引数を表示し、レビュー担当者を認証して、承認または拒否をエージェントに返しますか。
> Lesson 4のテキストのみのChatKitアダプターは、この一連のやり取りを <strong>実装</strong> していません。
> フラグだけを変更しても、確認用UIは作成されません。

---

## 検証内容

2026年12月10日に、Lesson 4のエージェントを使用し、使い捨ての `azd` 1.40.2と `azure.ai.agents` 1.3.1を対象に
Microsoft Foundryプロジェクトで確認しました。

- **実機で実行:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` および `delete --force`.
- **CLIではなくSDKを通じて、セッションの作成、一覧表示、表示を実機で実行しました。:** テストマシンでのサインイン遅延により、同等の
  呼び出しが不定期に失敗したため、 `azd ai agent sessions create`, `list` および `show` については、
  「 [デプロイ済みホスト型エージェントの運用](#operate-a-deployed-hosted-agent) 」に記載されている正確なコマンドは、これら3つのサブコマンドについて
  実機で検証されていません。 (ただし、CLIのヘルプには記載されています。).
- **未実施:** Capability Hostを使う標準セットアップ、 (セクション3～5)、独自ストレージの持ち込み、および
  ガバナンスチェックリストは未実施です。これらのセクションは設計指針として扱い、実行前にリンク先の
  Learnページで各コマンドを確認してください。

---

## 実習

1. **シナリオを分類する.** 次のそれぞれについて、 <em>基本</em> または <em>標準</em> セットアップのどちらかを判断し、その理由を説明してください。
   (a) ハッカソンのデモ、 (b) 個人情報を扱う医療機関のオンボーディングアシスタント、 (c) 社内
   FAQボット、 (d) すべてのデータをリージョン内に保持する必要がある銀行のエージェント。
2. **ストレージを対応付ける.** Lesson 4のエージェントについて、どのCapability Hostプロパティに
   その (a) チャット履歴、 (b) アップロードした従業員ファイル、 (c) ベクター埋め込みが保存されるかを列挙してください。
3. **承認ワークフローを設計する.** 仮想的な「Jiraチケットを作成」するMCPツールをエージェントに追加します。
   何を `approval_mode` 使いますか。その理由も説明してください。
4. **コストのトレードオフ.** トラフィックの多いエージェントを基本セットアップから標準セットアップに移行する場合のコスト面の影響について、
   2～3文で書いてください。
5. **シナリオを分類する：プロンプトエージェント、プロンプトエージェント＋Copilot harness、またはホスト型エージェント.**
   次の用途に適したものを選んでください。 (a) サポートされている検索ツールを使うFAQ、 (b) スキルとシェルコマンドで
   ファイルを調査するプレビュー限定の実験、 (c) カスタムミドルウェア、承認、専門担当への引き継ぎを備えた本番環境のオンボーディングワークフロー。オーケストレーションを誰が担うか、その理由と、
   Foundryの
   Microsoft Copilot harness **(プレビュー)** が本番環境向けの選択肢ではない理由を説明してください。

---

## リソース

- [標準セットアップのBicepテンプレートと前提条件](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Host — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準エージェントのセットアップ (組み込みのエンタープライズ対応)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [独自のリソースを使用する](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [エージェント環境をセットアップする (基本と標準の比較)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Serviceのプライベートネットワークをセットアップする](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [プロジェクトに接続を追加する](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCPサーバー](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Serviceの概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceのプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [プロンプトエージェントでMicrosoft Copilot harnessを使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harnessの発表とホスト型エージェントの回復性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot StudioのMicrosoft Copilot harnessを利用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotの宣言型エージェントとカスタムエンジンエージェントの比較](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent FrameworkとFoundry Agent Serviceの統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [長時間実行されるホスト型エージェントの回復性](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Serviceのネットワークオプション](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [独自のAKSクラスター上のホスト型エージェント (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — 詳しくは [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studioのハーネス](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Copilot StudioでMicrosoft Copilot harnessにアップグレードする (プレビュー)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**クリーンアップ:** 専用のラボをプロビジョニングした場合は、リソースを確認し、ラボの
リソースグループを終了後に削除してください。エージェントのみを削除しても、BYOの
検索、データベース、ストレージ、監視リソースへの課金は停止しません。共有リソースは削除しないでください。

**前へ:** [Lesson 4 — エージェントのデプロイ](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **次へ:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->