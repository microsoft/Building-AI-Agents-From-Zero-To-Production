# AIエージェントをゼロから本番環境まで構築する

![AIエージェントをゼロから本番環境まで構築する](../../translated_images/ja/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 多言語対応

#### 翻訳の管理： [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[アラビア語](../ar/README.md) | [ベンガル語](../bn/README.md) | [ブルガリア語](../bg/README.md) | [ビルマ語 (ミャンマー)](../my/README.md) | [中国語 (簡体字)](../zh-CN/README.md) | [中国語 (繁体字（香港）)](../zh-HK/README.md) | [中国語 (繁体字（マカオ）)](../zh-MO/README.md) | [中国語 (繁体字（台湾）)](../zh-TW/README.md) | [クロアチア語](../hr/README.md) | [チェコ語](../cs/README.md) | [デンマーク語](../da/README.md) | [オランダ語](../nl/README.md) | [エストニア語](../et/README.md) | [フィンランド語](../fi/README.md) | [フランス語](../fr/README.md) | [ドイツ語](../de/README.md) | [ギリシャ語](../el/README.md) | [ヘブライ語](../he/README.md) | [ヒンディー語](../hi/README.md) | [ハンガリー語](../hu/README.md) | [インドネシア語](../id/README.md) | [イタリア語](../it/README.md) | [日本語](./README.md) | [カンナダ語](../kn/README.md) | [クメール語](../km/README.md) | [韓国語](../ko/README.md) | [リトアニア語](../lt/README.md) | [マレー語](../ms/README.md) | [マラヤーラム語](../ml/README.md) | [マラーティー語](../mr/README.md) | [ネパール語](../ne/README.md) | [ナイジェリア・ピジン語](../pcm/README.md) | [ノルウェー語](../no/README.md) | [ペルシャ語 (ペルシア語)](../fa/README.md) | [ポーランド語](../pl/README.md) | [ポルトガル語 (ブラジル)](../pt-BR/README.md) | [ポルトガル語 (ポルトガル)](../pt-PT/README.md) | [パンジャブ語 (グルムキー文字)](../pa/README.md) | [ルーマニア語](../ro/README.md) | [ロシア語](../ru/README.md) | [セルビア語 (キリル文字)](../sr/README.md) | [スロバキア語](../sk/README.md) | [スロベニア語](../sl/README.md) | [スペイン語](../es/README.md) | [スワヒリ語](../sw/README.md) | [スウェーデン語](../sv/README.md) | [タガログ語 (フィリピン語)](../tl/README.md) | [タミル語](../ta/README.md) | [テルグ語](../te/README.md) | [タイ語](../th/README.md) | [トルコ語](../tr/README.md) | [ウクライナ語](../uk/README.md) | [ウルドゥー語](../ur/README.md) | [ベトナム語](../vi/README.md)

> **ローカルにクローンする場合?**
>
> このリポジトリには50以上の言語への翻訳が含まれているため、ダウンロードサイズが大幅に大きくなります。翻訳を含めずにクローンするには、スパースチェックアウトを使用します。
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
> これで、ダウンロード時間を大幅に短縮しながら、コースを完了するために必要なものがすべて揃います。
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AIエージェント開発ライフサイクルの基礎を学ぶコース

[![GitHubライセンス](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHubコントリビューター](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHubのIssue](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHubのプルリクエスト](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR歓迎](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 はじめに

このコースでは、AIエージェントの構築とデプロイの基礎を扱うレッスンを学びます。

各レッスンは前のレッスンを土台にしているため、最初から始めて最後まで順番に進めることをおすすめします。

AIエージェントのトピックについてさらに詳しく知りたい場合は、 [初心者向けAIエージェントコース](https://aka.ms/ai-agents-beginners).

### 他の受講者と交流し、質問への回答を得る

行き詰まったり、AIエージェントの構築について質問があったりする場合は、専用のDiscordチャンネルに参加してください。 [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 必要なもの

レッスン1と5では設計と本番環境に関する判断を扱います。その他のレッスンには実行可能なサンプルが含まれています。このリポジトリを [フォークして](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 独自のコピーを作成できます。

このコースでは現在、次のものを使用します。

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — デプロイ済みの **GPT-5シリーズ** モデルを含むプロジェクト (例： `gpt-5.1`)。 <strong>使用</strong> しないでください / 廃止されたGPT-4oおよびGPT-4.1モデルは。
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — サンプルを実行する前に、 `az login` でサインインしてください
- **Python 3.12以降**

開始する前に、これらのサービスを利用できることを確認してください。

**モデルのライフサイクル:** Foundryのモデルは、公開されたスケジュールに従って廃止されます。2026年12月10日時点で、Microsoft Learnには次のように記載されています。 `gpt-5-codex` (コーディングエージェントのモデルは) 廃止予定日が **2027年3月17日** 、また `gpt-5.1` は **2027年7月13日**; より新しいGPT-5およびGPT-6モデルが一般提供されています。ほとんどのテキストエージェントのサンプルでは、次のような環境変数からデプロイ名を読み込みます。 `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` または `MODEL_DEPLOYMENT`。必須の場合もあれば、既定値が設定されている場合もあります。より新しいモデルに移行するには、そのモデルをデプロイし、サンプルの変数または保存済みエージェント構成を変更してください。一部のマニフェストでは、レッスン8の `azure.yaml`など、モデルが直接指定されています。開始前に、 [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) を確認してください。週次CIチェックでは、このコースで言及しているモデルの廃止が近づくと警告が表示されます。

### コンテナーで開発する

この [devcontainerの構成](../../.devcontainer/devcontainer.json) はパブリックの
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` イメージを使用し、Python 3.12、
Node.js 22、Azure CLI、Azure Developer CLI (`azd`)、Docker CLI、PythonおよびBicep用の
VS Code拡張機能を提供します。GitHub Codespacesでも動作します。 `3-` のプレフィックスは
イメージのメジャーバージョンを固定し、 `3.12` はPythonをコースのCIで使われるバージョンに固定します。
コンテナーのセットアップにプライベートレジストリやAzureへのサインインは必要ありません。

1. ローカルで開発するには、Docker Desktop (またはDocker互換のランタイム) と、VS Codeの **Dev Containers** 拡張機能をインストールし、Dockerを起動してください。
2. このリポジトリをVS Codeで開き、コマンドパレットから **Dev Containers: Reopen in Container** を実行するか、このリポジトリ用のCodespaceを作成します。
3. セットアップがルートのPython要件を `/home/vscode/.venvs/course`にインストールするのを待ちます。この環境はPythonと新しいターミナル用に自動選択されます。ホストOSで作成した仮想環境は有効にしないでください。
4. ルートに `.env` ファイルを [`.env.example`](../../.env.example)から作成し、既存の値はそのまま保持して、Microsoft Foundryプロジェクトとモデルの設定を入力します。
5. コンテナーのターミナルで、 `az login --use-device-code`を使ってサインインします。デプロイのレッスンでは、さらに `azd auth login --use-device-code`.

も実行してください。サンプルの実行は、各レッスンの手順に従ってください。DevUIのポート **8090-8096**, 、A2Aの
サーバーポート **9000**, 、ChatKitのポート **3000** および **8001** は自動的に転送されます。
コンテナーのセットアップ中にエージェントが起動されたり、Azureリソースがプロビジョニングされたりすることはありません。

レッスン4では、バックエンド、ホステッドエージェント、フロントエンド用の追加依存関係が必要です。レッスンの
[セットアップ手順](./lesson-4-agentdeployment/README.md)に従い、Pythonコンポーネントごとに個別の
仮想環境を使用して、それぞれが独自の要件を使うようにしてください。
フロントエンドのパッケージは、そのフロントエンドディレクトリから `npm ci`
を使ってインストールします。

開発コンテナーのPython 3.12で、コースのサンプルとChatKitを実行できます。
ただし、ホステッドランタイム自体には、Python 3.13を使うDockerfileまたはレッスンの `azd` ソース
デプロイを使用してください。どちらも開発コンテナーとは別にランタイムを選択します。

ブラウザー上のGitHub Codespacesを使う場合は、そのディレクトリからフロントエンドを起動し、
転送されたホスト名を明示的に許可するために、次を実行してください。
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

このコンテナーはホストのDockerデーモンにアクセスして、レッスン4のイメージをビルドできます。
Dockerへのアクセスによってホストのデーモンを制御できるため、信頼できるリポジトリだけを開いてください。
Azureの資格情報はホストからマウントされません。コンテナーを再ビルドした
後、もう一度サインインしてください。既存の `.env` ファイルがコンテナーのセットアップによって上書きされることはありません。

> **💰 費用とクリーンアップ.** 実習レッスンでは、実際のAzureリソースが作成されます。Microsoft Foundryの
> プロジェクト、モデルのデプロイ、ベクトルストア、さらに (レッスン4～6では) ホステッドエージェントとツールボックスも作成されます。
> これらのリソースが存在する間は費用が発生する可能性があります。レッスンまたはコースを終えたら、
> 不要になったリソースを削除してください。最も簡単な方法は、すべてを専用のリソース
> グループに配置し、完了したらグループ全体を削除することです。
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundryポータルから、個々のエージェント、ベクトルストア、ツールボックスを削除することもできます。

> **モデルに関する注意事項.** このコースでは、すべてのモデルを **Microsoft Foundry**. 経由で提供します。 <strong>使用</strong>
> していません *GitHub Modelsは、*, 2026年7月30日に廃止された **ためです。** — Microsoft Foundryが
> 正式な移行先です。GitHub Modelsを呼び出す古いコードがある場合は、代わりにFoundryの
> モデルデプロイを指定してください。

まずは [エージェントの種類を選ぶ](./lesson-1-agent-design/README.md#choosing-an-agent-type)
を参照して、Foundryのプロンプトエージェントとホステッドエージェント、Microsoft Copilotハーネスの **(プレビュー)** （
Foundry内）、およびMicrosoft 365 Copilotエージェントを比較してください。このコースでは、Developer Onboarding Agentの
ロジックをコード内に保持しつつ、Foundryで本番環境のホスティングを管理します。

コード上の違いを確認するには、 [保存済みプロンプトエージェントとマネージドハーネスのラボ](./lesson-2-agent-development/saved-agents/README.md)を実行してください。既定のプロンプトエージェントはオンボーディングのチェックリストを返します。ハーネスの例では、そのチェックリストを会話ワークスペースに保存し、次のターンで読み込みます。次の場合は、 [レッスン4](./lesson-4-agentdeployment/README.md) を使用してください。Foundryで独自のPythonプロセスを実行する必要がある場合です。モデル、ツール、またはプレビューランタイムを選択する前に、 [Foundryの利用可能状況の表](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) を確認してください。

## 🗃️ レッスン

| <strong>レッスン</strong>         | <strong>説明</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [エージェントの設計](./lesson-1-agent-design/README.md)       | 「Developer Onboarding」エージェントのユースケースの紹介と、効果的なエージェントの設計方法  |
| [エージェントの開発](./lesson-2-agent-development/README.md)  | Microsoft Agent Frameworkを使用して (MAF)新しい開発者のオンボーディングを支援する、専門エージェントのセットを構築します。       |
| [エージェントの評価](./lesson-3-agent-evals/README.md)  | Microsoft Foundryを使用して、AIエージェントのパフォーマンスと改善方法を確認します。 |
| [エージェントのデプロイ](./lesson-4-agentdeployment/README.md)   | Microsoft FoundryのホステッドエージェントとOpenAI ChatKitを使って、AIエージェントを本番環境にデプロイする方法を確認します。       |
| [本番環境のホステッドエージェント](./lesson-5-hosted-agents-production/README.md)   | ホステッドエージェントをエンタープライズの本番環境に導入します。ホステッドエージェントとCapability Hosts、独自ストレージの持ち込み、メモリ、ガバナンスを扱います。       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | ツールを一度定義して一元管理します。ツールボックスを構築し、1つのMCPエンドポイントを介してエージェントから利用し、安全にバージョン管理できます。       |
| [マルチエージェントとA2A](./lesson-7-multi-agent-a2a/README.md)   | エージェントをネットワークサービスとして構成します。オープンなAgent-to-Agent (A2A) プロトコルを介してエージェントを公開し、リモートエージェントをピアとして利用します。       |
| [独自のAKSでホストされるエージェント (プレビュー)](./lesson-8-hosted-agents-on-aks/README.md)   | 自分で運用するKubernetesクラスターでホスト型エージェントを実行します。独自のAKS、共有運用モデル、クラスターの事前チェック、デプロイ手順を紹介します。       |
| [Agent Optimizer (プレビュー)](./lesson-9-agent-optimizer/README.md)   | 評価に基づく反復でエージェントを改善します。ベースラインを採点し、Agent Optimizerに候補を提案させ、最良の候補を確認して適用します。       |
| [ルーティン (プレビュー)](./lesson-10-routines/README.md)   | スケジュールまたはイベントに応じてエージェントを実行し、実行履歴を確認し、トークンを消費しないようルーティンを削除します。       |
| [音声エージェント](./lesson-11-voice-agents/README.md)   | エージェントに声を与えます。マネージド音声エージェントを作成し、マイクを使わずPythonから会話し、イベントフロー、レイテンシ、セキュリティを確認します。       |
| [本番環境の監視](./lesson-12-production-monitoring/README.md)   | リリース後のエージェントを運用します。トレースをApplication Insightsに送信し、KQLでクエリを実行し、継続的評価でライブトラフィックを採点します (プレビュー).       |
| [エージェントのCI/CD/エージェントのCI/CD](./lesson-13-agent-cicd/README.md)   | エージェントのデグレードを防ぎます。GitHub Actionsで評価とスモークテストを実行し、テスト済みバージョンを本番環境に昇格します。       |
| [メモリとスキル (プレビュー)](./lesson-14-memory-and-skills/README.md)   | 会話をまたいでエージェントに長期記憶を持たせ、エージェントに追加できる再利用可能なバージョン管理済みスキルをパッケージ化します。       |


## サンプルを検証する

この [コース検証ワークフロー](../../.github/workflows/smoke-test-hosted-agent.yml) は、プルリクエスト、 `main`へのプッシュ時、および毎週実行されます。毎週の実行では、依存関係、新しいazdまたはFoundry拡張機能のリリース、移動したドキュメントなど、このリポジトリ外の変更も検出します。これらのジョブではパッケージのインストールにネットワークアクセスが必要ですが、 **Azureアカウント、モデルのデプロイ、PAT、実際の `.env`**.

| 確認項目 | ローカルで再現する |
| --- | --- |
| Pythonサンプルの動作とSDKの互換性 | 次の <strong>個別の仮想環境</strong> をリポジトリのルートに作成して使用します（ (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13。実行環境に合わせてください）。それぞれで、)を実行し、 `lesson-4-agentdeployment/chatkit-server` (3.12)を実行してから、 `python -m pip install -r requirements.txt`, `python -m pip check`を実行します。 `python -m unittest discover -v -s tests`. |
| 開発コンテナー | CIでは完全な `.devcontainer` 構成を、その機能と `postCreateCommand`を含めてビルドし、その後 `python -m pip check` とルートのテストスイートを、コースの仮想環境内で `vscode` として実行します。再現するには、VS CodeまたはCodespacesで開発コンテナーを再ビルドし、そのターミナルでこれらのチェックを実行します。リポジトリのコントラクトテストでは、PythonのバージョンがコースのCIマトリックスと一致していることも必要です。 |
| リポジトリのコントラクト | ルートのテストスイートの一部です (`tests/test_repository_contracts.py`)。azd定義が存在しないエントリポイント、Dockerfile、またはプロジェクトフォルダーを参照している場合、ドキュメントに記載されていない変数を読み込む場合、またはCIで実行されないテストスイートがある場合に失敗します。また、ソース内の廃止済みモデル、レガシークライアント、実際の識別子やシークレットもスキャンします。 |
| ChatKitフロントエンド | から、 `lesson-4-agentdeployment/chatkit-server/frontend`を実行し、 `npm ci` と `npm run build` をNode.js 22で実行します。 |
| デプロイ用パッケージ | CIでは、オプションのレジストリ用Bicepをコンパイルし、固定されたrequirementsを使用してLesson 4のホスト型エージェントとLesson 8のAKSエージェントのDockerイメージをビルドし、各環境で `/readiness` をプローブします。さらに、 `azd ai agent doctor --local-only` ごとに、ルーティング不可能なテストエンドポイントを使用して `azure.yaml` を、コース内の (ホスト型、マネージドハーネスと [AKSホスト型](./lesson-8-hosted-agents-on-aks/README.md) の両方で実行します)。プルリクエストでは固定されたazdおよび拡張機能のバージョンを使用し、 (`.github/azd-extensions.txt`)毎週の実行では最新バージョンもインストールします。 `azd ext install microsoft.foundry`エージェントはデプロイしません。 |
| ワークフロー構文 | CIでは、コースのワークフローとLesson 13のデプロイおよび評価テンプレートに対してactionlintを実行します。ローカルでは、 `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| ドキュメントに記載されたazdコマンド | `python .github/scripts/check_azd_docs.py` がMarkdownの例とGitHub Actionsの `run:` ブロックを検査し、インストール済みCLIに `azd` コマンド、サブコマンド、またはフラグが存在しない場合に失敗します。 `.github/azd-extensions.txt`に記載された拡張機能をインストールした後に実行してください。サインインは不要です。 |
| モデルのライフサイクル | 毎週の実行では、 `python .github/scripts/check_model_lifecycle.py` ソースに記載されているすべてのモデルを、 [Learnの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)と照合します。廃止の180日前に警告し、60日前に失敗します。 |
| ドキュメントと構文 | CIでは、追跡対象のPythonファイルをコンパイルし、ソースMarkdown内のローカルパス、アンカー、公開リンクを確認します。生成された翻訳は編集しません。 |

**Azureが必要なもの:** ローカルチェックでは、モデルが利用者のリージョンで使用可能か、IDがデータを読み取れるか、エージェントが有用な回答を返すかを確認できません。 <strong>既存の</strong> デプロイをスモークテストするには、 **Foundryコース検証 → ワークフローを実行** を `main`で実行します。 `hosted`, `prompt`を選択するか、 `harness` 対応するエージェント名を指定します。プロンプト/ハーネスチェックでは、保存済みのランタイムを検証し、エージェントスコープのResponsesエンドポイント経由でプロンプトを送信して、空でないテキストが完了状態で返されることを確認し、会話をクリーンアップします。ホスト型チェックでは、 [Lesson 4のスモークケース](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)を使用します。どちらのジョブもエージェントをデプロイしません。

リポジトリ変数 `FOUNDRY_PROJECT_ENDPOINT`とシークレット `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` および `AZURE_SUBSCRIPTION_ID` を設定して、 [OIDCフェデレーションされたGitHub ID](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) に **Foundry User** テストプロジェクトへのアクセス権を付与します。モデルやツールの呼び出しには料金が発生する場合があります。品質評価には [Lesson 3](./lesson-3-agent-evals/README.md) を使用してください。スモークテストに成功しても、品質スコアにはなりません。

## 🎒 その他のコース

私たちのチームはほかにもコースを制作しています! こちらをご覧ください:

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
 
### コア学習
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

このプロジェクトでは、貢献や提案を歓迎しています。ほとんどの貢献には、
コントリビューターライセンス契約 (CLA) に同意し、貢献を許諾する権利を有していること、また実際に
貢献を使用する権利を当社に付与することを表明していただく必要があります。詳細については、 <https://cla.opensource.microsoft.com>.

プルリクエストを送信すると、CLAボットが自動的に、
CLAの提出が必要かどうかを判断し、PRに適切な表示を追加します (（例: ステータスチェック、コメント）。)ボットの指示に従ってください。CLAを採用しているすべてのリポジトリで必要となる手続きは、1回だけです。
このプロジェクトでは、

を採用しています。 [Microsoftオープンソース行動規範](https://opensource.microsoft.com/codeofconduct/).
詳細については、 [行動規範に関するFAQ](https://opensource.microsoft.com/codeofconduct/faq/) をご覧いただくか、
お問い合わせください: [opencode@microsoft.com](mailto:opencode@microsoft.com) ご質問やご意見があればお寄せください。

## 商標

このプロジェクトには、プロジェクト、製品、サービスの商標またはロゴが含まれている場合があります。Microsoftの商標やロゴを許可を得て使用する場合は、
に従う必要があります。
[Microsoftの商標およびブランドのガイドライン](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
このプロジェクトの改変版でMicrosoftの商標やロゴを使用する場合、混乱を招いたり、Microsoftが後援していると誤解させたりしてはなりません。
第三者の商標やロゴを使用する場合は、その第三者のポリシーに従う必要があります。

## ヘルプを受ける

行き詰まった場合や、AIアプリの構築について質問がある場合は、こちらにご参加ください:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

製品へのフィードバックや、構築中にエラーが発生した場合はこちらをご覧ください:

[![Microsoft Foundry開発者フォーラム](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->