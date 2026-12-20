# レッスン13：CIでエージェントをデリバリー/CD

を使って `azd deploy`。これで最初のリリースには対応できます。しかし10回目には通用しません。どのバージョンが稼働中か誰も覚えておらず、チェックを再実行する人もいません。プロンプトの変更に問題があっても、誰かが確認する前にユーザーへ届いてしまいます

このレッスンでは、同じエージェントを対象にパイプラインを構築します。すべてのプルリクエストを評価し、すべてのマージでビルド、テスト、ステージングへのデプロイ、スモークテストを行います。人が承認した後にのみ本番環境へ昇格します。すぐにコピーできるGitHub Actionsワークフローを2つ、ノートPCで再実行できるスモークテストファイル、小規模な評価、ロールバック手順書を用意します。

> **ステータス:** 2026年12月10日時点で確認済み。 `azd ai eval` コマンド (拡張機能 `azure.ai.evaluations` 1.0.0-beta.2) と `microsoft/ai-agent-evals` GitHub Actionは <strong>ベータ版</strong>, およびLearn CI/CDのガイダンスの一部は **(プレビュー)**. コマンドと出力は変更される場合があります。Learnのページは [「参考資料」](#sources).

> **検証内容:** のオフラインテストで `tests/test_agent_cicd.py` と `actionlint` の両方のワークフローテンプレートを確認します。ワークフローが実行するコマンドは、azd 1.40.2と `azure.ai.agents` 1.3.1. **を使い、使い捨てのMicrosoft Foundryプロジェクトに対して手動で再実行しました。GitHubホストのワークフロー実行は行っておらず、 `azd pipeline config` は実行していません.** 全一覧は [「検証内容」](#what-is-validated).

## 学習目標

このレッスンを終えると、次のことができるようになります。

- エージェントのデリバリーが通常のアプリのデリバリーとどう異なるかを説明する。
- パスワードレスのGitHubからAzureへのサインイン (OIDC)を設定し、何を `azd pipeline config` 作成するのかを正確に把握する。
- 評価の合格率を条件として、プルリクエストを `azd ai eval`.
- でゲートする。
- ステージングにデプロイしてスモークテストを実施し、未テストのバージョンにトラフィックを送らずに、承認後に本番環境へ昇格させる。
- エンドポイントを既知の正常なバージョンに向けてロールバックする。

## パイプラインのコストを抑え、フォークからのプルリクエストに対して安全にし、サプライチェーン攻撃への耐性を高める。

| 前提条件 | 必要なもの |
| --- | --- |
| 理由 | 少なくとも一度デプロイ済みの、レッスン4のホスト型エージェント `lesson-4-agentdeployment/hosted-agent`. |
| [レッスン3の](../lesson-3-agent-evals/README.md) (評価) | ゲートでは、判定モデルによる評価という考え方を再利用します。 |
| 管理者権限があり、環境が設定されたGitHubリポジトリ | 環境には承認とステージごとの変数を設定します。GitHub Freeプランでは、環境はパブリックリポジトリでのみ利用できます。 |
| Azure Developer CLI (`azd`) 1.40.2以降 | テンプレートでは1.40.2に固定しています。 |
| の `azure.ai.agents` 拡張機能 (1.3.1) | 次のコマンドでインストールします `azd extension install azure.ai.agents --version 1.3.1`. |
| の `azure.ai.evaluations` 拡張機能 (<strong>ベータ版</strong>, 1.0.0-beta.2) | 次のコマンドでインストールします `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。この `microsoft.foundry` 拡張機能パッケージには含まれていないため、明示的にインストールしてください。 |
| Python 3.13 | レッスン4のエージェントのテストは、CIで3.13を使用します。 |
| GitHub CLI (`gh`) | 変数を設定し、アクションのピン留めを検証します。 |
| `jq` と `yq` (任意) | ワークフローの手順を自分のマシンで再実行します。テンプレートでは、GitHubホストのランナーにあらかじめ用意されたものを使用します。 |
| Microsoft Entraアプリ登録を作成し、Foundryプロジェクトにロールを割り当てる権限 | OIDCでは、パイプライン用のIDが必要です。権限がない場合は管理者に依頼してください。 |

テンプレートはモデルのデプロイ名を `MODEL_DEPLOYMENT` 変数から読み取り、このコースではチャットに `gpt-5.1` 、評価判定に [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) を使用しています。モデルは公開されたスケジュールに従って廃止されるため、数か月間実行するパイプラインのデプロイ先を選ぶ前に確認してください。

## エージェントのデリバリーとアプリのデリバリーの違い

エージェントのパイプラインにも、ビルド、テスト、デプロイ、リリースという他と同じ段階があります。異なるのは、各段階で何を保証できるかです。

| 観点 | 通常のアプリのパイプライン | エージェントのパイプライン |
| --- | --- | --- |
| テスト合格の意味 | 同じ入力なら同じ出力。完全一致を検証する。 | 同じプロンプトでも、毎回異なる表現で応答する。 <strong>スモークテストケース</strong> では、エージェントが稼働しており、役割の範囲内で動作することを確認するため、大文字と小文字を区別しない緩やかな部分文字列の一致を検証する。 <strong>評価</strong> では品質をスコア化する。判定モデルがデータセットの回答を評価し、ゲートの基準は「すべて成功」ではなく合格率となる。 |
| コミットがなくても変わるもの | ほとんどない。依存関係は固定されている。 | モデルのデプロイの (バージョンは廃止され、クォータも変わる)ほか、ツールのエンドポイントやベクトルストアの内容も変化する。同じコミットでも翌週には挙動が異なる可能性があるため、定期的にもチェックを実行する ([レッスン12](../lesson-12-production-monitoring/README.md)). |
| デプロイとリリース | デプロイがリリースとなる。 | `azd deploy` 新しい不変のエージェント <strong>バージョン</strong>. を作成する。バージョンを固定しない限り、エージェントのエンドポイントは最新バージョンを提供する。リリースはルーティングの変更なので、まず本番環境のバージョンを固定する。 |
| ロールバック | 以前のビルドを再デプロイする。 | エンドポイントを以前のバージョンに向ける。バージョンは削除するまで残り、バージョン番号が再利用されることはない。 |
| ID | 単一のデプロイ用ID。 | パイプラインIDはデプロイを行う。各エージェント自身のIDは、実行時にモデルやツールを呼び出す。必要なロールのみを付与する。 |
| 環境 | 通常は複数のスロットを持つ1つのアプリ。 | Learnでは、環境ごとに1つのFoundryプロジェクトを推奨している。 |
| テスト実行のコスト | CPU時間。 | モデルのトークンも消費する。このレッスンで再実行した5行の評価では、判定用トークンを約1万～1万2千消費し、約1分かかった。 |

## このレッスンの内容

| 項目 | 内容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | へのプッシュ： `main`ビルドとテスト、ステージングへのデプロイ、スモークテストを行い、承認後に本番環境へ昇格します。 |
| `workflows/evaluate-agent.yml` | プルリクエストのゲート：全員に対してオフラインチェックを行い、同じリポジトリからのプルリクエストでは実環境で評価します。 |
| `smoke-cases.json` | コースのスモークワークフローで使用する形式に沿った、再実行可能な5つのスモークテストケース。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 評価の定義と5行のデータセット。 |
| `evals/evidence.jq` | 許可リストに基づいて証跡アーティファクトを構築するため、エージェントの回答が実行環境の外に出ることはありません。 |
| `rollback.md` | ロールバック手順書。 |

ワークフローはこのフォルダーにあり、 `.github/workflows/`にはないため、コースのリポジトリ内では実行されません。使用するには、自分のリポジトリにコピーしてください ([手順5](#step-5-copy-and-adapt-the-templates)).

## パイプラインの概要

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| ゲート | 場所 | パイプラインを停止する条件 |
| --- | --- | --- |
| 単体テスト | `build-test`, `offline-checks` | エージェントのテストが1つでも失敗するか、エージェントにテストがない。 |
| `azd ai agent doctor --local-only` | `build-test` | プロジェクト定義またはパッケージ化ファイルに問題がある。Azureへのサインインは不要。 |
| スモークテストケース | `deploy-staging`, `promote-production` | デプロイされたバージョンが応答しない、または役割の範囲を逸脱する。 |
| 評価の合格率 | `live-eval` | 合格する行が80％未満。 |
| 環境の承認 | `evaluation`, `production` | 必須のレビュアーが承認していない。 |
| 提供バージョンの確認 | `promote-production` | エンドポイントが、昇格したばかりのバージョンを提供していない。 |

## 手順1：自分のマシンでチェックを実行する

ジョブが実行する内容を `build-test` 実行しておけば、パイプラインが失敗しても不意を突かれることはありません。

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

次に、オフラインのプロジェクトチェックを実行します。サインインは不要です。Foundryプロジェクトの値にはプレースホルダーを使用します。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

コマンドは、少なくとも1つのチェックが合格し、失敗がなければ0、チェックが1つでも失敗すれば1、すべてのチェックがスキップされた場合は2で終了します。 `azd env new` を実行すると新しい環境が既定になります。作業が終わったら `.azure/offline` フォルダーを削除して `azd env select <your-environment>` を実行し、元の環境に戻してください。

## 手順2：スモークテストケースを再実行する

`smoke-cases.json` は、コースのスモークワークフローで使うファイルと同じ形式です。各ケースはエージェントのResponsesエンドポイントにプロンプトを送信し、返信を検証します。

| 検証条件 | 意味 |
| --- | --- |
| `status` | HTTPステータスが一致すること。 |
| `contains_any` | 指定した単語のうち、少なくとも1つが含まれること。 |
| `contains_all` | 指定したすべての単語が含まれること。 |
| `contains_none` | 指定した単語がどれも含まれないこと。 |

大文字と小文字を区別せずに照合するため、エージェントが回答を言い換えても問題ありません。 `save_response_id_as` と `use_previous_response_id` で2ターンをつなぎます。これを使って、 `threading-turn-2` エージェントが伝えた内容を覚えているか確認します。

スモークテストケースは少数にして低コストに保ちます。エージェントが稼働し、役割の範囲内で動作していることを確認します。品質は評価で判定します。

パイプラインでは、これらのケースを `JFolberth/ai-smoketest` アクションで実行します。同じコミットに固定された同じランナースクリプトを、ノートPCから実行することもできます。まずエージェントをデプロイし、作成されたバージョンを確認します。

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

の `show` 出力にはIDが含まれるため、必要なフィールドだけを読み取ります。 `name`, `version` と `status`.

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

を置き換えて `--agent-version 1` バージョンを指定します `show` 。フラグを省略すると、エンドポイントが提供するバージョンをテストします。 `FOUNDRY_PROJECT_ENDPOINT` を `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`に設定します。 `smoke-tests.py` 作業が終わったら削除してください。これはダウンロードしたコピーであり、レッスンの一部ではありません。

## 手順3：シークレットなしでGitHubからAzureにサインインする

OpenID Connect (OIDC) を使うと、ワークフローは有効期間の短いGitHubトークンをAzureトークンと交換できます。パスワードを保存する必要はありません。Azureは、 <strong>フェデレーション資格情報</strong> を信頼します。これは、このリポジトリからこのサブジェクトで発行されたトークンが、このアプリとして動作できることを示します。 `azure/login` アクションがトークンを交換し、 `azd config set auth.useAzCliAuth true` によってazdがそのAzure CLIセッションを再利用します。

IDを作成する方法は2つあります。

| | `azd pipeline config` | 手動 (ポータルまたは `az`) |
| --- | --- | --- |
| 手間 | 対話型コマンド1つ。 | 手順が多い。 |
| ロール | 既定でContributorとUser Access Administratorを付与。 `--principal-role` でロールを変更する。 | Learnの記載に従って次のロールを付与します。 **Foundry User** と **Contributor** をFoundryプロジェクトに割り当てます。 |
| フェデレーション資格情報 | ブランチとプルリクエストのサブジェクトのみ。 | 環境を含め、使用するサブジェクトごとに1つ。 |
| 変数 | リポジトリ変数を書き込む。 | 自分で書き込む。 |
| 適している用途 | サンドボックスサブスクリプションでの学習。 | 共有サブスクリプションや本番サブスクリプション。 |

### が `azd pipeline config` 実行する処理は

`azd pipeline config` 対話型です。 `--no-prompt`を指定して実行することはできません。CIでazdが自動的にプロンプトなしモードを有効にする場合も同様です。テナントに変更を加えるため、このレッスンでは <strong>実行</strong> していません。以下の説明は、コマンドのヘルプとazd 1.40.2のソースに基づいています。

```bash
azd pipeline config
```

このコマンドは、

1. Microsoft Entraアプリ登録とサービスプリンシパルを作成するか、既存のものを再利用します。 (`--principal-id`, `--principal-name`)ロールを割り当てます。既定では、サブスクリプションに対してContributorとUser Access Administratorを付与しますが、これはデプロイパイプラインに必要な範囲を大きく超えています。
2. 発行者
3. のフェデレーション資格情報を追加し、対象ユーザーを `https://token.actions.githubusercontent.com` に設定します。サブジェクトは `api://AzureADTokenExchange`、現在のブランチ、 `repo:<owner>/<repo>:pull_request`です。 `main`.
4. リポジトリの <strong>変数</strong>, をシークレットではなく設定します。 `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` と `AZURE_CLIENT_ID`。これらのIDは資格情報ではありません。シークレットは `pipeline.secrets` の `azure.yaml`.
5. スターター `.github/workflows/azure-dev.yml` を追加します。ただし、リポジトリにファイルがない場合に限ります。ピン留めされておらず、トップレベルの `id-token: write`があるため、代わりにこのレッスンのテンプレートを使用してください。

これは <strong>しません</strong> GitHub環境用のフェデレーション資格情報を作成しません。古いazdを使用していて、BicepまたはTerraformのパラメーターに引用符、バックスラッシュ、改行が含まれている場合は、azd 1.40.2にアップグレードした後にもう一度実行してください。このリリースでは、これらの値の保存方法が変更されています (リリースノートについては [ソース](#sources)).

使用しないでください `--auth-type client-credentials` このパイプラインには使用しないでください。長期間有効なシークレットが作成されますが、これはまさにOIDCが回避するものです。

### 環境資格情報を追加する

を宣言するジョブは `environment:` OIDCサブジェクトを取得します `repo:<owner>/<repo>:environment:<name>`。テンプレート内の3つの環境には、それぞれ独自のフェデレーション資格情報が必要です。

| ジョブ | 環境 | サブジェクト |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

これを `credential-production.json`として保存し、他の2つについても、それぞれ固有の名前とサブジェクトを使って繰り返します。この手順はレッスンでは実行していません。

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

次に、コードのデプロイ用としてLearnに記載されているロールをIDに付与します。 **Foundry User** および **Contributor**, を対象のFoundryプロジェクトに割り当てます。割り当てのスコープはサブスクリプションではなく、プロジェクトにしてください。コンテナーのデプロイには、追加のAzure Container Registryロールが必要です。本番環境には、別のFoundryプロジェクトを使用し、理想的には別のIDも使用してください。

## ステップ4：環境と変数を作成する

で環境を作成します **Settings** > **Environments**:

| 環境 | 使用目的 | 保護設定 |
| --- | --- | --- |
| `evaluation` | プルリクエストのライブ評価 | 必須レビュアー。同じリポジトリからのプルリクエストではワークフローファイルを編集できるため、この承認が、レビューされていないコードがAzureにアクセスするのを防ぐ制御になります。 |
| `staging` | ステージングにデプロイ | デプロイ対象ブランチ： `main` のみ。 |
| `production` | 本番環境に昇格 | 必須レビュアー (最大6人), <strong>自己レビューを禁止</strong>, デプロイ対象ブランチ： `main` のみ。 |

ジョブの `environment:` によって、読み取る環境変数とシークレットが決まります。また、環境シークレットがジョブに渡されるのは、承認が通った後だけです。そのため、テンプレートはFoundryの値を各環境から読み取ります。例外は `AGENT_EVAL_ENABLED`です。 `live-eval` ジョブの `if:` は環境が確定する前に評価されるため、この切り替えには <strong>リポジトリ</strong> 変数を使用する必要があります。

これらの変数を <strong>各</strong> 環境に、その環境固有の値を設定して追加します。 `gh variable set` または設定ページを使用します。

| 名前 | 値 |
| --- | --- |
| `AZURE_CLIENT_ID` | アプリ登録のアプリケーション (クライアント) ID。 |
| `AZURE_TENANT_ID` | EntraテナントID。 |
| `AZURE_SUBSCRIPTION_ID` | Foundryプロジェクトがあるサブスクリプション。 |
| `AZURE_LOCATION` | プロジェクトのリージョン。例： `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | プロジェクトのAzureリソースID。 `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | プロジェクト内のモデルデプロイ名。例： `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4のエージェントが検索するベクトルストア。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

次に、ライブ評価を有効にします。このリポジトリ変数を設定するまでは無効です。

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### シークレットと変数のどちらを使う？

| 値 | 保存先 | 理由 |
| --- | --- | --- |
| クライアント、テナント、サブスクリプションのID | 変数 (組織の方針であれば、環境シークレットでも可) | これらはIDを示すもので、資格情報ではありません。サインインできるユーザーを決めるのは、フェデレーション資格情報のサブジェクトです。テンプレートは `secrets.X || vars.X`を読み取るため、どちらでも構いません。 |
| Foundryエンドポイント、プロジェクトID、モデル名 | 変数 | 設定情報。 |
| パスワード、キー、クライアントシークレット | どこにも保存しない。 | OIDCによって不要になります。追加する場合は環境シークレットに保存し、決して出力しないでください。 |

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

プッシュする前に、次の箇所を変更します。

| 場所 | 変更内容 |
| --- | --- |
| `env:` 各ファイルの先頭にある | `AGENT_DIR`, `SERVICE` (内のサービス名 `azure.yaml`), `SMOKE_CASES`と、ピン留めするバージョン。 |
| `paths:` フィルター | フィルターでは `env`を読み取れないため、パスのリテラルも変更してください。 |
| `PASS_RATE`, `MAX_ROWS` | ゲートのしきい値と、 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 内のデータセットサイズ上限、および独自のデータセット。 |

テンプレート内のすべてのアクションは、末尾のコメントにバージョンを記載したうえで、完全なコミットSHAにピン留めされています。各ピンは自分で確認してください。このコマンドはタグが指すコミットを出力します。

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

の場合 `actions/checkout` で `v7.0.1` 次を出力します `3d3c42e5aac5ba805825da76410c181273ba90b1`。これはテンプレート内の値です。

## デプロイワークフローの仕組み

`deploy-hosted-agent.yml` は、 `main` エージェント、スモークテストケース、またはワークフローに変更があった場合のプッシュ時と、手動実行時に起動します。最上位の `permissions` は空です。各ジョブは必要な権限だけを要求し、デプロイジョブ2つだけが `id-token: write`.

### ビルドとテスト

`build-test` にはAzureへのアクセス権がありません。エージェントの依存関係をインストールし、ユニットテストを実行します。 (テストがない場合は失敗します。テストのないパイプラインでは何もゲートできないためです。)を検証し、 `smoke-cases.json` を使って `jq`を実行し、 `azd ai agent doctor --local-only` にはプレースホルダー値を指定します。

### ステージングにデプロイ

`deploy-staging` 環境で実行され、 `staging` 一度に1つだけ (`cancel-in-progress: false`のため、新しい実行がデプロイの途中で割り込まず、前の実行が終わるまで待機します)。OIDCでサインインした後、次の処理を行います。

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` は新しいランナーで実行されるため、ワークフローはエージェントの `azure.yaml` が必要とするすべての値（テナント、プロジェクトのエンドポイントとID、モデルデプロイ、ベクトルストア）を設定します。ワークフローは `show` の下にあるファイルに出力を書き込み、 `$RUNNER_TEMP` バージョンとステータスだけを出力します。ステータスは `active`でなければなりません。その後、スモークテストケースをまさにそのバージョンに対して実行します。

デプロイ前に、ワークフローは `azure.yaml` がエージェントの `.agentignore`に記載されていることを確認します。azdは `azure.yaml` でコードと一緒にパッケージ化されます（除外しない限り）。本番ジョブはランナーのワークスペース内の `azure.yaml` を編集します。除外しないと、ルーティングの変更によってパッケージが変わり、新しいバージョンが作成されます。

### 本番環境に昇格

`promote-production` はレビュアーの承認を待ちます。プッシュから数時間後に承認される場合もあるため、ジョブはガード処理から始まります。 `main` にこの実行でビルドしたコミットより新しいコミットがある場合、停止します。代わりに新しい実行を承認してください。次に、以下を行います。

1. **現在、本番環境で提供されているバージョンを特定する.** 新しいランナーにはエージェントのazd状態がないため、Foundry REST APIに問い合わせて、エンドポイントが提供しているバージョンを確認します。404の場合は初回リリースです。
2. **本番環境をそのバージョンに固定する.** バージョンセレクターが指定されていない場合、エンドポイントは最新バージョンを使用します。また、 `azd deploy` はセレクターを `azure.yaml`に適用します。そのため、ジョブは現在のバージョンを100パーセント使用するルールを `azure.yaml`に書き込み、その後 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` を実行して、 `azd ai agent endpoint show "$SERVICE" -o json`で結果を確認します。新しいバージョンは作成されません。
3. **候補をデプロイする.** `azd deploy --no-prompt` 新しいバージョンを作成します。本番環境では、引き続き固定されたバージョンが提供されます。
4. <strong>候補をスモークテストする</strong> バージョン固定セッションを使って実行します。固定セッションは、コンピューティングが実行されている間、候補バージョンを維持します。アイドルタイムアウト後（ (既定では15分) ）、エンドポイントのバージョンで再開します。
5. **昇格する.** 候補を100パーセント使用するルールを書き込み、 `endpoint update` をもう一度実行します。
6. **確認する.** セッションを使わない新しいリクエストが、昇格後のバージョンから返される必要があります。応答にはそのバージョンが `agent_reference.version`.
7. **クライアントから見た状態で、もう一度スモークテストする**, バージョン指定なしで実行します。
8. **失敗時に元に戻す.** 昇格後のいずれかの手順が失敗した場合、ジョブは以前のバージョンに再度固定します。候補バージョンを削除することはありません。 [rollback.md](rollback.md).

重要な点は3つあり、レッスンのリプレイではそれぞれ確認できました。

- セレクターはリテラルです。azdは `${VAR}` を `agentEndpoint`内で展開しないため、ジョブはランナーのワークスペース内のファイルを編集します。この編集がコミットされることはありません。
- セレクターが受け付けるのは、100パーセントのルールを1つだけです。2つのルールに分けるとHTTP 400で拒否されたため、テンプレートはすべてのトラフィックを1つのバージョンにルーティングします。
- 初回リリースはゲートできません。固定できる対象がなく、既定のセレクターは最新バージョンを提供します。それでも承認とステージングのスモークテストによって保護されます。

## ステップ6：評価でプルリクエストをゲートする

`evaluate-agent.yml` には2つのジョブがあります。

**`offline-checks`** はフォークを含むすべてのプルリクエストで実行されます。エージェントのテストを実行し、スモークテストケースを検証し、評価定義にエージェントターゲットが1つ以上、評価器が1つ以上あることを確認します。また、データセットが空、 `query`のない行がある、または `MAX_ROWS` 行を超える場合は失敗します。トークンは消費しません。

**`live-eval`** は次の条件をすべて満たす場合にのみ実行されます。リポジトリ変数 `AGENT_EVAL_ENABLED` が `true`であり、プルリクエストが同じリポジトリからのもので、ドラフトではなく、作成者がDependabotではないこと。フォークやDependabotからのプルリクエストにはシークレットもOIDCトークンも渡されないため、このジョブには到達しません。ジョブでは次の処理を行います。

1. プルリクエストのコードを <strong>一時エージェント</strong> としてデプロイする `<agent>-pr<number>-<run id>`サービスに新しい名前を付けるため、ランナーのコピー内の `azure.yaml`を変更します。各プルリクエストはそれぞれ独自のコードをテストし、実際のエージェントには触れません。
2. 一時エージェントをスモークテストします。低コストの5つのリクエストで、評価器のトークンを消費する前にデプロイが機能することを確認します。
3. 実行ごとに一意な名前で評価を登録し、開始して、完了を待ちます。

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. をビルドする <strong>証拠</strong> アーティファクトを `evals/evidence.jq`で作成し、ジョブにサマリーテーブルを書き込み、ゲートに失敗した場合はチェックを失敗させます。
5. 失敗時やキャンセル時も含め、必ず評価と一時エージェントを削除します。

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 合格率の仕組み

`--fail-on "pass-rate=0.8"` 合格した行数を全行数で割ります。失敗、エラー、スキップされた行はいずれも実行結果に不利に働くため、1行の不具合は1つの誤答と同じだけ合格率を下げます。

の定義では `evals/azure.eval.yaml` 組み込みの `builtin.relevance` 評価器を使用します。各回答を1～5で採点します。スコアが評価器のしきい値以上なら、その行は合格です。しきい値は、 `initializationParameters.threshold`を設定しない限り3です。リプレイでは、評価器ごとのしきい値が適用されることを確認しました。審査モデルは `MODEL_DEPLOYMENT`から取得されるため、他のデプロイは必要ありません。

リプレイでは、次の2点に時間がかかりました。

- **応答を `{{sample.output_text}}`.** にマッピングする `sample.output_items`既定のマッピングでは
- **が送られます。そのため、エージェントがホストされたMCPツールを呼び出した行ではエラーになります。エラー行は合格率を下げます。.** `azd ai eval run start` 初回実行では、IDではなく評価名を使う `--eval <name>` には `--path`と `create` が必要です。新しいランナーの

### は常に新しい評価グループを作成するため、実行ごとに独自の名前を付けて削除します。

終了コード `azure.ai.evaluations` Learnによると、このコマンドは品質違反と運用上の失敗の両方で1を返します。リプレイでは、azd 1.40.2と **2** 1.0.0-beta.2を使ったところ、品質違反では **1** 、運用上のエラーでは終了しました。ワークフローはゼロ以外の終了コードをすべて失敗として扱うため、この違いには依存しません。独自のスクリプトでも同じようにしてください。

### 証拠に含まれる内容

生のエクスポートにはエージェントの回答全文、レポートへのリンク、ユーザー名が含まれるため、ワークフローからアップロードされることはありません。 `evals/evidence.jq` コピーされるのは許可リストにある項目のみです。ゲートの設定、実行ステータスと件数、トークン使用量、そして各行のクエリ、エージェントのバージョン、評価者、スコア、しきい値、ラベル、300文字に切り詰めた判定理由です。理由には回答から数語が引用される場合があるため、この成果物は機密情報として扱ってください。14日間保持されます。生ファイルはクリーンアップ手順で削除されます。

### ゲートを自分で実行する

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

を取得し `<run-id>` の出力から `run start` ゲートの終了コードを `--arg gate_exit`. `export.json` には回答全文とレポートへのリンクが含まれるため、Gitで無視されます。作業が終わったら削除してください。PowerShellでは、 `"$FOUNDRY_PROJECT_ENDPOINT"` を `$env:FOUNDRY_PROJECT_ENDPOINT` に置き換え、 `cd lesson-13-agent-cicd\evals`.

### 代替手段 (ベータ)

Learnでは、 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)についても説明されています。これはエージェントIDを `name:version`として受け取ります <strong>ベータ</strong>, であり、タグが変わり得るうえ、このレッスンでは実行していません。採用する場合は、ここにある他のすべてのアクションと同様に、レビュー済みのコミットに固定してください。

### Evals APIに関する注意

OpenAI Python SDKは、OpenAIプラットフォームのEvals APIが非推奨であり、2026年11月30日に終了するという通知を表示します。このレッスンの評価実行は2026年12月10日にも成功し、その日に確認した `azd ai eval` およびGitHub ActionのLearnページには、非推奨化についての記載はありません。このレッスンでは `azd ai eval`を使用しています。これはLearnがパイプライン向けに案内している方法です。これを基に構築する前に、 [ソース](#sources) にあるLearnページを再確認し、変更に注意してください。

## ブランチ保護

の `main` の <strong>設定</strong> > <strong>ブランチ</strong> (またはルールセットで、):

- マージ前にプルリクエストを必須にし、Code Ownersによる承認を必須にします。 `CODEOWNERS` のエントリーを追加して、 `.github/workflows/` ワークフローの変更にパイプラインのオーナーによるレビューが必要となるようにします。
- ステータスチェックを必須にします。 <strong>オフラインチェック</strong> および <strong>プルリクエストのエージェントを評価</strong>.
- マージ前にブランチを最新の状態にすることを必須にします。
- 強制プッシュと削除をブロックします。

必須ジョブが <strong>スキップされた</strong> と報告されても、 `Success` マージはブロックされません。そのため、フォークからのプルリクエスト、ドラフトのプルリクエスト、および `AGENT_EVAL_ENABLED` が未設定の場合は、ライブゲートを通過してしまいます。フォークからのコントリビューションについては、変更をレビューしてからブランチを自分のリポジトリにプッシュし、同じリポジトリからプルリクエストを作成してゲートを実行してください。 `AGENT_EVAL_ENABLED` がない場合は、合格ではなくゲートが無効になっていると見なしてください。

## コスト管理

| 手段 | テンプレートでの使い方 |
| --- | --- |
| パスフィルター | どちらのワークフローも、エージェント、評価、スモークテストケース、またはワークフローファイルが変更された場合にのみ実行されます。 |
| 同時実行制御 | 評価では、同じプルリクエストの古い実行をキャンセルします。一方、デプロイジョブはキューに入るため、デプロイが途中で打ち切られることはありません。 |
| スキップ規則 | ドラフトのプルリクエスト、フォークからのプルリクエスト、Dependabotのプルリクエストでは、ライブジョブは開始されません。 |
| スイッチ | ライブジョブは、 `AGENT_EVAL_ENABLED` が `true`. |
| 行数の上限 | `MAX_ROWS` (25) トークンを消費する前にオフラインジョブを失敗させます。 |
| 小規模なデータセット | 5行の評価では、判定用トークンが約1万〜1万2千トークン使用され、所要時間は50〜75秒でした。 |

判定呼び出しはデプロイの1分あたりのトークン上限を消費するため、小規模なデプロイで2つのプルリクエストを同時に評価すると、HTTP 429が発生することがあります。その場合はCI用に別のデプロイを使用してください。クリーンアップ手順の前にランナーが停止すると、一時エージェントと評価が残ります。時々、残ったものを整理してください。エージェント名は `<agent>-pr<number>-<run id>`、評価名は `pr<number>-<run id>-<attempt>`です。このレッスンのコマンドを再実行した後も、 `eval-data-<timestamp>` に一致する行を持つ `evals/dataset.jsonl` という名前のデータセットがプロジェクトに残っていたので、これらも整理してください (「 [クリーンアップ](#clean-up))」を参照してください。プルリクエストのゲートをスケジュールで再実行しないでください。本番環境の継続的な評価については、 [レッスン12](../lesson-12-production-monitoring/README.md).

## ロールバック

`rollback.md` が手順書です。要点は、ロールバックは再デプロイではなくルーティングの変更だということです。エンドポイントを最後に正常だったバージョンに固定し、 `azd ai agent endpoint update`どのバージョンが応答するかを確認してください。問題のあるバージョンを慌てて削除しないでください。Learnには、削除はロールバックではないと明記されています。

## パイプラインを強化する

| 実践項目 | 理由 |
| --- | --- |
| すべてのアクションを完全なコミットSHAに固定し、末尾のコメントにバージョンを記載する | タグは変更されます。侵害されたタグは、あなたの権限を使ってパイプライン内で実行されます。 |
| Dependabotに固定情報を更新させる | 以下のスニペットを参照してください。SHAとコメントをまとめて更新します。 |
| アクションに完全な長さのコミットSHAを必須とするリポジトリポリシーを有効にする | これにより、レビューに頼るのではなく、未固定のアクションをプラットフォームが拒否します。 |
| `permissions: {}` を最上位に設定し、さらにジョブごとに | ジョブが取得するのは、明示的に要求したものだけです。 `id-token: write` はAzureにサインインするジョブにのみ現れます。 |
| `persist-credentials: false` チェックアウト時に | ジョブのトークンがチェックアウトしたリポジトリに残らないようにします。 |
| 絶対に使用しないでください `pull_request_target` プルリクエストのコードと一緒に | これはシークレットを使って実行されます。これらのテンプレートでは `pull_request`. |
| を決して入れないでください `${{ github.event.* }}` テキストを `run:` | 信頼できないタイトルやブランチ名がシェルコードになります。 `env:`. |
| 経由で渡してください。 `azd env get-values` または生の `azd ai agent show` 出力を表示しないでください | これらにはIDとエンドポイントが含まれます。必要な2つのフィールドだけを出力してください。 |
| IDをステップの `env:` 非表示にできないブロックに含めないでください | GitHubはステップの `env:` 値をログの冒頭に表示するため、テンプレートでは実行IDを `$RUNNER_TEMP`. |
| の変更は `.github/workflows/` Code Ownersを通じてレビューする | 同一リポジトリからのプルリクエストでは、Azureアクセス権を持つワークフローを変更できてしまいます。 `evaluation` 環境の承認が2つ目の制御になります。 |

Dependabotが読み取るのは `.github/workflows/`以下のワークフローのみなので、まずテンプレートをコピーしてください。これを `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## トラブルシューティング

| 症状 | 原因 | 対処法 |
| --- | --- | --- |
| `azure/login` が次のエラーで失敗する `AADSTS70021`、一致するフェデレーションIDレコードがない | ジョブのOIDCサブジェクトにフェデレーション資格情報がありません。 `environment:` を使用するジョブでは環境サブジェクトが使われますが、 `azd pipeline config` はそれらを作成しません。 | 用の資格情報を追加してください `repo:<owner>/<repo>:environment:<name>` ([ステップ3](#add-the-environment-credentials)). |
| `azure/login` がIDトークンを取得できない | ジョブに `id-token: write`. | がありません。そのジョブだけにこの権限を追加してください。 |
| `azd deploy` または `azd ai agent delete` が認可エラーで失敗する (通常はHTTP 403) | IDに、プロジェクトのFoundry UserまたはContributorロールがありません。 | プロジェクトスコープで両方のロールを割り当ててください。 |
| `azd ai agent show` 新しいazd環境で | `show` が読み取る値を `azd deploy` がazd環境に書き込みますが、新しいランナーにはまだ値がありません。 | を実行してください `show` の後に `azd deploy` を同じジョブ内で実行します。 `azd ai agent endpoint show` 新しい環境で動作します。 |
| `azd ai agent doctor` (なしで `--local-only`) が失敗する <strong>ホスト型エージェントはアクティブです</strong> | エージェントはまだそのプロジェクトにデプロイされていません。 | を実行してください `azd deploy`。パイプラインではデプロイ前に `--local-only` のみを使用します。 |
| 「新しいコミットが入ったら停止する」 | 古い実行を承認したか、再実行しました。 | 最新の実行を承認してください。ロールバックは再実行ではなく再固定です ([rollback.md](rollback.md)). |
| スモークテストケースが `contains_any` | に失敗する | 実際のリグレッションか、表現のずれのどちらかです。 ([ステップ2](#step-2-replay-the-smoke-cases))で同じケースをノートPCから実行し、ジョブログの返信を確認してから、指示を修正するか、許容する表現を広げてください。 |
| 評価の `errored` 行数が | 既定の応答マッピングは、ツール呼び出し行でエラーになります。 | を `response` にマッピングします `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` が失敗する | 初回実行では評価名と `--path`. | が必要です。ワークフローと同じように名前を渡してください。 |
| ゲートステップが終了コード2で終了する | 品質基準違反です (「 [終了コード](#exit-codes)). | 」を参照してください。ジョブのサマリーテーブルを確認し、エージェントまたはしきい値を修正してください。 |
| `azd ai eval` 拡張機能の状態を読み取れなかったという警告が出る | `delete` azdプロジェクトの外で実行されました。この警告は無害です。 | 無視してかまいません。評価が削除されたことを確認してください。 |
| 評価でHTTP 429が発生する | 判定用デプロイのクォータを使い切っています。 | 待ってから再実行するか、クォータを引き上げるか、CI用に別のデプロイを使用してください。 |
| 「テストがない/test_*.py」エラー | エージェントに単体テストがありません。 | テストを追加してください。テストのないパイプラインでは何もゲートできません。 |
| という名前のエージェントが残っている `<agent>-pr<number>-<run id>` | クリーンアップ手順が実行されませんでした。 | Foundryポータルで削除してください。 |

## クリーンアップ

実践として実際のパイプラインを構築した場合は、作成したものを削除してください。

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

最初のコマンドは、 `dev-onboarding` サービスが `azure.yaml` で説明されているエージェントを、そのすべてのバージョンとともに削除します。エージェントのフォルダーで実行してください。azdは `azure.yaml`からサービス名を検索するため、エージェント名がサービス名と異なる場合は拒否されます。1つのバージョンを削除するには `--version <number>` を追加します。 `azd ai eval delete` は評価とその実行を削除しますが、読み込んだデータセットは削除しません。 `eval-data-<timestamp>` の行が `evals/dataset.jsonl` の条件に一致する名前のデータセットはプロジェクトに残るため、それらも一覧表示して削除してください。データセットのコマンドは別のベータ版 `azure.ai.dataset` 拡張機能に含まれています。 [レッスン9](../lesson-9-agent-optimizer/README.md#clean-up) では、そのインストール方法、コマンド、そしてプレフィックスで削除する前にデータセットの行を確認すべき理由を説明しています。次に、 <strong>設定</strong> > <strong>環境</strong> で環境を削除し、 `AGENT_EVAL_ENABLED` 変数を削除して、コピーしたワークフローを削除します。アプリ登録を削除すると、そのフェデレーション資格情報も削除されます。

## 検証内容

2026年12月10日に、azd 1.40.2、 `azure.ai.agents` 1.3.1、および `azure.ai.evaluations` 1.0.0-beta.2 (<strong>ベータ</strong>).

<strong>ライブ実行</strong> は、使い捨てのMicrosoft Foundryプロジェクトに対して、ワークフローが実行するコマンドを開発者IDで手動実行して検証しました。

- レッスン4の `azure.yaml` をスクラッチフォルダーに採用し、 `azd ai agent init --template`で実行した後、 `azd deploy --no-prompt`.
- 5つのスモークテストケースは (5件中5件が成功し)、 [ステップ2](#step-2-replay-the-smoke-cases) のランナースクリプト経由と、 [`rollback.md`](rollback.md)のプレーンなリクエストの両方で、bashとPowerShellにて実行しました。
- エンドポイントを特定のバージョンに固定し、新しいバージョンをデプロイして昇格させ、 `agent_reference.version`を通じて配信中のバージョンを確認し、ロールバックしました。また、 `azd ai agent delete --version`.
- も確認しました。 `.agentignore` 変更では、レッスン4独自の `.agentignore`, `azd package` が `azure.yaml` をコードパッケージに配置します。 `azure.yaml` を除外した状態で、バージョンセレクターを変更して再度実行しても、 `azd deploy --no-prompt` 新しいバージョンは作成されませんでした。
- 評価ゲートでは、 `create`, `run start`, `run show --wait --fail-on`, `run output export`と `delete`を含め、証拠フィルター、評価者ごとのしきい値、終了コードを検証しました。
- プルリクエストごとに一時エージェントを作成するフローと、クリーンアップを検証しました。
- `azd ai agent doctor --local-only` (7件成功、0件失敗、8件スキップ).

**オフラインで確認済み:** `tests/test_agent_cicd.py` 両方のワークフローを解析し、ピン留めされたバージョン、権限、トリガー、スモークテスト、評価ファイル、エビデンスフィルター、およびこの README 内のコマンドとフラグをチェックします。 `actionlint` ShellCheck 1.7.12 では、どちらのテンプレートにも問題は報告されませんでした。

**未実行:**

- GitHub ホステッドのワークフロー実行。環境の承認、ランナーからの OIDC サインイン、ジョブが承認待ちの間の同時実行動作、アーティファクトのアップロードはテストしていません。
- `azd pipeline config` と `az ad app federated-credential create`。説明はヘルプテキストと azd のソースに基づいています。
- この `microsoft/ai-agent-evals` アクション。
- Azure ロールの最小セット。リプレイでは開発者 ID を使用しました。
- エージェントを削除すると、Entra エージェント ID も削除されるかどうか。
- ステージング用と本番用のプロジェクトを分けること。リプレイでは両方のステージに同じプロジェクトを使用しました。

## 参考資料

- [CI をセットアップ/Azure Developer CLI を使用したホステッド エージェントの CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (プレビュー)
- [CI をセットアップ/ホステッド エージェントの CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action で評価を実行する方法](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (プレビュー)
- [azd CLI でエージェントの評価を実行する](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (プレビュー)
- [Microsoft Foundry 評価拡張機能の概要](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI を使用してホステッド エージェントを本番環境に昇格する](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [ホステッド エージェントを管理する](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry のエージェント開発ライフサイクル](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service のホステッド エージェント](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [モデルの提供終了スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect を使用して GitHub Actions から Azure に認証する](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI/CD パイプラインでの Azure Developer CLI のサポートについて確認する/CD パイプライン](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 リリースノート](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect によるセキュリティ強化について](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [デプロイ用環境の管理](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [セキュリティで保護された使用方法のリファレンス](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot を使用してアクションを最新の状態に保つ](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [条件を使用してジョブの実行を制御する](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) と [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 次のステップ

- リリース後にエージェントを監視する： [レッスン 12：本番環境の監視](../lesson-12-production-monitoring/README.md).
- 次のリリースまでにトレースを基にエージェントを改善する： [レッスン 9：Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- エージェントに対して定期的な処理を実行する： [レッスン 10：ルーティン](../lesson-10-routines/README.md).
- エージェントにメモリとスキルを追加する： [レッスン 14：メモリとスキル](../lesson-14-memory-and-skills/README.md).
- デプロイ自体を見直す： [レッスン 4](../lesson-4-agentdeployment/README.md) と [レッスン 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->