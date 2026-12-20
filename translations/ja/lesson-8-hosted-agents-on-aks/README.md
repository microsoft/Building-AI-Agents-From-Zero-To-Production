# レッスン8：独自の AKS クラスターでのホステッド エージェント (プレビュー)

「 [レッスン4](../lesson-4-agentdeployment/README.md) ではホステッド エージェントをデプロイし、Microsoft
Foundry が実行しました。「 [レッスン5](../lesson-5-hosted-agents-production/README.md) では、
そのガバナンス方法を学びました。多くのチームにとって、ここで十分です。

一部の組織には、さらに要件があります。 **エージェントのワークロードを、すでに運用している
Kubernetes の境界内で実行する必要があり、**, 独自のネットワーク、ポリシー、監視、および
容量計画を利用します。Foundry の **独自の AKS クラスターでのホステッド エージェント** とも呼ばれる機能、
**独自の AKS を使用 (BYO AKS)**, は、このようなケースに対応するためのものです。エージェントは、所有する Azure
Kubernetes Service (AKS) クラスターで実行され、 **Foundry Agent Service は、引き続き
エージェントのデプロイ、バージョン管理、呼び出しを行う場所となります**.

> **プレビュー.** 独自の AKS クラスターでのホステッド エージェントは、 **パブリック プレビュー**. です。
> [Microsoft Azure プレビューの補足使用条件](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> が適用され、機能は変更される可能性があります。また、Microsoft のサンプル自体も <em>本番環境対応では</em> ない
> テンプレートと説明されています。また、この機能を利用するには、プレビューが有効になっているサブスクリプションとリージョンが必要です。AKS ノード、モデルのデプロイ、コンテナー レジストリ、ストレージ、テレメトリには、すべて
> Azure の料金が発生します
> <strong>このリポジトリで検証済みの内容</strong>.

> **プリフライト ツール、サンプル エージェント、.** マニフェスト、およびこのレッスンのテストは、Azure アカウントを必要としないオフライン CI チェックの対象です。
> コンテナー イメージはローカルでビルドされ、
> は HTTP 200 を返し、Docker のヘルス `/readiness` チェックにも合格しました。GitHub ホステッド ワークフローはまだ実行されていません。
> プロビジョニング、デプロイ、クラスター検証の手順は Microsoft Learn と
> 公式サンプルに従っていますが、このコースでは
> エンドツーエンドで実行して <strong>いません</strong>: これらにはプレビューが有効な
> サブスクリプションと課金対象の AKS ノードが必要です。特に、 `gpt-5.1` を使用したデプロイは
> `FoundryChatClient` このコース独自の選択です。公式サンプルでは `gpt-oss-120b`を使用しています。機能を前提に計画する前に、
> [機能の提供状況に関する記事](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> で最新の状況を確認してください。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- エージェントを **独自の AKS クラスターでホストする** か、Foundry が管理するホスティングを利用するかを判断する。
- 誰が何を運用するか、つまり **Foundry、自分、および Azure の役割と** (関係する) ID **について説明する。** 設計を始める前に、設計に影響するプレビューの
- 制限事項 **を列挙する。** 実行可能なプリフライト ツールを使って、AKS クラスターが文書化された要件を満たすか確認する。
- **Foundry プロジェクトをクラスターに接続し、** コンテナー化された
- ホステッド エージェントをデプロイする `azure.yaml` 方法を示す **を読み解く。**
  エージェントをデプロイ、呼び出し、監視し、自分で監視する必要がある部分を把握する。
- 前提条件

---

## 1&#46; 独自の AKS クラスターでエージェントをホストする理由

1. 「 [レッスン4](../lesson-4-agentdeployment/README.md) (を完了していれば、ホステッド エージェントとは何かを理解しており、)
   さらに [レッスン5](../lesson-5-hosted-agents-production/README.md).
2. を読んでいること。Azure サブスクリプションとリージョンが **BYO AKS プレビューで有効になっていること。**. Foundry が
   関連する ID とロール割り当てを作成できるようにするには、アカウントに <strong>所有者</strong>, または
   <strong>共同作成者</strong> に加えて、サブスクリプションに対する <strong>ロールベースのアクセス制御管理者</strong>, の権限が必要です。
   管理者が事前にプロビジョニングすることもできます。詳しくは
   [リソースを手動で準備する方法](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. を参照してください。 `gpt-5.1` Global Standard デプロイと AKS エージェント ノード プールのクォータ。
4. ローカル ツール：Azure CLI、 **Azure Developer CLI (`azd`) 1&#46;27&#46;1 以降、Python 3&#46;13、**, および Azure
   `kubectl` プレビューで使用する拡張機能： `kubelogin`.
5. このレッスンのオフライン部分、つまり

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

プリフライト ツールとテストでは、 (リポジトリのルートにあるコースの) 依存関係だけが必要です。
1&#46; 独自の AKS クラスターでエージェントをホストする理由 (`python -m pip install -r requirements.txt`).

---

## これは、

コンピューティングをどこで実行するか **を選ぶことだと考えてください。**. エージェント コード、Responses プロトコル、および
エージェントの呼び出し方法は変わりません。基盤となるマシンの所有者だけが変わります。

| 選択肢 | 状況 |
|---|---|
| **Foundry が管理するホスティング** (レッスン4および5) | 運用作業を最小限にしたい場合。Microsoft がホスティング インフラストラクチャを運用します。これが既定の選択肢で、最も多くの機能を利用できます。 |
| **独自の AKS クラスター** (このレッスン) | ポリシー上、ワークロードを自社の Kubernetes 境界内で実行する必要がある場合、すでに AKS のガバナンス、ネットワーク、監視、容量管理の慣行がある場合、またはエージェントのコンピューティングに対して顧客管理のネットワーク、ID、ストレージ、レジストリが必要な場合。 |

責任は <strong>分担</strong>:

| Microsoft が管理するもの | 自分が管理するもの |
|---|---|
| Foundry Agent Service とその API | AKS クラスター、ノード プール、Kubernetes バージョン、ノード イメージ |
| クラスターにインストールされた Foundry コンポーネントのデプロイと更新 | 仮想ネットワーク、DNS、ルート、ファイアウォール、プライベート エンドポイント |
| エージェントのオーケストレーションと認証済みの呼び出しルーティング | マネージド ID、ロール割り当て、ストレージ、Azure Container Registry |
| Foundry サービスの正常性 | エージェント コード、コンテナー イメージ、クラスター容量、および独自の監視 |

> **重要なポイント:** BYO AKS では、運用上の責任が <strong>自分に</strong> 移ります。チーム内にノード
> イメージへのパッチ適用やノード プールのサイズ設定を担当したい人がいない場合は、Foundry が管理するホスティングを利用してください。

---

## 2&#46; 仕組み

Foundry は引き続き **サービスのエントリ ポイントです**. エージェントは、クラスター内の
専用のサンドボックス化されたノード プールで Kubernetes ワークロードとして実行されます。Foundry がインストールするコンポーネント、 (つまり AKS 拡張機能が)
エージェントのデプロイを Kubernetes リソースに変換し、リクエストをエージェントにルーティングします。

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

5 つの ID によって責任が分離されています。それぞれの役割を把握しておけば、デバッグにかかる時間を大幅に減らせます。
：

| ID | 目的 |
|---|---|
| **自分 (運用担当者)** | ホスティング構成を作成し、エージェントをデプロイします。実行中のエージェントでは使用されません。 |
| **ホスティング マネージド ID** | Foundry がこれを使って、クラスター内の Foundry コンポーネントをインストールおよび管理します。 |
| **ワークロード マネージド ID** | エージェント ワークロードがセッションのスナップショット ストレージにアクセスするために使用します。 |
| **AKS kubelet ID** | ノードが Azure Container Registry からエージェント イメージをプルするときに認証します。エージェント コンテナーが自身のイメージをプルするわけではありません。 |
| **エージェント インスタンス ID** | デプロイされたエージェント自体の ID です。 <strong>モデル</strong>. |

へのアクセスが必要です。エージェント セッションは、各セッションのホーム ディレクトリを
ストレージ アカウント **にアーカイブすることで一時停止および再開されます。このアカウントは**. 自分が所有します。Microsoft がその内容を管理しますが、内容は変更または削除される場合があります。
予告なく変更されることもあります。これはプラットフォームの状態として扱い、独自データの保存場所にはしないでください。

ネットワーク フロー、内部 TLS、証明書の取り扱いについては、完全な [アーキテクチャに関する記事](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
を参照してください。

---

## 3&#46; 構築前に制限を確認する

多くのホステッド エージェント機能は、どちらのホスティング オプションでも同じように動作しますが、すべてではありません。こうした違いを踏まえて計画してください。
これらの違いは、 (2026 年 12 月時点のプレビューの状況です。必ず
[機能の提供状況に関する記事](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**を再確認してください。:**

- **プレビューではサポートされない機能.** レッスン4の `azure.yaml` は `codeConfiguration`を使用します。AKS では
  代わりに **コンテナー イメージを** 用意する必要があります。そのため、このレッスンには独自のサンプルがあります。
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot および Teams への直接公開。
- セッションのコンピューティング コマンドと公開されたセッション ポート。
- Azure Policy によるガバナンス、送信トラフィック、起動時のメモリ スナップショット、プライベート スキル カタログ。
- 「 **Microsoft Copilot ハーネス**. 」はプロンプト エージェント用のランタイムです。 (詳しくは
  [レッスン5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  を参照してください。したがって、ここでは該当しません。

**利用可能だが、違いがある機能:**

- 同時セッション数は、 **ノード プールの容量**, によって決まり、プラットフォームの固定上限ではありません。
- ネットワークの送信トラフィック ポリシーは利用できますが、シークレットを使用したヘッダーには対応していません。
- Terraform は <strong>スタンドアロンの</strong> Terraform としては利用できますが、 `azd`.
- を介した利用には対応していません。サードパーティのレジストリ（JFrog、Harbor）は、 (ノードに) インストールする Kubernetes 認証情報プロバイダーを通じて
  利用できます。

**既知の問題:** 日本西部、ポーランド中部、スイス西部、英国西部、および米国中西部では、
Foundry からクラスターへのトラフィックに <strong>パブリック</strong> ネットワークが使用されます。カスタム仮想
ネットワークを使用している場合も同様です。

---

## 4&#46; ステップ1：クラスターを確認する

要件をほぼ満たしているクラスターでも、問題が起きると発覚が遅く、解決にも時間がかかります。プレビューには特定の設定が必要なため、
まず確認してください。このレッスンには [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)という小さなツールが含まれており、
の出力を読み取り、文書化された各要件について `az aks show` PASS **、**, **FAIL**
、または **WARN**.

| を報告します。 | 領域 |
|---|---|
| 要件 | クラスター **AKS Standard** (（Automatic ではない）、Kubernetes)1&#46;31 以降、マネージド ID **（サービス プリンシパルではない）**, ネットワーク (Azure CNI Overlay) |
| または Azure CNI Pod Subnet | <strong>と</strong> ネットワーク ポリシー **が有効であること。**, kubenet と Azure CNI Node Subnet は要件を満たしません。 **ID** OIDC 発行者 (と Workload Identity が有効であること。) |
| エージェント プール | **Azure Linux 上の専用の** User **プール。** ノードが少なくとも 1 つあり、ノード イメージが |
| 以降で、ラベルが | 状態 <strong>クラスター</strong> とエージェント プールの両方で **と報告されること。** リージョン **`KataVmIsolation`**, クラスターが Foundry アカウントと `AKSAzureLinux-V3katagen2-202608.14.0` 同じサブスクリプション内の同じリージョンにあること。 `agents.ai.azure.com/sandbox-node=true` |
| クラスターに対して実行する場合 | 読み取り専用です。呼び出すのは **だけです。** Azure に一切アクセスせず、保存済みの出力に対して実行することもできます。 `Succeeded` |
| いくつかの問題があるクラスターの例を以下に示します。 | これは合成データの例です。 <strong>要件違反がなければ終了コードは</strong> 、要件違反があれば |

、クラスターを読み取れない場合は (になります。そのため、パイプラインでも使用できます。サブスクリプション ID やリソース ID は出力されません。 `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

チェックに合格することは必要条件ですが、十分条件ではありません。

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

このツールでは、ネットワークや (ファイアウォールの規則、権限、クォータ、プレビューの有効化は確認しません。):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

互換性のあるクラスターがない場合は、公式サンプル リポジトリに、 `0` クラスターを作成するスクリプトが `1` 含まれています `2` （Azure CNI Overlay、OIDC、Workload Identity、
および Kata サンドボックス プール）。

> **を実行する前に一度.** 実行してプランを確認し、その後
> を実行してください。

結果に対してプリフライト チェックを実行します。
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
5&#46; ステップ2：ネットワークと権限を計画する `provision_aks` Foundry からクラスターに到達でき、エージェントから依存先に到達できる必要があります。 (ネットワークとファイアウォールの規則
を確認してから、)プロビジョニングしてください。特に重要となる点は次のとおりです。 `-Apply` インバウンド
Foundry はクラスター内のサービスに接続します。プライベート

---

## ネットワークでは、Foundry の委任サブネットからの TCP 443 を許可してください（

またはそれ以上のサイズのサブネットが
[内部ロード バランサーに](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**委任されている必要があります）。Foundry** アカウントでプライベート仮想ネットワーク インジェクションを使用していない場合や、以下の既知の問題があるリージョンでは、

- **Foundry は代わりに.** パブリック `foundry-router` ロード バランサーを使用します。東日本 2 およびスウェーデン中部では、
  サービス タグからの TCP 443 をその IP に許可してください。 (その手前に、TLS を終端するプロキシや Web アプリケーション ファイアウォールを `/27` 設置しないでください。
  アウトバウンド `Microsoft.App/environments`) AKS 拡張機能、Microsoft Container Registry、Microsoft Entra ID、
  独自のレジストリ、セッション スナップショット ストレージ、テレメトリ、Foundry エンドポイントへのアクセスを許可してください。 (AKS コントロール プレーン、Microsoft Container Registry、Entra のサインインに対して、),
  TLS 検査を適用しないでください。 **これらのエンドポイントをブロックすると、プロビジョニングや拡張機能の更新がタイムアウトすることがあります。** そのため、
  `AzureMachineLearning` 停止した (`AzureCloud` 状態は、ファイアウォールの問題であることがよくあります。)6&#46; ステップ3：エージェントとマニフェストを読む
  サンプルは意図的に小さくしてあります。
- **このレッスンの主題はエージェントではなく、.** ホスティングです。
  は、Microsoft Agent Framework を使用して
  提供される通常のエージェントで、レッスン4と同じものです。追加されているのは、
- **に応答するプロセスに関する情報、つまり**, ホスト名、Python バージョン、
  Kubernetes サービス変数が存在するかどうかを報告するツールが 1 つだけです。 `azd provision` 指示では、モデルに報告するよう求めています。

---

## 6&#46; ステップ3：エージェントとマニフェストを読む

サンプルは意図的に小さくしてあります。 <strong>ホスティング</strong> がレッスンの主題であり、エージェント自体が主題ではありません。

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** は、レッスン4と同様、
`ResponsesHostServer`で提供される通常の Microsoft Agent Framework エージェントです。唯一の追加要素は、
`describe_runtime`というツールです。このツールは、 (ホスト名と Python バージョン、
および Kubernetes サービス変数が存在するかどうかを報告します。)指示では、モデルに報告するよう求めています。
ツールが返す内容だけを扱うため、エージェントが決して <em>主張しない</em> 証拠なしにAKS上で実行すると

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** イメージをビルドします。ホステッドエージェントのイメージはリッスンし
ポート **8088** で応答する必要があります `/readiness`。Lesson 4のものと同様です。

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** ここでBYO AKSが登場します。重要なのは3つです。

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` を指定します `azd` どのクラスターをFoundryプロジェクトに接続するか
  これがないと、 `azd` によってその接続が作成されることはありません。 (Foundryリソースを
  Azure portalで作成し、 **Connected AKS cluster**, を選ぶと、ポータルが接続を作成するので、
  このブロックを削除します。)
- `docker` を使って `remoteBuild: true` をデプロイします <strong>コンテナー</strong>. はありません `codeConfiguration`,
  AKSではソースデプロイがサポートされていないためです。
- モデルのデプロイは `gpt-5.1`で、コースで標準としているものです。Microsoftの公式サンプルでは
  `gpt-oss-120b` を使用し、クライアントライブラリもそれ用に切り替えていますが、このサンプルでは同じものを使います
  `FoundryChatClient` コースの他の部分と同じ

> **注意.** FoundryアカウントとAKSクラスターは、 <strong>同じリージョン</strong> かつ同じ
> サブスクリプションにある必要があります。 `AZURE_LOCATION` をクラスターのリージョンに設定します。

---

## 7. ステップ4: プロビジョニングとデプロイ

から次のコマンドを実行します `lesson-8-hosted-agents-on-aks`。これらのコマンドは課金対象のリソースを作成します。
プレースホルダーを自分の値に置き換え、 <strong>決してコミットしないでください</strong>; `azd` 環境変数を
Gitで無視される `.azure/` フォルダーに保存します。

**実行シェルでプレビューを有効にする `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**環境を作成し、クラスターを指定する:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**Foundryをプロビジョニングする (アカウント、プロジェクト、モデル、AKS接続)を作成してから、エージェントをデプロイする:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSONに `instance_identity.principal_id`が含まれるまで続行します。これは **エージェントインスタンスの
ID** で、ステップ2で作成したものです。

**4. エージェントにモデルへのアクセス権を付与する.** この拡張機能はこのロールを割り当てません。
を使い、 <strong>エージェントインスタンスの</strong> プリンシパルを指定します。ホスティングIDやワークロードIDではありません。また、スコープはモデルデプロイをホストする
Foundryアカウントに設定します。

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. 準備状況を確認してエージェントと会話する:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

2つ目の回答には `ORCHID`が含まれているはずです。これはFoundryセッションが
会話を `azd ai agent doctor` 保持したことを示します。モデル呼び出しはテストしないため、invokeが実際のテストです。
ロールの割り当てが反映されるまで数分かかることがあります。最初の呼び出しで
認証エラーが発生した場合は、待ってから再試行してください。

---

## 8. ステップ5: 検証と運用

を使って <strong>読み取り専用の</strong> コマンドを実行し、Foundryがエージェントをどのように配置したかを確認します。これらの
リソースはFoundryが管理するため、確認だけにとどめ、変更しないでください。

3つのKubernetesツール (`az aks get-credentials`, `kubelogin` および `kubectl`) はすべて
同じ **kubeconfigファイルを使う必要があります。**. このレッスンでは専用ファイルを使用するため、コマンドによって
他のクラスターコンテキストが変更されることはありません。また、 `KUBECONFIG` を設定すると、すべてのツールがそのファイルを参照します。環境変数は
現在のシェルでのみ有効なので、これらのコマンドはすべて同じセッションで実行してください。

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

名前空間の一覧で、 `foundry-system` とプロジェクトの名前空間を探します。
`foundry-router` サービスにはロードバランサーIPアドレスが割り当てられている必要があり (ではなく `<pending>`) そのポッドは
状態である必要があります `Ready`。 `.azure/` フォルダーはGitで無視されるため、kubeconfigがコミットに含まれることはありません。

が出力したセッションIDを使って、Foundry経由でエージェント自身のログを確認します。 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKSでは、可観測性は2つの層に分かれます。Foundryは次を記録します。 <strong>サービス側の呼び出しトレース</strong> を、プロジェクトに接続された
Application Insightsリソースに記録します。 **ノード、** Kubernetes、ネットワーク、レジストリ、ストレージの健全性、および自分で実行するOpenTelemetryコレクターについては、
お客様が責任を負います。

<strong>トラブルシューティング</strong>

| 症状 | 確認事項 |
|---|---|
| `azd provision` または拡張機能のインストールがタイムアウトする | AKS拡張機能とMicrosoft Container Registryのエンドポイントに対する送信ルール |
| `azd provision` が権限エラーで失敗する | Owner、またはContributorとRole Based Access Control Administratorが必要です。いずれも持っていない場合は、管理者に [リソースを手動で準備してもらってください](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| 呼び出しがモデルの認可エラーで失敗する | ロールの割り当て先は <strong>エージェントインスタンスの</strong> プリンシパルで、スコープは <strong>モデルをホストするアカウントに設定されていますか</strong>; 反映されるまで待ってください |
| まだ `instance_identity.principal_id` ありません | デプロイが完了していません。待ってから再実行してください `azd ai agent show --output json` および `azd ai agent doctor` |
| Foundryからクラスターに接続できない | `foundry-router` にロードバランサーIPアドレスが割り当てられていること、受信ルールがそのIPアドレスに一致すること、リージョンが既知の問題の一覧に含まれていないことを確認します |
| でAKSの設定が認識されない `azd` | を `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` この **シェルで設定しており、** 拡張機能がBYO AKSに対応していることを確認します `microsoft.foundry` 公式サンプルによると、標準バンドルにはプレビュー機能がまだ含まれていない場合があります (別のクラスターが表示される、またはサインインを求められる) |
| `kubectl` がこのレッスンのファイルを参照しているか確認します | `KUBECONFIG` このシェルで <strong>を実行します</strong>. その後、 `kubectl config current-context`を実行し、 `kubelogin convert-kubeconfig -l azurecli` をもう一度実行してください |

詳しい診断については、公式の
[トラブルシューティングガイド](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
を参照してください。

プルリクエストの評価ゲート、スモークテスト、エージェントバージョンの段階的な昇格については、
[レッスン13: エージェントの/CI/CD](../lesson-13-agent-cicd/README.md).

プルリクエストの評価ゲート、スモークテスト、エージェントバージョンの段階的な昇格については、
[レッスン13: エージェントの/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. クリーンアップ

AKSノード、レジストリ、ストレージ、モデルデプロイには、削除するまで料金が発生し続けます。
作業が終わったら、たとえば次のように、組織で承認された手順に従ってください。
Foundryリソースを格納しているリソースグループを削除します。

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

このレッスン用に作成した場合は、AKSクラスターも別途削除し、ローカルの
kubeconfigも削除して、クラスターの認証情報が残らないようにします。自分が所有していないリソースは削除しないでください。

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## オフライン部分のテスト

リポジトリのルートから次を実行します。

```bash
python -m unittest -v tests.test_aks_hosting
```

テストでは、すべての事前確認要件と、各要件が失敗すること、 (Azure CLIと)ARM RESTのプロパティ名が正しいこと、レポートにリソースIDが出力されないこと、マニフェストの不変条件を確認します。
AKSへの接続、コンテナーのデプロイ、
(がないこと、エージェントが起動して応答すること `codeConfiguration`)を確認します。CIではマニフェストに対して
`/readiness` も実行します。 `azd ai agent doctor --local-only` ハンズオン演習

---

## 間違いを見つける

1. **テスト用クラスターで.** の出力を保存し、事前確認を実行します。 `az aks show` 失敗した各チェックを修正するか、既存のクラスターでは変更できない理由を説明してください。
   ホストを選ぶ
2. **次のケースについて、.** a (ハッカソンのデモ、) b (すべてのコンピューティングを) 自社のサブスクリプション内のKubernetesで行う必要がある銀行、そして
   c (Kubernetesの専門知識を持たないチームの場合に、) Foundry管理のホスティングと独自のAKSクラスターのどちらを選ぶかを決め、その理由を説明してください。
   マニフェストを読む
3. **で、エージェントの実行場所を決める行を見つけてください。.** それを削除すると、同じ `azure.yaml`はどうなりますか。
   IDを整理する `azure.yaml` 各ステップ
4. **イメージのプル、セッションのスナップショット、モデル呼び出し、Foundry拡張機能の.** インストール (を実行するIDを特定してください。
   Lesson 4のエージェントを変換する)Lesson 4の
5. **をどのように変更すれば、エージェントを.** AKSにデプロイできますか。また、Lesson 4のどの機能が使えなくなりますか。 `azure.yaml` リソース
   独自のAKSクラスター上でのホステッドエージェント

---

## プレビュー

- [クイックスタート: ホステッドエージェントをAKSにデプロイする (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [前提条件とAKSの要件 (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [アーキテクチャとリソース (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [機能の提供状況と制限事項 (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [BYO-AKSのネットワークとファイアウォールルールを構成する (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [独自のAKSクラスター上のホステッドエージェント用リソースを手動で準備する (独自のAKSクラスター上のホステッドエージェントのトラブルシューティング)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [公式サンプル: foundry-hosted-agents-on-your-aks](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Foundry Agent Serviceのホステッドエージェント](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Azure Kubernetes Serviceのドキュメント](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Azure Kubernetes Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [ドキュメント](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->