# သင်ခန်းစာ ၂ Agent ဖွံ့ဖြိုးတည်ဆောက်ခြင်း

သင်ခန်းစာ ၁ တွင် စတင်မိတ်ဆက်မေးခွန်းများကို ကိရိယာများနှင့် ချိတ်ဆက်ခဲ့သည်။ ဤသင်ခန်းစာတွင် ပထမဆုံး local agent ကို ပြင်ဆင်သတ်မှတ်ပြီး၊ ဝန်ထမ်းလမ်းညွှန်နှင့် အဖြေတစ်ခုကို စစ်ဆေးကာ၊ coordinator က တောင်းဆိုမှုတစ်ခုကို အထူးပြု agent ထံ မည်သို့လွှဲပေးသည်ကို ကြည့်ရှုမည်။

## ကိရိယာများနှင့် စတင်ပြင်ဆင်ရန် လမ်းညွှန်ချက်များ

### Microsoft Foundry

နမူနာများကို သင့် Python process အတွင်းတွင် လုပ်ဆောင်ပြီး [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ကို မော်ဒယ် inference နှင့် hosted ကိရိယာများအတွက် အသုံးပြုသည်။ ၎င်းတို့၏ DevUI ကို ဖွင့်ခြင်းသည် agent တစ်ခုကို deploy လုပ်ခြင်းမဟုတ်ပါ။ မက်ဆေ့ချ်များပို့ခြင်းနှင့် ဖိုင်များသိမ်းဆည်းခြင်းတို့အတွက် ကုန်ကျစရိတ် ကျသင့်နိုင်သည်။

### OpenAI မော်ဒယ်များ

ဤသင်တန်းရှိ agent ကုဒ်နမူနာများကို OpenAI မော်ဒယ်များ အသုံးပြုရန် ပြင်ဆင်ထားပြီး [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

ကို လိုက်နာပါ [Microsoft Foundry ရင်းမြစ်များကို စတင်ပြင်ဆင်ပါ](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ကို deploy လုပ်ရန် `gpt-5.1` ကို chat အတွက် အသုံးပြုပါ။ ကုဒ်ရေးသားရန် တောင်းဆိုမှုများအတွက် `gpt-5-codex` ကိုလည်း project တစ်ခုတည်းတွင် deploy လုပ်ပါ။ **deployment အမည်များ**, ကို မှတ်သားထားပါ။ ၎င်းတို့သည် မော်ဒယ်အမည်များနှင့် တူညီရန် မလိုပါ။

### Microsoft Agent Framework

အစောပိုင်းတွင် ဖော်ပြခဲ့သည့်အတိုင်း၊ ကျွန်ုပ်တို့သည် [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ကို အသုံးပြု၍ AI Agent များကို ဖန်တီးပြီး စီမံညှိနှိုင်းမည်။

repository root မှ **Python 3.12 သို့မဟုတ် နောက်ပိုင်းဗားရှင်း** ပါဝင်သော virtual environment တစ်ခု ဖန်တီးပြီး activate လုပ်ပါ။ ထို့နောက် သင်တန်းအတွက် သတ်မှတ်ထားသော package များကို install လုပ်ပါ။

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure ဖြင့် အထောက်အထားစစ်ဆေးပါ

agent များသည် သင်၏ Azure CLI အထောက်အထားများကို အသုံးပြု၍ Microsoft Foundry သို့ အထောက်အထားစစ်ဆေးဝင်ရောက်သည်
(`AzureCliCredential`)ထို့ကြောင့် နမူနာများကို မလုပ်ဆောင်မီ sign in ဝင်ထားရမည်။

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

သင့်အကောင့်တွင် **Foundry User** အခန်းကဏ္ဍ ရှိကြောင်း သေချာပါစေ။ ထိုအခန်းကဏ္ဍဖြင့် Foundry project တွင် agent များကို တည်ဆောက်နိုင်သည်
နှင့် စမ်းသပ်နိုင်သည်။ ယခင်က ဤအခန်းကဏ္ဍကို **Azure AI User**; ဟု ခေါ်ခဲ့သည်။ ၎င်း၏ role ID နှင့် အဓိက
ခွင့်ပြုချက်များမှာ မပြောင်းလဲပါ။ အမည်ပြောင်းလဲနေစဉ် portal တွင် အမည်ဟောင်းကို ပြသနေသေးပါက [Foundry ၏ role-based access control](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ကို ကြည့်ပါ။

### .env ကိန်းရှင်များကို ပြင်ဆင်ခြင်း

ဤသင်တန်းရှိ ကုဒ်နမူနာများကို လုပ်ဆောင်ရန်၊ project ၏ root directory တွင် `.env` ဖိုင်တစ်ခု 

ဖန်တီးရပါမည်။ ပိုမိုလွယ်ကူစေရန် ပေးထားသော `.env.example` ဖိုင်ကို ကူးယူနိုင်သည်။

```bash
cp .env.example .env
``` 

ဤ deployment ဆက်တင်များကို ဖြည့်ပါ။

| ကိန်းရှင် | ၎င်း၏ အဓိပ္ပာယ် | မည်သည့်နေရာတွင် ရှာရမည် |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | သင်၏ Foundry **project** endpoint ဖြစ်ပြီး၊ အဆုံးတွင် `/api/projects/<project>` | Foundry portal → သင့် project → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | သင့် agent များ လုပ်ဆောင်မည့် မော်ဒယ် deployment အမည် (ဥပမာ `gpt-5.1`) | Foundry portal → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | ကုဒ်ရေးသားရန် အသုံးပြုသော deployment (မူလတန်ဖိုးမှာ `gpt-5-codex`) | တူညီသော project → **Models + endpoints** |

### ဝန်ထမ်း vector store ကို ဖန်တီးပါ

ဝန်ထမ်း agent၊ handoff workflow နှင့် သင်ခန်းစာ ၃ တို့သည်
Microsoft Foundry **vector store**. ထဲတွင် သိမ်းထားသော ဝန်ထမ်းလမ်းညွှန်ကို ရှာဖွေကြသည်။ ၎င်းကို တစ်ကြိမ်သာ ဖန်တီးပြီး ထုတ်ပေးသော ID ကို သင့် `.env`
ထဲသို့ `VECTOR_STORE_ID` (အဖြစ် ထည့်ပါ။ repository root မှ လုပ်ဆောင်ပါက သင့် `.env`):

```bash
python setup_vector_store.py
```

ကို ရယူနိုင်မည်။ [`data/employees.md`](../data/employees.md) စတင်ပြင်ဆင်ရန် entry point နှစ်ခုစလုံးသည် တူညီသော [ဖိုင်ရှာဖွေမှုဆိုင်ရာ ခွင့်ပြုချက်များ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)ကို ထည့်သွင်းစဉ်းစားပြီး store အသစ်တစ်ခုသို့ upload လုပ်သည်။ တစ်ခုတည်းကိုသာ လုပ်ဆောင်ပါ။ ကိုယ်ပိုင် storage account ကို အသုံးပြုပါက **Storage Blob Data Contributor** အပါအဝင် upload ခွင့်ပြုချက်များကို စစ်ဆေးပါ။

### နမူနာတစ်ခုကို လုပ်ဆောင်ပါ

agent တစ်ခုစီတွင် ကိုယ်ပိုင် local DevUI ရှိသည်။ ဥပမာ၊

```bash
python lesson-2-agent-development/employee-search-agent.py
```

ကို ဖွင့်ပါ `http://localhost:8090`။ DevUI က bearer token တောင်းပါက၊ သင့် Azure သို့မဟုတ် GitHub အထောက်အထားများမဟုတ်ဘဲ terminal မှ **local DevUI token** ကို ကူးထည့်ပါ။ “AI Engineering Team ကို ဘယ်သူက စီမံခန့်ခွဲသလဲ” ဟု မေးပြီး အဖြေကို [`data/employees.md`](../data/employees.md)နှင့် တိုက်စစ်ပါ။ Ctrl+C ဖြင့် server ကို ရပ်ပါ။ သင်ခန်းစာ ၃ အတွက် vector store ကို ပြန်သုံးပါ။ သင်တန်းပြီးဆုံးသည့်အခါ ၎င်းနှင့် project ထဲသို့ upload လုပ်ထားသော ဖိုင်ကို ဖယ်ရှားပါ။

## ဤသင်ခန်းစာရှိ agent များ

နမူနာတစ်ခုစီသည် Microsoft Agent Framework ဖြင့် တည်ဆောက်ထားသော သီးခြား agent တစ်ခုဖြစ်သည်။ ၎င်းတို့သည် အတူတကွ
သင်ခန်းစာ ၁ တွင် ဒီဇိုင်းရေးဆွဲခဲ့သော အခြေအနေများကို [အကောင်အထည်ဖော်သည်](../lesson-1-agent-design/README.md):

| နမူနာ | သင်ခန်းစာ ၁ မှ အခြေအနေ | အသုံးပြုသော ကိရိယာ | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | အခြေအနေ ၁ — ဝန်ထမ်းရှာဖွေခြင်း | Foundry တွင် host လုပ်ထားသော **ဖိုင်ရှာဖွေမှု** ဖြင့် vector store ကို ရှာဖွေခြင်း | 8090 |
| `task-recommendation-agent.py` | အခြေအနေ ၂ — လုပ်ငန်းတာဝန် အကြံပြုခြင်း | **GitHub MCP** server (host လုပ်ထားသော MCP ကိရိယာ) | 8095 |
| `azure-learning-agent.py` | အခြေအနေ ၃ — ကုဒ်အကူ (သုတေသန) | **Microsoft Learn MCP** server (host လုပ်ထားသော MCP ကိရိယာ) | 8092 |
| `coding-agent.py` | အခြေအနေ ၃ — ကုဒ်အကူ (ကုဒ်) | Coding model ကို တိုက်ရိုက်အသုံးပြုသည်။ Code Interpreter ကိရိယာ မပါဝင်ပါ | 8093 |
| `learning-recommendation-agent.py` | ပံ့ပိုးကူညီသော agent | Learn MCP + reasoning | 8091 |
| `agent-orchestration.py` | လူများ၊ သင်ယူမှုနှင့် ကုဒ်ရေးသားမှုဆိုင်ရာ မေးခွန်းများကို လမ်းကြောင်းသတ်မှတ်ပေးသည် (GitHub ကို မခေါ်ပါ) | Multi-agent **handoff** စီမံညှိနှိုင်းမှု | 8094 |

handoff ကို စမ်းကြည့်ရန် `python lesson-2-agent-development/agent-orchestration.py` ကို စတင်ပြီး port 8094 ကို ဖွင့်ပါ။ “HTTP-triggered Azure Function အတွက် Python နမူနာတစ်ခု ပြပါ” ဟု မေးပါ။ စာရွက်စာတမ်းအတွက် learning agent ထံ၊ ထို့နောက် ကုဒ်အတိုအတွက် coding agent ထံ လွှဲပေးရန် triage လုပ်သည်ကို စောင့်ကြည့်ပါ။ ထုတ်ပေးထားသောကုဒ်ကို ကိုယ်တိုင်မလုပ်ဆောင်မီ ပြန်လည်စစ်ဆေးပါ။

> **Task Recommendation Agent အကြောင်း မှတ်ချက်.** `task-recommendation-agent.py` တွင်
> `GITHUB_PERSONAL_ACCESS_TOKEN` အတွင်း `.env` (ကို ဖန်တီးရန် လိုအပ်သည်။ ၎င်းကို
> <https://github.com/settings/personal-access-tokens/new>)တွင် ဖန်တီးပါ။ ၎င်းသည် developer တစ်ဦး၏ မကြာသေးမီက
> GitHub commit များနှင့် သင်သတ်မှတ်ထားသော repository ရှိ ဖွင့်ထားဆဲ issue များကို ဖတ်ရှုသည်။ သက်တမ်းတိုပြီး အသေးစိတ်သတ်မှတ်ထားသော
> ဖတ်ရှုရန်သာ ခွင့်ပြုချက်ရှိသည့် token ကို အသုံးပြုပြီး **Contents** နှင့် **Issues** တို့ကို ရည်ရွယ်ထားသော repository များအတွက်သာ အသုံးပြုခွင့်ပေးပါ။
> agent သည် token ကို Foundry မှတစ်ဆင့် GitHub သို့ ပို့ပေးသည်။ ၎င်းကို DevUI ထဲသို့ ကူးမထည့်ပါနှင့်။

ဤ in-process agent များကို Foundry ရှိ ဗားရှင်းထိန်းချုပ်ထားသော ရင်းမြစ်တစ်ခုနှင့် နှိုင်းယှဉ်ကြည့်ရန် [သိမ်းဆည်းထားသော prompt agent နှင့် Microsoft Copilot harness နမူနာများ](./saved-agents/README.md)သို့ ဆက်လက်သွားပါ။ စာရိုက်မည့်အစား အသုံးပြုသူတစ်ဦးက agent နှင့် စကားပြောစေရန် [သင်ခန်းစာ ၁၁: အသံဖြင့် အသုံးပြုသော agent များ](../lesson-11-voice-agents/README.md).

## ရင်းမြစ်များ

- [Foundry Agent Service အကျဉ်းချုပ်](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ရှိ Prompt agent များ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agent များနှင့်အတူ Microsoft Copilot harness ကို အသုံးပြုခြင်း (အစမ်းသုံးနိုင်သော)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ကြေညာချက်နှင့် hosted agent များ၏ ခံနိုင်ရည်ရှိမှု](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ရှိ Microsoft Copilot harness ကို အသုံးပြုထားသော agent များ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot အတွက် declarative agent နှင့် custom engine agent များကို နှိုင်းယှဉ်ခြင်း](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service နှင့် Microsoft Agent Framework ပေါင်းစည်းမှု](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry ရှိ role-based access control](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->