# AGENTS.md

AI コーディングエージェント向けガイダンス (および人間の貢献者向け) このリポジトリで作業する場合のガイダンスです。変更を加える自動エージェントの場合は、
まずこのファイルを読み、記載された指示に従ってください。

## このリポジトリについて

**ゼロから本番環境までの AI エージェント構築** は Microsoft の学習コースです。開発者が
Microsoft Foundry 上で AI エージェントを設計、構築、評価、デプロイ、運用する方法を学びます。 **Microsoft Foundry** を使用し、
**Microsoft Agent Framework (MAF)**. コンテンツは一連のレッスンで構成され、各レッスンには
`README.md` と、実行可能な Python サンプルが含まれています。

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

ルートのドキュメント: `README.md` (ここから始めてください), `MIGRATION-GUIDE.md` (SDK 移行の詳細), `CHANGELOG.md`.

## 基本ルール

1. **シークレットをコミットしない.** 追跡されるのは `*.env.example` ファイルのみです。実際の `.env` ファイルは
   git で無視されます。サンプルやドキュメントにエンドポイント、キー、トークン、接続文字列をハードコードしないでください。
2. **編集しない `translations/` または `translated_images/`.** これらは次の処理で自動生成されます:
   翻訳 GitHub Action。手動で編集しないでください。変更はトップレベルのレッスン
   ファイルにのみ加えてください。
3. **非推奨モデルを使用しない.** チャットには **`gpt-5.1`** を使用し、/評価には **`gpt-5-codex`** 、コーディングには
   決して <strong>使用</strong> しないでください `gpt-4o`, `gpt-4.1`や、廃止されたモデルを導入しないでください。また、 *GitHub Models*
   (は 2026 年 7 月 30 日に廃止されました) — すべてのモデルは Microsoft Foundry を通じて提供されます。モデルは、次の
   [Learn 公開スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 年 12 月 10 日時点では、 `gpt-5-codex` は 2027 年 3 月 17 日に、 `gpt-5.1` は 2027 年 7 月 13 日に廃止されます。週次の
   `check_model_lifecycle.py` 実行では、廃止の 180 日前に警告し、60 日前に失敗します。その場合は、
   後継モデルをデプロイし、既定値を変更し、 `.env.example` ファイルと `azure.yaml` ドキュメントをまとめて更新してから、マージ前に
   各レッスンのライブチェックを再実行してください。
4. **最新の SDK のインターフェイスを使用する.** サンプルは、次でバージョンを固定した Agent Framework コンポーネントパッケージを対象としています: `requirements.txt`
   を使用し、 `FoundryChatClient` と **Responses API**. 古い
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` パターンを再導入しないでください。
5. <strong>用語を最新の状態に保つ</strong>: *Microsoft Foundry* (「Azure AI Foundry」ではありません), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *独自の AKS クラスター上でホストするエージェント (BYO AKS、プレビュー)*.

## セットアップ

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

必要なもの: **Python 3.12+**, と **Azure CLI**, および次のアクセス権: **Microsoft Foundry** プロジェクト
デプロイ済みの GPT-5 シリーズモデルがあること。各レッスンの README には、個別の前提条件と必要な環境変数が記載されています。
必要な (レッスンごとの `.env.example` がある場合は参照してください).

## サンプルの実行

レッスン 2 のサンプルの多くは、専用ポートでローカルの **DevUI** を起動します (（例: 8090～8096）)。A2A の
レッスン 7 のサーバーはポート 9000 で待ち受けます。正確なコマンドとポートは、各サンプルの docstring と/README を確認してください
。サンプルは Foundry のライブエンドポイントを呼び出すため、有効な `.env` と `az login`.

## 変更の検証

README に記載されている [検証コマンドを使用してください](./README.md#validate-the-samples).
。各 Python コントラクトテストスイートは、それぞれの環境で実行してください。 `requirements.txt`.

- **静的チェック (はコミット前に合格する必要があります):** すべてのサンプルをバイトコンパイルします。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell の場合:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown リンク:** CI では、すべてのソース Markdown を lychee でチェックします。ローカルアンカーはオフラインで、公開リンクは
  でチェックしてください `.github/lychee.toml`.
- **オフラインコントラクトテスト:** `tests/test_repository_contracts.py` azd が
  `azure.yaml` 存在しないプロジェクト、エントリーポイント、Dockerfile を参照している場合、README に記載されていない変数を読み取る場合、または
  `.env.example` に記載がない場合、あるいは CI マトリックスにテストスイートがない場合、ビルドを失敗させます。また、ソースをスキャンし、
  廃止モデル、旧式のクライアント、GitHub Models エンドポイント、実際の識別子やシークレットを検出します。エラーメッセージには
  一致した値ではなく、ファイル名とルールが示されます。
- **azd の定義と、ドキュメントに記載されたコマンド:** では、 `manifests` CI ジョブが次に記載されている azd 拡張機能をインストールし、
  で、 `.github/azd-extensions.txt`をすべての `azd ai agent doctor --local-only` ごとに実行し、 `azure.yaml` 見つかったものに対して
  を実行します。これは Markdown の例と `python .github/scripts/check_azd_docs.py`を検証し、
  GitHub Actions `run:` のブロックで、インストール済みの `azd` CLI に存在しないコマンド、サブコマンド、フラグを検出します。プルリクエストでは固定された azd と
  拡張機能のバージョンを使用します。週次スケジュールでは最新リリースも実行するため、上流の変更を学習者に反映する前に検出できます。
  この仕組みでは、上流の変更が学習者に届く前に検出されます。意図的に廃止済みコマンドを例示する場合は、 (`azd ext install
  microsoft.foundry`)を
  `docs-check: skip` コードブロックの直前の行に置いて、その例を除外してください。
  ローカルでは、同じ拡張機能をインストールしてから、リポジトリのルートでスクリプトを実行してください。
- **モデルのライフサイクル:** は週次スケジュールと手動実行で行われ、 (プルリクエストでは実行されません。
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` を読み取り、ソースで使われているすべてのモデル名を検出して、Learn の廃止スケジュールと照合します。廃止の 180 日前に警告し、
  廃止の 60 日前、またはモデルの廃止後に失敗します。コースで使用を禁止しているモデルは対象外です。
  コースで禁止されているモデルは無視されます。
- **スモークテスト:** `.github/workflows/smoke-test-hosted-agent.yml` 既存のホスト型環境、
  既定のプロンプト、またはマネージドハーネスのデプロイを呼び出せます (`workflow_dispatch` 上の `main`で実行します。OIDC を使用します).
  。PR チェックに Azure の認証情報やデプロイは必要ありません。AKS ホスティングのレッスンは
  (レッスン 8) オフラインのみで対象となり、ユニットテストと `azd ai agent doctor --local-only`.

CI は自動的に `.py` ファイルと `azure.yaml` 定義を検出するため、
ワークフローを編集しなくても新しいサンプルが対象になります。新しいテストスイートを追加する場合は、 (その `tests/` フォルダーの隣にある `requirements.txt`) にエントリーを 1 つ追加する必要があります。追加されるまでコントラクトテストは失敗します。
`python-samples` 失敗するコードをコミットしないでください。
`py_compile`.

## コミットの規約

- 明確で命令形のメッセージを付け、対象を絞ったコミットを作成してください。
- エージェントの支援を受けたコミットには、共著者トレーラーを追加してください:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
生成されたキャッシュ、仮想環境、または `.env` ファイルをコミットしないでください (いずれも git で無視されます).

## 変更内容ごとの編集場所

| 変更内容 | 場所 |
|--------|----------|
| コースの説明文 / レッスンのテキスト | `lesson-*/README.md` (ソースのみ — 決して `translations/`) |
| 実行可能なコード | `lesson-*/**.py`, `setup_vector_store.py` |
| 依存関係 | `requirements.txt` ファイル (バージョンを固定してください). Dependabot は週ごとにグループ化された更新を作成します。コースの検証ワークフローに合格した場合にのみマージしてください |
| 環境変数のドキュメント | `.env.example`、レッスンごとの `.env.example` |
| CI / 静的チェック | `.github/workflows/` |
| AI アシスタント向けのコーススキル | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->