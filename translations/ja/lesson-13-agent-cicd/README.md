# レッスン13：CIでエージェントをリリース/CD

レッスン4と5では、Developer Onboardingエージェントを手作業でデプロイしました `azd deploy`。初回リリースならそれで問題ありません。しかし10回目には通用しません。どのバージョンが稼働中なのか誰も覚えておらず、チェックを再実行する人もいません。プロンプトの変更に問題があっても、誰かが確認する前にユーザーに届いてしまいます。

このレッスンでは、同じエージェントを中心にパイプラインを構築します。すべてのプルリクエストを評価し、すべてのマージについてビルド、テスト、ステージングへのデプロイ、スモークテストを行います。本番環境への昇格は、担当者の承認後に限られます。すぐにコピーして使えるGitHub Actionsワークフローを2つ、ノートパソコンで再実行できるスモークテストファイル、小規模な評価、ロールバック手順書を用意します。

> **ステータス:** 2026年12月10日確認済み。この `azd ai eval` コマンド (拡張機能 `azure.ai.evaluations` 1.0.0-beta.2) と `microsoft/ai-agent-evals` GitHub Actionは <strong>ベータ版</strong>, であり、ホステッドエージェント向けのLearn CI/CDガイダンスの一部は **(プレビュー)**. として記載されています。コマンドと出力は変更される場合があります。Learnのページは [参照元](#sources).

> **検証内容:** にあるオフラインテストで `tests/test_agent_cicd.py` と `actionlint` の両ワークフローテンプレートを確認します。ワークフローが実行するコマンドは、azd 1.40.2と `azure.ai.agents` 1.3.1. **を使い、使い捨てのMicrosoft Foundryプロジェクトに対して手動で再実行しました。GitHubホステッドのワークフローは実行しておらず、 `azd pipeline config` も実行していません.** 全項目の一覧は [検証内容](#what-is-validated).

## 学習目標

このレッスンを終えると、次のことができるようになります。

- エージェントの提供が通常のアプリの提供とどう異なるかを説明する。
- パスワードレスのGitHubからAzureへのサインイン (OIDC)を設定し、何が `azd pipeline config` 作成されるのかを正確に把握する。
- 評価の合格率を基準に、プルリクエストを `azd ai eval`.
- でブロックする。
- ステージングにデプロイしてスモークテストを実施し、未テストのバージョンにトラフィックを送ることなく、承認を経て本番環境に昇格させる。
- エンドポイントを既知の正常なバージョンに切り替えてロールバックする。

## パイプラインを低コストに保ち、フォークからのプルリクエストに対して安全にし、サプライチェーン攻撃への耐性を高める。

| 前提条件 | 必要なもの |
| --- | --- |
| 理由 | 少なくとも一度デプロイ済みのレッスン4のホステッドエージェント `lesson-4-agentdeployment/hosted-agent`. |
| [レッスン3](../lesson-3-agent-evals/README.md) (の評価) | ゲートでは、評価者がスコアを付けるという考え方を再利用します。 |
| 環境を設定できるGitHubリポジトリ | 環境には、承認と各ステージの変数を設定します。GitHub Freeプランでは、環境を利用できるのはパブリックリポジトリのみです。 |
| Azure Developer CLI (`azd`) 1.40.2以降 | テンプレートでは1.40.2に固定しています。 |
| この `azure.ai.agents` 拡張機能 (1.3.1) | は次のコマンドでインストールします。 `azd extension install azure.ai.agents --version 1.3.1`. |
| この `azure.ai.evaluations` 拡張機能 (<strong>はベータ版です</strong>, （1.0.0-beta.2）) | 次のコマンドでインストールします。 `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。この `microsoft.foundry` 拡張機能パッケージには含まれていないため、明示的にインストールしてください。 |
| Python 3.13 | レッスン4のエージェントのテストは、CIで3.13を使用して実行します。 |
| GitHub CLI (`gh`) | 変数を設定し、アクションのピン留めを検証します。 |
| `jq` および `yq` (任意) | ワークフローの手順を自分のマシンで再実行できます。テンプレートでは、GitHubホステッドランナーに既にあるコピーを使います。 |
| Microsoft Entraアプリ登録を作成し、Foundryプロジェクトにロールを割り当てる権限 | OIDCではパイプライン用のIDが必要です。権限がない場合は管理者に依頼してください。 |

テンプレートはモデルのデプロイ名を `MODEL_DEPLOYMENT` 変数から読み込みます。また、このコースではチャットに `gpt-5.1` を、評価の判定モデルに [を使用します。モデルは公開スケジュールに従って廃止されるため、数か月にわたって実行するパイプライン用のデプロイを選ぶ前に、](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) モデルの廃止スケジュール

## を確認してください。

エージェントの提供とアプリの提供の違い

| エージェントのパイプラインにも、ビルド、テスト、デプロイ、リリースという他のパイプラインと同じステージがあります。異なるのは、各ステージで保証できることです。 | 懸念事項 | 通常のアプリのパイプライン |
| --- | --- | --- |
| エージェントのパイプライン | テスト合格の意味 | 同じ入力なら同じ出力。等価性を検証します。 **同じプロンプトでも、毎回異なる言い回しになります。** スモークテストでは **緩やかな大文字小文字を区別しない部分文字列を検証し、エージェントが応答し、役割の範囲内にいることを確認します。** 評価では |
| 品質をスコア化します。判定モデルがデータセット上の回答を評価し、ゲートの基準は「すべて合格」ではなく合格率です。 | コミットなしで変わるもの | ほとんどありません。依存関係は固定されています。 (モデルのデプロイ)バージョンは廃止され、クォータは変更され ([、ツールのエンドポイントやベクトルストアの内容も変化します。同じコミットでも翌週には挙動が変わる可能性があるため、定期的にもチェックを実行します](../lesson-12-production-monitoring/README.md)). |
| （レッスン12） | デプロイとリリース | `azd deploy` デプロイがリリースそのものです。 <strong>新しい不変のエージェント</strong>. バージョンが作成されます。エンドポイントは、特定のバージョンを指定しない限り、最新バージョンを提供します。リリースはルーティングの変更なので、まず本番環境のバージョンを固定します。 |
| ロールバック | 以前のビルドを再デプロイします。 | エンドポイントを以前のバージョンに切り替えます。削除するまでバージョンは保持され、バージョン番号が再利用されることはありません。 |
| ID | デプロイ用のIDが1つ。 | パイプラインIDはデプロイを行います。各エージェント独自のIDは、実行時にモデルやツールを呼び出します。それぞれに必要なロールだけを付与します。 |
| 環境 | 多くの場合、複数のスロットを持つ1つのアプリ。 | Learnでは、環境ごとにFoundryプロジェクトを1つ用意することを推奨しています。 |
| テスト実行のコスト | CPUの実行時間。 | モデルのトークンもかかります。このレッスンの再実行では、5行の評価に判定モデルのトークンが約1万～1万2千使われ、約1分かかりました。 |

## このレッスンの内容

| パス | 内容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 次にプッシュすると `main`ビルドとテストを行い、ステージングにデプロイしてスモークテストを実行した後、承認を経て本番環境に昇格します。 |
| `workflows/evaluate-agent.yml` | プルリクエストのゲート：全員にオフラインチェックを実施し、同じリポジトリからのプルリクエストでは実環境で評価します。 |
| `smoke-cases.json` | コースのスモークワークフローで使う形式の、再実行可能なスモークテストケース5件。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 評価の定義と5行のデータセット。 |
| `evals/evidence.jq` | 許可リストから証拠アーティファクトをビルドするため、エージェントの回答が実行環境の外に出ることはありません。 |
| `rollback.md` | ロールバック手順書。 |

ワークフローは `.github/workflows/`ではなくこのフォルダーにあります。そのため、コースのリポジトリでは実行されません。利用するには、自分のリポジトリにコピーしてください ([（手順5）](#step-5-copy-and-adapt-the-templates)).

## パイプラインの概要

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| ゲート | 場所 | 次の場合にパイプラインを停止 |
| --- | --- | --- |
| ユニットテスト | `build-test`, `offline-checks` | エージェントのテストが1つでも失敗する、またはエージェントにテストがない。 |
| `azd ai agent doctor --local-only` | `build-test` | プロジェクト定義またはパッケージ化ファイルに問題がある。Azureへのサインインは不要です。 |
| スモークテストケース | `deploy-staging`, `promote-production` | デプロイ済みのバージョンが応答しない、または役割の範囲を逸脱する。 |
| 評価の合格率 | `live-eval` | 合格する行が80％未満。 |
| 環境の承認 | `evaluation`, `production` | 必須のレビュアーが承認していない。 |
| 提供バージョンのチェック | `promote-production` | エンドポイントが、昇格したばかりのバージョンを提供していない。 |

## 手順1：自分のマシンでチェックを実行する

ジョブで実行する内容を `build-test` 実行しておけば、パイプラインが失敗しても不意を突かれることはありません。

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

次にオフラインのプロジェクトチェックを実行します。サインインは不要です。Foundryプロジェクトの代わりにプレースホルダー値を使用します。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

コマンドは、少なくとも1つのチェックが合格し、失敗がなければ0、チェックが1つでも失敗すれば1、すべてのチェックがスキップされた場合は2で終了します。 `azd env new` を実行すると新しい環境が既定になるため、作業が終わったら `.azure/offline` フォルダーを削除し、 `azd env select <your-environment>` を実行して元の環境に戻してください。

## 手順2：スモークテストケースを再実行する

`smoke-cases.json` は、コースのスモークワークフローで使うファイルと同じ形式です。各ケースはエージェントのResponsesエンドポイントにプロンプトを送信し、応答を検証します。

| 検証条件 | 意味 |
| --- | --- |
| `status` | HTTPステータスが一致していること。 |
| `contains_any` | 指定した単語のうち、少なくとも1つが含まれていること。 |
| `contains_all` | 指定したすべての単語が含まれていること。 |
| `contains_none` | 指定した単語が1つも含まれていないこと。 |

大文字小文字を区別せずに照合するため、エージェントが回答の言い回しを変えても対応できます。 `save_response_id_as` および `use_previous_response_id` 2つのターンを連結します。これは、エージェントがあなたの発言を覚えていることを `threading-turn-2` が確認する方法です。

スモークテストケースは少数にして、低コストに抑えましょう。エージェントが応答し、役割の範囲内にいることを確認します。品質は評価で判定します。

パイプラインでは `JFolberth/ai-smoketest` アクションを使ってこれらのケースを実行します。同じコミットに固定した同じランナースクリプトを、ノートパソコンから実行することもできます。まずエージェントをデプロイし、作成されたバージョンを確認します。

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

この `show` 出力にはIDが含まれるため、必要なフィールドだけを読み取ります。 `name`, `version` および `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

を `--agent-version 1` として報告されたバージョンに置き換えてください。フラグを省略すると、エンドポイントが提供するバージョンをテストします。 `show` を `FOUNDRY_PROJECT_ENDPOINT` に設定してください `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。作業が終わったら `smoke-tests.py` を削除してください。これはダウンロードしたコピーであり、レッスンの一部ではありません。

## 手順3：シークレットを使わずにGitHubからAzureへサインインする

OpenID Connect (（OIDC）) を使うと、ワークフローは有効期間の短いGitHubトークンをAzureトークンに交換できます。パスワードを保存する必要はありません。Azureは、次のように指定する <strong>フェデレーション資格情報</strong> を信頼します。このリポジトリからの、このサブジェクトを持つトークンは、このアプリとして動作できます。 `azure/login` アクションがトークンを交換します。 `azd config set auth.useAzCliAuth true` その後、azdがそのAzure CLIセッションを再利用するようにします。

IDを作成する方法は2つあります。

| | `azd pipeline config` | 手動 (ポータルまたは `az`) |
| --- | --- | --- |
| 手間 | 対話型コマンドを1つ実行。 | 手順が多い。 |
| ロール | 既定ではContributorとUser Access Administratorを付与します。 `--principal-role` でロールを変更します。 | Learnに記載された **Foundry User** と **Contributor** をFoundryプロジェクトに付与します。 |
| フェデレーション資格情報 | ブランチとプルリクエストのサブジェクトのみ。 | 環境を含め、使用するサブジェクトごとに1つ。 |
| 変数 | リポジトリ変数を書き込みます。 | 自分で書き込みます。 |
| 適した用途 | サンドボックスサブスクリプションでの学習。 | 共有サブスクリプションと本番サブスクリプション。 |

### この `azd pipeline config` が行う処理は

`azd pipeline config` 対話型です。 `--no-prompt`を使って実行することはできません。CIでazdが自動的にプロンプトなしモードを有効にした場合でも同様です。テナントを変更するため、このレッスンでは <strong>実際には</strong> 実行していません。以下の説明は、コマンドのヘルプとazd 1.40.2のソースに基づいています。

```bash
azd pipeline config
```

このコマンドは次の処理を行います。

1. 作成するか、既存のものを再利用して (`--principal-id`, `--principal-name`)、Microsoft Entraアプリ登録とサービスプリンシパルを用意します。
2. ロールを割り当てます。既定では、サブスクリプションに対してContributorとUser Access Administratorを付与しますが、これはデプロイパイプラインに必要な権限を大きく上回ります。
3. 発行者 `https://token.actions.githubusercontent.com` と対象ユーザー `api://AzureADTokenExchange`を持つフェデレーション資格情報を追加します。サブジェクトは `repo:<owner>/<repo>:pull_request`、現在のブランチ、および `main`.
4. です。リポジトリの <strong>変数</strong>, を設定します。シークレットではありません。 `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` と `AZURE_CLIENT_ID`です。これらのIDは資格情報ではありません。シークレットは `pipeline.secrets` の中にのみあります `azure.yaml`.
5. スターター用の `.github/workflows/azure-dev.yml` を追加します `id-token: write`（リポジトリにない場合）。これはピン留めされておらず、最上位の権限が設定されているため、このレッスンのテンプレートを代わりに使用してください。

これは **行いません。** GitHub 環境用のフェデレーション資格情報の作成を。古い azd を使っていて、Bicep または Terraform のパラメーターに引用符、バックスラッシュ、改行が含まれている場合は、リリースでそれらの値の保存方法が変更されたため、azd 1.40.2 にアップグレードしてから再実行してください (リリースノートは [ソース](#sources)).

使用しないでください `--auth-type client-credentials` このパイプラインでは。長期間有効なシークレットが作成されますが、これはまさに OIDC によって避けられるものです。

### 環境の認証情報を追加する

次を宣言するジョブ `environment:` は OIDC サブジェクトを取得します `repo:<owner>/<repo>:environment:<name>`。テンプレート内の3つの環境それぞれに、個別のフェデレーション資格情報が必要です。

| ジョブ | 環境 | サブジェクト |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

これを次の名前で保存し `credential-production.json`、残りの2つについても、それぞれの名前とサブジェクトを指定して繰り返します。この手順はレッスンでは実行していません。

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

次に、コードのデプロイ用として Learn が示すロールを ID に付与します。 **Foundry User** および **Contributor**, を対象の Foundry プロジェクトに付与します。ロールの割り当て範囲はサブスクリプションではなく、プロジェクトにしてください。コンテナーのデプロイには、Azure Container Registry の追加ロールが必要です。本番環境には別の Foundry プロジェクトを使い、できれば別の ID も使用してください。

## ステップ4：環境と変数を作成する

次の場所で環境を作成します。 **Settings** > **Environments**:

| 環境 | 用途 | 保護 |
| --- | --- | --- |
| `evaluation` | プルリクエストのライブ評価 | 必須レビュアー。同じリポジトリ内のプルリクエストではワークフローファイルを編集できるため、この承認によって未レビューのコードが Azure にアクセスするのを防ぎます。 |
| `staging` | ステージングへのデプロイ | デプロイ対象ブランチ： `main` のみ。 |
| `production` | 本番環境への昇格 | 必須レビュアー (最大6人), <strong>自己レビューを防止</strong>, デプロイ対象ブランチ： `main` のみ。 |

ジョブの `environment:` によって読み取る環境変数とシークレットが決まり、環境シークレットは承認が通った後にのみジョブから使用できます。そのため、テンプレートは各環境から Foundry の値を読み取ります。例外は `AGENT_EVAL_ENABLED`です。 `live-eval` ジョブの `if:` は環境が決まる前に評価されるため、この切り替えには <strong>リポジトリ</strong> 変数が必要です。

これらの変数を <strong>各</strong> 環境に、その環境固有の値で追加します。次を使うか `gh variable set` 設定ページから追加してください。

| 名前 | 値 |
| --- | --- |
| `AZURE_CLIENT_ID` | アプリ登録のアプリケーション (クライアント) ID。 |
| `AZURE_TENANT_ID` | Entra テナント ID。 |
| `AZURE_SUBSCRIPTION_ID` | Foundry プロジェクトがあるサブスクリプション。 |
| `AZURE_LOCATION` | プロジェクトのリージョン。例： `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | プロジェクトの Azure リソース ID。 `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | そのプロジェクトでのモデルデプロイ名。例： `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 のエージェントが検索するベクトルストア。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

次に、ライブ評価を有効にします。このリポジトリ変数を設定するまで、ライブ評価は無効です。

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### シークレットと変数のどちらを使うか

| 値 | 保存先 | 理由 |
| --- | --- | --- |
| クライアント、テナント、サブスクリプションの ID | 変数 (組織の方針に応じて環境シークレットにしてもかまいません) | これらは ID を示すもので、認証情報ではありません。サインインできるユーザーは、フェデレーション資格情報のサブジェクトによって決まります。テンプレートは `secrets.X || vars.X`を読み取るため、どちらでも使えます。 |
| Foundry エンドポイント、プロジェクト ID、モデル名 | 変数 | 構成情報です。 |
| パスワード、キー、クライアントシークレット | 保存しないでください。 | OIDC を使えば不要です。追加する場合は環境シークレットに保存し、絶対に出力しないでください。 |

## ステップ5：テンプレートをコピーして調整する

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

プッシュする前に、次の項目を変更してください。

| 場所 | 変更内容 |
| --- | --- |
| `env:` 各ファイルの先頭にある | `AGENT_DIR`, `SERVICE` (、および `azure.yaml`), `SMOKE_CASES`内のサービス名と固定バージョン。 |
| `paths:` フィルター | フィルターでは `env`を読み取れないため、パスも直接変更してください。 |
| `PASS_RATE`, `MAX_ROWS` | ゲートのしきい値と、 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 内のデータセットサイズの上限、および独自のデータセット。 |

テンプレート内の各アクションは、末尾のコメントにバージョンを記したうえで、完全なコミット SHA に固定されています。各固定先は自分で確認してください。次のコマンドは、タグが指すコミットを出力します。

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

次の `actions/checkout` に対して `v7.0.1` は `3d3c42e5aac5ba805825da76410c181273ba90b1`を出力します。これはテンプレート内の値です。

## デプロイワークフローの仕組み

`deploy-hosted-agent.yml` は `main` エージェント、スモークテストケース、またはワークフローに変更があったときのプッシュと、手動実行で動作します。トップレベルの `permissions` は空です。各ジョブは必要な権限だけを要求し、デプロイジョブの2つだけが `id-token: write`.

### ビルドとテスト

`build-test` は Azure にアクセスしません。エージェントの依存関係をインストールし、ユニットテストを実行します (テストが1つもない場合は失敗します。テストのないパイプラインでは何もゲートできないためです)を検証し `smoke-cases.json` を使って `jq`を実行します `azd ai agent doctor --local-only` プレースホルダー値を指定して。

### ステージングへのデプロイ

`deploy-staging` 環境で実行され、 `staging` 一度に1つずつ (`cancel-in-progress: false`新しい実行はデプロイを途中で中断せず、待機します)。OIDC でサインインした後、次を行います。

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` は新しいランナーで実行されるため、ワークフローはエージェントの `azure.yaml` が必要とするすべての値を設定します。テナント、プロジェクトのエンドポイントと ID、モデルデプロイ、ベクトルストアです。ワークフローは `show` の下にあるファイルに出力を書き込み `$RUNNER_TEMP` バージョンとステータスのみを出力します。ステータスは `active`でなければなりません。その後、スモークテストケースをそのバージョンに対して実行します。

デプロイする前に、ワークフローは `azure.yaml` がエージェントの `.agentignore`に記載されていることを確認します。azd は `azure.yaml` から除外しない限り、コードと一緒にパッケージ化します。また、本番ジョブはランナーのワークスペース内にある `azure.yaml` を編集します。除外しないと、ルーティングの変更によってパッケージが変わり、新しいバージョンが作成されます。

### 本番環境への昇格

`promote-production` ではレビュアーの承認を待ちます。プッシュから数時間後に承認されることもあるため、ジョブはガードで始まります。 `main` にこの実行でビルドしたものより新しいコミットがあれば、停止します。代わりに新しい実行を承認してください。その後、次を行います。

1. **現在本番環境で提供されているバージョンを特定する.** 新しいランナーにはエージェントの azd 状態がないため、ジョブは Foundry REST API に問い合わせて、エンドポイントが提供しているバージョンを確認します。404 の場合は初回リリースです。
2. **本番環境のバージョンを固定する.** バージョンセレクターで指定しない限り、エンドポイントは最新バージョンに追従します。また、 `azd deploy` はセレクターを `azure.yaml`に適用します。そのためジョブは、現在のバージョンに対する100%のルールを `azure.yaml`に書き込み、次に `azd ai agent endpoint update "$SERVICE" --force --no-prompt` を実行して、結果を `azd ai agent endpoint show "$SERVICE" -o json`で確認します。新しいバージョンは作成されません。
3. **候補をデプロイする.** `azd deploy --no-prompt` は新しいバージョンを作成します。本番環境では引き続き固定したバージョンが提供されます。
4. <strong>候補をスモークテストする</strong> バージョン固定セッションを通じて実行します。固定セッションは、コンピューティングが実行されている間、候補バージョンを使い続けます。アイドルタイムアウト後 (既定では15分) は、エンドポイントのバージョンで再開します。
5. **昇格する.** 候補に対する100%のルールを書き込み、 `endpoint update` をもう一度実行します。
6. **確認する.** セッションなしの新しいリクエストが、昇格したバージョンから返される必要があります。応答ではバージョンが `agent_reference.version`.
7. <strong>クライアントから見える状態でもう一度スモークテストする</strong>, バージョン指定なしで。
8. **失敗時に元に戻す.** 昇格後の手順で失敗があれば、ジョブは前のバージョンを再び固定します。候補を削除することはありません。 [rollback.md](rollback.md).

重要な点は3つあり、このレッスンの再実行でもそれぞれ確認されました。

- セレクターはリテラルです。azd は `${VAR}` を `agentEndpoint`内で展開しないため、ジョブはランナーのワークスペース内でファイルを編集します。この編集がコミットされることはありません。
- セレクターで指定できるのは、100%のルール1つです。2つのルールに分割すると HTTP 400 で拒否されたため、テンプレートではすべてのトラフィックを1つのバージョンに振り分けます。
- 初回リリースはゲートできません。固定する対象がなく、既定のセレクターは最新バージョンを提供するためです。それでも承認とステージングのスモークテストによって保護されます。

## ステップ6：評価でプルリクエストをゲートする

`evaluate-agent.yml` には2つのジョブがあります。

**`offline-checks`** はフォークを含むすべてのプルリクエストで実行されます。エージェントのテストとスモークテストケースの検証を行い、評価定義にエージェントターゲットが1つ以上、評価器が1つ以上あることを確認します。また、データセットが空の場合、 `query`のない行がある場合、または行数が `MAX_ROWS` を超える場合は失敗します。トークンは消費しません。

**`live-eval`** は、次の条件がすべて満たされた場合にのみ実行されます。リポジトリ変数 `AGENT_EVAL_ENABLED` が `true`であること、プルリクエストが同じリポジトリからのものであること、ドラフトではないこと、作成者が Dependabot ではないことです。フォークおよび Dependabot のプルリクエストにはシークレットも OIDC トークンも渡されないため、このジョブには到達しません。ジョブは次の処理を行います。

1. プルリクエストのコードを <strong>一時エージェント</strong> としてデプロイし `<agent>-pr<number>-<run id>`ランナーのコピー内でサービスに新しい名前を付けます `azure.yaml`。各プルリクエストはそれぞれのコードをテストし、実際のエージェントには一切触れません。
2. 一時エージェントをスモークテストします。5つの低コストなリクエストでデプロイの動作を確認してから、評価で判定トークンを消費します。
3. 実行ごとに一意の名前で評価を登録し、開始して、完了を待ちます。

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. をビルドし <strong>証拠</strong> アーティファクトを使って `evals/evidence.jq`ジョブにサマリーテーブルを書き込み、ゲートが失敗した場合はチェックを失敗させます。
5. 失敗またはキャンセルの場合も含め、常に評価と一時エージェントを削除します。

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 合格率の仕組み

`--fail-on "pass-rate=0.8"` 合格した行数を全行数で割ります。失敗、エラー、スキップされた行はすべて実行の合格率に影響するため、壊れた行1つも誤答1つと同じだけ合格率を下げます。

内の定義では `evals/azure.eval.yaml` 組み込みの `builtin.relevance` 評価器を使い、各回答を1～5で採点します。評価器のしきい値以上のスコアなら行は合格です。既定のしきい値は3ですが、 `initializationParameters.threshold`を設定して変更できます。再実行では評価器ごとのしきい値が反映されることを確認しました。判定モデルは `MODEL_DEPLOYMENT`から取得されるため、他のデプロイは必要ありません。

再実行では、2つの点で時間がかかりました。

- **応答を `{{sample.output_text}}`.** にマッピングする `sample.output_items`。既定のマッピングは
- **を使用する.** `azd ai eval run start` を必要としますが `--eval <name>` では `--path`ホストされた MCP ツールを呼び出した行でエラーになります。エラーになった行も合格率を下げます。 `create` 初回の実行では、ID ではなく評価名を使う

### 終了コード

Learn によると、品質基準に満たない場合と運用上の失敗のどちらも、コマンドは終了コード1を返します。再実行では、azd 1.40.2 と `azure.ai.evaluations` 1.0.0-beta.2 の組み合わせで、品質基準に満たない場合は **2** 、運用上のエラーでは **1** を返しました。ワークフローは0以外の終了コードをすべて失敗として扱うため、この違いに依存しません。独自のスクリプトでも同様にしてください。

### 証拠に含まれる内容

生のエクスポートにはエージェントの回答全文、レポートへのリンク、ユーザー名が含まれるため、ワークフローがアップロードすることはありません。 `evals/evidence.jq` 許可リストにある項目だけをコピーします。ゲート設定、実行ステータスと件数、トークン使用量、各行のクエリ、エージェントのバージョン、評価者、スコア、しきい値、ラベル、300文字に切り詰めた判定理由です。理由には回答からの短い引用が含まれることがあるため、成果物は機密情報として扱ってください。14日間保管されます。生ファイルはクリーンアップの手順で削除されます。

### 自分でゲートを実行する

CIを信頼する前に、デプロイ済みのエージェントに対してゲートを実行してください。 `evals/azure.eval.yaml` を対象とします `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

から取得した `<run-id>` の `run start` 出力。ゲートの終了コードを `--arg gate_exit`. `export.json` には回答全文とレポートへのリンクが含まれるため、gitで無視されます。作業が終わったら削除してください。PowerShellでは、 `"$FOUNDRY_PROJECT_ENDPOINT"` を次のように置き換え、 `$env:FOUNDRY_PROJECT_ENDPOINT` を使用してください `cd lesson-13-agent-cicd\evals`.

### 代替手段 (ベータ版)

Learnでは、 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)としてエージェントIDを受け取るものも紹介しています `name:version`。これは <strong>ベータ版</strong>, であり、変動するタグを使っていて、このレッスンでは実行していません。採用する場合は、ここで使われている他のすべてのアクションと同様に、レビュー済みのコミットに固定してください。

### Evals APIに関する注意

OpenAI Python SDKは、OpenAIプラットフォームのEvals APIが非推奨であり、2026年11月30日に停止されるという通知を出力します。このレッスンの評価実行は2026年12月10日にも成功しました。また、同日に確認した `azd ai eval` およびGitHub ActionのLearnページには、非推奨化についての記載がありません。このレッスンでは、 `azd ai eval`パイプライン向けにLearnが説明している方法を使用しています。 [ソース](#sources) でLearnページを再確認してから利用し、変更にも注意してください。

## ブランチ保護

の `main` の <strong>設定</strong> > <strong>ブランチ</strong> (またはルールセットで保護します):

- マージ前にプルリクエストを必須にし、Code Ownersの承認を必須にします。 `CODEOWNERS` のエントリを追加して `.github/workflows/` ワークフローの変更にパイプラインの担当者によるレビューが必要になるようにします。
- ステータスチェックを必須にします <strong>オフラインチェック</strong> と <strong>プルリクエストのエージェントを評価する</strong>.
- マージ前にブランチを最新の状態にすることを必須にします。
- 強制プッシュと削除を禁止します。

必須ジョブが <strong>スキップ</strong> と報告すると `Success` マージはブロックされません。これにより、フォークからのプルリクエスト、ドラフトのプルリクエスト、未設定の `AGENT_EVAL_ENABLED` はライブゲートを通過します。フォークからの貢献では、変更をレビューしてからブランチを自分のリポジトリにプッシュし、同じリポジトリからのプルリクエストとしてゲートを実行してください。 `AGENT_EVAL_ENABLED` がない場合は、合格ではなくゲートが無効になっているとみなしてください。

## コスト管理

| 対策 | テンプレートでの使用方法 |
| --- | --- |
| パスフィルター | どちらのワークフローも、エージェント、評価、スモークテストケース、またはワークフローファイルが変更された場合にのみ実行されます。 |
| 同時実行制御 | 評価では、同じプルリクエストの古い実行をキャンセルします。デプロイジョブはキューに入るため、デプロイが途中で中断されることはありません。 |
| スキップルール | ドラフトのプルリクエスト、フォークからのプルリクエスト、Dependabotのプルリクエストでは、ライブジョブは開始されません。 |
| スイッチ | ライブジョブは、 `AGENT_EVAL_ENABLED` が `true`. |
| 行数の上限 | `MAX_ROWS` (25) トークンを消費する前にオフラインジョブを失敗させます。 |
| 小規模なデータセット | 5行の評価では、判定用トークンを約1万〜1万2千トークン使用し、50〜75秒かかりました。 |

判定呼び出しはデプロイの1分あたりのトークン上限に計上されるため、小規模なデプロイで2つのプルリクエストが同時に評価されると、HTTP 429が発生する場合があります。その場合はCI専用のデプロイを使用してください。クリーンアップの手順より前にランナーが停止すると、一時的なエージェントと評価が残ります。ときどき残存物を整理してください。エージェント名は `<agent>-pr<number>-<run id>`、評価名は `pr<number>-<run id>-<attempt>`です。このレッスンのコマンドを再実行した後も、 `eval-data-<timestamp>` に一致する行を含む `evals/dataset.jsonl` という名前のデータセットがプロジェクトに残っていたため、これらも整理してください (「 [クリーンアップ](#clean-up))」を参照してください。プルリクエストのゲートをスケジュール実行しないでください。本番環境の継続的評価については、 [レッスン12](../lesson-12-production-monitoring/README.md).

## ロールバック

`rollback.md` が手順書です。要点は、ロールバックは再デプロイではなくルーティングの変更だということです。エンドポイントを最後に正常だったバージョンに固定して `azd ai agent endpoint update`から、どのバージョンが応答するか確認してください。問題のあるバージョンを慌てて削除しないでください。Learnでは、削除はロールバックではないと明記されています。

## パイプラインを強化する

| 実践 | 理由 |
| --- | --- |
| すべてのアクションを完全なコミットSHAに固定し、末尾のコメントにバージョンを記載する | タグは変更されます。侵害されたタグは、あなたの権限でパイプライン内で実行されます。 |
| Dependabotにピン留めを更新させる | 下のスニペットを参照してください。SHAとコメントを一緒に更新します。 |
| アクションに完全な長さのコミットSHAを必須とするリポジトリポリシーを有効にする | これにより、レビューに頼らず、ピン留めされていないアクションをプラットフォームが拒否します。 |
| `permissions: {}` を先頭に設定し、さらにジョブごとに | ジョブには、要求していない権限は一切付与されません。 `id-token: write` はAzureにサインインするジョブにのみ設定されます。 |
| `persist-credentials: false` チェックアウト時に | ジョブのトークンがチェックアウトしたリポジトリに残りません。 |
| 絶対に使わないでください `pull_request_target` プルリクエストのコードとともに | これを使うとシークレットを扱うことになります。これらのテンプレートでは `pull_request`. |
| を入れないでください `${{ github.event.* }}` の中にテキストを `run:` | 信頼できないタイトルやブランチ名はシェルコードになります。これらは `env:`. |
| 出力しないでください `azd env get-values` または生の `azd ai agent show` 出力を | それらにはIDとエンドポイントが含まれています。必要な2つのフィールドだけを出力してください。 |
| ステップの `env:` 隠せないブロックからIDを除外する | GitHubはステップの `env:` 値をログの先頭に出力するため、テンプレートでは実行IDを `$RUNNER_TEMP`. |
| への変更を `.github/workflows/` Code Ownersによるレビュー対象にする | 同じリポジトリからのプルリクエストでは、Azureへのアクセス権を持つワークフローを編集できます。 `evaluation` 環境の承認が第2の制御となります。 |

Dependabotが読み取るのは `.github/workflows/`以下のワークフローだけなので、最初にテンプレートをコピーしてください。次の内容を `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## トラブルシューティング

| 症状 | 原因 | 対処 |
| --- | --- | --- |
| `azure/login` が次のエラーで失敗する `AADSTS70021`一致するフェデレーションIDレコードがない | ジョブのOIDCサブジェクトにフェデレーション資格情報がありません。 `environment:` を使うジョブは環境のサブジェクトを使用し、 `azd pipeline config` はそれらを作成しません。 | 次の資格情報を追加する `repo:<owner>/<repo>:environment:<name>` ([手順3](#add-the-environment-credentials)). |
| `azure/login` IDトークンを取得できない | ジョブに `id-token: write`. | 権限がありません |
| `azd deploy` ジョブにだけその権限を追加してください。 `azd ai agent delete` または (認証エラーで失敗する) | 通常はHTTP 403 | IDにプロジェクトのFoundry UserまたはContributorロールがありません。 |
| `azd ai agent show` プロジェクトのスコープで両方のロールを割り当ててください。 | `show` 新しいazd環境で `azd deploy` が失敗する | は `show` がazd環境に書き込む値を読み取りますが、新しいランナーにはまだ何もありません。 `azd deploy` を実行してから `azd ai agent endpoint show` を同じジョブ内で実行してください。 |
| `azd ai agent doctor` (新しい環境でも動作します。 `--local-only`) なしで <strong>が失敗する</strong> | ホステッドエージェントは有効です | エージェントがまだそのプロジェクトにデプロイされていません。 `azd deploy`を実行してください。パイプラインでは、 `--local-only` デプロイ前にのみ使用します。 |
| 「新しいコミットが到着したら停止」 | 承認した、または再実行したのは古い実行です。 | 最新の実行を承認してください。ロールバックは再実行ではなく再固定です ([rollback.md](rollback.md)). |
| スモークテストケースが失敗する `contains_any` | 実際のリグレッションか、表現のずれのどちらかです。 | ジョブログの返信を読み、ノートPCから同じケースを実行してください ([手順2](#step-2-replay-the-smoke-cases))、その後、指示を修正するか、一致させる語句の範囲を広げてください。 |
| 評価の `errored` 行数は | ツール呼び出しの行で、デフォルトの応答マッピングがエラーになります。 | を次のようにマッピングする `response` へ `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` が失敗する | 最初の実行では評価名と `--path`. | が必要です。 |
| ワークフローと同様に名前を渡してください。 | ゲートのステップが終了コード2で終了する (品質基準違反 [「終了コード」を参照](#exit-codes)). | ジョブのサマリーテーブルを読み、エージェントまたはしきい値を修正してください。 |
| `azd ai eval` 拡張機能の状態を読み取れなかったという警告が出る | `delete` azdプロジェクトの外で実行されました。この警告は無害です。 | 無視してください。評価が削除されたことを確認してください。 |
| 評価でHTTP 429が発生する | 判定用デプロイのクォータが枯渇しています。 | 待ってから再実行するか、クォータを引き上げるか、CI専用のデプロイを使用してください。 |
| 「テストなし/test_*.py」エラー | エージェントにユニットテストがありません。 | テストを追加してください。テストのないパイプラインでは何もゲートできません。 |
| エージェントが残っている。名前は `<agent>-pr<number>-<run id>` | クリーンアップの手順が実行されませんでした。 | Foundryポータルで削除してください。 |

## クリーンアップ

練習用に実際のパイプラインを構築した場合は、作成したものを削除してください。

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

最初のコマンドは、 `dev-onboarding` サービスが `azure.yaml` に記述されているエージェントを、すべてのバージョンも含めて削除します。エージェントのフォルダーで実行してください。azdはサービス名を `azure.yaml`から検索するため、エージェント名がサービス名と異なる場合は拒否されます。 `--version <number>` を追加すると、1つのバージョンを削除できます。 `azd ai eval delete` は評価とその実行を削除しますが、読み取ったデータセットは削除しません。 `eval-data-<timestamp>` 行が `evals/dataset.jsonl` に一致する名前のデータセットはプロジェクトに残るため、それらも一覧表示して削除してください。データセットのコマンドは別のベータ版拡張機能に含まれており、 `azure.ai.dataset` および [レッスン9](../lesson-9-agent-optimizer/README.md#clean-up) では、拡張機能のインストール方法、コマンド、およびプレフィックスでデータセットを削除する前に行を確認すべき理由を説明しています。その後、 <strong>設定</strong> > <strong>環境</strong> で環境を削除し、 `AGENT_EVAL_ENABLED` 変数を削除して、コピーしたワークフローも削除してください。アプリ登録を削除すると、フェデレーション資格情報も削除されます。

## 検証内容

2026年12月10日にazd 1.40.2、 `azure.ai.agents` 1.3.1、 `azure.ai.evaluations` 1.0.0-beta.2 (<strong>ベータ版</strong>).

<strong>ライブ環境での実行</strong> 使い捨てのMicrosoft Foundryプロジェクトに対して、ワークフローが実行するコマンドを開発者IDで手動実行して確認しました。

- レッスン4の `azure.yaml` を一時フォルダーに適用し、 `azd ai agent init --template`を実行してから、 `azd deploy --no-prompt`.
- 5つのスモークテストケースは (5件中5件が成功しました)にあるランナースクリプト経由と、 [手順2](#step-2-replay-the-smoke-cases) にある通常のリクエストの両方で [`rollback.md`](rollback.md)、bashとPowerShellで実行しました。
- エンドポイントをあるバージョンに固定し、新しいバージョンをデプロイして昇格させ、提供中のバージョンを確認し、 `agent_reference.version`でロールバックし、 `azd ai agent delete --version`.
- を実行しました。 `.agentignore` 変更は、レッスン4独自の `.agentignore`, `azd package` によって `azure.yaml` がコードパッケージに含まれるようにしました。 `azure.yaml` を除外した状態でバージョンセレクターを変更して `azd deploy --no-prompt` を再実行しても、新しいバージョンは作成されませんでした。
- 評価ゲートでは、 `create`, `run start`, `run show --wait --fail-on`, `run output export`と `delete`（証拠フィルター、評価者ごとのしきい値、終了コードを含む）を確認しました。
- プルリクエストごとに一時エージェントを作成し、クリーンアップするフロー。
- `azd ai agent doctor --local-only` (成功7件、失敗0件、スキップ8件).

**オフラインで確認済み:** `tests/test_agent_cicd.py` 両方のワークフローを解析し、ピン留め、権限、トリガー、スモークテスト、評価ファイル、エビデンスのフィルター、およびこの README 内のコマンドとフラグを確認します。 `actionlint` ShellCheck 1.7.12 では、どちらのテンプレートにも問題は報告されませんでした。

**未実行:**

- GitHub ホステッドのワークフロー実行。環境の承認、ランナーからの OIDC サインイン、ジョブが承認待ちの間の同時実行動作、およびアーティファクトのアップロードはテストされていません。
- `azd pipeline config` および `az ad app federated-credential create`。これらの説明はヘルプテキストと azd のソースに基づいています。
- この `microsoft/ai-agent-evals` アクション。
- Azure ロールの最小セット。リプレイでは開発者の ID を使用しました。
- エージェントを削除すると、その Entra エージェント ID も削除されるかどうか。
- ステージング用と本番用の個別のプロジェクト。リプレイでは両方のステージに同じプロジェクトを使用しました。

## 参考資料

- [ホステッド エージェント向け CI の/Azure Developer CLI を使用した CD のセットアップ](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (プレビュー)
- [ホステッド エージェント向け CI の/CD のセットアップ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action で評価を実行する方法](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (プレビュー)
- [azd CLI でエージェント評価を実行する](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (プレビュー)
- [Microsoft Foundry 評価拡張機能の概要](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI を使用してホステッド エージェントを本番環境に昇格する](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [ホステッド エージェントを管理する](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry におけるエージェント開発ライフサイクル](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service のホステッド エージェント](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect を使用して GitHub Actions から Azure に認証する](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI/CD パイプライン向けの Azure Developer CLI サポートを確認する/CD パイプライン](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 リリースノート](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect によるセキュリティ強化について](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [デプロイ用の環境を管理する](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [セキュリティで保護された使用に関するリファレンス](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot でアクションを最新の状態に保つ](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [条件を使用してジョブの実行を制御する](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) および [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 次のステップ

- リリース後にエージェントを監視する: [レッスン 12: 本番環境の監視](../lesson-12-production-monitoring/README.md).
- 次のリリース前にトレースをもとにエージェントを改善する: [レッスン 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- エージェントに対してスケジュールされた作業を実行する: [レッスン 10: ルーチン](../lesson-10-routines/README.md).
- エージェントにメモリとスキルを追加する: [レッスン 14: メモリとスキル](../lesson-14-memory-and-skills/README.md).
- デプロイ自体を見直す: [レッスン 4](../lesson-4-agentdeployment/README.md) および [レッスン 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->