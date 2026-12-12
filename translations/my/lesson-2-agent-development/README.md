# သင်ခန်းစာ ၂ Agent ဖွံ့ဖြိုးတည်ဆောက်ခြင်း

သင်ခန်းစာ ၁ တွင် onboarding မေးခွန်းများကို tools များနှင့် ချိတ်ဆက်ခဲ့သည်။ ဤသင်ခန်းစာတွင် ပထမဆုံး local agent ကို သတ်မှတ်ပြင်ဆင်ပြီး၊ ဝန်ထမ်းလမ်းညွှန်နှင့် တိုက်ဆိုင်စစ်ဆေးကာ အဖြေတစ်ခုကို အတည်ပြုမည်ဖြစ်ပြီး၊ coordinator တစ်ခုက တောင်းဆိုချက်ကို အထူးပြုလုပ်ဆောင်သူထံ မည်သို့လွှဲပေးသည်ကိုလည်း ကြည့်ရှုမည်။

## Tools နှင့် စတင်ပြင်ဆင်ရန် ညွှန်ကြားချက်များ

### Microsoft Foundry

နမူနာများသည် သင့် Python လုပ်ငန်းစဉ်အတွင်း အလုပ်လုပ်ပြီး အသုံးပြုသည် [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) မော်ဒယ်အတွက် inference နှင့် hosted tools များကို အသုံးပြုသည်။ ၎င်းတို့၏ DevUI ကို ဖွင့်ခြင်းသည် agent ကို deploy လုပ်ခြင်း မဟုတ်ပါ။ မက်ဆေ့ချ်များပို့ခြင်းနှင့် ဖိုင်များသိမ်းဆည်းခြင်းတို့အတွက် ကျသင့်ငွေများ ရှိနိုင်သည်။

### OpenAI မော်ဒယ်များ

ဤသင်တန်းရှိ agent ကုဒ်နမူနာများကို OpenAI မော်ဒယ်များ အသုံးပြုရန် စတင်ပြင်ဆင်ထားပြီး၊ ၎င်းတို့ကို အသုံးပြုသည် [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

လိုက်နာပါ [Microsoft Foundry အရင်းအမြစ်များကို စတင်ပြင်ဆင်ပါ](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) deploy လုပ်ရန် `gpt-5.1` ချတ်အတွက်။ ကုဒ်ရေးသားမှုဆိုင်ရာ တောင်းဆိုချက်များအတွက်လည်း အတူတူ project တွင် deploy လုပ်ပါ `gpt-5-codex` နှင့် မှတ်တမ်းတင်ထားပါ **deployment အမည်များ**, ၎င်းတို့သည် မော်ဒယ်အမည်များနှင့် တူညီရန် မလိုအပ်ပါ။

### Microsoft Agent Framework

အစောပိုင်းတွင် ဖော်ပြခဲ့သည့်အတိုင်း၊ ကျွန်ုပ်တို့ အသုံးပြုမည်မှာ [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ဖြစ်ပြီး ကျွန်ုပ်တို့၏ AI Agent များကို ဖန်တီးရန်နှင့် စီမံညှိနှိုင်းရန် နှစ်မျိုးစလုံးအတွက် ဖြစ်သည်။

repository ၏ root မှ **Python 3.12 သို့မဟုတ် နောက်ပိုင်းဗားရှင်း** ပါဝင်သော virtual environment တစ်ခုကို ဖန်တီးပြီး activate လုပ်ပါ။ ထို့နောက် သင်တန်းအတွက် သတ်မှတ်ထားသော package များကို install လုပ်ပါ။

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure ဖြင့် အထောက်အထားအတည်ပြုပါ

agent များသည် သင်၏ Azure CLI အထောက်အထားများကို အသုံးပြု၍ Microsoft Foundry ဖြင့် အထောက်အထားအတည်ပြုသည်
(`AzureCliCredential`)ထို့ကြောင့် နမူနာတစ်ခုခုကို မလုပ်ဆောင်မီ sign in ဝင်ရပါမည်။

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

သင့်အကောင့်တွင် **Foundry User** role ကို Foundry project တွင် သတ်မှတ်ထားကြောင်း သေချာပါစေ။ ထိုသို့ဆိုလျှင် ၎င်းသည် agent များကို တည်ဆောက်နိုင်ပြီး
စမ်းသပ်နိုင်သည်။ ယခင်က ဤ role ကို **Azure AI User**; ဟု ခေါ်ခဲ့သော်လည်း၊ ၎င်း၏ role ID နှင့် အဓိက
ခွင့်ပြုချက်များမှာ မပြောင်းလဲပါ။ အမည်ပြောင်းလဲမှုကာလအတွင်း portal တွင် အမည်ဟောင်းကို ပြသနေသေးပါက [Foundry role-based access control](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ကို ကြည့်ပါ။

### Setup .env ပြောင်းလဲနိုင်သောတန်ဖိုးများ

ဤသင်တန်းရှိ ကုဒ်နမူနာများကို လုပ်ဆောင်ရန်၊ ဤ project ၏ root directory တွင် `.env` ဖိုင်တစ်ခု ဖန်တီးရန် လိုအပ်သည်။ 

ပိုမိုလွယ်ကူစေရန် ပေးထားသော `.env.example` ဖိုင်ကို ကူးယူနိုင်သည်။

```bash
cp .env.example .env
``` 

ဤ deployment ဆက်တင်များကို ဖြည့်ပါ။

| ပြောင်းလဲနိုင်သောတန်ဖိုး | ၎င်းက ဘာလဲ | ဘယ်မှာ ရှာရမလဲ |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | သင့် Foundry **project** endpoint ဖြစ်ပြီး အဆုံးတွင် `/api/projects/<project>` | Foundry portal → သင့် project → **ခြုံငုံသုံးသပ်ချက်** → *Endpoints* |
| `FOUNDRY_MODEL` | သင့် agent များ လုပ်ဆောင်မည့် မော်ဒယ် deployment အမည် (ဥပမာ `gpt-5.1`) | Foundry portal → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | ကုဒ်ရေးသားရာတွင် အသုံးပြုမည့် deployment (မူလတန်ဖိုးမှာ `gpt-5-codex`) | တူညီသော project → **Models + endpoints** |

### ဝန်ထမ်း vector store ကို ဖန်တီးပါ

ဝန်ထမ်း agent၊ handoff workflow နှင့် သင်ခန်းစာ ၃ တို့သည်
Microsoft Foundry **vector store တွင် သိမ်းဆည်းထားသော ဝန်ထမ်းလမ်းညွှန်ကို ရှာဖွေကြသည်။**. တစ်ကြိမ်သာ ဖန်တီးပြီး ၎င်းထုတ်ပေးသော ID ကို သင့် `.env`
ထဲသို့ `VECTOR_STORE_ID` (repository ၏ root မှ လုပ်ဆောင်ပါက သင့် `.env`):

```bash
python setup_vector_store.py
```

တပ်ဆင်မှု entry point နှစ်ခုစလုံးသည် တူညီသော [`data/employees.md`](../data/employees.md) ကို store အသစ်တစ်ခုသို့ upload လုပ်သည်။ တစ်ခုတည်းကိုသာ လုပ်ဆောင်ပါ။ ကိုယ်ပိုင် storage account ကို အသုံးပြုပါက [ဖိုင်ရှာဖွေမှု ခွင့်ပြုချက်များ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)ကို စစ်ဆေးပါ၊ အပါအဝင် **Storage Blob Data Contributor** upload လုပ်ရန် လိုအပ်သော ခွင့်ပြုချက်များကိုပါ။

### နမူနာတစ်ခုကို လုပ်ဆောင်ပါ

agent တစ်ခုစီတွင် ကိုယ်ပိုင် local DevUI ရှိသည်။ ဥပမာ၊

```bash
python lesson-2-agent-development/employee-search-agent.py
```

ဖွင့်ပါ `http://localhost:8090`။ DevUI က bearer token တောင်းပါက၊ terminal မှ **local DevUI token** ကို ထည့်ပါ။ သင့် Azure သို့မဟုတ် GitHub အထောက်အထားများကို မသုံးပါနှင့်။ “AI Engineering Team ကို ဘယ်သူ စီမံခန့်ခွဲသလဲ” ဟု မေးပြီး အဖြေကို [`data/employees.md`](../data/employees.md)နှင့် တိုက်ဆိုင်စစ်ဆေးပါ။ Ctrl+C နှိပ်၍ server ကို ရပ်ပါ။ သင်ခန်းစာ ၃ အတွက် vector store ကို ပြန်သုံးပါ။ သင်တန်းပြီးဆုံးပါက ၎င်းနှင့် upload လုပ်ထားသောဖိုင်ကို project မှ ဖယ်ရှားပါ။

## ဤသင်ခန်းစာရှိ agent များ

နမူနာတစ်ခုစီသည် Microsoft Agent Framework ဖြင့် တည်ဆောက်ထားသော သီးခြား agent တစ်ခုဖြစ်သည်။ ၎င်းတို့သည် စုပေါင်း၍
သင် ဒီဇိုင်းဆွဲခဲ့သည့် အခြေအနေများကို [သင်ခန်းစာ ၁](../lesson-1-agent-design/README.md):

| နမူနာ | သင်ခန်းစာ ၁ အခြေအနေ | အသုံးပြုသည့် tool | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | အခြေအနေ ၁ — ဝန်ထမ်းရှာဖွေခြင်း | Foundry တွင် host လုပ်ထားသော **ဖိုင်ရှာဖွေမှု** vector store ပေါ်တွင် | 8090 |
| `task-recommendation-agent.py` | အခြေအနေ ၂ — လုပ်ငန်းတာဝန် အကြံပြုခြင်း | **GitHub MCP** server (host လုပ်ထားသော MCP tool) | 8095 |
| `azure-learning-agent.py` | အခြေအနေ ၃ — ကုဒ်ရေးသားရေး အကူအညီပေးသူ (သုတေသန) | **Microsoft Learn MCP** server (host လုပ်ထားသော MCP tool) | 8092 |
| `coding-agent.py` | အခြေအနေ ၃ — ကုဒ်ရေးသားရေး အကူအညီပေးသူ (ကုဒ်ရေးသားခြင်း) | Coding model ကို တိုက်ရိုက်အသုံးပြုသည်။ Code Interpreter tool မရှိပါ | 8093 |
| `learning-recommendation-agent.py` | အထောက်အကူပြု agent | Learn MCP + reasoning | 8091 |
| `agent-orchestration.py` | လူများ၊ သင်ယူမှုနှင့် ကုဒ်ရေးသားမှုဆိုင်ရာ မေးခွန်းများကို လမ်းကြောင်းပြောင်းပေးသည် (GitHub ကို မခေါ်ယူပါ) | Multi-agent **handoff** စီမံညှိနှိုင်းမှု | 8094 |

handoff ကို စမ်းကြည့်ရန်၊ စတင်ပါ `python lesson-2-agent-development/agent-orchestration.py` နှင့် port 8094 ကို ဖွင့်ပါ။ “HTTP-triggered Azure Function အတွက် Python ဥပမာတစ်ခု ပြပေးပါ” ဟု မေးပါ။ စာရွက်စာတမ်းများအတွက် learning agent ထံ၊ ထို့နောက် code အတိုအထွာအတွက် coding agent ထံ triage က လွှဲပေးသည်ကို ကြည့်ပါ။ ကိုယ်တိုင် မလုပ်ဆောင်မီ ထုတ်ပေးထားသော ကုဒ်ကို ပြန်လည်စစ်ဆေးပါ။

> **Task Recommendation Agent အကြောင်း မှတ်ချက်.** `task-recommendation-agent.py` တွင်
> `GITHUB_PERSONAL_ACCESS_TOKEN` သင့် `.env` (အတွက် တစ်ခုကို
> <https://github.com/settings/personal-access-tokens/new>)တွင် ဖန်တီးပါ။ ၎င်းသည် developer တစ်ဦး၏ မကြာသေးမီက
> GitHub commit များနှင့် သင်သတ်မှတ်ထားသော repository ရှိ ဖွင့်ထားဆဲ issue များကို ဖတ်ရှုသည်။ ကာလတိုသက်တမ်းရှိပြီး အသေးစိတ်ခွင့်ပြုချက်များ သတ်မှတ်ထားသော
> ဖတ်ရှုခွင့်သာရှိသည့် token ကို **Contents** နှင့် **Issues** ဝင်ရောက်ခွင့်များဖြင့် လိုအပ်သော repository များအတွက်သာ အသုံးပြုပါ။
> agent သည် token ကို Foundry မှတစ်ဆင့် GitHub သို့ ပေးပို့သည်။ ၎င်းကို DevUI ထဲသို့ မကူးထည့်ပါနှင့်။

ဤလုပ်ငန်းစဉ်အတွင်းရှိ agent များကို Foundry ရှိ versioned resource တစ်ခုနှင့် နှိုင်းယှဉ်ကြည့်ရန်၊ ဆက်လက်ဖတ်ရှုပါ [သိမ်းဆည်းထားသော prompt agent နှင့် Microsoft Copilot harness နမူနာများ](./saved-agents/README.md)။ စာရိုက်မည့်အစား အသုံးပြုသူတစ်ဦးက agent နှင့် စကားပြောစေရန်၊ ကြည့်ပါ [သင်ခန်းစာ ၁၁: အသံဖြင့် အသုံးပြုသော agent များ](../lesson-11-voice-agents/README.md).

## အရင်းအမြစ်များ

- [Foundry Agent Service အကြောင်း ခြုံငုံသုံးသပ်ချက်](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ရှိ Prompt agent များ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agent များနှင့်အတူ Microsoft Copilot harness ကို အသုံးပြုခြင်း (အစမ်းသုံးဗားရှင်း)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ကြေညာချက်နှင့် hosted-agent ခံနိုင်ရည်ရှိမှု](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ရှိ Microsoft Copilot harness ဖြင့် လုပ်ဆောင်သော agent များ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot အတွက် declarative agent နှင့် custom engine agent များကို နှိုင်းယှဉ်ခြင်း](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework ကို Foundry Agent Service နှင့် ပေါင်းစည်းအသုံးပြုခြင်း](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry ရှိ Role-based access control](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->