# レッスン4：Microsoft Foundry Hosted Agents + ChatKit によるエージェントのデプロイ

このレッスンでは、ツールを使用するエージェントを Microsoft Foundry にホスト型エージェントとしてデプロイし、それと対話するための ChatKit ベースのフロントエンドを作成する方法を説明します。

## アーキテクチャ

ホスト型エージェントは **単一の `DevOnboardingAgent`** (上で実行される `gpt-5.1`) エージェントで、次の2つのホスト型ツールを使って開発者のオンボーディングに関する質問に回答します。 **File Search** 従業員ディレクトリのベクトルストアを検索するツールと、 **Microsoft Learn MCP** ツールです。ChatKit の React フロントエンドは FastAPI バックエンドと通信し、バックエンドは Foundry の **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## 前提条件

1. **Microsoft Foundry プロジェクト** ホスト型エージェントと使用するツールに対応したリージョンにあること
   (このコースでは North Central US を例にしています。 [現在の提供状況](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** 認証済み (`az login`)
3. **Azure Developer CLI** (`azd`) Microsoft Foundry 拡張機能を使った、推奨されるデプロイ方法
4. **Python 3.13** ホスト型ランタイム用 (ChatKit は Python 3.12 もサポートしています)および **Node.js 22.12+** Vite 用
5. 同じプロジェクト内にある `gpt-5.1` デプロイと従業員ディレクトリのベクトルストア <strong>が必要です</strong>. 必要に応じて [コースのベクトルストア設定スクリプト](../../../setup_vector_store.py) を使用してください。
6. エージェントのデプロイには **Foundry Project Manager** ロールと、エージェントの ID に適切なモデルおよびツールへのアクセス権が必要です。 [ホスト型エージェントの権限](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## クイックスタート

> **ホスト型エージェントを使う理由?** プロンプトエージェントでは、Foundry がモデル、指示、
> およびサポート対象のツールの構成を実行します。ホスト型エージェントでは、独自のコードとフレームワークを実行します。
> このコースでは、Microsoft Agent Framework のオーケストレーション、依存関係、将来の
> ハンドオフを自分で管理しながら、ホスティングは Foundry に任せます。
> 以下のデプロイでは、レッスン2～3の完全なマルチエージェント
> ワークフローではなく、ツールを使用する単一のオンボーディングエージェントを起動します。
> 独自のシナリオでランタイムを選ぶ前に、 [レッスン1のエージェントの種類の選択](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> をもう一度確認してください。

### 1. 環境変数を設定する

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. ホスト型エージェントをデプロイする

**オプションA：ソースをデプロイする方法（ `azd` (推奨。Docker やレジストリは不要).** まず
`lesson-4-agentdeployment`から始めます。マニフェストでは既存のプロジェクトとモデルを使用します。このサンプルを実行するためだけに
新しいプロジェクトを用意しないでください。 `azd` 1.40.2 と `azure.ai.agents` 1.3.1
拡張機能を使用する場合、非対話型の Python スキャフォールドでは、コードデプロイがデフォルトになります。このテンプレートでは
すでにコードデプロイが選択されています。 `codeConfiguration` では Python 3.13 を指定し、 `main.py`. `azd deploy` リモートビルド用に
ソースをアップロードします。これは隣接する Dockerfile を <strong>ビルド</strong> しません。サービスの
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 設定では仮想環境、 `.env` ファイル、
その他のローカル成果物がアップロードから除外されます。デプロイと呼び出しには料金が発生する場合があります。

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

のために新しいターゲットディレクトリを使用してください。 `init`以降の `azd` コマンドを実行し、エージェントを変更する際は、その
初期化済みコピーを使用します。プロジェクトの **リソース ID** には、 `--project-id`の HTTPS API エンドポイントではなく、その値を使用してください。
デプロイでは `azd` 環境を読み込みます。 <strong>レッスンで設定するのは</strong> 環境では `.env`ありません。Foundry が `FOUNDRY_PROJECT_ENDPOINT`;
を注入し、マニフェストにはモデルとベクトルストアの値が指定されています。使用しているバージョンが
**active**, と表示されるまで待ってから、レッスンの `HOSTED_AGENT_NAME` に `.env` デプロイしたエージェントの <strong>名前</strong>
を `show`から設定します。他の人のエージェント名を再利用すると、そのエージェントの別バージョンが作成されます。
エンドポイント、セッションファイル、ログを確認するには、 [デプロイ済みホスト型
エージェントの運用](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
また、 [Agent Framework によるホスティング](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**オプションB：独自の Linux コンテナーを登録する.** 既存のレジストリを使用します。イメージをプッシュする権限が必要です。
また、Foundry プロジェクトのマネージド ID には **AcrPull** (または **Container Registry Repository
Reader** ロールが、ABAC 対応レジストリ上で必要です)。詳しくは [コンテナーの要件と権限](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
レッスンの `IMAGE_URI` に `.env` レジストリのログインサーバー、リポジトリ、一意のタグを設定します。
から、 `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry は登録された各バージョンを自動的にプロビジョニングします。オプションの [レジストリ用 Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
は ACR とリソースグループを作成するだけで、Foundry の設定やレジストリロールの割り当ては行いません。

### 3. ChatKit バックエンドを起動する

リポジトリのルートで <strong>新しいターミナルを開きます</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

サーバーは `../.env`を読み込みます。 `http://127.0.0.1:8001/health` にアクセスしてローカルの準備状況を確認します
Foundry を呼び出さずに確認できます。メッセージを送信すると、開発者 ID と指定したエージェントのデフォルトリリースが使用されます。
ChatKit は独自のローカル SQLite 会話履歴を保持し、各ターンで直近のメッセージを送信します。
。

### 4. ChatKit フロントエンドを起動する

別の <strong>新しいターミナルをリポジトリのルートで開きます</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

を開きます。 `http://localhost:3000`Vite は `/chatkit` にプロキシします `127.0.0.1:8001`。
バックエンドのポートを変更する場合は、Vite の起動時に `BACKEND_URL` を設定してください。両サーバーは <strong>単一ユーザー向けのローカルデモです</strong>.
プロキシやバックエンドを他のユーザーに公開しないでください。本番環境では、認証、ユーザーごとの
ストアコンテキスト、同一オリジンの `/chatkit` ルート、およびフロントエンドのビルド時に登録された公開用 `VITE_CHATKIT_API_DOMAIN_KEY`
が必要です。また、ブラウザーから OpenAI ChatKit CDN にアクセスできる必要があります。

### 5. アプリケーションをテストする

ブラウザーで `http://localhost:3000` を開き、次の質問を試してください。

**従業員の検索:**
- 「ここに来たばかりです! Microsoft で働いたことのある人はいますか？」
- 「Azure Functions の経験がある人はいますか？」

**学習リソース:**
- 「Kubernetes の学習パスを作成してください」
- 「クラウドアーキテクチャ向けに、どの認定資格を取得すべきですか？」

**コーディングの支援:**
- 「CosmosDB に接続する Python コードの作成を手伝ってください」
- 「Azure Function の作成方法を教えてください」

**2つのツールにまたがる質問:**
- 「クラウドエンジニアとして働き始めます。誰とつながり、何を学ぶべきですか？」

## プロジェクト構成

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## エージェントとそのツール

ホスト型エージェントは <strong>単一のエージェント</strong> (`DevOnboardingAgent`で、 `hosted-agent/main.py`) に定義されており、3つのオンボーディング領域に対応します。個別のサブエージェントをオーケストレーションする代わりに、各機能をツールとして公開するか、 (モデルに直接処理させます):

| 機能 | 処理方法 | ツール |
|-----------|------------------|------|
| <strong>従業員の検索とつながり</strong> | 従業員ディレクトリのベクトルストアに対する Foundry ホスト型 File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| <strong>学習とトレーニング</strong> | Microsoft Learn MCP サーバー (ホスト型 MCP ツール) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>コーディング支援</strong> | 次によって処理されます： `gpt-5.1` モデルが直接処理 — 外部ツールなし | — |

エージェントは `Agent(client=client, ...)` で作成され、ポート8088で
`ResponsesHostServer(agent).run()`を使用して提供されます。ホストアダプターが Responses の履歴を処理するため、内部モデル
クライアント側で重複した会話履歴を保存することはありません。

> **設計上の注意.** このレッスンの初期ドラフトでは、 `HandoffBuilder` マルチエージェントのワークフロー、 (つまりトリアージから専門エージェントへの引き継ぎを使用していました)。公開版のエージェントは、ツールを使用する単一のエージェントです。オンボーディング形式の質疑応答では、より簡単にデプロイでき、動作も把握しやすくなります。マルチエージェントのオーケストレーションとハンドオフの例については、レッスン2とレッスン3を参照してください。

## ホスト型エージェントのスモークテスト (CI ゲート)

ホスト型エージェントのデプロイが「成功」したというだけでは、コントロールプレーンが
定義を受け付けたことしか確認できず、エージェントが実際に回答することを <strong>証明</strong> できません。依存関係の不足、
モデルルーティングの誤り、または接続の期限切れによって、成功表示でも応答しないエージェントになることがあります。

このレッスンには軽量な <strong>スモークテスト</strong> が含まれています。これは、デプロイ後に素早く低コストで実施できる
ゲートです。 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action を使い、プロンプトをエージェントの Foundry **Responses** エンドポイントに POST して
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
返されたテキストを検証します。デプロイの不具合、認証の後退、
システムプロンプトの逸脱、スレッド処理の破損を数秒で検出できます。

> スモークテストは、 **レッスン3の完全な評価の** 代わりにはなりません
> [。両者は補完関係にあります。スモークテストでは、](../lesson-3-agent-evals/README.md) 次のことを
> 確認します。 *"エージェントに到達できるか、応答するか、基本的なプロンプトの期待に従うか?"*;
> 評価では、 *"応答の質はどの程度か?"*. デプロイのたびに低コストのゲートを実行してください。

### テスト対象

テストカタログは [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
にあり、エージェントの3つの領域に加えて、プロンプトへの準拠と複数ターンのスレッド処理を検証します。

| テスト | 検証内容 |
|------|------------------|
| `reachability` | エージェントが空でない、対象範囲内のテキストを返す |
| `employee-search` | File Search 領域が正常な `200` (応答を返す（データに依存する）) |
| `learning-path` | 学習領域がトピックに言及し、学習パス形式の回答を生成する |
| `coding-assistance` | コーディング領域がコード形式の Python 回答を返す |
| `prompt-adherence-offtopic` | 回答に特定のケーキレシピ用語が含まれないこと（品質評価ではなく代替的な確認） |
| `threading-turn-1/2` | 会話状態が `previous_response_id` |

### を通じてターン間で保持される

CI での実行 [Foundry コース検証ワークフロー](../../../.github/workflows/smoke-test-hosted-agent.yml)
は、Azure アカウントなしで Python の動作、フロントエンドのビルド、デプロイ用パッケージ、ドキュメントを検証します。
詳しくは [サンプルの検証](../README.md#validate-the-samples) を参照して、ローカルコマンドを確認してください。
Azure に接続するスモークテストは別です。Actions で **Foundry course validation → Run workflow
を選び、** で `main`を選択して、 `hosted` 既存のエージェントを指定します。課金対象のプロンプトを送信しますが、
リソースはデプロイしません。

スモークテストジョブ用に、リポジトリの次の <strong>変数</strong> と <strong>シークレット</strong> を設定します。

| 種類 | 名前 | 値 |
|------|------|-------|
| 変数 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 変数 | `HOSTED_AGENT_NAME` | デプロイ済みエージェント名 (例： `dev-onboarding` — デプロイ名と一致させる必要があります) |
| シークレット | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC フェデレーション ID（ `azure/login` |

ランナー ID には、 **Foundry User** ロールを **Foundry プロジェクトのスコープで** 付与する必要があります
このサンプルの Responses および会話操作に必要です。このロールは以前、 **Azure AI User**;
と呼ばれていましたが、ロール ID は変更されていません。名称変更の移行期間中はロール ID を使用してください。

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ローカルでの実行

プッシュする前に、同じカタログを実行できます。データプレーン用のトークンを
`https://ai.azure.com/` スコープで取得し、ランナーにデプロイ先を指定します。

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

終了コード： `0` すべて成功、 `1` アサーション失敗、 `2` ランナーエラー (不正なカタログ / トークン).

## 検証内容

2026年12月10日に、使い捨ての Microsoft Foundry プロジェクトと `gpt-5.1` デプロイを使用して確認しました。

| 手順 | 結果 |
|------|--------|
| `setup_vector_store.py` インデックス作成を待機した後、エージェントが従業員ディレクトリに関する質問に回答 | ライブ実行 |
| ホスト型エージェントをローカルで実行：根拠のあるディレクトリ回答とコーディング回答 | ライブ実行 |
| オプションAのソースデプロイ。 `show`, `doctor`1つのセッション内で2回呼び出し、最初のターンを想起 | 以前のビルドの `azure.ai.agents` 拡張機能 (beta.22) を使用したライブ実行と、 `azd` 1.40.2 を使用した再実行 `azure.ai.agents` 1.3.1 |
| のスモークケース `hosted-agent/tests/smoke-tests.json` デプロイ済みエージェントに対して | 最初の実行では、エージェントが範囲外の要求に回答したため、7件中6件が成功しました。 `main.py` のスコープ指示を厳格化したところ、再実行では両方のツールチェーンで7件中7件が成功しました |
| デプロイ済みエージェントに対する ChatKit バックエンド：応答のストリーミング、再起動後の会話再生 | 以前の拡張機能ビルドのみでライブ実行。フロントエンドはビルドしましたが、ブラウザーでの操作は行っていません |
| `azd ai agent delete --force` | ライブ実行後、エージェントとそのバージョンを削除しました |
| オフラインテスト (`hosted-agent` 2, `chatkit-server` 4)、コンテナービルドと `/readiness` プローブ | テストとコンテナービルドはローカルで成功します。 `/readiness` HTTP 200 を返し、Docker のヘルスチェックも成功します。これらはプルリクエストの CI チェックとして構成されています。書き換えたワークフローは、まだ GitHub 上で実行されていません |

**未実行:** オプション B (`deploy.py` 独自のレジストリにプッシュしてイメージを登録する)、その
手動の GitHub Actions スモークジョブ、および GitHub ホスト型 CI コンテナービルド。

## トラブルシューティング

### エージェントが応答しない
- ホスト型エージェントが Microsoft Foundry にデプロイされ、実行中であることを確認します
- 確認してください： `HOSTED_AGENT_NAME` がデプロイに一致し、リリースバージョンが <strong>有効</strong>

### ベクトルストアのエラー
- 次を確認してください： `VECTOR_STORE_ID` が正しく設定されていることを確認します
- ベクトルストアに従業員データが含まれていることを確認します

### 認証エラー
- 実行して `az login` 資格情報を更新します
- Microsoft Foundry プロジェクトへのアクセス権があることを確認します

## リソース

- [Microsoft Foundry ホスト型エージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit のセルフホスト型サンプル](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions で Microsoft Foundry エージェントをスモークテストする (ブログ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service の概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service のプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot ハーネスをプロンプトエージェントで使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ハーネスの発表とホスト型エージェントの回復性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio の Microsoft Copilot ハーネスを利用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot 向けの宣言型エージェントとカスタムエンジンエージェントを比較する](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service と Microsoft Agent Framework の統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry のロールベースのアクセス制御](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 次のステップ

専用の <strong>テストエージェント</strong>, 実行し `azd ai agent show --output json` 初期化済みのコピーで
実行する前に名前を確認してください `azd ai agent delete --force`。これにより削除されます <strong>すべてのバージョン</strong>
エージェントのセッションも終了します。テスト会話、従業員ディレクトリの
ベクトルストア <strong>および別途アップロードしたソースファイルは</strong> この演習用に作成した場合に限り削除してください。
作成した画像も削除してください。専用のラボ
リソースグループは、共有プロジェクト、モデル、データが含まれていないことを確認してから削除してください。停止し、
ローカルサーバーを停止して削除 `chatkit-server/chatkit_onboarding.db` そのトランスクリプトが不要になった場合は。

エージェントは Microsoft 管理のインフラストラクチャ上で実行されます。エンタープライズ向けの本番環境に移行するには —
データの保存場所を制御すること (データ主権、プライベートネットワーク、独自の Azure
Cosmos DB / Storage / AI Search) およびツールを管理することについては、次に進んでください
**[レッスン 5: 本番環境のホスト型エージェント](../lesson-5-hosted-agents-production/README.md)**, では
重要な違いを説明しています **Hosted Agents** と **Capability Hosts**.

エージェントのデプロイ後は、次のこともできます [ルーティンを使ってスケジュールに従って実行する](../lesson-10-routines/README.md)
(プレビュー) および [本番環境で監視する](../lesson-12-production-monitoring/README.md).
スモークテストと評価で変更をゲートし、テスト済みのバージョンを昇格する方法については、こちらを参照してください
[レッスン 13: CI/エージェント向け CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->