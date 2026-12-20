# レッスン4：Microsoft Foundry Hosted Agents と ChatKit を使ったエージェントのデプロイ

このレッスンでは、ツールを使用するエージェントを Microsoft Foundry にホスト型エージェントとしてデプロイし、ChatKit ベースのフロントエンドを作成して操作する方法を紹介します。

## アーキテクチャ

ホスト型エージェントは **単一の `DevOnboardingAgent`** (上で実行される `gpt-5.1`) 次の2つのホスト型ツールを使用して開発者のオンボーディングに関する質問に回答する **File Search** 従業員ディレクトリのベクトルストアを対象とするツールと、 **Microsoft Learn MCP** ツールです。ChatKit の React フロントエンドは FastAPI バックエンドと通信し、バックエンドは Foundry の **Responses API**.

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
   (コースでは North Central US を使用します。最新の [提供状況](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** で認証済みであること (`az login`)
3. **Azure Developer CLI** (`azd`) Microsoft Foundry 拡張機能を使っていること（推奨されるデプロイに必要）
4. **Python 3.13** ホスト型ランタイム用 (ChatKit は Python 3.12 にも対応しています)。また、 **Node.js 22.12+** は Vite 用です
5. 同じプロジェクト内に `gpt-5.1` デプロイ先と従業員ディレクトリのベクトルストア <strong>が必要</strong>. 必要であれば、 [コースのベクトルストア設定スクリプト](../../../setup_vector_store.py) を使用してください。
6. エージェントの ID に、デプロイに必要な **Foundry Project Manager** ロール、および適切なモデルとツールへのアクセス権があること。詳しくは [ホスト型エージェントのアクセス許可](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## クイックスタート

> **ホスト型エージェントを使う理由?** プロンプトエージェントでは、Foundry がモデル、指示、
> およびサポート対象のツールの構成を実行します。一方、ホスト型エージェントでは、独自のコードとフレームワークを実行します。
> このコースでは、Microsoft Agent Framework によるオーケストレーション、依存関係、および将来的な
> ハンドオフを自分で管理しながら、ホスティングは Foundry に任せます。
> 以下のデプロイでは、レッスン2～3の完全なマルチエージェント
> ワークフローではなく、ツールを使う単一のオンボーディングエージェントを用います。
> ランタイムを選ぶ前に、 [レッスン1の「エージェントの種類を選ぶ」](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> を再確認し、自分のシナリオに適したものを選んでください。

### 1. 環境変数を設定する

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. ホスト型エージェントをデプロイする

**オプション A：ソースをデプロイする（ `azd` (推奨。Docker やレジストリは不要).** から開始します
`lesson-4-agentdeployment`。マニフェストは既存のプロジェクトとモデルを使用します。このサンプルを実行するためだけに、
新しいプロジェクトを作成しないでください。 `azd` 1.40.2 と `azure.ai.agents` 1.3.1
拡張機能を使用すると、非対話型の Python スキャフォールドでは、コードデプロイがデフォルトになります。このテンプレートでは
すでに選択されています。 `codeConfiguration` Python 3.13 を指定し、 `main.py`. `azd deploy` ソースを
リモートビルド用にアップロードします。隣接する Dockerfile は **ビルドしません。サービスの** 設定は
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 仮想環境、 `.env` ファイル、
その他のローカル成果物をアップロード対象から除外します。デプロイと呼び出しには料金が発生する場合があります。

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

新しいターゲットディレクトリを使用して `init`ください。以降の `azd` コマンドを実行し、エージェントを変更するのは、その
初期化済みコピー内にしてください。プロジェクトの **リソース ID** には `--project-id`HTTPS API エンドポイントではなく、
デプロイ時に `azd` 環境変数を読み込みます。 <strong>レッスンの</strong> 環境変数は読み込まず、 `.env`マニフェストでモデルとベクトルストアの値を指定します。使用しているバージョンの状態が `FOUNDRY_PROJECT_ENDPOINT`;
と表示されるまで待ちます。
**active**, になったら、レッスン内の `HOSTED_AGENT_NAME` 設定を `.env` デプロイ済みエージェントの <strong>名前</strong>
に設定します。名前は `show`から取得します。他の人のエージェント名を再利用すると、そのエージェントの別バージョンが作成されます。
エンドポイント、セッションファイル、ログを確認するには、 [デプロイ済みホスト型エージェントの
運用](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
「 [Agent Framework によるホスティング](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**オプション B：独自の Linux コンテナーを登録する。.** 既存のレジストリを使用してください。プッシュ権限が必要です。
また、Foundry プロジェクトのマネージド ID に **AcrPull** (または **Container Registry Repository
Reader** ロールが必要です（ABAC 対応レジストリの場合）)。詳しくは [コンテナーの要件とアクセス許可](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
を参照してください。レッスン内の `IMAGE_URI` 設定を `.env` レジストリのログインサーバー、リポジトリ、一意のタグに設定します。
から `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

登録した各バージョンのリソースが Foundry によって自動的にプロビジョニングされます。省略可能な [レジストリ用 Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
は ACR とリソースグループのみを作成します。Foundry の設定やレジストリロールの割り当ては行いません。

### 3. ChatKit バックエンドを起動する

新しい <strong>ターミナルをリポジトリのルートで開きます</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

サーバーは `../.env`を読み込みます。 `http://127.0.0.1:8001/health` にアクセスして、Foundry を呼び出さずにローカルの準備状況を確認します。
メッセージを送信すると、開発者 ID と、指定したエージェントのデフォルトリリースが使用されます。
ChatKit はローカルの SQLite に会話履歴を保持し、各ターンのリクエストと一緒に直近のメッセージを送信します。
。

### 4. ChatKit フロントエンドを起動する

別の <strong>ターミナルをリポジトリのルートで開きます</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

を開きます。 `http://localhost:3000`Vite は `/chatkit` にプロキシし、 `127.0.0.1:8001`を使用します。
バックエンドのポートを変更する場合は、Vite の起動時に `BACKEND_URL` を設定してください。両方のサーバーは <strong>単一ユーザー向けのローカルデモです</strong>.
バックエンドは `/chatkit` 正確に一致するブラウザーのオリジンからのリクエストのみを受け付け、
`http://localhost:3000` 次の `application/json` Content-Type を必要とします。Origin がない場合、
`null`異なる場合はリクエストが拒否されます。オリジンのないコマンドライン API 呼び出しも同様です。
これらのブラウザーリクエストのチェックは、認証ではありません。
プロキシやバックエンドを他のユーザーに公開しないでください。本番環境では、認証、ユーザーごとの
ストアコンテキスト、同一オリジンの `/chatkit` ルート、およびフロントエンドのビルド時に登録された公開用の `VITE_CHATKIT_API_DOMAIN_KEY`
エンドポイントが必要です。また、ブラウザーから OpenAI ChatKit CDN にアクセスできる必要があります。

### 5. アプリケーションをテストする

を `http://localhost:3000` ブラウザーで開き、次のクエリを試してください。

**従業員の検索:**
- 「ここに来たばかりです! Microsoft で働いた経験のある人はいますか？」
- 「Azure Functions の経験がある人はいますか？」

**学習リソース:**
- 「Kubernetes の学習パスを作成してください」
- 「クラウドアーキテクチャのどの認定資格を取得すべきですか？」

**コーディング支援:**
- 「CosmosDB に接続する Python コードを書くのを手伝ってください」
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

ホスト型エージェントは <strong>単一のエージェント</strong> (`DevOnboardingAgent`で、 `hosted-agent/main.py`) に定義され、オンボーディングに関する3つの分野を扱います。個別のサブエージェントをオーケストレーションするのではなく、それぞれの機能をツールとして公開するか、 (モデルに直接処理させます):

| 機能 | 処理方法 | ツール |
|-----------|------------------|------|
| <strong>従業員の検索とつながり</strong> | 従業員ディレクトリのベクトルストアを対象とする、Foundry ホスト型 File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| <strong>学習とトレーニング</strong> | Microsoft Learn MCP サーバー (ホスト型 MCP ツール) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>コーディング支援</strong> | 次の `gpt-5.1` モデルが直接処理（外部ツールなし） | — |

エージェントは `Agent(client=client, ...)` を使って作成され、8088 ポートで
`ResponsesHostServer(agent).run()`によって提供されます。ホストアダプターが Responses の履歴を処理するため、内部のモデル
クライアントでは会話履歴を重複して保存しません。

> **設計上の注意.** このレッスンの初期草稿では、 `HandoffBuilder` マルチエージェントワークフロー (（トリアージ → 専門エージェント）を使用していました)。公開版のエージェントは、ツールを使う単一エージェントです。オンボーディング形式の質疑応答では、デプロイや動作の把握が簡単になります。マルチエージェントのオーケストレーションとハンドオフの例については、レッスン2とレッスン3を参照してください。

## ホスト型エージェントのスモークテスト (CI ゲート)

ホスト型エージェントのデプロイが「成功」したとしても、コントロールプレーンが
定義を受け付けたことを示すだけで、 <strong>実際に</strong> エージェントが回答することを保証するものではありません。依存関係の不足や、
モデルのルーティング不良、接続の期限切れにより、成功表示なのに応答しないエージェントになることがあります。

このレッスンには軽量な <strong>スモークテスト</strong> が含まれています。デプロイ後のゲートとして、迅速かつ低コストで
実行できます。 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action を使って、Foundry のエージェントの **Responses** エンドポイントにプロンプトを POST し、返されたテキストを検証します。
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
これにより、デプロイの不具合、認証の後退、
システムプロンプトのずれ、スレッド処理の不具合を数秒で検出できます。

> スモークテストは、 **レッスン3の完全な評価の** 代わりにはなりません。
> [「レッスン3」](../lesson-3-agent-evals/README.md) を補完するものです。スモークテストでは
> 次のことに *"答えます。エージェントに到達できるか、応答するか、基本的なプロンプトの期待に従うか?"*;
> 。一方、評価では *"応答の質はどうか?"*. を確認します。低コストのゲートをデプロイごとに実行しましょう。

### テスト内容

テストカタログは [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
にあり、エージェントの3つの分野に加えて、プロンプトへの準拠と複数ターンのスレッド処理をテストします。

| テスト | 検証内容 |
|------|------------------|
| `reachability` | エージェントが、空でなく範囲内のテキストを返す |
| `employee-search` | File Search の分野で正常な `200` (応答を返す（データに依存する応答）) |
| `learning-path` | 学習の分野でトピックを反映し、学習パス形式の回答を生成する |
| `coding-assistance` | コーディングの分野で、コード形式の Python 回答を返す |
| `prompt-adherence-offtopic` | ケーキのレシピに関する具体的な語句を避ける（品質評価ではなく、代理的なチェック） |
| `threading-turn-1/2` | 会話状態が、次のターン間でも保持される `previous_response_id` |

### CI で実行する

「 [Foundry コース検証ワークフロー](../../../.github/workflows/smoke-test-hosted-agent.yml)
」は、Azure アカウントなしで Python の動作、フロントエンドのビルド、デプロイ用パッケージ、ドキュメントを検証します。
詳しくは [サンプルの検証](../README.md#validate-the-samples) を参照してください。ローカルで実行するコマンドが記載されています。
Azure に接続するスモークテストは別のテストです。Actions で、 **Foundry course validation → Run
workflow** を選び、 `main`から `hosted` テスト対象となる既存のエージェントを指定します。課金対象のプロンプトを送信しますが、
リソースはデプロイしません。

このスモークテストジョブには、リポジトリの次の <strong>変数</strong> と <strong>シークレット</strong> を設定してください。

| 種類 | 名前 | 値 |
|------|------|-------|
| 変数 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 変数 | `HOSTED_AGENT_NAME` | デプロイ済みエージェント名 (例： `dev-onboarding` デプロイ時の名前と一致すること) |
| シークレット | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC フェデレーション ID（ `azure/login` |

ランナーの ID には、次の **Foundry User** ロールを **Foundry プロジェクトのスコープで** 割り当てる必要があります。これは、この
サンプルの Responses と会話操作に必要です。このロールは以前 **Azure AI User**;
と呼ばれていましたが、ロール ID は変わっていません。名称変更の移行期間中は、ロール ID を使用してください。

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ローカルで実行する

プッシュする前に、同じカタログを実行できます。
`https://ai.azure.com/` をスコープとするデータプレーントークンを取得し、ランナーがデプロイ先を参照するように設定します。

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

終了コード： `0` すべて合格、 `1` アサーション失敗、 `2` ランナーエラー (カタログの不備 / トークンの不備).

## 検証内容

2026年12月10日に、使い捨ての Microsoft Foundry プロジェクトと `gpt-5.1` デプロイを使って検証しました。

| ステップ | 結果 |
|------|--------|
| `setup_vector_store.py` インデックス作成を待機し、その後エージェントが従業員ディレクトリに関する質問に回答 | 実環境で成功 |
| ホスト型エージェントをローカルで実行：根拠に基づくディレクトリ回答とコーディング回答 | 実環境で成功 |
| オプション A のソースデプロイ、 `show`, `doctor`1つのセッションで2回呼び出し、最初のターンを想起 | 「 `azure.ai.agents` 」拡張機能の以前のビルドで実環境テストを実施 (beta.22) さらに、 `azd` 1.40.2 と `azure.ai.agents` 1.3.1 |
| デプロイ済みエージェントに対する `hosted-agent/tests/smoke-tests.json` のスモークテストケース | 最初の実行では、エージェントが範囲外のリクエストに回答したため、7件中6件が合格しました。 `main.py` 内のスコープ指示を厳格化して再実行したところ、両方のツールチェーンで7件中7件が合格しました |
| デプロイ済みエージェントに対する ChatKit バックエンドのテスト：ストリーミング応答、再起動後の会話再生 | 以前にビルドした拡張機能のみを使ってライブ実行します。フロントエンドはビルド済みですが、ブラウザーでの操作は行っていません |
| `azd ai agent delete --force` | ライブ実行。エージェントとそのバージョンは削除済みです |
| オフラインテスト (`hosted-agent` 2, `chatkit-server` 4)、コンテナーのビルド、および `/readiness` プローブ | テストとコンテナーのビルドはローカルで成功します。 `/readiness` は HTTP 200 を返し、Docker のヘルスチェックも成功します。これらはプルリクエストの CI チェックとして構成されています。書き換えたワークフローは、まだ GitHub で実行されていません |

**未実行:** オプション B (`deploy.py` 独自のレジストリにプッシュして、イメージを登録すること)、
手動の GitHub Actions スモークテストジョブ、および GitHub ホストの CI コンテナー ビルド。

## トラブルシューティング

### エージェントが応答しない
- ホストされたエージェントが Microsoft Foundry にデプロイされ、実行中であることを確認してください
- が `HOSTED_AGENT_NAME` デプロイと一致し、リリース バージョンが <strong>アクティブ</strong>

### ベクトル ストアのエラー
- が `VECTOR_STORE_ID` 正しく設定されていることを確認してください
- ベクトル ストアに従業員データが含まれていることを確認してください

### 認証エラー
- を実行して `az login` 資格情報を更新してください
- Microsoft Foundry プロジェクトへのアクセス権があることを確認してください

## リソース

- [Microsoft Foundry ホスト型エージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit のセルフホスト例](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions を使った Microsoft Foundry エージェントのスモークテスト (ブログ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service の概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service のプロンプト エージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot ハーネスをプロンプト エージェントで使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ハーネスの発表とホスト型エージェントの回復性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio の Microsoft Copilot ハーネスを活用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot の宣言型エージェントとカスタム エンジン エージェントの比較](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework と Foundry Agent Service の統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry のロールベースのアクセス制御](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 次のステップ

専用のテスト エージェントを **専用のテスト エージェント**, 実行し `azd ai agent show --output json` 初期化済みのコピーで
実行前に名前を確認してください `azd ai agent delete --force`。これにより削除されるのは <strong>すべてのバージョン</strong>
であり、エージェントのセッションも終了します。テスト用の会話、従業員ディレクトリの
ベクトル ストア **と、別途アップロードしたソース ファイルは** この演習用に作成した場合に限り、削除してください。
作成したイメージを削除してください。専用のラボ
リソース グループは、共有プロジェクト、モデル、データが含まれていないことを確認してから削除してください。
ローカル サーバーを停止し、 `chatkit-server/chatkit_onboarding.db` そのトランスクリプトが不要になった場合は削除してください。

エージェントは Microsoft が管理するインフラストラクチャ上で実行されます。エンタープライズ環境の本番運用に移行するには、
データの保存場所を制御し、 (データ主権、プライベート ネットワーク、Azure の持ち込み、
Cosmos DB / Storage / AI Search) ツールを管理する方法については、
**[レッスン 5：本番環境のホスト型エージェント](../lesson-5-hosted-agents-production/README.md)**, では
次の重要な違いを説明しています。 <strong>ホスト型エージェント</strong> と **Capability Host**.

エージェントのデプロイ後は、 [ルーチンを使ってスケジュールに従って実行する](../lesson-10-routines/README.md)
(プレビュー) および [本番環境で監視する](../lesson-12-production-monitoring/README.md).
スモークテストと評価で変更をゲートし、テスト済みのバージョンを昇格させる方法については、
[レッスン 13：エージェントの CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->