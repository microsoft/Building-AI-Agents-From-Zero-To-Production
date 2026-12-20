# レッスン 2 エージェントの開発

レッスン 1 では、オンボーディングの質問をツールに対応付けました。ここでは、最初のローカルエージェントを設定し、従業員ディレクトリの情報と回答を照合し、コーディネーターがリクエストを専門エージェントに引き継ぐ様子を確認します。

## ツールとセットアップ手順

### Microsoft Foundry

サンプルは Python プロセス内で実行され、 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) をモデルの推論とホストされたツールに使用します。DevUI を開いても、エージェントはデプロイされません。メッセージの送信やファイルの保存には料金が発生する場合があります。

### OpenAI モデル

このコースのエージェントコードサンプルは、OpenAI モデルを [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

に従って [Microsoft Foundry リソースをセットアップする](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) をデプロイし、チャット用に `gpt-5.1` をデプロイします。コーディングのリクエストには、同じプロジェクトで `gpt-5-codex` もデプロイしてください。 <strong>デプロイ名</strong>, を記録してください。モデル名と同じである必要はありません。

### Microsoft Agent Framework

前述のとおり、 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) を使って AI エージェントを作成し、オーケストレーションします。

リポジトリのルートで、 **Python 3.12 以降** を使って仮想環境を作成し、有効化します。次に、バージョンが固定されたコース用パッケージをインストールします。

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure で認証する

エージェントは Azure CLI の認証情報を使って Microsoft Foundry に対する認証を行うため、サンプルを実行する前にサインインする必要があります
(`AzureCliCredential`)。

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

アカウントに **Foundry ユーザー** ロールが割り当てられていることを確認してください。このロールにより、Foundry プロジェクトでエージェントを構築
およびテストできます。このロールは以前、 **Azure AI ユーザー**; と呼ばれていました。ロール ID と基本的な
権限は変更されていません。 [Foundry のロールベースのアクセス制御](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
を参照してください。名称変更の展開中は、ポータルに以前の名前が表示される場合があります。

### .env 変数の設定

このコースのコードサンプルを実行するには、このプロジェクトのルートディレクトリに `.env` ファイルを作成する必要があります。 

簡単に作成するには、用意されている `.env.example` ファイルをコピーします。

```bash
cp .env.example .env
``` 

次のデプロイ設定を入力します。

| 変数 | 内容 | 確認場所 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry の <strong>プロジェクト</strong> エンドポイント。末尾は `/api/projects/<project>` | Foundry ポータル → プロジェクト → <strong>概要</strong> → <em>エンドポイント</em> |
| `FOUNDRY_MODEL` | エージェントが実行時に使用するモデルのデプロイ名 (例： `gpt-5.1`) | Foundry ポータル → <strong>モデルとエンドポイント</strong> |
| `FOUNDRY_CODING_MODEL` | コーディングに使用するデプロイ (既定値は `gpt-5-codex`) | 同じプロジェクト → <strong>モデルとエンドポイント</strong> |

### 従業員ベクトルストアを作成する

従業員エージェント、ハンドオフワークフロー、レッスン 3 では、
Microsoft Foundry <strong>ベクトルストア</strong>. に格納された従業員ディレクトリを検索します。一度作成し、出力された ID を `.env`
にコピーして、 `VECTOR_STORE_ID` (をリポジトリのルートから実行し、 `.env`):

```bash
python setup_vector_store.py
```

両方のセットアップ方法は同じ [`data/employees.md`](../data/employees.md) を新しいストアにアップロードします。実行するのはどちらか一方だけにしてください。独自のストレージアカウントを使う場合は、 [ファイル検索のアクセス許可](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)を確認してください。これには **Storage Blob Data Contributor** （アップロード用）が含まれます。

### サンプルを実行する

各エージェントはそれぞれ独自のローカル DevUI を実行します。たとえば、次のようにします。

```bash
python lesson-2-agent-development/employee-search-agent.py
```

開いてください `http://localhost:8090`。DevUI でベアラートークンを求められた場合は、Azure や GitHub の認証情報ではなく、ターミナルに表示された **ローカル DevUI トークン** を貼り付けます。「AI Engineering Team のマネージャーは誰ですか？」と質問し、回答を [`data/employees.md`](../data/employees.md)と照合してください。Ctrl+C でサーバーを停止します。レッスン 3 でもベクトルストアを再利用してください。コースを終えたら、プロジェクトからベクトルストアとアップロードしたファイルを削除してください。

## このレッスンのエージェント

各サンプルは、Microsoft Agent Framework で構築されたスタンドアロンのエージェントです。これらを組み合わせて、
設計したシナリオを [レッスン 1](../lesson-1-agent-design/README.md):

| サンプル | レッスン 1 のシナリオ | 使用するツール | ポート |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | シナリオ 1 — 従業員検索 | Foundry ホスト型 <strong>ファイル検索</strong> （ベクトルストアを対象） | 8090 |
| `task-recommendation-agent.py` | シナリオ 2 — タスクの推奨 | **GitHub MCP** サーバー (ホスト型 MCP ツール) | 8095 |
| `azure-learning-agent.py` | シナリオ 3 — コードアシスタント (調査) | **Microsoft Learn MCP** サーバー (ホスト型 MCP ツール) | 8092 |
| `coding-agent.py` | シナリオ 3 — コードアシスタント (コーディング) | コーディングモデルを直接使用。Code Interpreter ツールは使用しない | 8093 |
| `learning-recommendation-agent.py` | サポートエージェント | Learn MCP + 推論 | 8091 |
| `agent-orchestration.py` | 人事、学習、コーディングに関する質問を振り分ける (GitHub は呼び出さない) | マルチエージェント <strong>ハンドオフ</strong> オーケストレーション | 8094 |

ハンドオフを試すには、 `python lesson-2-agent-development/agent-orchestration.py` を起動し、ポート 8094 を開きます。「HTTP トリガーを使う Azure Function の Python サンプルを見せて」と質問します。まずトリアージがドキュメントを確認するために学習エージェントへ、続いてコードスニペットを作成するためにコーディングエージェントへ引き継ぐ様子を確認してください。生成されたコードは、自分で実行する前に確認してください。

> **タスク推奨エージェントに関する注意.** `task-recommendation-agent.py` には、
> `GITHUB_PERSONAL_ACCESS_TOKEN` が必要です。 `.env` (で作成してください
> <https://github.com/settings/personal-access-tokens/new>)。このエージェントは、指定したリポジトリにおける開発者の最近の
> GitHub コミットと未解決の Issue を読み取ります。有効期間が短く、読み取り専用の
> トークンを使用し、 **Contents** と **Issues** へのアクセスを、対象のリポジトリのみに許可してください。
> エージェントは Foundry 経由でトークンを GitHub に転送します。DevUI に貼り付けないでください。

これらのプロセス内エージェントと、Foundry のバージョン管理されたリソースを比較するには、 [保存済みプロンプトエージェントと Microsoft Copilot ハーネスのサンプル](./saved-agents/README.md)に進んでください。ユーザーが入力する代わりにエージェントと会話できるようにする方法については、 [レッスン 11：音声エージェント](../lesson-11-voice-agents/README.md).

## リソース

- [Foundry Agent Service の概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service のプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [プロンプトエージェントで Microsoft Copilot ハーネスを使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ハーネスの発表とホスト型エージェントの回復性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio の Microsoft Copilot ハーネスを利用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot 向けの宣言型エージェントとカスタムエンジンエージェントの比較](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework と Foundry Agent Service の統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry のロールベースのアクセス制御](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->