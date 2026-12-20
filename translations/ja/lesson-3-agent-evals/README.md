# レッスン 3：Microsoft Foundry でのエージェント評価

「 **"AI エージェントをゼロから本番環境へ"** 」コースの第 3 レッスンへようこそ!

レッスン [2](../lesson-2-agent-development/README.md) ではエージェントを構築しました。このレッスンでは、
さらに難しい問いに答える方法を学びます。 **エージェントの性能は本当に優れているか?** 実行できるエージェントを
リリースするのは簡単です。しかし、正しくルーティングし、データに根拠を置き、
適切にツールを使えているかを把握することが、デモと本番システムを分けます。

このレッスンでは、次の内容を取り上げます。

- エージェント評価が重要な理由と、従来のテストとの違い
- 次の違い <strong>可観測性</strong>, <strong>スモークテスト</strong>, と <strong>評価</strong>
- 測定対象となるマルチエージェントのワークフロー
- 組み込みの **Microsoft Foundry 評価器** (関連性、根拠性、ツール呼び出しの精度、ツール出力の活用度)
- 評価パイプラインを順を追って確認する [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 実行方法と結果の読み方

---

## エージェントを評価する理由

従来の単体テストでは、次のことを検証します `add(2, 2) == 4`。エージェントはそのようには動作しません。同じ
プロンプトでも実行のたびに異なる言い回しが生成されることがあり、ツールの呼び出し順も変わり、
「正しい」かどうかは二者択一ではなく程度の問題であることがよくあります。完全一致する文字列を検証することはできません。

その代わり、エージェントを <strong>品質の観点</strong> に沿って、モデルベースの <em>評価器</em> (（別名
「LLM による判定」) ）と、ツール使用に関する決定論的なチェックで評価します。これにより、次のようなことがわかります。

- 回答は実際に質問に答えているか？ (<strong>関連性</strong>)
- 回答は取得したデータに裏付けられているか、それともエージェントが幻覚を起こしたか？ (<strong>根拠性</strong>)
- エージェントは適切な引数で正しいツールを呼び出したか？ (<strong>ツール呼び出しの精度</strong>)
- エージェントはツールから返された情報を実際に使ったか？ (<strong>ツール出力の活用度</strong>)

### 相互補完的な 3 つの品質レイヤー

これらは競合する手法ではありません。本番環境のエージェントでは、3 つすべてを使います。

| レイヤー | 答える問い | コスト | 実行タイミング | 取り上げるレッスン |
|-------|--------------------|------|--------------|------------|
| **可観測性 / トレース** | *エージェントは手順ごとに何をしたか?* | テレメトリの取り込みと保持に料金が発生する場合があります | 構成後、本番環境で継続的に | このレッスン |
| <strong>スモークテスト</strong> | *エージェントに接続でき、基本的なプロンプトに従っているか?* | 1 回以上のライブモデル呼び出し | このコースでは、デプロイ後に手動で実行 | [レッスン 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評価</strong> | *応答の <strong>品質は</strong> どの程度か?* | 時間がかかり、モデルの使用量に応じて課金 | 必要に応じて / 夜間 / リリース前 | このレッスン |

スモークテストが答えるのは「壊れていないか？」、評価が答えるのは「品質は良いか？」です。両方が必要です。

---

## 前提条件

1. 完了済みの [レッスン 2](../lesson-2-agent-development/README.md) (のエージェントとベクトルストア).
2. 次の **Microsoft Foundry** プロジェクト、 **Foundry User** ロール、および判定用のチャットデプロイ。 [クラウド評価の前提条件](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** で認証済みであること。 `az login`.
4. **Python 3.12+** およびレッスン 2 の仮想環境が有効になっていること。リポジトリのルートから、

   ```bash
   python -m pip install -r requirements.txt
   ```

5. リポジトリルートにある `.env`:

   | 変数 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry プロジェクトのエンドポイント (`https://<account>.services.ai.azure.com/api/projects/<project>`)。エージェントの `FoundryChatClient` <strong>と</strong> 評価ヘルパーが読み取ります。 |
   | `FOUNDRY_MODEL` | 次のモデルデプロイ。 <strong>エージェントが</strong> 実行される (例： `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | コーディング要求用のデプロイ (デフォルト値は `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | レッスン 2 で作成した従業員ディレクトリのベクトルストア |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 評価器が使用するモデルデプロイ <strong>評価器が使用する</strong> (デフォルト値は `FOUNDRY_MODEL`、その後 `gpt-5.1`) |

> 評価器自体もモデルを利用するため、 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> はどのデプロイを判定に使うかを指定します。エージェントが使用するモデルと
> 同じである必要はありません。

---

## 評価するワークフロー

何かを評価するには、まずそれを実行する必要があります。このレッスンでは、 <strong>開発者オンボーディング</strong>
マルチエージェントのワークフローを再利用します。そこでは、 <strong>トリアージ</strong> コーディネーターが 3 つの専門エージェントに処理を引き継ぎます。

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

このワークフローは、Microsoft Agent Framework の <strong>ハンドオフ</strong> オーケストレーションで構築されています。評価の重要な
考え方は、 **各エージェントのターンがサーバー側に永続化され、** によって識別されることです。
`response_id`これらの ID を評価サービスに渡します。

---

## 評価パイプラインの手順

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) は 6 段階のパイプラインを実装します。各段階の内容と、
その理由を説明します。

### ステップ 1 — ワークフローを実行し、応答 ID を追跡する

サンプルでは、各エージェントのデフォルトオプションに `store=True` を渡して、 `workflow.run(query, stream=True)`を実行します。エージェントごとに、個別の `AgentResponseUpdate.response_id`を記録します。応答 ID は、会話全体ではなく、保存された 1 つのモデル応答を識別します。永続化された応答は評価の生の
素材です。評価対象は、再生成したものではなく、 <em>実際の</em> 本番環境に即した応答です。
。

### ステップ 2 — 取得内容を要約する

簡単な要約に各エージェントが生成した応答数が表示されるので、評価対象とするエージェントが
実際にワークフローで実行されたことを確認できます。

### ステップ 3 — 最終応答を取得する

各エージェントの最後の `response_id` は、プロジェクトの OpenAI 互換
クライアント (`project_client.get_openai_client().responses.retrieve(...)`) を通じて取得されます。これにより、判定対象となる
テキストをプレビューできます。

### ステップ 4 — 評価を作成する

評価は、次の 4 つの組み込み **Foundry 評価器**:

| 評価器 | `evaluator_name` | 測定対象 |
|-----------|------------------|------------------|
| 関連性 | `builtin.relevance` | 応答はユーザーの要求に答えているか？ |
| 根拠性 | `builtin.groundedness` | 応答は、取得した/ツールデータ (に裏付けられており、幻覚ではないか？)? |
| ツール呼び出しの精度 | `builtin.tool_call_accuracy` | 適切な引数で正しいツールが呼び出されたか？ |
| ツール出力の活用度 | `builtin.tool_output_utilization` | エージェントは回答にツールの結果を実際に使ったか？ |

各評価器は、 `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **で指定されたデプロイを使って初期化されます。?** なぜこの 4 つなのか *関連性と根拠性は、*; 回答の品質
> を測定し、2 つのツール *評価器は、* エージェント的な振る舞い
> を測定します。これは従来の NLP 指標ではまったく見落とされる部分です。ツールを使うマルチエージェントシステムでは、ツールに関する指標に実際のリグレッションが隠れていることがよくあります。

### ステップ 5 — 評価を実行する

取得した `response_id`は、 `evals.runs.create(...)` をデータソースとして渡されます。
サービスは、保存された各応答をすべての評価器で再実行します。

### ステップ 6 — 監視して結果を読む

完了すると、サンプルは結果件数と
**`report_url`** を出力します。これは Foundry ポータルへのディープリンクで、指標ごとのスコア、
合格/・不合格の件数、個別に判定された応答を確認できます。実行が失敗またはキャンセルされると、エラーが発生します。サンプルは 15 分後にポーリングを停止しますが、クラウドでの実行は <strong>キャンセルされ</strong> ません。出力された ID を使ってポータルで確認してください。

---

## 実行する

```bash
python lesson-3-agent-evals/agent-evals.py
```

デフォルトでは、最初のサンプルクエリを評価します
(`"I'm new here! Has anyone worked at Microsoft here?"`)。学習用とコーディング用のサンプルクエリがあと 2 つ、
に含まれています `run_evaluation_workflow()` 。 `query` 変数を切り替えると、
1 回の実行でより多くのエージェントを呼び出すルーティングシナリオを試せます。

想定されるコンソールの流れ：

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

## 可観測性とトレース

評価でわかるのは応答の <em>品質</em> ですが、 <strong>可観測性</strong> では応答が生成されるまでに <em>何が起きたか</em>
がわかります。評価スクリプトは保存済みの応答 ID を使用し、トレースを有効にする必要も、Application Insights リソースも必要ありません。トレースを使うには、Application Insights をプロジェクトに接続し、仮想環境にオプションのエクスポーターをインストールして、 `create_agents`の構築直後に一度だけ有効にします。 `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

スコアが低い場合はトレースを使って原因を調べます。たとえば、従業員エージェントはファイル検索を呼び出したでしょうか？実際の従業員データを扱うときは、機密コンテンツの記録をオフにしてください。テレメトリの取り込みと保持に料金が発生する場合があります。

---

## 「実行する」から「品質が良い」へ：実践での活用方法

- **リリース前のゲート.** 新しいプロンプトやモデルを
  昇格する前に、代表的なクエリを固定したセットに対して評価を実行します。以前のバージョンとスコアを比較し、低下を
  リグレッションとして扱います。
- **夜間の品質シグナル.** 評価をスケジュールし、データや依存関係の
  変更によるドリフトを検出します。
- **スモークテストと組み合わせる.** デプロイ済みエンドポイントに対して [レッスン 4 のスモークテスト](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  を実行します。より詳細な品質チェックには、スケジュールに従って、またはリリース前に評価を使います。このコースでは、どちらのライブチェックもマージのたびに自動実行されることはありません。

---

## SDK の互換性に関する注意

サンプルでは、プロジェクトスコープの OpenAI クライアントと [保存済み応答の評価コントラクト](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)を使用します。この手順を実行するときは、コースで固定されている依存関係を維持してください。ツール固有の指標にスコアがない場合は、その応答にツール呼び出しまたはその出力が実際に含まれていたかを確認してください。ハンドオフだけの応答は、完全な回答ではありません。

OpenAI クライアントライブラリが、OpenAI の Evals API に関する非推奨の警告を出すことがあります。このサンプルが呼び出すのは、 **Foundry プロジェクトのエンドポイント**, であり、 `api.openai.com`ではありません。Azure サービスのコントラクトについては、上記の Microsoft Foundry ガイドを参照してください。

---

## 次に進むには

評価はリリース後も続きます。 [レッスン 12](../lesson-12-production-monitoring/README.md) では継続的な評価でライブトラフィックを採点し、 [レッスン 9](../lesson-9-agent-optimizer/README.md) では評価データセットを使ってエージェントを自動的に改善する (プレビュー)を扱い、 [レッスン 13](../lesson-13-agent-cicd/README.md) では評価とスモークテストをプルリクエストのゲートにします。

---

## リソース

- [生成 AI モデルとアプリケーションを評価する (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成 AI 用の組み込み評価器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry の可観測性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [エージェントのハンドオフ オーケストレーション](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service の概要](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service のプロンプト エージェント](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [プロンプト エージェントで Microsoft Copilot ハーネスを使用する (プレビュー)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ハーネスのお知らせとホステッド エージェントのレジリエンス](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio の Microsoft Copilot ハーネスを利用するエージェント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot の宣言型エージェントとカスタム エンジン エージェントを比較する](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework と Foundry Agent Service の統合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [エージェント トレースの概要とコストに関する考慮事項](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->