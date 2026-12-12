# レッスン 2 エージェント開発

レッスン 1 では、オンボーディングに関する質問をツールに対応付けました。ここでは、最初のローカルエージェントを設定し、従業員ディレクトリを使って回答を検証し、コーディネーターがリクエストを専門エージェントに引き継ぐ方法を確認します。

## ツールとセットアップ手順

### Microsoft Foundry

サンプルは Python プロセス内で実行され、 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) をモデル推論とホスト型ツールに使用します。DevUI を開いても、エージェントはデプロイされません。メッセージの送信やファイルの保存には料金が発生する場合があります。

### OpenAI モデル

このコースのエージェントコードサンプルは、OpenAI モデルを次のサービス経由で使用するよう設定されています。 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

次の手順に従ってください： [Microsoft Foundry リソースをセットアップする](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) をデプロイします。 `gpt-5.1` をチャット用にデプロイします。コード作成のリクエストには、同じプロジェクトに `gpt-5-codex` もデプロイします。 <strong>デプロイ名</strong>, を記録してください。モデル名と同じである必要はありません。

### Microsoft Agent Framework

前述のとおり、ここでは [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) を使って AI エージェントを作成し、オーケストレーションします。

リポジトリのルートから、次のバージョンの **Python 3.12 以降** を使って仮想環境を作成し、有効化します。次に、バージョンを固定したコース用パッケージをインストールします：

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure で認証する

エージェントは Azure CLI の認証情報を使って Microsoft Foundry に対して認証するため
(`AzureCliCredential`)、サンプルを実行する前にサインインする必要があります：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

アカウントに **Foundry ユーザー** ロールが Foundry プロジェクトに割り当てられていることを確認してください。これにより、エージェントをビルド
してテストできます。このロールは以前、 **Azure AI ユーザー**; と呼ばれていました。ロール ID と基本的な
権限は変更されていません。名前の変更が展開される間、ポータルに古い名前が表示される場合は、 [Foundry のロールベースのアクセス制御](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
を参照してください。

### .env 変数を設定する

このコースのコードサンプルを実行するには、 `.env` ファイルをこのプロジェクトのルートディレクトリに作成する必要があります。 

手軽に行うには、用意されている `.env.example` ファイルをコピーしてください：

```bash
cp .env.example .env
``` 

次のデプロイ設定を入力します：

| 変数 | 内容 | 確認場所 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry の <strong>プロジェクト</strong> エンドポイント。末尾は `/api/projects/<project>` | Foundry ポータル → プロジェクト → <strong>概要</strong> → <em>エンドポイント</em> |
| `FOUNDRY_MODEL` | エージェントが実行されるモデルのデプロイ名 (例： `gpt-5.1`) | Foundry ポータル → **モデル + エンドポイント** |
| `FOUNDRY_CODING_MODEL` | コード作成に使用するデプロイ (既定値は `gpt-5-codex`) | 同じプロジェクト → **モデル + エンドポイント** |

### 従業員用ベクトルストアを作成する

従業員エージェント、ハンドオフワークフロー、およびレッスン 3 では、次の場所に保存された従業員ディレクトリを検索します：
Microsoft Foundry <strong>ベクトルストア</strong>. 一度作成し、出力された ID を次のファイルにコピーします： `.env`
に、 `VECTOR_STORE_ID` (リポジトリのルートから実行し、 `.env`):

```bash
python setup_vector_store.py
```

2 つのセットアップ用エントリーポイントは、同じ [`data/employees.md`](../data/employees.md) を新しいストアにアップロードします。どちらか一方だけを実行してください。独自のストレージアカウントを使う場合は、 [ファイル検索のアクセス許可](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)（次の権限を含む）を確認してください： **Storage Blob Data Contributor** （アップロード用）。

### サンプルを実行する

各エージェントは、それぞれ独自のローカル DevUI を実行します。例：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

を開きます `http://localhost:8090`。DevUI からベアラートークンを求められた場合は、Azure や GitHub の認証情報ではなく、ターミナルに表示された **ローカル DevUI トークン** を貼り付けます。「AI Engineering Team のマネージャーは誰ですか？」と質問し、回答を [`data/employees.md`](../data/employees.md)と照らし合わせて確認してください。Ctrl+C でサーバーを停止します。レッスン 3 でもベクトルストアを再利用し、コースを終えたらプロジェクトからストアとアップロードしたファイルを削除してください。

## このレッスンのエージェント

各サンプルは、Microsoft Agent Framework で構築された単独で動作するエージェントです。これらを組み合わせて、
で設計したシナリオを実装します： [レッスン 1](../lesson-1-agent-design/README.md):

| サンプル | レッスン 1 のシナリオ | 使用するツール | ポート |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | シナリオ 1 — 従業員検索 | Foundry ホスト型 <strong>ファイル検索</strong> ベクトルストアを検索 | 8090 |
| `task-recommendation-agent.py` | シナリオ 2 — タスクの推奨 | **GitHub MCP** サーバー (ホスト型 MCP ツール) | 8095 |
| `azure-learning-agent.py` | シナリオ 3 — コードアシスタント (リサーチ) | **Microsoft Learn MCP** サーバー (ホスト型 MCP ツール) | 8092 |
| `coding-agent.py` | シナリオ 3 — コードアシスタント (コード) | コーディングモデルを直接使用。Code Interpreter ツールは使用しない | 8093 |
| `learning-recommendation-agent.py` | サポートエージェント | Learn MCP + 推論 | 8091 |
| `agent-orchestration.py` | 人事、学習、コーディングに関する質問を振り分ける (GitHub は呼び出さない) | マルチエージェント <strong>ハンドオフ</strong> オーケストレーション | 8094 |

ハンドオフを試すには、 `python lesson-2-agent-development/agent-orchestration.py` を起動し、ポート 8094 を開きます。「HTTP トリガーを使う Azure Functions の Python の例を見せてください」と質問します。まず学習エージェントに引き継いでドキュメントを確認し、次にコーディングエージェントに引き継いでコード例を作成する流れを確認してください。生成されたコードは、自分で実行する前に確認してください。

> **タスク推奨エージェントについて.** `task-recommendation-agent.py` には、
> `GITHUB_PERSONAL_ACCESS_TOKEN` にあるものが必要です。 `.env` (次の場所で作成してください：
> <https://github.com/settings/personal-access-tokens/new>)。指定したリポジトリにある、開発者の最近の
> GitHub コミットと未解決の issue を読み取ります。有効期間が短い、読み取り専用の
> トークンを使用し、 **Contents** と **Issues** へのアクセスを必要なリポジトリのみに限定してください。
> このエージェントはトークンを Foundry 経由で GitHub に転送します。DevUI に貼り付けないでください。

これらのプロセス内エージェントと、Foundry のバージョン管理されたリソースを比較するには、次に進んでください： [保存済みプロンプトエージェントと Microsoft Copilot ハーネスの例](./saved-agents/README.md)。ユーザーが文字を入力する代わりにエージェントと会話できるようにする方法については、 [レッスン 11：音声エージェント](../lesson-11-voice-agents/README.md).

## リソース

- [Foundry Agent Service の概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service のプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [プロンプトエージェントで Microsoft Copilot ハーネスを使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ハーネスの発表とホスト型エージェントの回復性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio の Microsoft Copilot ハーネスを利用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot の宣言型エージェントとカスタムエンジンエージェントを比較する](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework と Foundry Agent Service の統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry のロールベースのアクセス制御](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->