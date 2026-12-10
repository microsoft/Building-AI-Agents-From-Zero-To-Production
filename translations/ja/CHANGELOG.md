# 変更履歴

「 **Building AI Agents from Zero to Production** 」に関する重要な変更をすべて記録しています。

形式は [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
に基づいています。
このコースはバージョン管理されたソフトウェアパッケージではなく、継続的に更新されるカリキュラムであるため、変更項目はセマンティックバージョン番号ではなく

## 2026年7月13日

### 追加
- <strong>一般公開に向けたリポジトリの整備</strong> — 専用の `.gitignore` を追加して強化
  Python / ノートブック / シークレット / OS セクション (env ファイルの各形式、 `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)をすべて `*.env.example`
  追跡対象にした。さらにこの `CHANGELOG.md`、 `AGENTS.md` コントリビューター向け/エージェントガイドとコース用スキル
  ファイルを追加。

### 変更
- 一般公開に向けてリポジトリを整備：公開ドキュメントから個人情報および実環境の識別情報を削除し、
  (アカウント、プロジェクト、リソースグループ、ID の名前) を削除。また、内部向けの
  モダナイゼーション/ギャップ分析レポートをリポジトリ外に移し、 (学習者向けの要約をこの
  変更履歴).

## [2026 Foundry modernisation]

コースを Microsoft Foundry
**2026** プラットフォームに合わせるための、技術、用語、カリキュラム全体の刷新。コードレベルの移行の詳細は `MIGRATION-GUIDE.md` を参照してください。

### 追加
- **レッスン 5 – 本番環境向けホステッドエージェント** (`lesson-5-hosted-agents-production/`)：ホステッドエージェントと
  Capability Hosts、独自の Cosmos DB / ストレージ、 / AI Search、メモリとスレッドの永続化、
  ホステッド MCP の承認ワークフロー、ガバナンスチェックリスト。
- **レッスン 6 – Microsoft Toolbox** (`lesson-6-toolbox/`)：ツールを一度定義して一元管理し、
  実行可能な利用サンプルも追加。これにより (`toolbox_agent.py`) 単一の MCP エンドポイントを介して
  ツールボックスにアクセスします。
- **レッスン 7 – マルチエージェントと A2A** (`lesson-7-multi-agent-a2a/`)：オープンな
  Agent-to-Agent (A2A) プロトコルを介して (`a2a_server.py`) エージェントを公開し、リモートエージェントを対等なエージェントとして利用します
  (`a2a_client.py`)。実環境でエンドツーエンドの検証済み。
- <strong>タスク推薦エージェント</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  では、レッスン 1 のシナリオ 2 を実装し、GitHub のリモート MCP サーバーをツールとして使用。
- <strong>ベクトルストアのセットアップスクリプト</strong> (`setup_vector_store.py`)：ベクトルストアを作成してデータを投入。
  従業員検索エージェントが依存する (ものの、これまで参照されていながら存在しなかった).
- **CI スモークテストと静的チェック** (`.github/workflows/smoke-test-hosted-agent.yml`)： `static` ジョブで
  `py_compile` および markdown-link-check をすべての PR と/プッシュ時に実行。さらに `smoke` ジョブで AI Smoke Test
  アクションをデプロイ済みのホステッドエージェントに対して実行。 (OIDC、 `workflow_dispatch`).
- <strong>前提条件とセットアップのガイダンスを</strong> すべてのレッスンとルート README に追加。
  (Python 3.12 以降、 `az login`、モデルのガイダンス、コストとクリーンアップ).
- <strong>新しい主要ドキュメント</strong>: `MIGRATION-GUIDE.md`.

### 変更
- <strong>名称変更</strong>: *Azure AI Foundry* → **Microsoft Foundry** にコース全体で統一。
- **SDK の移行** 現在の Microsoft Agent Framework のインターフェイスに移行し、サンプルでは
  `agent-framework` `1.2.0` と `FoundryChatClient` および **Responses API**, を、従来の
  以前の `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` パターンに代えて使用。
- <strong>依存関係のバージョンを固定</strong>: `requirements.txt` では、バージョンを固定して `agent-framework`, `agent-framework-foundry`
  および関連パッケージを使用するように変更。バージョン未固定のプレリリースをインストールする方式をやめ、サンプルを再現可能に。
- <strong>環境変数を</strong> 全体で統一し、 `deploy.py`, `agent.yaml`, `main.py` および
  `.env.example` ファイルにも反映。
- README のアーキテクチャ図とエージェントの/シナリオ一覧を、実際に提供されるコードに合わせて書き直し。

### 修正
- ルート README のレッスン 4 へのリンク切れを修正。 (`lesson-4-agentdeployment`).
- 内容が空だったレッスン 3 の README を作成。 (評価とオブザーバビリティ).
- 非推奨となった `asyncio.get_event_loop().run_until_complete` パターンを
  学習推薦エージェント内で置き換え。

### 非推奨化 / 削除
- 廃止された **GPT-4o / GPT-4.1** モデルの使用をすべて削除。チャットと評価のサンプルでは現在
  **gpt-5.1**; を使用し、コーディングのサンプルでは **gpt-5-codex**.
- が **GitHub Models** の提供を終了することを文書化。終了日は (2026年7月30日)。コースではすべてのモデルを
  Microsoft Foundry 経由で提供し、GitHub Models には依存しません。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->