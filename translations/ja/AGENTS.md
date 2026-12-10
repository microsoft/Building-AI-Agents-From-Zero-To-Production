# AGENTS.md

AIコーディングエージェント向けガイダンス (および人間のコントリビューター向け) このリポジトリで作業する方へ。
このリポジトリを変更する自動エージェントの場合は、まずこのファイルを読み、記載の指示に従ってください。

## このリポジトリについて

**Building AI Agents from Zero to Production** は、Microsoft の学習コースです。開発者が AI エージェントを
設計、構築、評価、デプロイ、運用する方法を **Microsoft Foundry** で学び、
**Microsoft Agent Framework (（MAF）)**. 各レッスンで構成される一連の教材です。各レッスンには
`README.md` と実行可能な Python サンプルが含まれます。

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

ルートのドキュメント： `README.md` (ここから始める), `MIGRATION-GUIDE.md` (SDK 移行の詳細), `CHANGELOG.md`.

## 基本ルール

1. **シークレットをコミットしない.** 追跡対象となるのは `*.env.example` ファイルのみです。実際の `.env` ファイルは
   Git で無視されます。サンプルやドキュメントにエンドポイント、キー、トークン、接続文字列をハードコードしないでください。
2. **編集しない `translations/` または `translated_images/`.** これらは
   翻訳用 GitHub Action によって自動生成されます。手動で編集せず、ソースの変更はトップレベルのレッスン
   ファイルのみに加えてください。
3. **非推奨モデルを使用しない.** チャットには **`gpt-5.1`** を使用し、/評価には **`gpt-5-codex`** 、コーディングには
   を <strong>使用</strong> しないでください `gpt-4o`, `gpt-4.1`。また、廃止されたモデルも使用せず、 *GitHub Models*
   (（2026年7月30日に提供終了）) も使用しないでください。すべてのモデルは Microsoft Foundry を通じて提供されます。
4. **現行の SDK API を使用する.** サンプルの対象は `agent-framework` (で固定された `requirements.txt`)
   で、 `FoundryChatClient` および **Responses API**. を使用します。以前の
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` パターンを再導入しないでください。
5. <strong>用語を最新の状態に保つ</strong>: *Microsoft Foundry* (（「Azure AI Foundry」ではない）), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## セットアップ

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

必要なもの： **Python 3.12+**, 、 **Azure CLI**, 、および **Microsoft Foundry** プロジェクトへのアクセス
デプロイ済みの GPT-5 シリーズモデルが必要です。各レッスンの README に、そのレッスン固有の前提条件と必要な環境変数が記載されています。
必要となる環境変数 (レッスンごとの `.env.example` がある場合は参照してください).

## サンプルの実行

レッスン2のサンプルの多くは、ローカルの **DevUI** を専用ポートで起動します (（例：8090～8096）)。A2A
レッスン7のサーバーはポート9000で待ち受けます。正確なコマンドについては、各サンプルの docstring と/README を確認してください
。サンプルは稼働中の Foundry エンドポイントを呼び出すため、有効な `.env` と `az login`.

## 変更の検証

ユニットテストスイートはありません。検証は静的チェックと実環境でのテストで行います：

- **静的チェック (コミット前に必ず合格すること):** すべてのサンプルをバイトコンパイルします。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell の場合：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown リンク:** CI の `static` ジョブでは `markdown-link-check`
  (設定： `.github/workflows/markdown-link-check-config.json`)を検証します。新しい外部リンクを追加する場合は、
  リンク先に到達できることを確認してください (（HTTP 200）。).
- **スモークテスト:** `.github/workflows/smoke-test-hosted-agent.yml` は AI Smoke Test アクションを実行し、
  デプロイ済みのホスト型エージェントを対象にします (`workflow_dispatch`（OIDC)）。実環境でのエージェント実行には Azure へのアクセスが必要です。

CI (`static` ジョブは) を自動検出するため、新しいサンプルを追加しても `.py` ワークフローを編集せずに対象に含まれます。
失敗するコードをコミットしないでください `py_compile`.

## コミット規約

- 変更範囲を絞り、明確な命令形のメッセージでコミットしてください。
- エージェントの支援を受けたコミットには、共同作成者のトレーラーを含めてください：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 生成されたキャッシュ、仮想環境、または `.env` ファイルをコミットしないでください (これらはすべて Git で無視されます).

## 変更内容ごとの場所

| 変更内容 | 場所 |
|--------|----------|
| コースの説明文 / レッスンのテキスト | `lesson-*/README.md` (ソースのみ。決して `translations/`) |
| 実行可能コード | `lesson-*/**.py`, `setup_vector_store.py` |
| 依存関係 | `requirements.txt` (バージョンを固定する) |
| 環境変数のドキュメント | `.env.example`、レッスンごとの `.env.example` |
| CI / 静的チェック | `.github/workflows/` |
| AI アシスタント向けコーススキル | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->