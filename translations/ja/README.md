# AIエージェントをゼロから本番環境へ

![AIエージェントをゼロから本番環境へ](../../translated_images/ja/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 多言語対応

#### 翻訳の管理： [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[アラビア語](../ar/README.md) | [ベンガル語](../bn/README.md) | [ブルガリア語](../bg/README.md) | [ビルマ語 (ミャンマー)](../my/README.md) | [中国語 (簡体字)](../zh-CN/README.md) | [中国語 (繁体字、香港)](../zh-HK/README.md) | [中国語 (繁体字、マカオ)](../zh-MO/README.md) | [中国語 (繁体字、台湾)](../zh-TW/README.md) | [クロアチア語](../hr/README.md) | [チェコ語](../cs/README.md) | [デンマーク語](../da/README.md) | [オランダ語](../nl/README.md) | [エストニア語](../et/README.md) | [フィンランド語](../fi/README.md) | [フランス語](../fr/README.md) | [ドイツ語](../de/README.md) | [ギリシャ語](../el/README.md) | [ヘブライ語](../he/README.md) | [ヒンディー語](../hi/README.md) | [ハンガリー語](../hu/README.md) | [インドネシア語](../id/README.md) | [イタリア語](../it/README.md) | [日本語](./README.md) | [カンナダ語](../kn/README.md) | [クメール語](../km/README.md) | [韓国語](../ko/README.md) | [リトアニア語](../lt/README.md) | [マレー語](../ms/README.md) | [マラヤーラム語](../ml/README.md) | [マラーティー語](../mr/README.md) | [ネパール語](../ne/README.md) | [ナイジェリア・ピジン語](../pcm/README.md) | [ノルウェー語](../no/README.md) | [ペルシア語 (ファルシー語)](../fa/README.md) | [ポーランド語](../pl/README.md) | [ポルトガル語 (ブラジル)](../pt-BR/README.md) | [ポルトガル語 (ポルトガル)](../pt-PT/README.md) | [パンジャーブ語 (グルムキー文字)](../pa/README.md) | [ルーマニア語](../ro/README.md) | [ロシア語](../ru/README.md) | [セルビア語 (キリル文字)](../sr/README.md) | [スロバキア語](../sk/README.md) | [スロベニア語](../sl/README.md) | [スペイン語](../es/README.md) | [スワヒリ語](../sw/README.md) | [スウェーデン語](../sv/README.md) | [タガログ語 (フィリピン語)](../tl/README.md) | [タミル語](../ta/README.md) | [テルグ語](../te/README.md) | [タイ語](../th/README.md) | [トルコ語](../tr/README.md) | [ウクライナ語](../uk/README.md) | [ウルドゥー語](../ur/README.md) | [ベトナム語](../vi/README.md)

> **ローカルにクローンする?**
>
> このリポジトリには50以上の言語への翻訳が含まれているため、ダウンロードサイズが大幅に増加します。翻訳を含めずにクローンするには、スパースチェックアウトを使用してください。
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> これにより、ダウンロードを大幅に高速化しながら、コースを完了するために必要なものをすべて取得できます。
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AIエージェント開発ライフサイクルの基礎を学ぶコース

[![GitHubライセンス](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHubコントリビューター](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHubの課題](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHubプルリクエスト](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![プルリクエスト歓迎](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 はじめに

このコースでは、AIエージェントの構築とデプロイの基礎を扱うレッスンを提供しています。

各レッスンは前のレッスンを土台としているため、最初から始めて最後まで順に進めることをおすすめします。

AIエージェントのトピックについてさらに知りたい場合は、こちらをご覧ください： [初心者向けAIエージェントコース](https://aka.ms/ai-agents-beginners).

### ほかの学習者と交流し、質問への回答を得る

行き詰まったり、AIエージェントの構築について質問があったりする場合は、専用のDiscordチャンネルに参加してください： [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 必要なもの

レッスン1と5では設計および本番環境に関する判断を扱います。その他のレッスンには実行可能なサンプルが含まれています。次の操作で [このリポジトリをフォーク](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) して、自分用のコピーを作成できます。

このコースでは現在、以下を使用します：

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — デプロイ済みの **GPT-5シリーズ** モデルを含むプロジェクト (たとえば `gpt-5.1`)。使用 <strong>しないで</strong> 廃止されたGPT-4o / GPT-4.1モデルを。
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — 次の方法でサインインしてください： `az login` サンプルを実行する前に
- **Python 3.12以降**

開始する前に、これらのサービスを利用できることを確認してください。

**モデルのライフサイクル:** Foundryモデルは公開されたスケジュールに従って廃止されます。2026年12月10日時点で、Microsoft Learnには次のように記載されています： `gpt-5-codex` (コーディングエージェントのモデルは) 廃止予定： **2027年3月17日** 、また `gpt-5.1` 、 **2027年7月13日**; には、より新しいGPT-5およびGPT-6モデルが一般提供されています。ほとんどのテキストエージェントのサンプルでは、次のような環境変数からデプロイ名を読み込みます： `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` または `MODEL_DEPLOYMENT`。必須の場合もあれば、既定値が設定されている場合もあります。新しいモデルに切り替えるには、そのモデルをデプロイし、サンプルの変数または保存済みエージェントの構成を変更してください。一部のマニフェストではモデルが直接指定されており、レッスン8の `azure.yaml`などが該当します。開始前に [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) を確認してください。週次のCIチェックでは、このコースで指定されているモデルの廃止が近づくと警告が表示されます。

### コンテナーで開発する

この [devcontainer構成](../../.devcontainer/devcontainer.json) では、Python 3.12、
Node.js 22、Azure CLI、Azure Developer CLI (`azd`)、Docker CLI、PythonおよびBicep用の
VS Code拡張機能が提供されます。GitHub Codespacesでも動作します。

1. ローカルで開発する場合は、Docker Desktop (またはDocker互換のランタイム) とVS Codeの **Dev Containers** 拡張機能をインストールしてから、Dockerを起動してください。
2. このリポジトリをVS Codeで開き、コマンドパレットから **Dev Containers: Reopen in Container** を実行するか、このリポジトリのCodespaceを作成します。
3. セットアップによってルートのPython要件がインストールされるまで待ってください。これはPythonと新しいターミナル用に自動選択されます。ホストOSで作成した仮想環境は有効化しないでください。 `/home/vscode/.venvs/course`。
4. ルートに `.env` を基に [`.env.example`](../../.env.example)（既存の値はそのまま残す）、Microsoft Foundryのプロジェクトとモデルの設定を入力してください。
5. コンテナーのターミナルで、次のコマンドを使用してサインインします： `az login --use-device-code`。デプロイのレッスンでは、さらに次のコマンドも実行します： `azd auth login --use-device-code`.

レッスンの手順に従ってサンプルを実行してください。DevUIのポート、 **8090-8096**, A2Aの
サーバーポート、 **9000**, ChatKitのポートである **3000** および **8001** は自動的に転送されます。
コンテナーのセットアップ中にエージェントが起動されたり、Azureリソースがプロビジョニングされたりすることはありません。

レッスン4には、バックエンド、ホステッドエージェント、フロントエンドに関する追加の依存関係があります。レッスンの
[セットアップ手順](./lesson-4-agentdeployment/README.md)に従い、Pythonコンポーネントごとに別々の
仮想環境を使用して、それぞれが個別の要件を使うようにしてください。
フロントエンドのパッケージは、フロントエンドのディレクトリで `npm ci`
を実行してインストールします。

開発コンテナーのPython 3.12で、コースのサンプルとChatKitを実行できます。
ただし、ホステッドランタイム自体には、そのPython 3.13用Dockerfileまたはレッスンの `azd` ソース
デプロイを使用してください。どちらも開発コンテナーとは独立してランタイムを選択します。

ブラウザー上のGitHub Codespacesを使用する場合は、そのディレクトリからフロントエンドを起動し、
転送されたホスト名を明示的に許可するには、次を実行します：
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

このコンテナーはホストのDockerデーモンにアクセスして、レッスン4のイメージをビルドできます。信頼できるリポジトリのみを開いてください。Dockerへのアクセスにより、ホストのデーモンを制御できるためです。
。
Azureの認証情報はホストからマウントされません。コンテナーを再ビルドした
後に、コンテナー内でもう一度サインインしてください。既存の `.env` ファイルがコンテナーのセットアップによって上書きされることはありません。

> **💰 費用とクリーンアップ.** 実習レッスンでは、Microsoft Foundryの
> プロジェクト、モデルのデプロイ、ベクトルストア、および (レッスン4～6の) ホステッドエージェントとツールボックスなど、実際のAzureリソースが作成されます。
> これらのリソースが存在する間は費用が発生する可能性があります。レッスンまたはコースを終えたら、不要になった
> リソースを削除してください。最も簡単なのは、すべてを専用のリソース
> グループにまとめ、完了後にグループ全体を削除する方法です：
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundryポータルから、個々のエージェント、ベクトルストア、ツールボックスを削除することもできます。

> **モデルに関する注意.** このコースでは、すべてのモデルを **Microsoft Foundry**. 経由で提供しています。 **GitHub Models**
> は使用 *せず、*, 2026年7月30日に廃止された **GitHub Models** の
> 公式な移行先はMicrosoft Foundryです。GitHub Modelsを呼び出す古いコードがある場合は、代わりにFoundryの
> モデルデプロイを指定してください。

まずは [エージェントの種類を選ぶ](./lesson-1-agent-design/README.md#choosing-an-agent-type)
から始めて、Foundryのプロンプトエージェントとホステッドエージェント、Microsoft Copilotハーネスの **(プレビュー)** を
Foundryで使用する方法、およびMicrosoft 365 Copilotエージェントを比較しましょう。このコースでは、Developer Onboarding Agentの
ロジックをコード内に保持し、Foundryで本番環境のホスティングを管理します。

コードでの違いを確認するには、次を実行してください： [保存済みプロンプトエージェントとマネージドハーネスのラボ](./lesson-2-agent-development/saved-agents/README.md)。既定のプロンプトエージェントはオンボーディングのチェックリストを返します。ハーネスの例では、それを会話ワークスペースに保存し、次のターンで読み戻します。Foundryで独自のPythonプロセスを実行する必要がある場合は、代わりに [レッスン4](./lesson-4-agentdeployment/README.md) を使用してください。モデル、ツール、またはプレビューランタイムを選ぶ前に、 [Foundryの提供状況一覧](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) を確認してください。

## 🗃️ レッスン

| <strong>レッスン</strong>         | <strong>説明</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [エージェント設計](./lesson-1-agent-design/README.md)       | 「Developer Onboarding」エージェントのユースケースの紹介と、効果的なエージェントの設計方法  |
| [エージェント開発](./lesson-2-agent-development/README.md)  | Microsoft Agent Frameworkを使用して (MAF)新しい開発者のオンボーディングを支援する、特化型エージェント群を構築します。       |
| [エージェントの評価](./lesson-3-agent-evals/README.md)  | Microsoft Foundryを使用して、AIエージェントのパフォーマンスを評価し、改善方法を学びます。 |
| [エージェントのデプロイ](./lesson-4-agentdeployment/README.md)   | Microsoft FoundryのホステッドエージェントとOpenAI ChatKitを使用して、AIエージェントを本番環境にデプロイする方法を学びます。       |
| [本番環境向けホステッドエージェント](./lesson-5-hosted-agents-production/README.md)   | ホステッドエージェントとCapability Hostsの比較、独自ストレージの持ち込み、メモリ、ガバナンスを通じて、ホステッドエージェントをエンタープライズの本番環境へ導入します。       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | ツールを一度定義して一元的に管理します。ツールボックスを構築し、単一のMCPエンドポイント経由でエージェントから利用し、ツールを安全にバージョン管理します。       |
| [マルチエージェントとA2A](./lesson-7-multi-agent-a2a/README.md)   | エージェントをネットワークサービスとして構成します。オープンなAgent-to-Agent (A2A) プロトコルを通じてエージェントを公開し、リモートエージェントを対等な相手として利用します。       |
| [独自のAKSでホスト型エージェントを実行する (プレビュー)](./lesson-8-hosted-agents-on-aks/README.md)   | 運用するKubernetesクラスターでホスト型エージェントを実行します。独自のAKS、共有運用モデル、クラスターの事前確認、デプロイ手順を解説します。       |
| [エージェントオプティマイザー (プレビュー)](./lesson-9-agent-optimizer/README.md)   | 評価主導のループでエージェントを改善します。ベースラインを評価し、Agent Optimizerに候補を提案させ、最良の候補を確認して適用します。       |
| [ルーティン (プレビュー)](./lesson-10-routines/README.md)   | スケジュールまたはイベントに応じてエージェントを実行し、実行履歴を確認して、トークンを消費しないようルーティンを削除します。       |
| [音声エージェント](./lesson-11-voice-agents/README.md)   | エージェントに音声を与えましょう。マネージド音声エージェントを作成し、マイクなしでPythonから対話して、イベントの流れ、レイテンシ、セキュリティを確認します。       |
| [本番環境の監視](./lesson-12-production-monitoring/README.md)   | リリース後のエージェントを運用します。トレースをApplication Insightsに送信し、KQLでクエリを実行して、継続的評価でライブトラフィックを評価します。 (プレビュー).       |
| [CI/エージェント向けCD](./lesson-13-agent-cicd/README.md)   | エージェントのデグレードを防ぎます。GitHub Actionsで評価とスモークテストを実行し、テスト済みのバージョンを本番環境に昇格します。       |
| [メモリとスキル (プレビュー)](./lesson-14-memory-and-skills/README.md)   | 会話をまたいで使える長期メモリをエージェントに与え、エージェントに追加できる再利用可能なバージョン管理済みスキルをパッケージ化します。       |


## サンプルを検証する

この [コース検証ワークフロー](../../.github/workflows/smoke-test-hosted-agent.yml) は、プルリクエスト、 `main`へのプッシュ、および毎週実行されます。週次実行では、依存関係、新しいazdまたはFoundry拡張機能のリリース、ドキュメントの移動など、このリポジトリ外の変更も検出します。これらのジョブではパッケージのインストールにネットワークアクセスが必要ですが、 **Azureアカウント、モデルのデプロイ、PAT、実際の `.env`**.

| 確認項目 | ローカルで再現する |
| --- | --- |
| Pythonサンプルの動作とSDKの互換性 | を使用して <strong>個別の仮想環境</strong> リポジトリのルートに (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (およびランタイムに一致する3.13)を用意し、各環境で `lesson-4-agentdeployment/chatkit-server` (3.12)を実行します。続いて `python -m pip install -r requirements.txt`, `python -m pip check`を実行します。 `python -m unittest discover -v -s tests`. |
| リポジトリの契約 | ルートスイートの一部です (`tests/test_repository_contracts.py`)。azd定義が存在しないエントリポイント、Dockerfile、またはプロジェクトフォルダーを参照している場合、文書化されていない変数を読み取る場合、またはCIで実行されないテストスイートがある場合に失敗します。また、ソース内の廃止モデル、レガシークライアント、実際の識別子やシークレットもスキャンします。 |
| ChatKitフロントエンド | から `lesson-4-agentdeployment/chatkit-server/frontend`を実行します。 `npm ci` および `npm run build` をNode.js 22で実行します。 |
| デプロイ用パッケージ | CIでは、オプションのレジストリBicepをコンパイルし、Lesson 4のホスト型エージェントとLesson 8のAKSエージェントのDockerイメージを固定された依存関係からビルドし、 `/readiness` を各環境でプローブします。 `azd ai agent doctor --local-only` は、到達不能なテストエンドポイントを使って各 `azure.yaml` で実行します。コースの (ホスト型、マネージドハーネス、 [AKSホスト型](./lesson-8-hosted-agents-on-aks/README.md) の現状)。プルリクエストではazdと拡張機能のバージョンを固定して使用します。 (`.github/azd-extensions.txt`)。週次実行では最新バージョンもインストールします。 `azd ext install microsoft.foundry`エージェントはデプロイしません。 |
| ワークフロー構文 | CIでは、コースのワークフローとLesson 13のデプロイおよび評価テンプレートに対してactionlintを実行します。ローカルでは `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| 文書化されたazdコマンド | `python .github/scripts/check_azd_docs.py` Markdownの例とGitHub Actionsの `run:` ブロックをチェックし、 `azd` コマンド、サブコマンド、またはフラグがインストール済みCLIに存在しない場合に失敗します。 `.github/azd-extensions.txt`に記載された拡張機能をインストールしてから実行してください。サインインは不要です。 |
| モデルのライフサイクル | 週次実行では、 `python .github/scripts/check_model_lifecycle.py` ソースに記載されているすべてのモデルを [Learnの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)と照合します。廃止の180日前に警告し、60日前に失敗します。 |
| ドキュメントと構文 | CIでは、追跡対象のPythonファイルをコンパイルし、ソースMarkdown内のローカルパス、アンカー、公開リンクを確認します。生成された翻訳は編集しません。 |

**Azureが必要な確認:** ローカル確認では、モデルがお使いのリージョンで利用可能か、IDがデータを読み取れるか、エージェントが有用な回答を返すかは確認できません。 <strong>既存の</strong> デプロイをスモークテストするには、 **Foundryコース検証 → ワークフローを実行** から実行します。 `main`を選択します。 `hosted`, `prompt`または `harness` を選び、対応するエージェント名を指定します。プロンプト/ハーネスの確認では、保存済みのランタイムを検証し、エージェント固有のResponsesエンドポイントを通じてプロンプトを送信して、完了済みの空でないテキストを必須とし、会話をクリーンアップします。ホスト型の確認では、 [Lesson 4のスモークケース](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)を使用します。どちらのジョブもエージェントをデプロイしません。

リポジトリ変数を構成し、 `FOUNDRY_PROJECT_ENDPOINT`シークレット `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` および `AZURE_SUBSCRIPTION_ID` テストプロジェクトへの [OIDCフェデレーション対応GitHub ID](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) に **Foundryユーザー** アクセス権を付与します。モデルやツールの呼び出しには料金が発生する場合があります。品質評価には [Lesson 3](./lesson-3-agent-evals/README.md) を使用してください。スモークテストに成功しても、品質スコアにはなりません。

## 🎒 その他のコース

私たちのチームは他のコースも制作しています! こちらをご覧ください:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![初心者向けLangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![初心者向けLangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![初心者向けLangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / エージェント
[![初心者向けAZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けEdge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けMCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けAIエージェント](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### 生成AIシリーズ
[![初心者向け生成AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![生成AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![生成AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![生成AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### 基礎学習
[![初心者向け機械学習](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けデータサイエンス](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けAI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けサイバーセキュリティ](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![初心者向けWeb開発](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けIoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けXR開発](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilotシリーズ
[![AIペアプログラミングのためのCopilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C向けCopilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilotアドベンチャー](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 貢献

このプロジェクトでは、皆様からの貢献や提案を歓迎しています。ほとんどの貢献には、以下への同意が必要です。
コントリビューターライセンス契約 (CLA) これは、お客様が権利を有し、実際に当社に付与することを宣言するものです。
貢献を利用する権利の詳細については、 <https://cla.opensource.microsoft.com>.

プルリクエストを送信すると、CLAボットが自動的に、
CLAの提出が必要かどうかを判定し、PRに適切な表示を行います (（例: ステータスチェック、コメント）)。ボットの
案内に従ってください。CLAへの対応が必要なのは、当社のCLAを使用するすべてのリポジトリを通じて一度だけです。

このプロジェクトでは、 [Microsoftオープンソース行動規範](https://opensource.microsoft.com/codeofconduct/).
を採用しています。詳細については、 [行動規範に関するFAQ](https://opensource.microsoft.com/codeofconduct/faq/) をご覧いただくか、
お問い合わせください [opencode@microsoft.com](mailto:opencode@microsoft.com) ご質問やご意見がございましたら、お気軽にご連絡ください。

## 商標

このプロジェクトには、プロジェクト、製品、サービスの商標またはロゴが含まれている場合があります。Microsoftの商標またはロゴを使用する場合は、
以下に従う必要があります。
[Microsoftの商標およびブランドのガイドライン](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
このプロジェクトの変更版でMicrosoftの商標またはロゴを使用する際は、混乱を招いたり、Microsoftの後援があると誤解させたりしてはなりません。
第三者の商標またはロゴを使用する場合は、該当する第三者のポリシーに従ってください。

## サポートを受ける

行き詰まった場合や、AIアプリの構築についてご質問がある場合は、こちらにご参加ください:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

製品へのフィードバックや、構築中に発生したエラーについては、こちらをご覧ください:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->