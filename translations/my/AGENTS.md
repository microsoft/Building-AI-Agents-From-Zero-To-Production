# AGENTS.md

AI ကုဒ်ရေးသားရေး အေးဂျင့်များအတွက် လမ်းညွှန်ချက် (နှင့် လူသားပါဝင်ကူညီသူများ) ဤ repository တွင် လုပ်ဆောင်နေသူများအတွက် ဖြစ်သည်။ သင်သည်
ဤနေရာတွင် ပြောင်းလဲမှုများပြုလုပ်မည့် အလိုအလျောက်အေးဂျင့်ဖြစ်ပါက ဤဖိုင်ကို ဦးစွာဖတ်ပြီး လိုက်နာပါ။

## ဤ repository အကြောင်း

**Building AI Agents from Zero to Production** သည် Microsoft ၏ သင်ယူရေးသင်တန်းတစ်ခုဖြစ်သည်။ ၎င်းတွင် developer များအား
AI အေးဂျင့်များကို ဒီဇိုင်းရေးဆွဲခြင်း၊ တည်ဆောက်ခြင်း၊ အကဲဖြတ်ခြင်း၊ ဖြန့်ချိခြင်းနှင့် လည်ပတ်စီမံခြင်းတို့ကို **Microsoft Foundry** ကို အသုံးပြု၍
**Microsoft Agent Framework (MAF)**. သင်ခန်းစာတစ်ခုစီပါဝင်သော အစီအစဉ်အတိုင်း စီစဉ်ထားပြီး၊ သင်ခန်းစာတစ်ခုစီတွင်
`README.md` နှင့် လုပ်ဆောင်နိုင်သော Python နမူနာများ ပါဝင်သည်။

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

Root စာရွက်စာတမ်းများ- `README.md` (ဤနေရာမှ စတင်ပါ), `MIGRATION-GUIDE.md` (SDK ရွှေ့ပြောင်းမှုဆိုင်ရာ အသေးစိတ်), `CHANGELOG.md`.

## အဓိကလိုက်နာရမည့် စည်းမျဉ်းများ

1. **လျှို့ဝှက်ချက်များကို ဘယ်တော့မှ commit မလုပ်ပါနှင့်။.** သာ `*.env.example` ဖိုင်များကိုသာ track လုပ်ထားပြီး၊ အမှန်တကယ်အသုံးပြုသည့် `.env` ဖိုင်များကို
   git က လျစ်လျူရှုထားသည်။ နမူနာများ သို့မဟုတ် စာရွက်စာတမ်းများတွင် endpoint များ၊ key များ၊ token များ သို့မဟုတ် connection string များကို တိုက်ရိုက်မထည့်ပါနှင့်။
2. **မပြင်ဆင်ပါနှင့် `translations/` သို့မဟုတ် `translated_images/`.** ၎င်းတို့ကို
   ဘာသာပြန်ပေးသည့် GitHub Action က အလိုအလျောက်ဖန်တီးပေးသည်။ ၎င်းတို့ကို လက်ဖြင့် ဘယ်တော့မှ မပြင်ဆင်ပါနှင့်။ အပေါ်ဆုံးအဆင့်ရှိ သင်ခန်းစာ
   ဖိုင်များကိုသာ ပြင်ဆင်ပါ။
3. **အသုံးမပြုတော့သော model များကို မသုံးပါနှင့်.** အသုံးပြုပါ **`gpt-5.1`** chat အတွက်/အကဲဖြတ်မှုအတွက်နှင့် **`gpt-5-codex`** ကုဒ်ရေးသားရန်အတွက်။
   မ **ပါနှင့်** ထည့်သွင်း `gpt-4o`, `gpt-4.1`ခြင်း သို့မဟုတ် အသုံးမပြုတော့သည့် မည်သည့် model မဆို၊ ထို့အပြင် *GitHub Models*
   (ကို 2026 ခုနှစ် ဇူလိုင်လ 30 ရက်တွင် အသုံးမပြုတော့ပါ) — model အားလုံးကို Microsoft Foundry မှတစ်ဆင့် ဝန်ဆောင်မှုပေးသည်။ Model များကို
   [Learn တွင် ထုတ်ပြန်ထားသော အချိန်ဇယားအတိုင်း](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 ခုနှစ် ဒီဇင်ဘာလ 10 ရက်အထိ၊ `gpt-5-codex` သည် 2027 ခုနှစ် မတ်လ 17 ရက်တွင် အသုံးမပြုတော့မည်ဖြစ်ပြီး `gpt-5.1` သည် 2027 ခုနှစ် ဇူလိုင်လ 13 ရက်တွင် အသုံးမပြုတော့ပါ။ အပတ်စဉ်
   `check_model_lifecycle.py` လုပ်ဆောင်မှုသည် ရက်ပေါင်း 180 ကြိုတင်သတိပေးပြီး ရက်ပေါင်း 60 ကြိုတင်၍ မအောင်မြင်တော့ပါ။ ထိုသို့ဖြစ်လာပါက
   အစားထိုးမည့် model ကို deploy လုပ်ပါ၊ မူလတန်ဖိုးများကို ပြောင်းလဲပါ၊ `.env.example` ဖိုင်များ၊ `azure.yaml` နှင့် စာရွက်စာတမ်းများကို တစ်ပြိုင်တည်းပြင်ဆင်ပြီး ပြန်လည်လုပ်ဆောင်ပါ
   သင်ခန်းစာများ၏ တိုက်ရိုက်စစ်ဆေးမှုများကို merge မလုပ်မီ။
4. **လက်ရှိ SDK interface ကို အသုံးပြုပါ.** နမူနာများတွင် pin လုပ်ထားသော Agent Framework component package များကို အသုံးပြုထားသည် `requirements.txt`
   တွင် `FoundryChatClient` နှင့် **Responses API**. အဟောင်းကို ပြန်လည်မထည့်သွင်းပါနှင့်
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ပုံစံများ။
5. **ဝေါဟာရများကို လက်ရှိအသုံးအနှုန်းအတိုင်း ထားပါ**: *Microsoft Foundry* ("Azure AI Foundry" မဟုတ်ပါ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *သင့်ကိုယ်ပိုင် AKS cluster ပေါ်ရှိ hosted agent (ကိုယ်ပိုင် AKS၊ အစမ်းသုံးအဆင့်)*.

## စတင်ပြင်ဆင်ခြင်း

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

လိုအပ်ချက်များ- **Python 3.12+**, ၊ **Azure CLI**, နှင့် အောက်ပါအရာကို အသုံးပြုခွင့် **Microsoft Foundry** project
တွင် GPT-5-series model တစ်ခုကို deploy လုပ်ထားရမည်။ သင်ခန်းစာ README တစ်ခုစီတွင် ၎င်း၏ လိုအပ်ချက်များနှင့် လိုအပ်သည့် env var များကို ဖော်ပြထားသည်
တို့ကို (သင်ခန်းစာအဆင့်ရှိ `.env.example` ရှိပါက ကြည့်ပါ).

## နမူနာများကို လုပ်ဆောင်ခြင်း

သင်ခန်းစာ 2 ရှိ နမူနာအများစုသည် ဒေသတွင်း **DevUI** ကို သတ်မှတ်ထားသော port တစ်ခုတွင် စတင်အသုံးပြုစေသည် (ဥပမာ 8090–8096); A2A
သင်ခန်းစာ 7 ရှိ server သည် port 9000 တွင် နားထောင်သည်။ အတိအကျသုံးရမည့် command ကို နမူနာတစ်ခုစီ၏ docstring/နှင့် README တွင် port နှင့်အတူ စစ်ဆေးပါ
။ နမူနာများသည် Foundry endpoint များကို တိုက်ရိုက်ခေါ်ဆိုသောကြောင့် မှန်ကန်သော `.env` နှင့် `az login`.

## ပြောင်းလဲမှုများကို အတည်ပြုခြင်း

ကို အသုံးပြုပါ [README ရှိ အတည်ပြုစစ်ဆေးရန် command များ](./README.md#validate-the-samples).
Python contract suite တစ်ခုစီကို ၎င်း၏ သက်ဆိုင်ရာ ပတ်ဝန်းကျင်တွင် လုပ်ဆောင်ပါ `requirements.txt`.

- **Static gate (သည် commit မလုပ်မီ အောင်မြင်ရမည်):** နမူနာတိုင်းကို byte-compile လုပ်ပါ။
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell တွင်-
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown လင့်ခ်များ:** CI သည် အရင်းအမြစ် Markdown အားလုံးကို lychee ဖြင့် စစ်ဆေးသည်။ ဒေသတွင်း anchor များကို offline ဖြင့် စစ်ဆေးပါ
  နှင့် အများမြင် link များကို `.github/lychee.toml`.
- **Offline contract test များ:** `tests/test_repository_contracts.py` azd တစ်ခုက
  `azure.yaml` မရှိသော project၊ entry point သို့မဟုတ် Dockerfile ကို ညွှန်းဆိုခြင်း၊ README သို့မဟုတ်
  `.env.example` တစ်ခုမှ မဖော်ပြထားသည့် variable ကို ဖတ်ရှုခြင်း သို့မဟုတ် test suite တစ်ခုကို CI matrix တွင် မထည့်ထားခြင်းတို့ဖြစ်ပါက build ကို မအောင်မြင်စေသည်။ ထို့အပြင် အရင်းအမြစ်ဖိုင်များတွင်
  အသုံးမပြုတော့သော model များ၊ legacy client များ၊ GitHub Models endpoint များနှင့် တိုက်ရိုက်အသုံးပြုနိုင်သည့် identifier များ သို့မဟုတ် လျှို့ဝှက်ချက်များကို စစ်ဆေးသည်။ ၎င်း၏
  မက်ဆေ့ချ်များတွင် ဖိုင်နှင့် စည်းမျဉ်းကို ဖော်ပြပြီး ကိုက်ညီသော တန်ဖိုးကို မဖော်ပြပါ။
- **azd သတ်မှတ်ချက်များနှင့် မှတ်တမ်းတင်ထားသော command များ:** ၊ `manifests` CI job သည် ဖော်ပြထားသော azd extension များကို install လုပ်သည်
  တွင် `.github/azd-extensions.txt`၊ `azd ai agent doctor --local-only` တိုင်းတွင် `azure.yaml` ၎င်းတို့ကို
  တွေ့ရှိပြီး `python .github/scripts/check_azd_docs.py`ကို လုပ်ဆောင်ကာ Markdown နမူနာများနှင့်
  GitHub Actions `run:` တို့အတွက် `azd` ထည့်သွင်းထားသော
  CLI တွင် မရှိသော command များ၊ subcommand များနှင့် flag များကို စစ်ဆေးသည်။ Pull request များတွင် pin လုပ်ထားသော azd နှင့်
  extension ဗားရှင်းများကို အသုံးပြုသည်။ အပတ်စဉ် အချိန်ဇယားအရ နောက်ဆုံးထွက်ဗားရှင်းကိုလည်း လုပ်ဆောင်သည် (`azd ext install
  microsoft.foundry`)၊ ထို့ကြောင့် upstream အပြောင်းအလဲများသည် သင်ယူသူများထံ မရောက်မီ ထိုနေရာတွင် ပေါ်လာသည်။
  `docs-check: skip` အသုံးမပြုတော့သော command ကို ရည်ရွယ်ချက်ရှိရှိ နမူနာပြသည့်အခါ code block မတိုင်မီ စာကြောင်းတွင် ထည့်ပါ။
  ဒေသတွင်းတွင် တူညီသော extension များကို install လုပ်ပြီး repository root မှ script ကို လုပ်ဆောင်ပါ။
- **Model သက်တမ်းစီမံခန့်ခွဲမှု:** အပတ်စဉ်အချိန်ဇယားနှင့် ကိုယ်တိုင်လုပ်ဆောင်မှုများတွင် (pull request များတွင် မဟုတ်ပါ၊ အကြောင်းမှာ ၎င်းသည်
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ကို ဖတ်ရှုပြီး အရင်းအမြစ်ဖိုင်များတွင် အသုံးပြုထားသော model အမည်အားလုံးကို ရှာဖွေကာ
  Learn ၏ အသုံးပြုမှုရပ်ဆိုင်းမည့် အချိန်ဇယားနှင့် နှိုင်းယှဉ်စစ်ဆေးသည်။ အသုံးပြုမှုရပ်ဆိုင်းမည့်ရက်မတိုင်မီ ရက်ပေါင်း 180 တွင် သတိပေးပြီး ရက်ပေါင်း
  60 ကြိုတင်တွင် သို့မဟုတ် model အသုံးပြုမှုရပ်ဆိုင်းသည့်အခါ မအောင်မြင်စေသည်။ သင်တန်းက တားမြစ်ထားသော model များကို လျစ်လျူရှုသည်။
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` ရှိပြီးသား hosted၊
  မူလ prompt သို့မဟုတ် စီမံခန့်ခွဲထားသော harness deployment ကို ခေါ်ယူနိုင်သည် (`workflow_dispatch` တွင် `main`၊ OIDC).
  PR စစ်ဆေးမှုများအတွက် Azure အထောက်အထားများ သို့မဟုတ် deployment များ မလိုအပ်ပါ။ AKS hosting သင်ခန်းစာ
  (သင်ခန်းစာ 8) ကို offline စစ်ဆေးမှုများဖြင့်သာ လွှမ်းခြုံထားသည်- unit test များနှင့် `azd ai agent doctor --local-only`.

CI သည် အလိုအလျောက် ရှာဖွေသည် `.py` ဖိုင်များနှင့် `azure.yaml` သတ်မှတ်ချက်များကို ရှာဖွေသောကြောင့် workflow ကို ပြင်ဆင်စရာမလိုဘဲ နမူနာအသစ်များလည်း စစ်ဆေးခံရသည်။ စမ်းသပ်မှုအစုအသစ်တစ်ခု
ရှိပါက (တစ်ခု `tests/` ဖိုင်တွဲဘေးရှိ `requirements.txt`) တွင် ထည့်သွင်းချက်တစ်ခု လိုအပ်သည်
`python-samples` ; ထည့်သွင်းမပြီးမချင်း contract test မအောင်မြင်ပါ။ မအောင်မြင်သော
`py_compile`.

## Commit လုပ်ထုံးလုပ်နည်းများ

- အာရုံစိုက်ထားပြီး ရှင်းလင်းသော အမိန့်ပေးပုံစံ commit စာတိုများကို ရေးပါ။
- အေးဂျင့်အကူအညီဖြင့် ပြုလုပ်သော commit များတွင် ပူးတွဲရေးသားသူ trailer ကို ထည့်ပါ-
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- ဖန်တီးထုတ်လုပ်ထားသော cache များ၊ virtual environment များ သို့မဟုတ် `.env` ဖိုင်များကို commit မလုပ်ပါနှင့် (၎င်းတို့အားလုံးကို git က လျစ်လျူရှုထားသည်).

## သီးခြားပြောင်းလဲမှုများ ပြုလုပ်ရမည့်နေရာ

| ပြောင်းလဲမှု | တည်နေရာ |
|--------|----------|
| သင်တန်းအကြောင်းအရာ / သင်ခန်းစာစာသား | `lesson-*/README.md` (— source ကိုသာ၊ ဘယ်တော့မှ `translations/`) |
| လုပ်ဆောင်နိုင်သော ကုဒ် | `lesson-*/**.py`, `setup_vector_store.py` |
| မှီခိုမှုများ | `requirements.txt` ဖိုင်များ (ဗားရှင်းများကို pin လုပ်ထားပါ). Dependabot သည် အပတ်စဉ် update များကို အုပ်စုဖွဲ့၍ ဖွင့်ပေးသည်။ သင်တန်းအတည်ပြုရေး workflow အောင်မြင်မှသာ ၎င်းတို့ကို merge လုပ်ပါ |
| Env var စာရွက်စာတမ်းများ | `.env.example`, သင်ခန်းစာအဆင့် `.env.example` |
| CI / static gate | `.github/workflows/` |
| AI အကူများအတွက် သင်တန်းကျွမ်းကျင်မှုများ | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->