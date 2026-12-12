# AGENTS.md

AI コーディングエージェント向けガイダンス (および人間の貢献者向け) このリポジトリで作業する人向けです。このリポジトリで変更を加える
自動エージェントの場合は、まずこのファイルを読み、従ってください。

## このリポジトリについて

**Building AI Agents from Zero to Production** は Microsoft の学習コースです。開発者に
AI エージェントを設計、構築、評価、デプロイ、運用する方法を教えます **Microsoft Foundry** 上で
**Microsoft Agent Framework (MAF)**. コンテンツは一連のレッスンとして構成されており、それぞれに
`README.md` と実行可能な Python サンプルが含まれています。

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

ルートのドキュメント: `README.md` (まずここから), `MIGRATION-GUIDE.md` (SDK 移行の詳細), `CHANGELOG.md`.

## 重要なルール

1. **シークレットを絶対にコミットしない.** 追跡対象は `*.env.example` ファイルのみです。実際の `.env` ファイルは
   git で無視されます。サンプルやドキュメントにエンドポイント、キー、トークン、接続文字列をハードコードしないでください。
2. **編集しない `translations/` または `translated_images/`.** これらは
   翻訳 GitHub Action によって自動生成されます。手作業で編集せず、ソースの変更はトップレベルのレッスン
   ファイルのみで行ってください。
3. **非推奨モデルを使わない.** チャットには **`gpt-5.1`** を使用し、評価には/、コーディングには **`gpt-5-codex`** を使用してください。
   使用 <strong>しないで</strong> ください `gpt-4o`, `gpt-4.1`や、その他の提供終了モデルを導入したり、 *GitHub Models*
   (（2026 年 7 月 30 日に提供終了）を使用したりしないでください) — すべてのモデルは Microsoft Foundry を通じて提供されます。モデルの提供終了は
   [Learn の公開スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 年 12 月 10 日時点では、 `gpt-5-codex` は 2027 年 3 月 17 日に、 `gpt-5.1` は 2027 年 7 月 13 日に提供終了します。週次の
   `check_model_lifecycle.py` 実行では 180 日前に警告し、60 日前に失敗します。その場合は、
   後継モデルをデプロイし、デフォルト設定、 `.env.example` ファイル、 `azure.yaml` ドキュメントをまとめて変更し、マージ前に
   レッスンのライブチェックを再実行してください。
4. **現行の SDK API を使用する.** サンプルは、 `requirements.txt`
   で固定された Agent Framework コンポーネントパッケージを対象とし、 `FoundryChatClient` および **Responses API**. を使用します。古い
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` パターンを再導入しないでください。
5. <strong>用語を最新に保つ</strong>: *Microsoft Foundry* (「Azure AI Foundry」ではない), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *独自の AKS クラスター上のホステッドエージェント (BYO AKS、プレビュー)*.

## セットアップ

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

要件: **Python 3.12+**, 、 **Azure CLI**, 、および **Microsoft Foundry** プロジェクトへのアクセス
デプロイ済みの GPT-5 シリーズモデルが必要です。各レッスンの README には、それぞれの前提条件と必要な環境変数が記載されています
。 (レッスンごとの `.env.example` がある場合は参照してください).

## サンプルの実行

レッスン 2 のサンプルの多くは、ローカルの **DevUI** を専用ポートで起動します (（例: 8090～8096）)。レッスン 7 の A2A
サーバーはポート 9000 で待ち受けます。正確なコマンドは、各サンプルの docstring と/README で確認してください
。サンプルは Foundry のライブエンドポイントを呼び出すため、有効な `.env` と `az login`.

## が必要です

変更の検証 [README の検証コマンド](./README.md#validate-the-samples).
を使用してください。各 Python コントラクトテストスイートは、それぞれの環境で実行します。 `requirements.txt`.

- **静的ゲート (はコミット前に合格する必要があります):** すべてのサンプルをバイトコンパイルします。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell の場合:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown リンク:** CI はすべてのソース Markdown を lychee でチェックします。ローカルアンカーはオフラインで、公開リンクは
  を使って確認します `.github/lychee.toml`.
- **オフラインのコントラクトテスト:** `tests/test_repository_contracts.py` azd の
  `azure.yaml` が存在しないプロジェクト、エントリポイント、Dockerfile を参照している場合、README または
  `.env.example` に記載されていない変数を読み取る場合、あるいは CI マトリックスにテストスイートがない場合、ビルドを失敗させます。また、ソース内の
  提供終了モデル、旧式クライアント、GitHub Models エンドポイント、ライブ識別子やシークレットもスキャンします。エラー
  メッセージにはファイル名とルールが示され、一致した値は表示されません。
- **azd の定義とドキュメントに記載されたコマンド:** については、 `manifests` CI ジョブが
  に記載された azd 拡張機能をインストールし、 `.github/azd-extensions.txt`を実行し、すべての `azd ai agent doctor --local-only` で `azure.yaml` を実行します
  。さらに `python .github/scripts/check_azd_docs.py`も実行し、Markdown の例と
  GitHub Actions `run:` ブロックで使われている `azd` コマンド、サブコマンド、フラグが、インストール済みの
  CLI に存在するかを確認します。プルリクエストでは固定バージョンの azd と
  拡張機能を使用します。週次スケジュールでは最新リリースも実行するため、上流の変更を学習者に影響する前に検出できます。 (`azd ext install
  microsoft.foundry`)意図的に提供終了コマンドを例示する場合は、コードブロックの直前の行に
  `docs-check: skip` を記述して除外してください。
  ローカルでは同じ拡張機能をインストールしてから、リポジトリのルートでスクリプトを実行します。
- **モデルのライフサイクル:** チェックは週次スケジュールと手動実行で行われます (。プルリクエストでは実行しません。これは
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` を読み取るためです。コースのソースで使用されているすべてのモデル名を検出し、Learn の提供終了スケジュールと照合します。提供終了の 180 日前に警告し、
  60 日前、またはモデル提供終了後に失敗します。コースで禁止されているモデルは無視されます。
  を対象とします
- **スモークテスト:** `.github/workflows/smoke-test-hosted-agent.yml` は、既存のホステッド環境、
  デフォルトのプロンプト、またはマネージドハーネスのデプロイを呼び出す場合があります (`workflow_dispatch` 。 `main`では OIDC を使用します).
  。PR チェックに Azure 資格情報やデプロイは不要です。AKS ホスティングのレッスンは
  (レッスン 8) については、ユニットテストと `azd ai agent doctor --local-only`.

CI は `.py` ファイルと `azure.yaml` 定義を自動検出するため、新しいサンプルもワークフローを編集せずに対象になります。新しいテストスイートを追加する場合は、
そのテストスイートに (対応する `tests/` フォルダーを `requirements.txt`) の隣に作成し、
`python-samples` マトリックスに 1 件登録する必要があります。追加するまでコントラクトテストは失敗します。
`py_compile`.

## コミット規約

- 明確で命令形のメッセージを付け、目的を絞ったコミットを作成してください。
- エージェントの支援を受けたコミットには、共同作成者のトレーラーを含めてください:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 生成キャッシュ、仮想環境、または `.env` ファイルをコミットしないでください (これらはすべて git で無視されます。).

## 変更内容ごとの作業場所

| 変更内容 | 場所 |
|--------|----------|
| コースの説明文 / レッスンのテキスト | `lesson-*/README.md` (ソースのみ — 決して `translations/`) |
| 実行可能なコード | `lesson-*/**.py`, `setup_vector_store.py` |
| 依存関係 | `requirements.txt` ファイル (バージョンを固定してください)。Dependabot は週次で更新をグループ化して作成します。コース検証ワークフローに合格した場合にのみマージしてください |
| 環境変数のドキュメント | `.env.example`、レッスンごとの `.env.example` |
| CI / 静的ゲート | `.github/workflows/` |
| AI アシスタント向けコーススキル | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->