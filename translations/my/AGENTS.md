# AGENTS.md

AI ကုဒ်ရေးသားရေး အေးဂျင့်များအတွက် လမ်းညွှန်ချက်များ (နှင့် လူသားပံ့ပိုးသူများ) ဤ repository တွင် လုပ်ဆောင်နေသူများ။ သင်သည်
ဤနေရာတွင် ပြင်ဆင်မှုများပြုလုပ်နေသော အလိုအလျောက်အေးဂျင့်ဖြစ်ပါက၊ ဤဖိုင်ကို အရင်ဖတ်ပြီး လိုက်နာပါ။

## ဤ repository အကြောင်း

**AI အေးဂျင့်များကို အခြေခံမှ ထုတ်လုပ်မှုအဆင့်အထိ တည်ဆောက်ခြင်း** သည် Microsoft ၏ သင်ယူရေးသင်တန်းတစ်ခုဖြစ်သည်။ ၎င်းတွင် developer များကို
AI အေးဂျင့်များကို ဒီဇိုင်းဆွဲခြင်း၊ တည်ဆောက်ခြင်း၊ အကဲဖြတ်ခြင်း၊ ဖြန့်ချိခြင်းနှင့် လုပ်ဆောင်ထိန်းသိမ်းခြင်းတို့ကို **Microsoft Foundry** ကို အသုံးပြု၍
**Microsoft Agent Framework (MAF)**. အကြောင်း သင်ကြားပေးသည်။ အကြောင်းအရာကို သင်ခန်းစာများ အစဉ်လိုက်ဖြင့် စီစဉ်ထားပြီး သင်ခန်းစာတစ်ခုစီတွင်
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

အခြေခံလမ်းညွှန်စာရွက်စာတမ်းများ- `README.md` (ဤနေရာမှ စတင်ပါ), `MIGRATION-GUIDE.md` (SDK ပြောင်းရွှေ့ခြင်းဆိုင်ရာ အသေးစိတ်), `CHANGELOG.md`.

## အရေးကြီးသော စည်းမျဉ်းများ

1. **လျှို့ဝှက်အချက်အလက်များကို commit မလုပ်ပါနှင့်။.** … သာ `*.env.example` ဖိုင်များကို ခြေရာခံထားပြီး၊ အမှန်တကယ်ရှိသော `.env` ဖိုင်များကို
   git က ခြေရာခံခြင်းမှ ဖယ်ထားသည်။ နမူနာများ သို့မဟုတ် စာရွက်စာတမ်းများတွင် endpoint များ၊ key များ၊ token များ သို့မဟုတ် connection string များကို ကုဒ်ထဲတွင် တိုက်ရိုက်မထည့်ပါနှင့်။
2. **မပြင်ဆင်ပါနှင့် `translations/` သို့မဟုတ် `translated_images/`.** ၎င်းတို့ကို
   ဘာသာပြန်ရေး GitHub Action က အလိုအလျောက် ထုတ်ပေးသည်။ ၎င်းတို့ကို လက်ဖြင့်မပြင်ပါနှင့်။ အရင်းအမြစ်ပြောင်းလဲမှုများကို ထိပ်ဆုံးအဆင့်ရှိ သင်ခန်းစာ
   ဖိုင်များတွင်သာ ပြုလုပ်ပါ။
3. **ကန့်သတ်သက်တမ်းကုန်နေသော မော်ဒယ်များ မသုံးပါနှင့်.** အသုံးပြုပါ **`gpt-5.1`** chat အတွက်၊/အကဲဖြတ်မှုအတွက်နှင့် **`gpt-5-codex`** ကုဒ်ရေးသားမှုအတွက်။
   မ **လုပ်ပါ** မိတ်ဆက် `gpt-4o`, `gpt-4.1`၊ သို့မဟုတ် သုံးစွဲမှုရပ်ဆိုင်းထားသော မော်ဒယ်တစ်ခုခုကို အသုံးမပြုပါနှင့်။ ထို့အပြင် *GitHub Models*
   (ကို 2026 ခုနှစ် ဇူလိုင် 30 ရက်တွင် သုံးစွဲမှုရပ်ဆိုင်းခဲ့သည်) — မော်ဒယ်အားလုံးကို Microsoft Foundry မှတစ်ဆင့် ဝန်ဆောင်မှုပေးသည်။ မော်ဒယ်များကို
   [Learn တွင် ထုတ်ပြန်ထားသော အချိန်ဇယားအတိုင်း](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်အထိ၊ `gpt-5-codex` သည် 2027 ခုနှစ် မတ်လ 17 ရက်တွင်၊ `gpt-5.1` သည် 2027 ခုနှစ် ဇူလိုင် 13 ရက်တွင် သုံးစွဲမှုရပ်ဆိုင်းမည်ဖြစ်သည်။ အပတ်စဉ်
   `check_model_lifecycle.py` စစ်ဆေးမှုက ရက် 180 ကြိုတင်သတိပေးပြီး ရက် 60 အလိုတွင် မအောင်မြင်ပါက၊
   အစားထိုးမော်ဒယ်ကို ဖြန့်ချိပါ၊ မူလတန်ဖိုးများကို ပြောင်းလဲပါ၊ `.env.example` ဖိုင်များနှင့် `azure.yaml` စာရွက်စာတမ်းများကို တစ်ပါတည်းပြင်ဆင်ပြီး၊
   သင်ခန်းစာများ၏ တိုက်ရိုက်စစ်ဆေးမှုများကို ပေါင်းစည်းမီ ပြန်လုပ်ပါ။
4. **လက်ရှိ SDK မျက်နှာပြင်ကို အသုံးပြုပါ.** နမူနာများသည် Agent Framework ၏ component package များကို ရည်ညွှန်းထားပြီး `requirements.txt`
   ထဲတွင် သတ်မှတ်ထားကာ `FoundryChatClient` နှင့် **Responses API**. တို့ကို အသုံးပြုသည်။ ယခင်က အသုံးပြုခဲ့သော
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ပုံစံများကို ပြန်မထည့်ပါနှင့်။
5. **လက်ရှိအသုံးအနှုန်းများကို ထိန်းသိမ်းပါ**: *Microsoft Foundry* (“Azure AI Foundry” မဟုတ်ပါ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *သင့်ကိုယ်ပိုင် AKS cluster တွင် လက်ခံထားသော အေးဂျင့် (ကိုယ်ပိုင် AKS ကို အသုံးပြုခြင်း၊ အစမ်းသုံးအဆင့်)*.

## တပ်ဆင်ပြင်ဆင်ခြင်း

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

လိုအပ်ချက်များ- **Python 3.12+**, ၊ **Azure CLI**, နှင့် **Microsoft Foundry** project တစ်ခုကို အသုံးပြုခွင့်
လိုအပ်ပြီး GPT-5-series မော်ဒယ်တစ်ခုကို ဖြန့်ချိထားရမည်။ သင်ခန်းစာ README တစ်ခုစီတွင် ၎င်း၏ လိုအပ်ချက်များနှင့် လိုအပ်သော env var များကို ဖော်ပြထားသည်။
၎င်းလိုအပ်သည့် (သင်ခန်းစာအဆင့်ရှိ `.env.example` ရှိပါက ကြည့်ပါ).

## နမူနာများကို လုပ်ဆောင်ခြင်း

သင်ခန်းစာ 2 ရှိ နမူနာအများစုသည် ဒေသတွင်း **DevUI** ကို သီးသန့် port တစ်ခုတွင် စတင်ဖွင့်သည် (ဥပမာ 8090–8096); A2A
သင်ခန်းစာ 7 ရှိ server သည် port 9000 တွင် နားထောင်သည်။ တိကျသော command ကို သိရန် နမူနာတစ်ခုစီ၏ docstring နှင့်/README တွင် ဖော်ပြထားသော port ကို စစ်ဆေးပါ။ နမူနာများသည် Foundry ၏ တိုက်ရိုက် endpoint များကို ခေါ်ဆိုသောကြောင့် တရားဝင်သော
တစ်ခု လိုအပ်ပြီး၊ `.env` လည်း လိုအပ်သည်။ `az login`.

## ပြောင်းလဲမှုများကို အတည်ပြုခြင်း

README ရှိ [အတည်ပြုစစ်ဆေးမှု command များကို အသုံးပြုပါ။](./README.md#validate-the-samples).
Python contract စမ်းသပ်မှုတစ်ခုစီကို ၎င်း၏ သက်ဆိုင်ရာ ပတ်ဝန်းကျင်တွင် လုပ်ဆောင်ပါ။ `requirements.txt`.

- **Static gate (သည် commit မလုပ်မီ အောင်မြင်ရမည်။):** နမူနာတိုင်းကို byte-compile လုပ်ပါ။
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell တွင်-
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown လင့်ခ်များ:** CI သည် အရင်းအမြစ် Markdown ဖိုင်အားလုံးကို lychee ဖြင့် စစ်ဆေးသည်။ ဒေသတွင်း anchor များကို အင်တာနက်မလိုဘဲ စစ်ဆေးပြီး၊ အများပြည်သူကြည့်နိုင်သော လင့်ခ်များကို
  ဖြင့် စစ်ဆေးပါ။ `.github/lychee.toml`.
- **အင်တာနက်မလိုသော contract စမ်းသပ်မှုများ:** `tests/test_repository_contracts.py` azd တစ်ခုက
  `azure.yaml` မရှိသော project၊ entry point သို့မဟုတ် Dockerfile ကို ညွှန်ပြပါက၊ README တစ်ခုမျှ မဖော်ပြထားသော variable ကို ဖတ်ပါက၊ သို့မဟုတ်
  `.env.example` တွင် မှတ်တမ်းမတင်ထားပါက၊ သို့မဟုတ် စမ်းသပ်မှုအစုံသည် CI matrix တွင် မပါရှိပါက build ကို မအောင်မြင်စေသည်။ ထို့အပြင် အရင်းအမြစ်များတွင်
  သုံးစွဲမှုရပ်ဆိုင်းထားသော မော်ဒယ်များ၊ ယခင် client များ၊ GitHub Models endpoint များနှင့် တိုက်ရိုက်အသုံးပြုနိုင်သော identifier များ သို့မဟုတ် လျှို့ဝှက်အချက်အလက်များကိုလည်း စစ်ဆေးသည်။ ၎င်း၏
  သတိပေးစာများတွင် ကိုက်ညီသည့်တန်ဖိုးကို မဖော်ပြဘဲ ဖိုင်အမည်နှင့် စည်းမျဉ်းကို ဖော်ပြသည်။
- **azd သတ်မှတ်ချက်များနှင့် မှတ်တမ်းတင်ထားသော command များ:** တို့အတွက် `manifests` CI အလုပ်က ဖော်ပြထားသော azd extension များကို ထည့်သွင်းပြီး
  ထဲတွင် `.github/azd-extensions.txt`ကို လုပ်ဆောင်ကာ၊ `azd ai agent doctor --local-only` တိုင်းတွင် တွေ့ရှိသည့် `azure.yaml` ကို လုပ်ဆောင်သည်။ ထို့နောက်
  ကို လုပ်ဆောင်ပြီး `python .github/scripts/check_azd_docs.py`၎င်းက Markdown ဥပမာများနှင့်
  GitHub Actions `run:` တွင် အသုံးပြုထားသော `azd` command၊ subcommand နှင့် flag များကို ထည့်သွင်းထားသော CLI တွင် မရှိပါက စစ်ဆေးပေးသည်။ Pull request များသည် သတ်မှတ်ထားသော azd နှင့်
  extension ဗားရှင်းများကို အသုံးပြုသည်။ အပတ်စဉ်အချိန်ဇယားကလည်း
  နောက်ဆုံးထွက်ဗားရှင်းကို လုပ်ဆောင်သည်။ (`azd ext install
  microsoft.foundry`)ထို့ကြောင့် upstream ပြောင်းလဲမှုများသည် သင်ယူသူများထံ မရောက်မီ ဤနေရာတွင် ပေါ်လာသည်။ သုံးစွဲမှုရပ်ဆိုင်းထားသော command ဥပမာတစ်ခုကို ရည်ရွယ်ချက်ရှိရှိ ထည့်သွင်းထားပါက code block မတိုင်မီ စာကြောင်းတွင်
  `docs-check: skip` ကို ထည့်ပါ။
  ဒေသတွင်းတွင် တူညီသော extension များကို ထည့်သွင်းပြီး repository ၏ root မှ script ကို လုပ်ဆောင်ပါ။
- **မော်ဒယ်သက်တမ်းစက်ဝန်း:** အပတ်စဉ်အချိန်ဇယားနှင့် ကိုယ်တိုင်စတင်လုပ်ဆောင်မှုများတွင် (သာ လုပ်ဆောင်ပြီး pull request များတွင် မလုပ်ဆောင်ပါ၊ အဘယ်ကြောင့်ဆိုသော် ၎င်းက
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ကို ဖတ်ရှုပြီး အရင်းအမြစ်
  များတွင် အသုံးပြုထားသော မော်ဒယ်အမည်အားလုံးကို ရှာဖွေကာ Learn ၏ သုံးစွဲမှုရပ်ဆိုင်းမည့် အချိန်ဇယားနှင့် နှိုင်းယှဉ်သည်။ သုံးစွဲမှုရပ်ဆိုင်းမည့်ရက်မတိုင်မီ ရက် 180 တွင် သတိပေးပြီး ရက်
  60 အလိုတွင်၊ သို့မဟုတ် မော်ဒယ်တစ်ခု သုံးစွဲမှုရပ်ဆိုင်းပြီးနောက်တွင် မအောင်မြင်ပါ။ သင်တန်းက အသုံးပြုခွင့်မပြုသော မော်ဒယ်များကို လျစ်လျူရှုသည်။
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` က ရှိပြီးသား hosted၊
  မူလ prompt သို့မဟုတ် စီမံထားသော harness deployment ကို ခေါ်ယူနိုင်သည် (`workflow_dispatch` တွင် `main`၊ OIDC ကို အသုံးပြု၍).
  PR စစ်ဆေးမှုများအတွက် Azure အထောက်အထားများ သို့မဟုတ် deployment များ မလိုအပ်ပါ။ AKS hosting သင်ခန်းစာ
  (သင်ခန်းစာ 8) ကို အင်တာနက်မလိုသည့် စစ်ဆေးမှုများဖြင့်သာ လွှမ်းခြုံထားသည်- unit test များနှင့် `azd ai agent doctor --local-only`.

CI သည် အလိုအလျောက် ရှာဖွေတွေ့ရှိသည် `.py` ဖိုင်များနှင့် `azure.yaml` သတ်မှတ်ချက်များကို၊ ထို့ကြောင့် အသစ်ထည့်သော နမူနာများကို workflow ကို မပြင်ဘဲ စစ်ဆေးနိုင်သည်။
စမ်းသပ်မှုအစုံအသစ်တစ်ခု (တွင် `tests/` ဖိုင်တွဲတစ်ခု၏ ဘေးတွင် `requirements.txt`) ရှိပါက
`python-samples` matrix တွင် ထည့်သွင်းရမည်။ contract စမ်းသပ်မှုက ထည့်သွင်းသည်အထိ မအောင်မြင်ပါ။
`py_compile`.

## Commit ပြုလုပ်ပုံစံများ

- ရှင်းလင်းပြီး လုပ်ဆောင်ချက်ကို ဖော်ပြသော စာတိုများဖြင့် အာရုံစိုက်ထားသည့် commit များ ပြုလုပ်ပါ။
- အေးဂျင့်အကူအညီဖြင့် ပြုလုပ်သော commit များတွင် ပူးတွဲရေးသားသူ trailer ကို ထည့်ပါ-
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
ထုတ်လုပ်ထားသော cache များ၊ virtual environment များ သို့မဟုတ် `.env` ဖိုင်များကို commit မလုပ်ပါနှင့်။ (အားလုံးကို git က ခြေရာခံခြင်းမှ ဖယ်ထားသည်).

## သီးခြားပြောင်းလဲမှုများကို ပြုလုပ်ရမည့်နေရာ

| ပြောင်းလဲမှု | တည်နေရာ |
|--------|----------|
| သင်တန်းအကြောင်းအရာ / သင်ခန်းစာစာသား | `lesson-*/README.md` (အရင်းအမြစ်တွင်သာ ပြင်ဆင်ပါ — မည်သည့်အခါမျှ `translations/`) |
| လုပ်ဆောင်နိုင်သော ကုဒ် | `lesson-*/**.py`, `setup_vector_store.py` |
| မှီခိုမှုများ | `requirements.txt` ဖိုင်များကို (ဗားရှင်းများကို သတ်မှတ်ထားသည့်အတိုင်း ထိန်းထားပါ). Dependabot သည် အပတ်စဉ် အုပ်စုလိုက် update များကို ဖွင့်ပေးသည်။ သင်တန်းအတည်ပြုရေး workflow အောင်မြင်မှသာ ၎င်းတို့ကို ပေါင်းစည်းပါ။ |
| ပတ်ဝန်းကျင် variable မှတ်တမ်း | `.env.example`, သင်ခန်းစာအဆင့်ရှိ `.env.example` |
| CI / static gate | `.github/workflows/` |
| AI အကူအညီပေးသူများအတွက် သင်တန်းကျွမ်းကျင်မှုများ | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->