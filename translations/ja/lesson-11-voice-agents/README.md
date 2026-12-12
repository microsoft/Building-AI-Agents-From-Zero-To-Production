# レッスン11：Foundry音声エージェントでエージェントに声を与える

> **状態 (2026年12月10日に Microsoft Learn と照合済み).** Microsoft Foundry **音声エージェントは
> 一般提供 (GA)<strong>. 周辺機能の一部はまだ </strong>プレビュー**: GPT-Live音声エージェント
> (`sub_protocol: live`)は `microsoft-realtime-flash-1` モデル、SIPバインディング、テレフォニーキャンペーン、
> 通話後の配信、インラインサブエージェント、WebRTCです。このレッスンではGAの経路のみを使用し、すべての
> プレビュー機能 <em>プレビュー</em> はサービスレベル契約がなく、機能が変更される可能性があり、Microsoftは
> 本番環境での使用を推奨していません。

> **検証済みの内容.** 2026年12月10日に、一時的なFoundryプロジェクトでライブ実行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2、 `azure.ai.agents` 1.3.1)、マネージド
> 音声エージェントを作成し、 `voice_client.py` を使って `--text` と `--wav` (あいさつ、ツール呼び出し、文字起こし、音声の
> 戻り). **完了まで:** `azd deploy` 実行していない (最後のセクションを参照)、マイククライアント、
> ホスト型ラッパー経路とプレイグラウンド。オフラインテストはAzureアカウントなしでCI上で実行されます。

では [レッスン2](../lesson-2-agent-development/README.md) ではテキストエージェントを作成しました。多くの実ユーザーは
入力したいのではなく、ハンズフリーで話し、1秒以内に回答を聞きたいと考えています。 <strong>音声エージェント</strong>
はまさにそれを実現します。このレッスンでは、単一の `azd` コマンド
を使って作成・デプロイし、Pythonから <strong>マイクなしで</strong>.

## 学習内容

- 以前作成したテキストエージェントと音声エージェントの違い。
- 実行方法は2つ： <strong>マネージド</strong> (Foundryがすべてをホスト) または <strong>ホスト型ラッパー</strong> (コードが
  回答を生成).
- リアルタイムモデル、音声、ターン検出、文字起こしの設定の役割。
- クライアントがWebSocket経由で接続する方法と、会話で発生するイベントの順序。
- 入力テキストまたは録音済み音声ファイルでテストする方法、および (必要に応じて) マイクを使う方法。
- レイテンシ、コスト、リージョン、セキュリティの基本。

## 前提条件

1. [レッスン2](../lesson-2-agent-development/README.md) (エージェント、指示、ツールとは何かを理解している).
2. 音声エージェントが利用可能なリージョンのMicrosoft Foundryプロジェクト (参照
   [サポートされているリージョン](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   とプロジェクトの <strong>モデル</strong> ページ).
3. プロジェクトで **Foundryユーザー** ロール (エージェントの作成と呼び出しに必要).
4. Azure CLIにサインイン済み (`az login`), **Azure Developer CLI (`azd`) 1.37.0以降** と
   `azure.ai.agents` 拡張機能 **1.0.0以降** (レッスンはazd 1.40.2と拡張機能1.3.1で実行しました)、さらに
   **Python 3.12以降**.
5. **コストに関する注意.** 音声エージェントではリアルタイムモデルの入力および出力に課金されます (音声トークン)、音声
   文字起こし用の認識、および追加した電話またはアバター機能にも課金されます。短いテスト会話なら
   数セントです。セッションを開いたままにしても課金されません。参照：
   [音声ベースのエージェントの価格](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

レッスンフォルダーからPythonをセットアップします：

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

音声 <strong>エージェント</strong> はFoundryエージェントで、ランタイムがライブの <strong>音声間</strong> セッションであり、
リクエストとレスポンスではありません。音声は1つの開いた接続を通じて双方向に流れます。Foundryは
セッションを **Voice Live**, 音声認識を処理するサービス、 <strong>ターン交替</strong> (つまり
話し終わったタイミング)、モデル、音声合成を通じて実行します。

| | テキストエージェント (レッスン2) | 音声エージェント |
|---|---|---|
| 入力と出力 | テキスト、1回のリクエストと1回の応答 | 双方向のストリーミング音声 (テキストも使用可能) |
| 接続 | HTTPS (Responses API) | 会話ごとに1つのWebSocket |
| ターンの終了を誰が判断するか | ユーザー (メッセージを送信する) | サービス (ターン検出) |
| ユーザーは割り込めるか？ | いいえ | はい (バージイン) |
| テスト方法 `azd ai agent invoke` | はい | **いいえ.** 音声クライアントではありません。プレイグラウンド、またはこのレッスンのようなVoice Liveクライアントを使用します |
| インタラクションモード | 変更可能 | **作成時に固定.** 切り替えるには別のエージェントを作成 |

2つの <strong>アーキテクチャが</strong> あります。選択したモデルに応じてサービスが選択します：

| アーキテクチャ | フロー | 選択する状況 |
|---|---|---|
| <strong>ネイティブ音声間</strong> (リアルタイムモデル) | 音声入力、モデル、音声出力 | 最も自然で低レイテンシの会話を求める場合。このレッスンで使用 |
| <strong>カスケード型</strong> | 音声認識、テキストモデル、音声合成 | テキストモデルや文字起こしまたはAzure音声の完全な制御が必要で、レイテンシ増加を許容できる場合 |

## 2. マネージドとホスト型ラッパーのどちらを使うか？

| オプション | ロジックの実行場所 | 状態 | 使用する状況 |
|---|---|---|---|
| <strong>マネージド音声エージェント</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。コードもコンテナーも不要、 <strong>独自のモデルデプロイも不要</strong> | GA | 指示とツールで十分。 <strong>このレッスン</strong> |
| 独自モデルを使ったマネージド音声エージェント (`modelType: self_deployed`) | Foundry、作成済みのデプロイ上 | GA | 独自のデプロイを使う必要がある場合 (クォータ、コンプライアンス、カスケード型テキストモデル) |
| <strong>ホスト型音声ラッパー</strong> (`conversationEngine: { type: hosted_agent }`) | ホスト型エージェント ([レッスン4](../lesson-4-agentdeployment/README.md)) が回答テキストを生成し、音声ラッパーが音声を追加 | Learnの記事を確認してください。一部はプレビューと記載されています | フレームワークやプライベートデータアクセスなど、ロジックにカスタムコードが必要 |

どちらのマネージドオプションでもクライアント体験は同じです。ホスト型ラッパーでは、1つの
`azure.yaml` (ホスト対象と、それを指す音声ラッパー `conversationEngine`)が2つのサービスとして追加されます。このレッスンでは
デプロイしません。まず
[Learnのウォークスルー](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 会話を形作る設定

| 設定 | 役割 | このレッスンでの設定 |
|---|---|---|
| <strong>モデル</strong> (`model.id`) | リアルタイム音声モデル。 `modelType: managed`を使うと、 <strong>サービスが</strong> ホストします | `gpt-realtime-2.1` |
| <strong>音声</strong> (`voice`、または `audio.output.voice`) | エージェントの声。Azure標準音声など `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>ターン検出</strong> (`audio.input.turnDetection`) | 発話者が話し終えたタイミング。既定で有効。種類には `server_vad` (無音ベース), `semantic_vad` とAzureのセマンティック型が含まれます | 既定 |
| <strong>文字起こし</strong> (`audio.input.transcription`) | ログや表示用の、発話者が話した内容のテキスト。モデル <em>名</em> （例： `azure-speech`）、デプロイではありません | 既定 |
| <strong>あいさつ</strong> (`greeting`) | セッション開始時にエージェントが話す内容 | テンプレート |
| <strong>指示</strong> | 音声プロンプトは簡潔に：性格、環境 (「通話中」)、口調、目標、ガードレール | 参照 `azure.yaml` |
| <strong>ツール</strong> (`tools`) | エージェントが呼び出せる関数。クライアントが `function` ツールを実行し、結果を返します | `get_onboarding_checklist` |
| <strong>音声形式</strong> | 既定では24 kHz、16ビット、モノラルPCM | 同じ |

開く `azure.yaml` このフォルダー内。上記の設定はすべてコード不要の1つのサービスブロックです。
Learnには高度なフィールドの全リストがあります
[音声エージェントを構成する](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **モデルを選ぶ際は廃止スケジュールも確認.** リアルタイムモデルには公表済みの廃止
> スケジュールがあります。2026年12月10日時点で、Learnには次のように記載されていました `gpt-realtime` (2025-08-28) 2027年3月2日に廃止 (後継
> `gpt-realtime-2.1`), `gpt-realtime-mini` 2027年6月15日に (後継 `gpt-realtime-2.1-mini`) および
> `gpt-live-1` 2027年9月10日に (後継 `gpt-live-1.1`)。この `azd` ヘルプには依然として
> `gpt-realtime` が既定として表示されているため、このレッスンでは `gpt-realtime-2.1` を明示的に設定します。
> [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> を、構築する `gpt-5.1` テキストエージェント向けのコース方針は、リアルタイムモデルには適用されません。これらは
> 独自の日程を持つ別個のモデルファミリです。

## 4. 音声エージェントを作成してデプロイする

`azd ai agent init --kind prompt-voice` はマニフェストを自動生成します。このリポジトリにはDev Buddyの指示、あいさつ、ツールを含む
完成物がすでにあるため、 `init` を省略して `azure.yaml` そのまま使用できます。
が生成する内容を `init` 確認するには、空の作業用フォルダーで実行します：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

このコマンドは `kind: prompt-voice`, `modelType: managed`, `model.id` と `voice`を書き込みます。 `--voice`
フラグは <strong>新しい</strong> 音声エージェント専用です。後で音声を変更するには、 `azure.yaml`を編集してください。 `init` に対して
既存のプロジェクト `azure.yaml`もプロジェクトのエンドポイントを
に書き込みます。実際の

エンドポイントを含むこのファイルをコミットしないでください。 `azure.yaml` このレッスンのエージェントをデプロイするには、 `azd ai agent init`
を空のフォルダーにコピーしてから
を実行し、プロジェクトを選択するか、すでにあるプロジェクトを指定します。以下の手順は、 `azure.yaml` フォルダー内で作業し、その `dev-onboarding-voice` がサービスとazd環境を定義している前提です：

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

`azd provision` はプロジェクトがまだ存在しない場合にのみ必要です。既存プロジェクトを再利用する場合は、
省略します。エンドポイントの出力で、末尾が `endpoints.voice` のものを探します `/endpoint/protocols/voice?api-version=v1`.
これは音声プロトコルのWebSocketアドレスです。

## 5. マイクなしでPythonから接続する

`voice_client.py` はFoundry SDKを使用し、エージェントへのVoice Live WebSocketを開きます
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) と自分のサインイン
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

クライアントはあいさつを表示し、質問を実行し、ツール呼び出しがあればローカルで応答し、文字起こしを表示します。
また、受信した音声の量、最初の音声までの時間、受け取ったイベントの種類も表示します。録音済みの
質問をマイク入力のように聞かせるには、24 kHz、16ビット、モノラルのWAVファイルを指定します `--wav question.wav`。クライアントは
リアルタイム速度でストリーミングし、ターン検出が発話終了を検知できるよう、その後に1秒間の無音を送ります。

### イベントの流れ

プロトコルを暗記する必要はありませんが、順序を知っておくとデバッグに役立ちます：

| 手順 | イベント (特に記載がない限りサーバーからクライアント) | 意味 |
|---|---|---|
| 1 | `session.created`, `session.updated` | セッションがエージェントの設定で開始 |
| 2 | `response.created`、続いて `response.output_audio.delta` と `response.output_audio_transcript.*` | あいさつが再生される |
| 3 | `conversation.item.create` および `response.create` (クライアントからサーバー) | テキストのターンを送信します。音声の場合は代わりに `input_audio_buffer.append` を送ります |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | ターン検出が発話の開始と終了を検知 (音声のみ) |
| 5 | `conversation.item.input_audio_transcription.completed` | 発話した内容のテキスト |
| 6 | `response.function_call_arguments.done` | エージェントがツールを要求。次の `function_call_output` アイテムと `response.create` |
| 7 | `response.output_audio.delta` (複数の), `response.output_audio_transcript.done` | 音声の回答。到着した小さなチャンクごとに再生 |
| 8 | `response.done` | ターンが終了。 `status` は `completed`、または終了理由を示します |

すべてのデータは1つのWebSocket上のJSONテキストで、音声はその中にbase64形式で含まれます `delta`を使用します。ブラウザーでは
同じイベントを使用します。そのため、SDKではイベントが型付きオブジェクトとして公開されています。

## 6. 任意：マイクを使用する

`voice_mic.py` マイクの音声をエージェントにストリーミングし、応答を再生します。発話を始めると割り込みが可能で (話し始めたときに、
キューにある音声は破棄されます)。エージェントが自分の音声を拾わないよう、ヘッドセットを使用してください。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> この手順は **任意であり、検証されていません** このコースでは検証されていません。テスト用マシンには音声ハードウェアがありませんでした。
> 動作しない場合は、Foundryポータルのプレイグラウンドで同じエージェントをテストしてください (**エージェント > を構築 >** エージェント **> プレイグラウンド
> で開いて**) クライアントの問題とエージェントの問題を切り分けてください。

## 7. レイテンシ、コスト、リージョン、セキュリティ

- **レイテンシ.** 自然な会話には、1秒を大きく下回る時間で最初の音声が届く必要があります。クライアントは
  <em>最初の音声までの時間</em>. を出力します。ツール呼び出しはその時間に加算されるため、ツールを高速に保ち、中間応答を使ってください。 (短い
  「少々お待ちください」) を遅い処理に使います。カスケード型アーキテクチャでは、ステージごとに処理が1段階増えます。
- **コスト.** 料金は音声トークンと音声サービスに基づくため、無音のセッションが長く続いても
  費用が発生します。不要になったセッションは終了してください。 `response.done` イベントには推定コストが含まれることがあり、
  クライアントはそれを出力します。請求額ではなく、あくまで推定値として扱ってください。
- **リージョンとモデル.** 利用可能かどうかは、プロジェクトのリージョン、モデル、音声、サブスクリプションによって異なります。
  ポータルの <strong>モデル</strong> ページを確認してください。このレッスンだけでは不十分です。
- **セキュリティ.** キーやトークンをWebページやモバイルアプリに埋め込まないでください。Pythonクライアントは、
  Microsoft Entra IDのユーザーIDを使ってサインインします。ブラウザーアプリでは、 **独自の
  バックエンド**, から有効期間の短い資格情報を取得してください。バックエンドにはユーザーIDを保持し、Foundry Userロールを割り当てます。音声や文字起こしの全内容をログに記録しないでください。
  音声 `.gitignore` によって個人を特定できるため `*.wav`.
- **ガードレール.** エージェントがパスワードやトークンを尋ねてはならないことを指示に記載してください。このレッスンの指示と同様に、
  コンテンツセーフティポリシーも追加してください。 [レッスン5](../lesson-5-hosted-agents-production/README.md).

## 8. クリーンアップ

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

を追加してください `--force` ライブまたは最近のセッションがあるエージェントは、それがないと削除されないためです。ローカルの
`reply.wav` ファイルを削除してください。 `azd` 専用のプロジェクトを作成した場合は、 `azd down` 全体を削除します **リソース
グループ**: 共有しているプロジェクトに対しては絶対に実行しないでください。

## トラブルシューティング

| 症状 | 原因 | 対処方法 |
|---|---|---|
| `azd ai agent invoke` 音声会話を開始できないというメッセージが表示される | 音声エージェントはテキストエージェントではありません | を使用する `voice_client.py` か、プレイグラウンドを使用してください |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 変数が設定されていない | プロジェクトのエンドポイントを設定する (を使用して `/api/projects/<project>`) |
| `Could not get an access token` | サインインしていない | を実行する `az login` |
| `403` か、接続時に権限エラーが発生する | ロールが不足している | 次のロールを要求する **Foundry User** をプロジェクトに割り当てる |
| デプロイ時にモデルまたは音声が拒否される | お使いのリージョンでは利用できない | ポータルの <strong>モデル</strong> ページで別のモデルまたは音声を選ぶか、別のリージョンを選択してください |
| `needs 24 kHz, 16-bit, mono PCM` | WAV形式が正しくない | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| エージェントが音声を出力せずに終了する | 音声出力モダリティが削除されている | を既定のままにするか、 `outputModalities` を含める `audio` |
| 発話内容の文字起こしがない | 文字起こしが無効になっている | を設定する `audio.input.transcription.model` に `azure-speech` |
| エージェントが自分自身に応答し続ける | スピーカーの音声がマイクに入っている | ヘッドセットを装着する |
| `Timed out waiting for the agent` | ツールまたはキャパシティの処理が遅い | を増やす `--timeout`。ツールを確認する |

## 検証済みの内容

ライブ環境で確認済み。使用したのは `azure-ai-projects` 2.11.0とマネージドモデル `gpt-realtime-2.1` (モデルは不要
独自のデプロイは不要でした):

- **`azd ai agent init`** を使うと `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  ここで使用する形式のマニフェストが生成されました (`modelType: managed`, `model.id`、トップレベルの `voice`)を含みます。生成された
  に実際のプロジェクトエンドポイントを書き込みます `azure.yaml`。そのため、このファイルをコミットしないでください。
- **`azd deploy`** マニフェストは受け付けられ、「音声エージェントをデプロイしています」まで進みましたが、テスト用マシンでは
  3回失敗しました。原因は `AzureDeveloperCLICredential: exit status 1`処理の遅い `az` トークン要求が
  azdの短いサインインタイムアウトを超過したことでした。同じエージェントバージョンをPython SDKで作成しました。
  (`agents.create_version` モデル、指示、挨拶、ツールは同じです)。このエラーが表示された場合は、
  を使ってウォームアップして `az account get-access-token`から、再試行してください。このコースではazdによるクリーンなデプロイを確認できませんでした。
- **`--text "What should I do on day two?"`**: 挨拶は音声で届きました (約9秒で)エージェントは
  `get_onboarding_checklist` を呼び出し `{"day": 2}`、3つの項目を読み上げ、約14秒の音声をストリーミングしました
  。文字起こしも含まれていました。ツール呼び出しを含む最初の音声までの時間は0.78秒でした。イベントは約120件で、その大半は
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` および `response.output_item.added`でした。サービスが報告したコストは約
  このターンで0.013米ドル (（推定値）).
- **`--wav`** リアルタイムでストリーミングした24 kHzモノラルファイルでは、エージェントは応答し、ツールを呼び出しました。
  (最初の音声は1.5秒で届きました)が、クライアントは `Heard: (nothing)`と出力したため、この実行では入力の文字起こしは返されませんでした
  。自分の発話の文字起こしは未確認として扱ってください。
- クリーンアップ：エージェントをforce指定で削除し、その後の一覧では残っていないことを確認しました。

## 参考資料

- [クイックスタート：音声ベースのプロンプトエージェントを作成する](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [音声エージェントを構成する](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundryのエージェント (音声エージェント、一般提供機能およびプレビュー機能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [ホスト型音声エージェントをデプロイする](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [音声ベースのエージェントの料金](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [サポートされているリージョンと制限](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [モデルの廃止スケジュール](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 次のステップ

- 戻る： [レッスン2：エージェントを構築する](../lesson-2-agent-development/README.md).
- 次へ： [レッスン12：本番環境でエージェントを監視する](../lesson-12-production-monitoring/README.md)。音声
  接続レイテンシなどのチャートにはApplication Insightsが必要です。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->