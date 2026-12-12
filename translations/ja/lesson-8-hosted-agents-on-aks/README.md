# レッスン8：独自のAKSクラスターでのホスト型エージェント (プレビュー)

レッスン [レッスン4](../lesson-4-agentdeployment/README.md) でホスト型エージェントをデプロイし、Microsoft
Foundryが実行しました。レッスン [レッスン5](../lesson-5-hosted-agents-production/README.md) では
ガバナンスの方法を学びました。多くのチームにとって、ここで終えるのが適切です。

組織によっては、さらに次の要件があります。 **エージェントのワークロードを、すでに運用している
Kubernetesの境界内で実行する**, 独自のネットワーク、ポリシー、監視、
容量計画を使用することです。Foundryの **独自のAKSクラスター上のホスト型エージェント** とも呼ばれる機能、
**Bring Your Own AKS (BYO AKS)**, は、このようなケース向けに設計されています。エージェントは、お客様が所有するAzure
Kubernetes Service (AKS) クラスター上で実行され、 **Foundry Agent Serviceは引き続き、エージェントを
デプロイ、バージョン管理、呼び出す場所となります**.

> **プレビュー.** 独自のAKSクラスター上のホスト型エージェントは <strong>パブリックプレビュー</strong>. です。
> [Microsoft Azureプレビューの補足使用条件](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> が適用されます。機能セットは変更される場合があり、Microsoftのサンプル自体も <em>本番環境向け</em> ではない
> テンプレートとして説明されています。また、
> プレビューが有効になっているサブスクリプションとリージョンが必要です。AKSノード、モデルのデプロイ、コンテナーレジストリ、ストレージ、テレメトリには、いずれも
> **Azureの料金が発生します**.

> **このリポジトリで検証済みの内容.** このレッスンの事前チェックツール、サンプルエージェント、
> マニフェスト、テストは、Azureアカウントを使わないオフラインCIチェックの対象です。
> コンテナーイメージはローカルでビルド済みです。 `/readiness` はHTTP 200を返し、Dockerのヘルス
> チェックにも合格しました。GitHubホステッドワークフローはまだ実行していません。
> プロビジョニング、デプロイ、クラスター検証の手順はMicrosoft Learnと
> 公式サンプルに従っていますが、このコースでは <strong>最初から最後まで実行していません</strong>: プレビューが有効な
> サブスクリプションと料金の発生するAKSノードが必要です。特に、 `gpt-5.1` を使用したデプロイは
> `FoundryChatClient` このコースで選択した方法です。公式サンプルでは `gpt-oss-120b`を使用します。機能を前提に計画する前に、
> [機能の提供状況に関する記事](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> で最新状況を確認してください。

## 学習目標

このレッスンを終えると、次のことができるようになります。

- エージェントを **独自のAKSクラスターでホストする** か、Foundryが管理するホスティングを利用するかを判断する。
- 次の項目を説明する。 <strong>誰が何を運用するのか</strong> (Foundry、お客様、Azureの間で) 、また、どの **ID** が関与するのか。
- 設計に影響するプレビューの <strong>制限事項</strong> を構築前に列挙する。
- **AKSクラスターが** 文書化された要件を満たすか、実行可能な事前チェックツールで確認する。
- Foundryプロジェクトをクラスターに接続し、 `azure.yaml` をデプロイする <strong>コンテナー</strong>
  ホスト型エージェントのマニフェストを読む。
- エージェントをデプロイ、呼び出し、監視し、自分で監視しなければならない部分を把握する。

---

## 前提条件

1. 完了済みの [レッスン4](../lesson-4-agentdeployment/README.md) (でホスト型エージェントとは何かを学び、)
   レッスン5 [を読んでいること。](../lesson-5-hosted-agents-production/README.md).
2. BYO AKSプレビューが有効な **Azureサブスクリプションとリージョン**. Foundryが
   サポートするIDとロール割り当てを作成できるようにするには、アカウントに <strong>所有者</strong>, または
   <strong>共同作成者</strong> に加えて、サブスクリプションの <strong>ロールベースのアクセス制御管理者</strong>, ロールが必要です。
   管理者がこれらを事前にプロビジョニングすることもできます。詳しくは、
   [リソースを手動で準備する](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global StandardデプロイとAKSエージェントノードプールの `gpt-5.1` クォータ。
4. ローカルツール：Azure CLI、 **Azure Developer CLI (`azd`) 1.27.1以降、**, Python 3.13、
   `kubectl` およびAzure。 `kubelogin`.
5. このプレビューで使用する拡張機能：

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

このレッスンのオフライン部分、 (つまり事前チェックツールとテストには、) コースの
リポジトリルートにある依存関係だけが必要です。 (`python -m pip install -r requirements.txt`).

---

## 1. 独自のAKSクラスターでエージェントをホストする理由

これは、 <strong>コンピューティングをどこで実行するか</strong>. を選ぶことだと考えてください。エージェントコード、Responsesプロトコル、
エージェントの呼び出し方は変わりません。基盤となるマシンの所有者だけが変わります。

| 選択肢 | 状況 |
|---|---|
| **Foundryが管理するホスティング** (レッスン4と5) | 運用作業を最小限にしたい場合。Microsoftがホスティングインフラストラクチャを運用します。これが既定の方法で、最も多くの機能を備えています。 |
| **独自のAKSクラスター** (このレッスン) | ポリシーによりワークロードを自社のKubernetes境界内で実行する必要がある場合、AKSのガバナンス、ネットワーク、監視、容量に関する慣行がすでに整っている場合、またはエージェントのコンピューティングに顧客管理のネットワーク、ID、ストレージ、レジストリが必要な場合。 |

責任は <strong>共有されます</strong>:

| Microsoftが管理するもの | お客様が管理するもの |
|---|---|
| Foundry Agent ServiceとそのAPI | AKSクラスター、ノードプール、Kubernetesのバージョン、ノードイメージ |
| クラスターにインストールされたFoundryコンポーネントのデプロイと更新 | 仮想ネットワーク、DNS、ルート、ファイアウォール、プライベートエンドポイント |
| エージェントのオーケストレーションと認証済みの呼び出しルーティング | マネージドID、ロール割り当て、ストレージ、Azure Container Registry |
| Foundryサービスの正常性 | エージェントコード、コンテナーイメージ、クラスター容量、お客様独自の監視 |

> **重要なポイント:** BYO AKSでは <strong>運用</strong> がお客様の責任になります。チーム内にノード
> イメージのパッチ適用やノードプールのサイズ調整を担いたい人がいない場合は、Foundryが管理するホスティングを利用してください。

---

## 2. 仕組み

Foundryは引き続き <strong>サービスのエントリーポイント</strong>. です。エージェントは、
クラスター内の専用サンドボックス化ノードプールでKubernetesワークロードとして実行されます。Foundryがインストールするコンポーネント（ (AKS拡張機能）が)
エージェントのデプロイをKubernetesリソースに変換し、リクエストをエージェントにルーティングします。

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

5つのIDで責任を分離しています。それぞれの役割を把握しておくと、
デバッグにかかる時間を大幅に減らせます。

| ID | 用途 |
|---|---|
| **お客様 (運用担当者)** | ホスティング構成を作成し、エージェントをデプロイします。実行中のエージェントでは使用されません。 |
| **ホスティング用マネージドID** | Foundryがクラスター内のFoundryコンポーネントのインストールと管理に使用します。 |
| **ワークロード用マネージドID** | エージェントのワークロードがセッションのスナップショットストレージにアクセスするために使用します。 |
| **AKS kubelet ID** | ノードがAzure Container Registryからエージェントイメージをプルする際の認証に使用します。エージェントコンテナーが自分でイメージをプルするわけではありません。 |
| **エージェントインスタンスID** | デプロイされたエージェント自体のIDです。お客様の <strong>モデル</strong>. |

エージェントセッションは、各セッションのホームディレクトリを
ストレージアカウント **にアーカイブすることで、中断および再開されます。ストレージアカウントはお客様が所有します。**. Microsoftがその内容を管理しますが、予告なく変更または削除される場合があります。
独自のデータを置く場所ではなく、プラットフォームの状態を保存する場所として扱ってください。

ネットワークフロー、内部TLS、証明書の処理については、 [アーキテクチャに関する記事全文](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
をお読みください。

---

## 3. 構築前に制限事項を確認する

ホスト型エージェントの機能の多くは、どちらのホスティング方法でも同じように動作しますが、すべてではありません。こうした違いを考慮して
計画してください (2026年12月時点の状況です。必ず
[機能の提供状況に関する記事](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**プレビューでサポートされない機能：:**

- **ソースコードからのデプロイ。.** レッスン4の `azure.yaml` は `codeConfiguration`を使用します。AKSでは
  代わりに <strong>コンテナーイメージ</strong> を用意する必要があるため、このレッスンでは独自の
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 CopilotおよびTeamsへの直接公開。
- セッションのコンピューティングコマンドと公開されたセッションポート。
- エグレスに対するAzure Policyのガバナンス、起動時のメモリスナップショット、プライベートスキルカタログ。
- 「 **Microsoft Copilotハーネス**. はプロンプトエージェント向けのランタイムです。 (詳しくは
  [レッスン5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  をご覧ください。そのため、ここでは対象になりません。

**利用可能な機能と相違点：:**

- 同時セッション数は <strong>ノードプールの容量</strong>, によって決まり、プラットフォームの固定上限ではありません。
- ネットワークのエグレスポリシーは利用できますが、シークレットを使用したヘッダーには対応していません。
- Terraformは <strong>スタンドアロンの</strong> Terraformとしては動作しますが、 `azd`.
- サードパーティレジストリ（ (JFrog、Harbor) ）は、
  ノードにインストールするKubernetes資格情報プロバイダーを通じて利用できます。

**既知の問題：:** Japan West、Poland Central、Switzerland West、UK West、West Central USでは、
Foundryからクラスターへのトラフィックに <strong>パブリック</strong> ネットワークが使用されます。カスタム仮想
ネットワークを使用している場合も同様です。

---

## 4. ステップ1：クラスターを確認する

要件をほぼ満たすだけのクラスターでは、問題の発見が遅れ、解決にも時間がかかります。このプレビューには特定の設定が必要なため、
まず確認してください。このレッスンには、 [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)が含まれています。
の出力を読み取り、文書化された各要件を `az aks show` として報告する小さなツールです。 <strong>合格</strong>, <strong>不合格</strong>
、または <strong>警告</strong>.

| 領域 | 要件 |
|---|---|
| クラスター | AKS **Standard** (であること（Automaticではない）)。Kubernetesは **1.31以降**, マネージドIDを使用 (すること（サービスプリンシパルではない）) |
| ネットワーク | **Azure CNI Overlay** または **Azure CNI Pod Subnet**, を使用し、 <strong>ネットワークポリシーが</strong> 有効であること (。kubenetとAzure CNI Node Subnetは不可) |
| ID | **OIDC発行者** および **Workload Identityが** 有効であること |
| エージェントプール | 専用の **User** プールを **Azure Linux** 上で使用し、 **`KataVmIsolation`**, ノードを1つ以上配置すること。ノードイメージは `AKSAzureLinux-V3katagen2-202608.14.0` 以降とし、ラベルを設定すること `agents.ai.azure.com/sandbox-node=true` |
| 状態 | クラスターと <strong>エージェントプールの両方が</strong> を報告すること `Succeeded` |
| リージョン | クラスターがFoundryアカウントと <strong>同じリージョン</strong> かつ同じサブスクリプションにあること |

クラスターに対して実行します（ (読み取り専用で、 `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Azureへのアクセスなしで保存済みの出力に対して実行することもできます。

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

いくつかの誤りがあるクラスターの出力例を示します（ (合成データの例です）。):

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

失敗項目がない場合の終了コードは `0` 、要件違反がある場合は `1` 、クラスターを `2` 読み取れない場合は
となるため、パイプラインでも使用できます。サブスクリプションIDやリソースIDが出力されることはありません。

> **チェックに合格しても、必要条件を満たしたことにはなりません。.** このツールでは、ネットワークや
> ファイアウォールのルール、アクセス許可、クォータ、プレビューの有効化状況は確認しません。

互換性のあるクラスターがありませんか？公式サンプルリポジトリの
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
には、 `provision_aks` クラスターを作成するスクリプト (（Azure CNI Overlay、OIDC、Workload Identity
、Kataサンドボックスプール）が含まれています。)を使わずに一度実行して `-Apply` 最初に計画を確認してから実行し、
作成されたクラスターに対して事前チェックを実行してください。

---

## 5. ステップ2：ネットワークとアクセス許可を計画する

Foundryからクラスターに接続でき、エージェントから依存先に接続できる必要があります。次の
[ネットワークとファイアウォールのルール](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
<strong>を</strong> プロビジョニング前に確認してください。特に重要な点は次のとおりです。

- **インバウンド.** Foundryからクラスター内の `foundry-router` サービスに接続します。プライベート
  ネットワークの場合は、Foundryの委任サブネットからのTCP 443を許可してください。 (/ `/27` 以上のサブネットを
  内部ロードバランサーに `Microsoft.App/environments`) 委任します。Foundry
  アカウントでプライベート仮想ネットワークの挿入を使用していない場合、 (および以下の既知の問題があるリージョンでは、),
  Foundryは代わりに <strong>パブリック</strong> ロードバランサーを使用します。次の送信元からそのIPへのTCP 443を許可してください。
  `AzureMachineLearning` サービス タグ (`AzureCloud` （East US 2およびSweden Central）)。また、その前段に
  TLSを終端するプロキシやWebアプリケーションファイアウォールを配置しないでください。
- **アウトバウンド.** AKS拡張機能、Microsoft Container Registry、Microsoft Entra ID、
  お客様のレジストリ、セッションスナップショットストレージ、テレメトリ、Foundryエンドポイントへの通信を許可してください。次の対象には
  TLS検査を適用しないでください：AKSコントロールプレーン、Microsoft Container Registry、Entraサインイン。
- **これらのエンドポイントをブロックすると、プロビジョニングや拡張機能の更新がタイムアウトすることがあります。**, そのため、
  停止した `azd provision` 状態は、多くの場合ファイアウォールの問題です。

---

## 6. ステップ3：エージェントとマニフェストを読む

サンプルは、 <strong>ホスティング</strong> がレッスンの主題であり、エージェント自体ではないことが分かるよう、意図的に小さくしています。

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** は、レッスン4と同じく、通常のMicrosoft Agent Frameworkエージェントを
`ResponsesHostServer`でホストします。追加されているのは1つのツール、
`describe_runtime`だけです。このツールは、 (ホスト名、Pythonのバージョン
、Kubernetesのサービス変数が存在するかどうかなど、)応答を返すプロセスに関する情報を報告するようモデルに指示します。
ツールが返した内容だけを扱うため、エージェントが <em>と主張して</em> 証拠なしに AKS 上で実行されることはありません。

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** イメージをビルドします。ホストエージェントのイメージは
ポート **8088** で応答する必要があります。Lesson 4 のイメージと同様です。 `/readiness`でリッスンし、

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** が BYO AKS を設定する場所です。重要なのは次の 3 点です。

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

- `agentHosting.clusterResourceId` は `azd` Foundry プロジェクトを接続するクラスターを指定します。
  これがないと、 `azd` その接続は作成されません。 (Foundry リソースを
  Azure portal で作成し、 **Connected AKS cluster**, を選択すると、ポータルが接続を作成するので、このブロックを
  削除します。)
- `docker` は `remoteBuild: true` をデプロイします。 <strong>コンテナー</strong>. はありません。 `codeConfiguration`,
  AKS ではソースからのデプロイがサポートされていないためです。
- モデルのデプロイは `gpt-5.1`で、コースの標準です。Microsoft の公式サンプルでは
  `gpt-oss-120b` を使用し、クライアントライブラリを切り替えています。このサンプルでは、コースの他の部分と同じ
  `FoundryChatClient` を使用しています。

> **注.** Foundry アカウントと AKS クラスターは <strong>同じリージョン</strong> かつ同じ
> サブスクリプションに属している必要があります。 `AZURE_LOCATION` にはクラスターのリージョンを設定します。

---

## 7. ステップ 4：プロビジョニングとデプロイ

次のコマンドは `lesson-8-hosted-agents-on-aks`から実行します。課金対象のリソースが作成されます。
プレースホルダーを独自の値に置き換え、 <strong>決してコミットしないでください</strong>; `azd` 環境変数は
Git の追跡対象外の `.azure/` フォルダーに保存します。

**1. 次のコマンドを実行するシェルでプレビューを有効にする `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. 環境を作成し、クラスターを指定する:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry をプロビジョニングする (アカウント、プロジェクト、モデル、AKS 接続)を作成してから、エージェントをデプロイする:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON に `instance_identity.principal_id`が含まれていることを確認してから続行します。これは **エージェントインスタンスの
ID** であり、ステップ 2 で作成したものです。

**4. エージェントにモデルへのアクセス権を付与する.** この拡張機能は、このロールを自動で割り当てません。
次を使用します。 <strong>エージェントインスタンスの</strong> ホスティング ID やワークロード ID ではなくプリンシパルを指定し、スコープをモデルデプロイをホストする
Foundry アカウントに設定します。

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. 準備状況を確認し、エージェントと会話する:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

2 つ目の応答には `ORCHID`が含まれているはずです。これは Foundry セッションが
会話を維持したことを示します。 `azd ai agent doctor` ではモデル呼び出しをテストしないため、実際に呼び出してテストします。
ロールの割り当てが反映されるまで数分かかることがあります。最初の呼び出しで
認可エラーが発生した場合は、待ってから再試行してください。

---

## 8. ステップ 5：確認と運用

次の <strong>読み取り専用</strong> コマンドを使って、Foundry がエージェントをどのように配置したか確認します。これらの
リソースは Foundry が管理するため、確認するだけにして変更しないでください。

3 つの Kubernetes ツールは (`az aks get-credentials`, `kubelogin` と `kubectl`) すべて同じ
を使用する必要があります。 **kubeconfig ファイル**. このレッスンでは、コマンドによって他のクラスターコンテキストが変更されないように専用ファイルを使い、
を設定します。 `KUBECONFIG` これにより、すべてのツールがこのファイルを見つけられます。環境変数は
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
`foundry-router` サービスにはロードバランサー IP が割り当てられ、 (ではなく、 `<pending>`) その Pod は
である必要があります。 `Ready`フォルダーは Git の追跡対象外なので、kubeconfig がコミットに含まれることはありません。 `.azure/` のフォルダーは Git の追跡対象外なので、kubeconfig がコミットに含まれることはありません。

で出力されたセッション ID を使って、Foundry 経由でエージェント自身のログを読み取ります。 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS では、可観測性は 2 つのレイヤーに分かれます。Foundry は <strong>サービス側の呼び出しトレースを</strong> プロジェクトに接続された
Application Insights リソースに記録します。 **一方、** ノード、
Kubernetes、ネットワーク、レジストリ、ストレージの健全性と、実行する OpenTelemetry コレクターについては、自分で管理する必要があります。

<strong>トラブルシューティング</strong>

| 症状 | 確認事項 |
|---|---|
| `azd provision` または拡張機能のインストールがタイムアウトする | AKS 拡張機能および Microsoft Container Registry エンドポイントへの送信ルール |
| `azd provision` 権限エラーで失敗する | Owner、または Contributor と Role Based Access Control Administrator が必要です。それ以外の場合は、管理者に [リソースを手動で準備してもらってください](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| モデルの認可エラーで呼び出しに失敗する | ロールは <strong>エージェントインスタンスの</strong> プリンシパルに割り当てられ、 <strong>モデルをホストするアカウントをスコープとして指定する</strong>; 反映されるまで待つ |
| まだ `instance_identity.principal_id` ありません | デプロイが完了していません。待ってから再実行してください。 `azd ai agent show --output json` と `azd ai agent doctor` |
| Foundry からクラスターに接続できない | `foundry-router` にロードバランサー IP が割り当てられていること、受信ルールがその IP に一致すること、リージョンが既知の問題の一覧にないことを確認する |
| AKS 設定が `azd` | に認識されない `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` を <strong>その</strong> シェルで設定し、 `microsoft.foundry` 拡張機能が BYO AKS をサポートしていることを確認してください。 (公式サンプルでは、標準バンドルにプレビュー機能がまだ含まれていない場合があると記載されています) |
| `kubectl` に誤ったクラスターが表示される、またはサインインを求められる | `KUBECONFIG` がこのレッスンのファイルを参照していることを確認する <strong>このシェルで</strong>. を実行してから、 `kubectl config current-context`を実行し、 `kubelogin convert-kubeconfig -l azurecli` もう一度実行してください |

詳しい診断については、公式の
[トラブルシューティング ガイド](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
を参照してください。

プルリクエストの評価ゲート、スモークテスト、エージェントのバージョンの段階的な昇格については、次を参照してください。
[レッスン 13：エージェントの CI/CD](../lesson-13-agent-cicd/README.md).

プルリクエストの評価ゲート、スモークテスト、エージェントのバージョンの段階的な昇格については、次を参照してください。
[レッスン 13：エージェントの CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. クリーンアップ

AKS ノード、レジストリ、ストレージ、モデルのデプロイには、削除するまで費用がかかり続けます。
作業が終わったら、たとえば Foundry リソースを格納するリソース グループを削除するなど、
組織で承認された手順に従ってください。

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

このレッスン用に AKS クラスターを作成した場合は、クラスターも別途削除し、ローカルの
kubeconfig も削除して、クラスターの認証情報が残らないようにしてください。自分が所有していないリソースは削除しないでください。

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

テストでは、すべての事前チェック要件と、各要件が失敗することを (確認するほか、)Azure CLI と
ARM REST のプロパティ名、レポートにリソース ID が出力されないこと、マニフェストの不変条件を確認します。
(AKS に接続し、コンテナーをデプロイし、 `codeConfiguration`)を使わずにエージェントが起動して応答することも確認します。
`/readiness` プロセス内で実行します。CI では、 `azd ai agent doctor --local-only` マニフェストに対しても実行します。

---

## 実践演習

1. **間違いを見つける.** の出力をテスト用クラスターに保存し、事前チェックを実行します。 `az aks show` の出力を保存して
   失敗したチェックをそれぞれ修正するか、既存のクラスターでは変更できない理由を説明してください。
2. **ホストを選ぶ.** 次のケースについて、 (a：) ハッカソンのデモ、 (b：) すべてのコンピューティングを
   自社のサブスクリプション内の Kubernetes で実行するポリシーがある銀行、 (c：) Kubernetes の専門知識がないチームの場合、
   Foundry 管理のホスティングと独自の AKS クラスターのどちらを選ぶか決め、理由を説明してください。
3. **マニフェストを読む.** では、 `azure.yaml`エージェントの実行場所を決める行を見つけてください。
   同じ `azure.yaml` を削除するとどうなりますか？
4. **ID を整理する.** 各手順について、 (イメージのプル、セッションのスナップショット、モデル呼び出し、Foundry 拡張機能の
   インストール、)それぞれを実行する ID を挙げてください。
5. **Lesson 4 のエージェントを変換する.** Lesson 4 の `azure.yaml` を変更して
   エージェントを AKS にデプロイするには何が必要ですか。また、Lesson 4 のどの機能が使えなくなりますか？

---

## リソース

- [独自の AKS クラスター上のホストエージェント (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [クイックスタート：ホストエージェントを AKS にデプロイする (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [前提条件と AKS の要件 (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [アーキテクチャとリソース (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [機能の利用可否と制限事項 (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS のネットワークとファイアウォールのルールを構成する (プレビュー)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [AKS クラスター上のホストエージェント用リソースを手動で準備する](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [独自の AKS クラスター上のホストエージェントのトラブルシューティング](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [公式サンプル：foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service のホストエージェント](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service のドキュメント](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->