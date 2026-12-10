# AIエージェントをゼロから本番環境まで構築する

![AIエージェントをゼロから本番環境まで構築する](../../translated_images/ja/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 多言語サポート

#### 翻訳の管理： [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[アラビア語](../ar/README.md) | [ベンガル語](../bn/README.md) | [ブルガリア語](../bg/README.md) | [ビルマ語 (ミャンマー)](../my/README.md) | [中国語 (簡体字)](../zh-CN/README.md) | [中国語 (繁体字、香港)](../zh-HK/README.md) | [中国語 (繁体字、マカオ)](../zh-MO/README.md) | [中国語 (繁体字、台湾)](../zh-TW/README.md) | [クロアチア語](../hr/README.md) | [チェコ語](../cs/README.md) | [デンマーク語](../da/README.md) | [オランダ語](../nl/README.md) | [エストニア語](../et/README.md) | [フィンランド語](../fi/README.md) | [フランス語](../fr/README.md) | [ドイツ語](../de/README.md) | [ギリシャ語](../el/README.md) | [ヘブライ語](../he/README.md) | [ヒンディー語](../hi/README.md) | [ハンガリー語](../hu/README.md) | [インドネシア語](../id/README.md) | [イタリア語](../it/README.md) | [日本語](./README.md) | [カンナダ語](../kn/README.md) | [クメール語](../km/README.md) | [韓国語](../ko/README.md) | [リトアニア語](../lt/README.md) | [マレー語](../ms/README.md) | [マラヤーラム語](../ml/README.md) | [マラーティー語](../mr/README.md) | [ネパール語](../ne/README.md) | [ナイジェリア・ピジン語](../pcm/README.md) | [ノルウェー語](../no/README.md) | [ペルシア語 (ファルシー語)](../fa/README.md) | [ポーランド語](../pl/README.md) | [ポルトガル語 (ブラジル)](../pt-BR/README.md) | [ポルトガル語 (ポルトガル)](../pt-PT/README.md) | [パンジャブ語 (グルムキー文字)](../pa/README.md) | [ルーマニア語](../ro/README.md) | [ロシア語](../ru/README.md) | [セルビア語 (キリル文字)](../sr/README.md) | [スロバキア語](../sk/README.md) | [スロベニア語](../sl/README.md) | [スペイン語](../es/README.md) | [スワヒリ語](../sw/README.md) | [スウェーデン語](../sv/README.md) | [タガログ語 (フィリピン語)](../tl/README.md) | [タミル語](../ta/README.md) | [テルグ語](../te/README.md) | [タイ語](../th/README.md) | [トルコ語](../tr/README.md) | [ウクライナ語](../uk/README.md) | [ウルドゥー語](../ur/README.md) | [ベトナム語](../vi/README.md)

> **ローカルにクローンする場合?**
>
> このリポジトリには50以上の言語への翻訳が含まれているため、ダウンロードサイズが大幅に増加します。翻訳を含めずにクローンするには、スパースチェックアウトを使用してください：
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> これにより、ダウンロード時間を大幅に短縮しながら、コースの受講に必要なものをすべて取得できます。
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AIエージェント開発ライフサイクルの基礎を学ぶコース

[![GitHub ライセンス](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub コントリビューター](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub のイシュー](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub のプルリクエスト](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![プルリクエスト歓迎](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 はじめに

このコースでは、AIエージェントの構築とデプロイの基礎を扱うレッスンを提供します。

各レッスンは前のレッスンを踏まえて進むため、最初から順番に最後まで学ぶことをおすすめします。

AIエージェントに関するトピックをさらに詳しく知りたい場合は、 [初心者向けAIエージェントコース](https://aka.ms/ai-agents-beginners).

### 他の学習者と交流し、質問への回答を得る

AIエージェントの構築で行き詰まったり、質問があったりする場合は、専用のDiscordチャンネルに参加してください： [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 必要なもの

各レッスンには、ローカルで実行できるコードサンプルがあります。このリポジトリを [フォークして](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 自分用のコピーを作成できます。

このコースでは現在、以下を使用します：

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — デプロイ済みの **GPT-5シリーズ** モデルを使用するプロジェクト (たとえば `gpt-5.1`)を使用します。 <strong>使用</strong> しないでください：廃止された GPT-4o / および GPT-4.1 モデル。
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — 実行前に `az login` でサインインしてください
- **Python 3.12 以降**

開始する前に、これらのサービスを利用できることを確認してください。

> **💰 費用とリソースの削除.** 実習レッスンでは、Microsoft Foundry の
> プロジェクト、モデルのデプロイ、ベクトルストアに加えて、 (レッスン4～6では) ホスト型エージェントとツールボックスを作成します。
> これらのリソースが存在している間は費用が発生する場合があります。レッスンまたはコースを終えたら、
> 不要になったリソースを削除してください。最も簡単な方法は、すべてを専用のリソース
> グループにまとめ、完了後にグループ全体を削除することです：
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundryポータルから、個々のエージェント、ベクトルストア、ツールボックスを削除することもできます。

> **モデルに関する注意.** このコースでは、すべてのモデルを **Microsoft Foundry**. 経由で提供します。 <strong>使用</strong>
> しません： *GitHub Models*, は、 **2026年7月30日** に廃止される予定です。Microsoft Foundryが
> 正式な移行先です。GitHub Modelsを呼び出す古いコードがある場合は、Foundryの
> モデルデプロイを参照するように変更してください。

モデルのホスティングとサービスに関する選択肢は、近日中に追加予定です。 

## 🗃️ レッスン

| <strong>レッスン</strong>         | <strong>説明</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [エージェントの設計](./lesson-1-agent-design/README.md)       | 「開発者オンボーディング」エージェントのユースケースと、効果的なエージェントの設計方法を紹介します  |
| [エージェントの開発](./lesson-2-agent-development/README.md)  | Microsoft Agent Frameworkを使用して (MAF)、新しい開発者のオンボーディングを支援する専門エージェント群を構築します。       |
| [エージェントの評価](./lesson-3-agent-evals/README.md)  | Microsoft Foundryを使用して、AIエージェントの性能と改善方法を確認します。 |
| [エージェントのデプロイ](./lesson-4-agentdeployment/README.md)   | Microsoft Foundryのホスト型エージェントとOpenAI ChatKitを使用して、AIエージェントを本番環境にデプロイする方法を学びます。       |
| [本番環境向けホスト型エージェント](./lesson-5-hosted-agents-production/README.md)   | ホスト型エージェントをエンタープライズの本番環境に導入します。ホスト型エージェントとCapability Hosts、独自ストレージの利用、メモリ、ガバナンスを扱います。       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | ツールを一度定義して一元管理します。ツールボックスを構築し、単一のMCPエンドポイント経由でエージェントから利用し、ツールを安全にバージョン管理します。       |
| [マルチエージェントとA2A](./lesson-7-multi-agent-a2a/README.md)   | エージェントをネットワーク上のサービスとして構成します。エージェントをオープンなAgent-to-Agent (A2A) プロトコル経由で公開し、リモートエージェントを対等なエージェントとして利用します。       |


## 🎒 その他のコース

私たちのチームでは、ほかにもコースを制作しています! ぜひご覧ください：

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![初心者向けLangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![初心者向けLangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![初心者向けLangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / エージェント
[![初心者向けAZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けEdge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けMCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けAIエージェント](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### 生成AIシリーズ
[![初心者向け生成AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![生成AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![生成AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![生成AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### コア学習
[![初心者向け機械学習](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けデータサイエンス](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けAI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けサイバーセキュリティ](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![初心者向けWeb開発](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けIoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![初心者向けXR開発](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilotシリーズ
[![AIペアプログラミングのためのCopilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C#向けCopilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilotアドベンチャー](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 貢献

このプロジェクトでは、貢献や提案を歓迎します。ほとんどの貢献について、以下を定めた
コントリビューター ライセンス契約 (CLA) に同意していただく必要があります。これは、貢献を提供する権利を有し、実際にその権利を行使して、私たちに
貢献を使用する権利を許諾することを宣言するものです。詳細については、 <https://cla.opensource.microsoft.com>.

プルリクエストを送信すると、CLA botがCLAの提出が必要かどうかを自動的に判定し、
プルリクエストに適切な情報を追加します (（例：ステータスチェック、コメント）。)CLA bot
の指示に従ってください。私たちのCLAを使用するすべてのリポジトリを通じて、この手続きが必要なのは一度だけです。

このプロジェクトでは、 [Microsoftオープンソース行動規範](https://opensource.microsoft.com/codeofconduct/).
を採用しています。詳細については、 [行動規範に関するFAQ](https://opensource.microsoft.com/codeofconduct/faq/) をご覧いただくか、
お問い合わせください： [opencode@microsoft.com](mailto:opencode@microsoft.com) ご質問やご意見もお寄せください。

## 商標

このプロジェクトには、プロジェクト、製品、サービスの商標またはロゴが含まれている場合があります。Microsoftの商標やロゴを使用する場合は、正規の使用であることに加え、
商標またはロゴの使用は、以下に従う必要があります：
[Microsoftの商標およびブランドのガイドライン](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
このプロジェクトの改変版で Microsoft の商標またはロゴを使用する場合、混乱を招いたり、Microsoft の支援を受けていると誤解させたりしてはなりません。
第三者の商標またはロゴを使用する場合は、その第三者のポリシーに従う必要があります。

## ヘルプを受ける

AI アプリの構築で行き詰まったり、質問があったりする場合は、次に参加してください。

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

製品へのフィードバックや、構築中にエラーが発生した場合は、こちらをご覧ください。

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責事項**：
本書類は AI 翻訳サービス [Co-op Translator](https://github.com/Azure/co-op-translator) を使用して翻訳されています。正確性を期していますが、自動翻訳には誤りや不正確な部分が含まれる可能性があることをご承知おきください。原文の原語版が正式な情報源とみなされるべきです。重要な情報については、専門の人間による翻訳を推奨します。本翻訳の利用により生じたいかなる誤解や解釈違いについても、当方は責任を負いかねます。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->