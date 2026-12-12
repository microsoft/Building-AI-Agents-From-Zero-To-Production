# レッスン3：Microsoft Foundryでのエージェント評価

「 **"AIエージェントをゼロから本番環境まで構築する"** コース」の第3レッスンへようこそ!

「 [レッスン2](../lesson-2-agent-development/README.md) 」ではエージェントを構築しました。このレッスンでは
さらに難しい問いへの答え方を学びます。 **エージェントの品質は十分か?** 実行できるエージェントをリリースするのは簡単です。しかし、正しくルーティングし、データに根拠を置き、
ツールを適切に使っているかを把握することが、デモと本番システムを分けるポイントです。
その違いを生み出すのは、まさにこうした点です。

このレッスンでは、次の内容を扱います。

- エージェント評価が重要な理由と、従来のテストとの違い
- 次の違い： <strong>オブザーバビリティ</strong>, <strong>スモークテスト</strong>, と <strong>評価</strong>
- 測定対象となるマルチエージェントのワークフロー
- 組み込みの **Microsoft Foundry 評価器** (関連性、根拠性、ツール呼び出しの正確性、ツール出力の活用度)
- 評価パイプラインの手順を追った解説（場所： [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 実行方法と結果の読み方

---

## エージェントを評価する理由

従来の単体テストでは、 `add(2, 2) == 4`が成り立つことを検証します。エージェントはそうはいきません。同じ
プロンプトでも実行のたびに表現が変わることがあり、ツールの呼び出し順序も異なる場合があります。また、
「正しい」かどうかは真偽値ではなく、程度の問題であることがよくあります。完全一致の文字列を検証することはできません。

そこで、エージェントを次のような <strong>品質特性</strong> に沿って、モデルベースの <em>評価器</em> (（
「LLM-as-a-judge」とも呼ばれます) ）と、ツール使用に関する決定論的なチェックで評価します。これにより、次のようなことがわかります。

- 回答は実際に質問に答えているか (<strong>関連性</strong>)
- 回答は取得したデータに裏付けられているか。それともエージェントが幻覚を起こしたか (<strong>根拠性</strong>)
- エージェントは適切な引数で正しいツールを呼び出したか (<strong>ツール呼び出しの正確性</strong>)
- エージェントはツールの返した内容を実際に活用したか (<strong>ツール出力の活用度</strong>)

### 相互に補完する3つの品質レイヤー

これらは競合する手法ではありません。本番環境のエージェントでは、3つすべてを使います。

| レイヤー | 答える問い | コスト | 実行タイミング | 対象レッスン |
|-------|--------------------|------|--------------|------------|
| **オブザーバビリティ / トレース** | *エージェントは段階ごとに何をしたか?* | テレメトリの取り込みと保持に料金が発生する場合があります | 設定後、本番環境で継続的に | このレッスン |
| <strong>スモークテスト</strong> | *エージェントに接続でき、基本プロンプトに従っているか?* | 1回以上の実際のモデル呼び出し | このコースではデプロイ後に手動で実行 | [レッスン4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評価</strong> | *回答の <strong>品質は</strong> どの程度か?* | 低速で、モデルの利用量に応じて課金 | 必要に応じて / 夜間 / リリース前 | このレッスン |

スモークテストが答えるのは「壊れていないか？」、評価が答えるのは「品質は十分か？」です。両方が必要です。

---

## 前提条件

1. 完了済みの [レッスン2](../lesson-2-agent-development/README.md) (エージェントとベクターストア).
2. 次のものを用意してください。 **Microsoft Foundry** プロジェクトと、 **Foundry User** ロール、および評価を行うためのチャットデプロイ。 [クラウド評価の前提条件](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** で認証済みであること。 `az login`.
4. **Python 3.12+** と、レッスン2の仮想環境が有効になっていること。リポジトリのルートから実行します。

   ```bash
   python -m pip install -r requirements.txt
   ```

5. リポジトリのルートにある `.env`:

   | 変数 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundryプロジェクトのエンドポイント (`https://<account>.services.ai.azure.com/api/projects/<project>`)。エージェントの `FoundryChatClient` <strong>および</strong> 評価ヘルパーによって読み取られます。 |
   | `FOUNDRY_MODEL` | エージェントが <strong>実行に</strong> 使用するモデルのデプロイ (例： `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | コーディング要求用のデプロイ (の既定値です。 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | レッスン2で作成した従業員ディレクトリのベクターストア |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 評価器が使用するモデルのデプロイ <strong>先頭が</strong> (の既定値です。 `FOUNDRY_MODEL`。続いて `gpt-5.1`) |

> 評価器自体もモデルを使って動作するため、 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> は評価に使うデプロイを指定します。エージェントが使用するモデルと同じである必要はありません。
> エージェントが使用するモデルと同じである必要はありません。

---

## 評価対象のワークフロー

何かを評価するには、まずそれを実行する必要があります。このレッスンでは、 <strong>開発者オンボーディング</strong>
のマルチエージェント・ワークフローを再利用します。 <strong>トリアージ</strong> コーディネーターが3人の専門エージェントに引き継ぎます。

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

このワークフローは、Microsoft Agent Frameworkの <strong>ハンドオフ</strong> オーケストレーションで構築されています。評価の要点は、
ということです。 **すべてのエージェントターンがサーバー側に永続化され、** で識別されます。
`response_id`そのIDを評価サービスに渡します。

---

## 評価パイプラインの手順

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) は6つのステップからなるパイプラインを実装します。各ステップの内容と
その理由を説明します。

### ステップ1 — ワークフローを実行し、応答IDを追跡する

サンプルでは、 `store=True` を各エージェントの既定のオプションに渡して実行します。 `workflow.run(query, stream=True)`。各エージェントについて、個別の `AgentResponseUpdate.response_id`を記録します。応答IDは、会話全体ではなく、保存された1つのモデル応答を識別します。永続化された応答は、評価の生の
素材です。評価するのは、 <em>実際の</em> 本番環境を想定した応答であり、再生成された
応答ではありません。

### ステップ2 — 取得内容を要約する

簡単な要約に、各エージェントが生成した応答数が表示されます。これにより、評価対象のエージェントが
実際に実行されたことを確認できます。

### ステップ3 — 最終応答を取得する

各エージェントの最後の `response_id` 応答は、プロジェクトのOpenAI互換
クライアント (`project_client.get_openai_client().responses.retrieve(...)`) を通じて取得され、評価対象となる
テキストをプレビューできます。

### ステップ4 — 評価を作成する

評価は、次の4つの **Foundry組み込み評価器**:

| 評価器 | `evaluator_name` | 測定内容 |
|-----------|------------------|------------------|
| 関連性 | `builtin.relevance` | 応答はユーザーの要求に答えているか |
| 根拠性 | `builtin.groundedness` | 応答は取得した/ツールデータ (に裏付けられており、幻覚ではないか)? |
| ツール呼び出しの正確性 | `builtin.tool_call_accuracy` | 適切な引数で正しいツールが呼び出されたか |
| ツール出力の活用度 | `builtin.tool_output_utilization` | エージェントは回答でツールの結果を実際に活用したか |

各評価器は、 `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **で指定されたデプロイを使って初期化されます。?** なぜこの4つなのか *関連性と根拠性は、*; 回答の品質を測定します。2つのツール
> 評価器は <em>エージェント的な振る舞い</em> を測定します。これは、従来のNLP指標ではまったく捉えられない部分です。
> ツールを使うマルチエージェントシステムでは、実際のリグレッションが見つかるのはツール指標であることがよくあります。

### ステップ5 — 評価を実行する

取得した `response_id`はデータソースとして `evals.runs.create(...)` に渡されます。
サービスは保存された各応答を、すべての評価器で再評価します。

### ステップ6 — 監視して結果を読む

完了すると、サンプルは結果数と
**`report_url`** を出力します。これはFoundryポータルへのディープリンクで、指標ごとのスコア、
合格数/、不合格数、個別に評価された応答を確認できます。失敗またはキャンセルされた実行ではエラーが発生します。サンプルは15分後にポーリングを停止しますが、クラウドでの実行を <strong>キャンセル</strong> するわけではありません。出力されたIDを使ってポータルで確認してください。

---

## 実行する

```bash
python lesson-3-agent-evals/agent-evals.py
```

既定では、最初のサンプルクエリを評価します。
(`"I'm new here! Has anyone worked at Microsoft here?"`)学習用とコーディング用のサンプルクエリがあと2つ
に含まれています。 `run_evaluation_workflow()` 変数を切り替えて、 `query` 1回の実行でより多くのエージェントを動かすルーティングシナリオを試してください。
1回の実行でより多くのエージェントを動かすルーティングシナリオを試してください。

コンソールには次のように表示されます。

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## オブザーバビリティとトレーシング

評価によってわかるのは、 <em>応答がどの程度良かったか</em> です。一方、 <strong>オブザーバビリティ</strong> によってわかるのは、 <em>何が起きたか</em>
です。評価スクリプトは保存済みの応答IDを使用し、トレーシングを有効にしたり、Application Insightsリソースを必要としたりしません。利用するには、Application Insightsをプロジェクトに接続し、仮想環境にオプションのエクスポーターをインストールして、 `create_agents`を構築した直後に一度だけ有効にします。 `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

スコアが低かった原因を調査するにはトレーシングを使います。たとえば、従業員エージェントがファイル検索を呼び出したかを確認できます。実際の従業員データを扱う場合は、機密コンテンツの記録を無効にしてください。テレメトリの取り込みと保持には料金が発生する場合があります。

---

## 「実行する」から「品質を高める」へ：実践での活用方法

- **リリース前のゲート.** 新しいプロンプトやモデルを昇格させる前に、固定した代表的なクエリセットで評価を実行します。
  前のバージョンとスコアを比較し、低下を
  リグレッションとして扱います。
- **夜間の品質シグナル.** データや依存関係の
  変更によるドリフトを検出できるよう、評価をスケジュール実行します。
- **スモークテストと併用.** デプロイ済みのエンドポイントに対して、 [レッスン4のスモークテスト](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  を実行します。より深い品質チェックには、スケジュール実行またはリリース前の評価を使います。このコースでは、どちらのライブチェックもマージごとに自動実行されるわけではありません。

---

## SDKの互換性に関する注意

このサンプルでは、プロジェクトスコープのOpenAIクライアントと、 [保存済み応答の評価コントラクト](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)を使用します。手順に従う際は、コースで固定されている依存関係を維持してください。ツール固有の指標にスコアがない場合は、その応答にツール呼び出しまたはツール出力が実際に含まれていたか確認してください。引き継ぎだけの応答は、完全な回答ではありません。

OpenAIクライアントライブラリから、OpenAIのEvals APIに関する非推奨警告が出る場合があります。このサンプルが呼び出すのは **お使いのFoundryプロジェクトのエンドポイントであり、**, では `api.openai.com`ありません。Azureサービスのコントラクトについては、上記のMicrosoft Foundryガイドを参照してください。

---

## 次に進むには

評価はリリースして終わりではありません。 [レッスン12](../lesson-12-production-monitoring/README.md) では継続的評価により実際のトラフィックをスコアリングし、 [レッスン9](../lesson-9-agent-optimizer/README.md) では評価データセットを使ってエージェントを自動的に改善します。 (プレビュー)機能で、 [レッスン13](../lesson-13-agent-cicd/README.md) では評価とスモークテストをプルリクエストのゲートにします。

---

## リソース

- [生成AIモデルとアプリケーションを評価する (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成AI向けの組み込み評価器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundryのオブザーバビリティ](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [エージェントのハンドオフ・オーケストレーション](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Serviceの概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceのプロンプトエージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [プロンプトエージェントでMicrosoft Copilotハーネスを使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilotハーネスの発表とホスト型エージェントのレジリエンス](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot StudioのMicrosoft Copilotハーネスを利用したエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot向けの宣言型エージェントとカスタムエンジンエージェントを比較する](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent FrameworkとFoundry Agent Serviceの統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [エージェントトレーシングの概要とコストに関する考慮事項](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->