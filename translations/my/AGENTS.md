# AGENTS.md

AI ကုဒ်ရေးသားရေး အေးဂျင့်များအတွက် လမ်းညွှန်ချက် (လူသား ပါဝင်ကူညီသူများလည်း အပါအဝင်) ဤ repository တွင် အလုပ်လုပ်သူများအတွက် ဖြစ်သည်။ အကယ်၍ သင်သည်
ဤနေရာတွင် အပြောင်းအလဲများ ပြုလုပ်နေသော အလိုအလျောက် အေးဂျင့်တစ်ဦးဖြစ်ပါက ဤဖိုင်ကို ဦးစွာဖတ်ပြီး လိုက်နာပါ။

## ဤ repository အကြောင်း

**Building AI Agents from Zero to Production** သည် Microsoft ၏ သင်တန်းတစ်ခုဖြစ်သည်။ ၎င်းတွင် developer များအား
AI အေးဂျင့်များကို ဒီဇိုင်းရေးဆွဲခြင်း၊ တည်ဆောက်ခြင်း၊ အကဲဖြတ်ခြင်း၊ ဖြန့်ချိခြင်းနှင့် လည်ပတ်စီမံခြင်းတို့ကို **Microsoft Foundry** ပေါ်တွင် အသုံးပြု၍ လုပ်ဆောင်ရန် သင်ကြားပေးသည်။ အသုံးပြုသည့်အရာမှာ
**Microsoft Agent Framework (MAF)**. အကြောင်းအရာကို သင်ခန်းစာများ အစဉ်လိုက် စုစည်းထားပြီး သင်ခန်းစာတစ်ခုစီတွင်
`README.md` နှင့် လုပ်ဆောင်နိုင်သော Python နမူနာများ ပါရှိသည်။

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Root စာရွက်စာတမ်းများ - `README.md` (ဤနေရာမှ စတင်ပါ), `MIGRATION-GUIDE.md` (SDK ပြောင်းရွှေ့ခြင်းဆိုင်ရာ အသေးစိတ်), `CHANGELOG.md`.

## အဓိကစည်းမျဉ်းများ

1. **လျှို့ဝှက်ချက်များကို ဘယ်တော့မှ commit မလုပ်ပါနှင့်.** ခြေရာခံထားသည်မှာ `*.env.example` ဖိုင်များသာ ဖြစ်သည်။ အမှန်တကယ် `.env` ဖိုင်များကို
   git က လျစ်လျူရှုထားသည်။ နမူနာများ သို့မဟုတ် စာရွက်စာတမ်းများတွင် endpoint၊ key၊ token သို့မဟုတ် connection string များကို တိုက်ရိုက်ထည့်သွင်း မရေးသားပါနှင့်။
2. **မပြင်ဆင်ပါနှင့် `translations/` သို့မဟုတ် `translated_images/`.** ၎င်းတို့ကို
   ဘာသာပြန် GitHub Action က အလိုအလျောက် ထုတ်ပေးသည်။ ၎င်းတို့ကို ကိုယ်တိုင် ဘယ်တော့မှ မပြင်ဆင်ပါနှင့်။ အရင်းအမြစ် အပြောင်းအလဲများကို ထိပ်ဆုံးအဆင့်ရှိ သင်ခန်းစာ
   ဖိုင်များတွင်သာ ပြုလုပ်ပါ။
3. **အသုံးမပြုတော့သော မော်ဒယ်များကို မသုံးပါနှင့်.** အသုံးပြုပါ - **`gpt-5.1`** ကို chat/eval အတွက်၊ ထို့အပြင် **`gpt-5-codex`** ကို ကုဒ်ရေးသားရန် အသုံးပြုပါ။
   မိတ်ဆက် **မ** ပါနှင့် - `gpt-4o`, `gpt-4.1`၊ သို့မဟုတ် အသုံးရပ်ဆိုင်းထားသော မည်သည့်မော်ဒယ်ကိုမဆို။ ထို့အပြင် *GitHub Models*
   (၂၀၂၆ ခုနှစ် ဇူလိုင်လ ၃၀ ရက်တွင် အသုံးရပ်ဆိုင်းမည်) ကို မသုံးပါနှင့် — မော်ဒယ်အားလုံးကို Microsoft Foundry မှတစ်ဆင့် ပံ့ပိုးပေးသည်။
4. **လက်ရှိ SDK interface ကို အသုံးပြုပါ.** နမူနာများ၏ ပစ်မှတ်မှာ `agent-framework` (တွင် ဗားရှင်းသတ်မှတ်ထားသော `requirements.txt`)
   ဖြစ်ပြီး အသုံးပြုထားသည်မှာ `FoundryChatClient` နှင့် **Responses API**. ဖြစ်သည်။ ယခင်က အသုံးပြုခဲ့သော
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ပုံစံများကို ပြန်လည်မိတ်ဆက်ပါနှင့်။
5. **လက်ရှိ အသုံးအနှုန်းများကိုသာ သုံးပါ**: *Microsoft Foundry* ("Azure AI Foundry" မဟုတ်), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## ပြင်ဆင်သတ်မှတ်ခြင်း

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

လိုအပ်ချက်များ - **Python 3.12+**, ထို့အပြင် **Azure CLI**, နှင့် **Microsoft Foundry** project တစ်ခုကို အသုံးပြုခွင့်
လိုအပ်ပြီး ၎င်းတွင် GPT-5 စီးရီး မော်ဒယ်တစ်ခုကို ဖြန့်ချိထားရမည်။ သင်ခန်းစာတစ်ခုစီ၏ README တွင် ၎င်းအတွက် လိုအပ်သည့် ကြိုတင်လိုအပ်ချက်များနှင့် env var များကို
ဖော်ပြထားသည် (သင်ခန်းစာအဆင့်ရှိ `.env.example` ကို ရှိပါက ကြည့်ပါ).

## နမူနာများကို လုပ်ဆောင်ခြင်း

သင်ခန်းစာ ၂ မှ နမူနာအများစုသည် စက်တွင်း၌ **DevUI** ကို သီးသန့် port တစ်ခုတွင် စတင်သည် (ဥပမာ 8090–8096)။ သင်ခန်းစာ ၇ ရှိ A2A
server သည် port 9000 တွင် နားထောင်သည်။ အတိအကျ command နှင့် port ကို သိရန် နမူနာတစ်ခုစီ၏ docstring/README ကို စစ်ဆေးပါ
။ နမူနာများသည် လက်ရှိအသုံးပြုနေသော Foundry endpoint များကို ခေါ်သုံးသောကြောင့် မှန်ကန်သော `.env` နှင့် အခြားလိုအပ်သည့်အရာမှာ `az login`.

## အပြောင်းအလဲများကို စစ်ဆေးအတည်ပြုခြင်း

unit-test suite မရှိပါ။ စစ်ဆေးအတည်ပြုမှုတွင် static နှင့် live စစ်ဆေးမှုများ ပါဝင်သည် -

- **Static gate (commit မလုပ်မီ အောင်မြင်ရမည်):** နမူနာတိုင်းကို byte-compile လုပ်ပါ။
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell တွင် -
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown လင့်ခ်များ:** CI ၏ `static` job က အောက်ပါတို့ကို လုပ်ဆောင်သည် - `markdown-link-check`
  (config - `.github/workflows/markdown-link-check-config.json`)။ ပြင်ပလင့်ခ်အသစ်များ အလုပ်လုပ်ကြောင်း
  စစ်ဆေးပါ (HTTP 200).
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` သည် AI Smoke Test action ကို လုပ်ဆောင်သည်
  ဖြန့်ချိထားသော hosted agent တစ်ခုနှင့် စမ်းသပ်ရန် (`workflow_dispatch`၊ OIDC)။ လက်ရှိအသုံးပြုနေသော agent များကို လုပ်ဆောင်ရန် Azure အသုံးပြုခွင့် လိုအပ်သည်။

CI (`static` job) သည် အလိုအလျောက် ရှာဖွေတွေ့ရှိသည် - `.py` ဖိုင်များ၊ ထို့ကြောင့် နမူနာအသစ်များအတွက်
workflow ကို ပြင်ဆင်စရာမလိုပါ။ အောက်ပါစစ်ဆေးမှု မအောင်မြင်သော ကုဒ်ကို commit မလုပ်ပါနှင့် - `py_compile`.

## Commit စည်းမျဉ်းများ

- အကြောင်းအရာတစ်ခုကိုသာ အာရုံစိုက်သော commit များကို ရှင်းလင်းပြီး ခိုင်းစေမှုပုံစံရှိသော စာသားများဖြင့် ရေးပါ။
- အေးဂျင့်၏အကူအညီဖြင့် ပြုလုပ်သော commit များတွင် co-author trailer ကို ထည့်ပါ -
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- ထုတ်လုပ်ထားသော cache များ၊ virtual environment များ သို့မဟုတ် `.env` ဖိုင်များကို commit မလုပ်ပါနှင့် (အားလုံးကို git က လျစ်လျူရှုထားသည်).

## သီးခြားအပြောင်းအလဲများကို ပြုလုပ်ရမည့်နေရာ

| အပြောင်းအလဲ | တည်နေရာ |
|--------|----------|
| သင်တန်းအကြောင်းအရာ / သင်ခန်းစာစာသား | `lesson-*/README.md` (အရင်းအမြစ်သာ — ဘယ်တော့မှ မဟုတ် `translations/`) |
| လုပ်ဆောင်နိုင်သော ကုဒ် | `lesson-*/**.py`, `setup_vector_store.py` |
| မှီခိုမှုများ | `requirements.txt` (ဗားရှင်းများကို သတ်မှတ်ထားပါ) |
| Env var စာရွက်စာတမ်း | `.env.example`၊ သင်ခန်းစာအဆင့်ရှိ `.env.example` |
| CI / static gate | `.github/workflows/` |
| AI assistant များအတွက် သင်တန်းဆိုင်ရာ ကျွမ်းကျင်မှုများ | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->