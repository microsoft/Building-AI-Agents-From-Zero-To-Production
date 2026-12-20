# レッスン11：Foundry音声エージェントでエージェントに声を与える

> **ステータス (2026年12月10日に Microsoft Learn で確認済み).** Microsoft Foundry **音声エージェントは
> 一般提供されています (GA)<strong>. 一部の関連機能はまだ </strong>プレビュー**: GPT-Live 音声エージェント
> (`sub_protocol: live`)、 `microsoft-realtime-flash-1` モデル、SIP バインディング、テレフォニーキャンペーン、
> 通話後の配信、インラインサブエージェント、WebRTC です。このレッスンでは GA の機能のみを使用し、すべての
> プレビュー機能を明記します。 <em>プレビュー</em> は、サービスレベル契約がなく、機能が変更される可能性があり、Microsoft が本番環境での使用を
> 推奨していないことを意味します。

> **検証内容.** 2026年12月10日に使い捨ての Foundry プロジェクトで実行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2、 `azure.ai.agents` 1.3.1)、マネージド
> 音声エージェントの作成、および `voice_client.py` を使った `--text` 、 `--wav` (あいさつ、ツール呼び出し、文字起こし、音声の
> やり取り). **未完了:** `azd deploy` まで実行 (最終セクションを参照)、マイククライアント、ホスト型ラッパーの
> 経路、プレイグラウンド。オフラインテストは Azure アカウントなしで CI で実行されます。

「 [レッスン2](../lesson-2-agent-development/README.md) 」ではテキストエージェントを作成しました。多くの実際のユーザーは
入力したいのではなく、ハンズフリーで話し、1秒以内に回答を聞きたいと考えています。 <strong>音声エージェント</strong>
はまさにそれを実現します。このレッスンでは、1つの `azd` コマンドで作成してデプロイし、
Pythonから会話します <strong>マイクなしで</strong>.

## 学習内容

- 音声エージェントと、これまでに作成したテキストエージェントとの違い。
- 実行方法の2つの選択肢： <strong>マネージド</strong> (Foundryがすべてをホストする方式) または <strong>ホスト型ラッパー</strong> (コードが
  回答を生成する方式).
- リアルタイムモデル、音声、ターン検出、文字起こしの設定が行うこと。
- クライアントが WebSocket 経由で接続する方法と、会話中に発生するイベントの順序。
- 入力したテキストや録音した音声ファイルでテストする方法、および (必要に応じて) マイクを使ってテストする方法。
- レイテンシ、コスト、リージョン、セキュリティの基本。

## 前提条件

1. [レッスン2](../lesson-2-agent-development/README.md) (で、エージェント、指示、ツールとは何かを理解していること).
2. 音声エージェントを利用できるリージョンの Microsoft Foundry プロジェクト (「
   [サポートされているリージョン](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   」およびプロジェクトの <strong>モデル</strong> ページを参照).
3. プロジェクトの **Foundry ユーザー** ロール (エージェントの作成と呼び出しが可能です).
4. Azure CLI にサインイン済みであること (`az login`), **Azure Developer CLI (`azd`) 1.37.0 以降** および
   `azure.ai.agents` 拡張機能 **1.0.0 以降** (このレッスンは azd 1.40.2 と拡張機能 1.3.1 で実行しました)、さらに
   **Python 3.12 以降**.
5. **コストに関する注意.** 音声エージェントでは、リアルタイムモデルの入力および出力の (音声トークン)、文字起こし用の音声
   認識、追加した電話やアバター機能に対して課金されます。短いテスト会話の
   コストは数セントですが、セッションを開いたままにしても課金されません。「
   [音声ベースのエージェントの価格](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

」を参照してください。レッスンフォルダーで Python をセットアップします：

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. 音声エージェントとテキストエージェントの違い

「 <strong>音声エージェント</strong> 」は、実行時にライブの <strong>音声間</strong> セッションを使用する Foundry エージェントです。通常の
要求と応答の代わりに、音声が1つの開いた接続を通じて双方向に流れます。Foundry はこの
セッションを **Voice Live**, を通じて実行します。これは音声認識、 <strong>ターン交替</strong> (つまり、話し終わった
タイミングの判定)、モデル、音声合成を処理するサービスです。

| | テキストエージェント (レッスン2) | 音声エージェント |
|---|---|---|
| 入力と出力 | テキストによる1回の要求と1回の応答 | 双方向のストリーミング音声 (テキストも使用可能) |
| 接続 | HTTPS (Responses API) | 会話ごとに1つの WebSocket |
| ターンの終了を判断するのは誰か | ユーザー (メッセージを送信する) | サービス (ターン検出) |
| ユーザーは割り込めるか | いいえ | はい (バージイン) |
| テキスト入力でテスト `azd ai agent invoke` | はい | **いいえ.** これは音声クライアントではありません。プレイグラウンド、またはこのレッスンのような Voice Live クライアントを使用してください |
| 対話モード | 変更可能 | **作成時に固定.** 切り替えるには、別のエージェントを作成 |

2つの <strong>アーキテクチャが</strong> あります。選択したモデルに応じて、サービスがどちらかを選びます：

| アーキテクチャ | 処理の流れ | 選択するケース |
|---|---|---|
| <strong>ネイティブ音声間</strong> (リアルタイムモデル) | 音声入力、モデル、音声出力 | 最も自然でレイテンシの低い会話を実現したい場合。このレッスンではこれを使用します |
| <strong>カスケード</strong> | 音声認識、テキストモデル、音声合成 | テキストモデル、文字起こしの完全な制御、または Azure 音声が必要で、レイテンシの増加を許容できる場合 |

## 2. マネージド方式とホスト型ラッパーのどちらを選ぶか

| 選択肢 | ロジックの実行場所 | ステータス | 使用するケース |
|---|---|---|---|
| <strong>マネージド音声エージェント</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。コードもコンテナーも不要で、 <strong>独自のモデルデプロイも不要</strong> | GA | 指示とツールだけで十分な場合。 <strong>このレッスン</strong> |
| 独自のモデルを使用するマネージド音声エージェント (`modelType: self_deployed`) | 作成したデプロイ上の Foundry | GA | 独自のデプロイを使用する必要がある場合 (クォータ、コンプライアンス、カスケード型テキストモデル) |
| <strong>ホスト型音声ラッパー</strong> (`conversationEngine: { type: hosted_agent }`) | ホストされているエージェント ([レッスン4](../lesson-4-agentdeployment/README.md)) が回答テキストを生成し、音声ラッパーが音声を追加 | Learn の記事を確認してください。一部はプレビューと記されています | フレームワークやプライベートデータへのアクセスなど、カスタムコードが必要なロジック |

どちらのマネージド方式でも、クライアントの使用感は同じです。ホスト型ラッパーでは、2つのサービスを組み合わせて
`azure.yaml` (ホスト対象と、それを参照する音声ラッパーを `conversationEngine`)使用します。このレッスンでは
デプロイしません。
[Learn の手順](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 会話を形作る設定

| 設定 | 機能 | このレッスンでの設定 |
|---|---|---|
| <strong>モデル</strong> (`model.id`) | リアルタイム音声モデル。 `modelType: managed`の場合、 <strong>サービスが</strong> ホストします | `gpt-realtime-2.1` |
| <strong>音声</strong> (`voice`または `audio.output.voice`) | エージェントの声。Azure 標準音声など `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>ターン検出</strong> (`audio.input.turnDetection`) | 呼び出し元が話し終えたタイミング。既定で有効。種類には `server_vad` (無音ベースの検出), `semantic_vad` および Azure のセマンティック型が含まれます | 既定 |
| <strong>文字起こし</strong> (`audio.input.transcription`) | ログや表示用に、呼び出し元が話した内容をテキスト化します。モデルの <em>名前</em> （例： `azure-speech`。デプロイ名ではありません） | 既定 |
| <strong>あいさつ</strong> (`greeting`) | セッション開始時にエージェントが話す内容 | テンプレート |
| <strong>指示</strong> | 音声プロンプトは簡潔にします。性格、環境（ (「通話中」)）、口調、目標、ガードレール | 「 `azure.yaml` |
| <strong>ツール</strong> (`tools`) | エージェントが呼び出せる関数。クライアントが `function` ツールを実行し、結果を返します | `get_onboarding_checklist` |
| <strong>音声形式</strong> | 既定では 24 kHz、16ビット、モノラル PCM | 同じ |

このフォルダーで `azure.yaml` を開きます。ここまで設定した内容はすべて、コード不要の1つのサービスブロックに含まれます。
Learn では、高度なフィールドの全一覧を確認できます。
[音声エージェントを構成する](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **廃止スケジュールを確認してモデルを選ぶ.** リアルタイムモデルには公開済みの廃止
> スケジュールがあります。2026年12月10日時点で Learn には、 `gpt-realtime` (2025-08-28) 2027年3月2日に廃止 (後継モデル
> `gpt-realtime-2.1`), `gpt-realtime-mini` 2027年6月15日に廃止 (後継モデル `gpt-realtime-2.1-mini`) および
> `gpt-live-1` 2027年9月10日に廃止 (後継モデル `gpt-live-1.1`)と記載されていました。 `azd` ヘルプでは、引き続き
> `gpt-realtime` が既定として表示されているため、このレッスンでは `gpt-realtime-2.1` を明示的に設定します。「
> [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 」を確認してから構築してください。テキストエージェント向けのコースポリシーである `gpt-5.1` は、リアルタイムモデルには適用されません。これらは
> それぞれ独自の日程を持つ別のモデルファミリです。

## 4. 音声エージェントを作成してデプロイする

`azd ai agent init --kind prompt-voice` がマニフェストを自動作成します。このリポジトリには、Dev Buddy の指示、あいさつ、ツールを含む
生成結果がすでに含まれているため、 `init` を省略して `azure.yaml` そのまま使用できます。
何が `init` 生成されるかを確認するには、空の作業用フォルダーで実行します：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

このコマンドは `kind: prompt-voice`, `modelType: managed`, `model.id` と `voice`を書き込みます。 `--voice`
フラグは <strong>新規の</strong> 音声エージェント専用です。後から音声を変更するには、 `azure.yaml`を編集します。なお、 `init` 既存の
プロジェクトに対して実行すると、プロジェクトのエンドポイントも `azure.yaml`に書き込まれます。実際の
エンドポイントを含むこのファイルをコミットしないでください。

このレッスンのエージェントをデプロイするには、 `azure.yaml` を空のフォルダーにコピーしてから、 `azd ai agent init`
を実行してプロジェクトを選択するか、既存のプロジェクトを指定します。以下の手順では、
フォルダー内にいて、その `azure.yaml` が `dev-onboarding-voice` サービスと azd 環境を定義していることを前提とします：

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` が必要なのはプロジェクトがまだ存在しない場合のみです。既存のプロジェクトを再利用する場合は、
省略してください。エンドポイントの出力から、末尾が `endpoints.voice` のものを探してください。 `/endpoint/protocols/voice?api-version=v1`.
これが音声プロトコルの WebSocket アドレスです。

## 5. マイクなしで Python から接続する

`voice_client.py` は Foundry SDK を使用して、エージェントへの Voice Live WebSocket を開きます
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) および自分のサインイン情報
(`DefaultAzureCredential`)。必要なのはプロジェクトのエンドポイントとエージェント名だけです：

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

クライアントはあいさつを出力し、質問を実行して、ツール呼び出しがあればローカルで応答し、文字起こしを出力します。
返された音声の量、最初の音声が届くまでの時間、受信したイベントの種類も表示します。録音済みの音声をマイクからの入力のように認識させるには、24 kHz、16ビット、モノラルの WAV ファイルを
で指定します。クライアントは `--wav question.wav`これを
リアルタイムの速度でストリーミングし、その後に1秒間の無音を送信します。これによりターン検出で発話の終了が認識されます。

### イベントの流れ

プロトコルを暗記する必要はありませんが、順序を知っておくとデバッグに役立ちます：

| 手順 | イベント (特に記載がない限り、サーバーからクライアント) | 意味 |
|---|---|---|
| 1 | `session.created`, `session.updated` | エージェントの設定でセッションが開始しました |
| 2 | `response.created`、続いて `response.output_audio.delta` および `response.output_audio_transcript.*` | あいさつが再生されます |
| 3 | `conversation.item.create` および `response.create` (クライアントからサーバー) | テキストのターンを送信します。音声の場合は、代わりに `input_audio_buffer.append` を送信します |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | ターン検出が話し始めと話し終わりを検出しました (音声のみ) |
| 5 | `conversation.item.input_audio_transcription.completed` | 話した内容のテキスト |
| 6 | `response.function_call_arguments.done` | エージェントがツールを要求しています。 `function_call_output` 項目を含めて応答します。 `response.create` |
| 7 | `response.output_audio.delta` (複数の), `response.output_audio_transcript.done` | 話し言葉の回答が、小さなチャンクに分けて届きます。受信したら再生します |
| 8 | `response.done` | ターンが終了しました。 `status` は `completed`、または終了しなかった理由を示します |

すべてが1つのWebSocket上のJSONテキストで、音声はその中にbase64として含まれます `delta`。ブラウザーでは
同じイベントを使用するため、SDKではそれらを型付きオブジェクトとして公開しています。

## 6. オプション：マイクを使用する

`voice_mic.py` マイクの音声をエージェントにストリーミングし、応答を再生します。発話すると割り込みが可能で、 (あなたが話すと、
キューに入っている音声は破棄されます)。エージェントが自分の音声を聞かないよう、ヘッドセットを使用してください。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> この手順は **オプションであり、検証されていません** 。このコースではテスト用マシンにオーディオハードウェアがなかったためです。
> 動作がおかしい場合は、Foundryポータルのプレイグラウンドで同じエージェントをテストしてください (**ビルド > エージェント >** 自分のエージェント **> 開く
> プレイグラウンドで**) クライアントの問題とエージェントの問題を切り分けられます。

## 7. レイテンシ、コスト、リージョン、セキュリティ

- **レイテンシ.** 自然な会話には、1秒を大幅に下回る時間で最初の音声が必要です。クライアントは
  <em>最初の音声までの時間</em>. を出力します。ツール呼び出しは時間を延ばすため、ツールを高速に保ち、暫定応答として (短い
  「少々お待ちください」) を使用してください。遅いツールがある場合、カスケード型アーキテクチャでは各段階で1回ずつ処理が追加されます。
- **コスト.** 料金は音声トークンと音声サービスに応じて発生するため、無音のセッションが長く続いても
  コストがかかります。不要になったセッションは終了してください。 `response.done` イベントには推定コストが含まれることがあり、
  クライアントが出力します。請求額ではなく、あくまで推定値として扱ってください。
- **リージョンとモデル.** 利用可否は、プロジェクトのリージョン、モデル、音声、サブスクリプションによって異なります。
  ポータルの <strong>モデル</strong> ページを確認してください。このレッスンだけを確認しても不十分です。
- **セキュリティ.** キーやトークンをWebページやモバイルアプリに含めてはいけません。Pythonクライアントは
  Microsoft Entra IDのIDでサインインします。ブラウザーアプリでは、有効期間の短い認証情報を **独自の
  バックエンド**, から取得してください。バックエンドでIDとFoundry Userロールを保持します。音声や文字起こしの全文をログに記録しないでください。
  音声から人物を特定できるため、 `.gitignore` では除外されています `*.wav`.
- **ガードレール.** エージェントがパスワードやトークンを尋ねないよう指示に明記してください。この
  レッスンの指示にもそう記載されています。また、 [レッスン5](../lesson-5-hosted-agents-production/README.md).

## 8. クリーンアップ

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

実行します `--force` 。ライブセッションまたは最近のセッションがあるエージェントは、そうしないと削除されないためです。ローカルの
`reply.wav` ファイルを削除します。 `azd` 専用のプロジェクトが作成されている場合は、 `azd down` 次のコマンドで **リソース
グループ全体を削除します**: 共有しているプロジェクトに対しては絶対に実行しないでください。

## トラブルシューティング

| 症状 | 原因 | 対処方法 |
|---|---|---|
| `azd ai agent invoke` 音声会話を開始できないというメッセージが表示される | 音声エージェントはテキストエージェントではありません | を使用するか、プレイグラウンドを使用してください `voice_client.py` 。 |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 変数が設定されていない | プロジェクトのエンドポイントを設定してください (を使って `/api/projects/<project>`) |
| `Could not get an access token` | サインインしていない | を実行してください `az login` |
| `403` または接続時にアクセス許可エラーが発生する | ロールが不足している | 次のロールを割り当ててもらってください： **Foundry User** プロジェクト上で |
| デプロイ時にモデルまたは音声が拒否される | お使いのリージョンでは利用できない | ポータルの <strong>モデル</strong> ページで別のモデルまたは音声を選ぶか、別のリージョンを選択してください |
| `needs 24 kHz, 16-bit, mono PCM` | WAV形式が正しくない | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| エージェントは完了するが音声がない | 音声出力モダリティが削除されている | デフォルトのままにする `outputModalities` か、含めてください `audio` |
| 発話内容の文字起こしがない | 文字起こしが無効になっている | 設定してください `audio.input.transcription.model` を `azure-speech` |
| エージェントが自分自身に応答し続ける | スピーカーの音声がマイクに入っている | ヘッドセットを装着してください |
| `Timed out waiting for the agent` | ツールの処理が遅いか、容量が不足している | 増やしてください `--timeout`。ツールも確認してください |

## 検証済みの内容

ライブ環境で確認しました。 `azure-ai-projects` 2.11.0とマネージドモデルを使用し、 `gpt-realtime-2.1` (モデルの
デプロイは不要でした):

- **`azd ai agent init`** を使用して `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  ここで使用している形式のマニフェストが生成されました (`modelType: managed`, `model.id`、トップレベルの `voice`)。これにより
  実際のプロジェクトエンドポイントが生成された `azure.yaml`に書き込まれるため、そのファイルをコミットしないでください。
- **`azd deploy`** マニフェストは受け入れられ、「音声エージェントをデプロイ中」に到達しましたが、テスト用マシンでは
  3回失敗しました。エラーは `AzureDeveloperCLICredential: exit status 1`遅い `az` トークン要求が
  azdの短いサインインタイムアウトを超過したためです。代わりにPython SDKで同じバージョンのエージェントを作成しました。
  (`agents.create_version` モデル、指示、挨拶、ツールは同じものを使用しました)。このエラーが発生した場合は、
  でウォームアップしてから `az account get-access-token`再試行してください。このコースではazdによるデプロイが問題なく完了することは確認できませんでした。
- **`--text "What should I do on day two?"`**: 挨拶は音声で届きました (約9秒後に)エージェントが
  `get_onboarding_checklist` を呼び出し、 `{"day": 2}`3つの項目を読み上げ、約14秒の音声をストリーミングしました
  。文字起こしもありました。ツール呼び出しを含む、最初の音声までの時間は0.78秒でした。イベントは約120件で、その大部分は
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` と `response.output_item.added`でした。サービスから報告されたターンのコストは約
  0.013米ドルでした (（推定値）。).
- **`--wav`** 24 kHzのモノラルファイルをリアルタイムでストリーミングしたところ、エージェントは応答し、ツールを呼び出しました。
  (最初の音声は1.5秒後に届きました)が、クライアントには `Heard: (nothing)`と出力されたため、この実行では入力の文字起こしが返されませんでした。
  自分の発話の文字起こしについては、未確認として扱ってください。
- クリーンアップ：エージェントはforceを指定して削除し、その後の一覧に残っていないことを確認しました。

## 参考資料

- [クイックスタート：音声ベースのプロンプトエージェントを作成する](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [音声エージェントを構成する](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundryのエージェント (音声エージェント、GA機能とプレビュー機能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [ホスト型音声エージェントをデプロイする](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [音声ベースのエージェントの料金](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [サポートされているリージョンと制限](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 次のステップ

- 戻る： [レッスン2：エージェントを構築する](../lesson-2-agent-development/README.md).
- 次へ： [レッスン12：本番環境でエージェントを監視する](../lesson-12-production-monitoring/README.md)。音声
  接続レイテンシなどのグラフにはApplication Insightsが必要です。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->