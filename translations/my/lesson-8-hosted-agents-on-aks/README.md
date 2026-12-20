# သင်ခန်းစာ ၈: ကိုယ်ပိုင် AKS Cluster ပေါ်ရှိ Hosted Agent များ (အစမ်းသုံးဗားရှင်း)

တွင် [သင်ခန်းစာ ၄](../lesson-4-agentdeployment/README.md) သင်သည် hosted agent တစ်ခုကို deploy လုပ်ခဲ့ပြီး Microsoft က
Foundry က ၎င်းကို သင့်အတွက် လုပ်ဆောင်ပေးခဲ့သည်။ တွင် [သင်ခန်းစာ ၅](../lesson-5-hosted-agents-production/README.md) သင်
၎င်းကို မည်သို့ထိန်းချုပ်ရမည်ကို လေ့လာခဲ့သည်။ အသင်းအဖွဲ့အများစုအတွက် ဤနေရာတွင် ရပ်လိုက်ခြင်းက သင့်တော်သည်။

အချို့အဖွဲ့အစည်းများတွင် နောက်ထပ်လိုအပ်ချက်တစ်ခု ရှိသည်။ **agent workload များသည် ၎င်းတို့လုပ်ဆောင်နေပြီးသား
Kubernetes နယ်နိမိတ်အတွင်းတွင် လုပ်ဆောင်ရမည်**, ၎င်းတို့၏ ကိုယ်ပိုင် networking၊ မူဝါဒများ၊ စောင့်ကြည့်မှုနှင့်
Foundry ၏ **ကိုယ်ပိုင် AKS cluster ပေါ်ရှိ hosted agent** အင်္ဂါရပ်၊ ၎င်းကိုလည်း
**ကိုယ်ပိုင် AKS ကို ယူဆောင်လာခြင်း (BYO AKS)**, ဤကဲ့သို့သောအခြေအနေအတွက် ဖန်တီးထားသည်။ သင့် agent သည် သင်ပိုင်ဆိုင်သော Azure
Kubernetes Service (AKS) cluster ပေါ်တွင် လုပ်ဆောင်ပြီး **Foundry Agent Service သည်
၎င်းကို deploy လုပ်ခြင်း၊ ဗားရှင်းစီမံခြင်းနှင့် ခေါ်ယူအသုံးပြုခြင်းတို့ ပြုလုပ်သည့်နေရာအဖြစ် ဆက်လက်ရှိနေသည်**.

> **အစမ်းသုံးဗားရှင်း.** ကိုယ်ပိုင် AKS cluster ပေါ်ရှိ hosted agent သည် **အများပြည်သူသုံး အစမ်းသုံးဗားရှင်း**. ဖြစ်သည်။
> [Microsoft Azure အစမ်းသုံးဗားရှင်းများအတွက် ဖြည့်စွက်အသုံးပြုမှု စည်းကမ်းချက်များ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> သက်ဆိုင်သည်၊ အင်္ဂါရပ်များ ပြောင်းလဲနိုင်ပြီး Microsoft ၏ ကိုယ်ပိုင်နမူနာကို *မဟုတ်သေးသော* ထုတ်လုပ်မှုအတွက် အသင့်ဖြစ်သည့်
> ပုံစံငယ်အဖြစ် ဖော်ပြထားသည်။ ထို့အပြင်
> အစမ်းသုံးဗားရှင်းအတွက် ဖွင့်ထားသော subscription နှင့် region လိုအပ်သည်။ AKS node များ၊ model deployment၊ container registry၊ storage နှင့် telemetry တို့အားလုံး
> **Azure ကုန်ကျစရိတ်များ ကျသင့်စေသည်**.

> **ဤ repository တွင် အတည်ပြုထားသည့်အရာများ.** preflight tool၊ နမူနာ agent၊
> manifest နှင့် ဤသင်ခန်းစာရှိ စမ်းသပ်မှုများကို Azure account မလိုဘဲ offline CI စစ်ဆေးမှုများဖြင့် အကျုံးဝင်စစ်ဆေးထားသည်။
> Container image ကို စက်တွင်းတွင် တည်ဆောက်ထားသည်။ `/readiness` HTTP 200 ကို ပြန်ပေးခဲ့ပြီး Docker health
> စစ်ဆေးမှု အောင်မြင်ခဲ့သည်။ GitHub-hosted workflow ကို မလုပ်ဆောင်ရသေးပါ။
> Provisioning၊ deployment နှင့် cluster အတည်ပြုခြင်းအဆင့်များသည် Microsoft Learn နှင့်
> တရားဝင်နမူနာကို လိုက်နာထားသော်လည်း ဤသင်တန်းသည် **၎င်းတို့ကို အစမှအဆုံး လုပ်ဆောင်စမ်းသပ်ထားခြင်း မရှိပါ**: ၎င်းတို့အတွက် အစမ်းသုံးဗားရှင်းဖွင့်ထားသော
> subscription နှင့် ကုန်ကျစရိတ်ကျသင့်သော AKS node များ လိုအပ်သည်။ အထူးသဖြင့် `gpt-5.1` ဖြင့် deployment ပြုလုပ်ခြင်းသည်
> `FoundryChatClient` ဤသင်တန်း၏ ရွေးချယ်မှုဖြစ်ပြီး တရားဝင်နမူနာတွင် `gpt-oss-120b`ကို အသုံးပြုသည်။
> [အင်္ဂါရပ်ရရှိနိုင်မှုဆိုင်ရာ ဆောင်းပါး](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> အင်္ဂါရပ်တစ်ခုကို အခြေခံ၍ စီစဉ်မလုပ်ဆောင်မီ လက်ရှိအခြေအနေကို စစ်ဆေးပါ။

## သင်ယူမှုရည်မှန်းချက်များ

ဤသင်ခန်းစာအဆုံးတွင် သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည်ဖြစ်သည်။

- agent တစ်ခုကို မိမိ၏ **ကိုယ်ပိုင် AKS cluster** ပေါ်တွင် host လုပ်မလား၊ Foundry စီမံသော hosting ကို အသုံးပြုမလား ဆုံးဖြတ်နိုင်မည်။
- ရှင်းပြနိုင်မည် **မည်သူက ဘာကို လုပ်ဆောင်ရသည်** (Foundry၊ သင်နှင့် Azure တို့အကြား) နှင့် မည်သည့် **identity များ** ပါဝင်နေသည်ကို သိနိုင်မည်။
- အစမ်းသုံးဗားရှင်း၏ **ကန့်သတ်ချက်များ** တည်ဆောက်မှုမစမီ သင့်ဒီဇိုင်းအပေါ် သက်ရောက်မှုရှိသောအရာများကို စာရင်းပြုစုနိုင်မည်။
- **AKS cluster တစ်ခုကို** လုပ်ဆောင်အသုံးပြုနိုင်သော preflight tool ဖြင့် မှတ်တမ်းတင်ထားသည့် လိုအပ်ချက်များနှင့် ကိုက်ညီမှု စစ်ဆေးနိုင်မည်။
- Foundry project ကို cluster နှင့် ချိတ်ဆက်ပြီး `azure.yaml` တစ်ခုကို deploy လုပ်သည့် **container**
  hosted agent တစ်ခုကို ချိတ်ဆက်ပေးသည့် ဖိုင်ကို ဖတ်ရှုနိုင်မည်။
- agent ကို deploy လုပ်ခြင်း၊ ခေါ်ယူအသုံးပြုခြင်းနှင့် စောင့်ကြည့်ခြင်းတို့ကို ပြုလုပ်နိုင်ပြီး ကိုယ်တိုင် စောင့်ကြည့်ရမည့်အပိုင်းများကို သိရှိနိုင်မည်။

---

## ကြိုတင်လိုအပ်ချက်များ

1. ပြီးဆုံးထားသော [သင်ခန်းစာ ၄](../lesson-4-agentdeployment/README.md) (တွင် hosted agent ဆိုသည်မှာ ဘာလဲဆိုတာ သင်သိထားသည်)
   ထို့အပြင် ဖတ်ရှုထားသည် [သင်ခန်းစာ ၅](../lesson-5-hosted-agents-production/README.md).
2. Azure subscription နှင့် region တစ်ခု **BYO AKS အစမ်းသုံးဗားရှင်းအတွက် ဖွင့်ထားရမည်**. Foundry ကို ဖန်တီးခွင့်ပေးရန်
   ပံ့ပိုးပေးသော identity များနှင့် role assignment များ၊ သင့် account တွင် အောက်ပါတို့ လိုအပ်သည်။ **Owner**, သို့မဟုတ်
   **Contributor** အပြင် **Role Based Access Control Administrator**, ကို subscription အဆင့်တွင် ပေးထားရမည်။
   စီမံခန့်ခွဲသူတစ်ဦးက ၎င်းတို့ကို ကြိုတင်ဖန်တီးပေးနိုင်သည်။ ကြည့်ရန်
   [အရင်းအမြစ်များကို ကိုယ်တိုင် ကြိုတင်ပြင်ဆင်ခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. အတွက် quota `gpt-5.1` Global Standard deployment နှင့် AKS agent node pool အတွက်။
4. စက်တွင်းသုံး ကိရိယာများ- Azure CLI၊ **Azure Developer CLI (`azd`) 1.27.1 သို့မဟုတ် နောက်ပိုင်း**, Python 3.13၊
   `kubectl` နှင့် Azure `kubelogin`.
5. အစမ်းသုံးဗားရှင်းတွင် အသုံးပြုသော extension များ-

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ဤသင်ခန်းစာ၏ offline အပိုင်းများအတွက် (preflight tool နှင့် စမ်းသပ်မှုများ) သင်လိုအပ်သည်မှာ သင်တန်း၏
repository root မှ dependencies များသာ ဖြစ်သည် (`python -m pip install -r requirements.txt`).

---

## ၁။ Agent များကို ကိုယ်ပိုင် AKS cluster ပေါ်တွင် ဘာကြောင့် host လုပ်သနည်း။

၎င်းကို ရွေးချယ်မှုတစ်ခုအဖြစ် စဉ်းစားပါ **compute ကို မည်သည့်နေရာတွင် ထားရှိမည်ဆိုတာ**. Agent code၊ Responses protocol နှင့်
agent ကို ခေါ်ယူအသုံးပြုပုံတို့သည် မပြောင်းလဲပါ။ အောက်ခံစက်များကို မည်သူပိုင်ဆိုင်သနည်းဆိုတာသာ ပြောင်းလဲသည်။

| ရွေးချယ်ရန်... | အခြေအနေ |
|---|---|
| **Foundry စီမံသော hosting** (သင်ခန်းစာ ၄ နှင့် ၅) | လုပ်ငန်းလည်ပတ်မှုဆိုင်ရာ အလုပ်အနည်းဆုံး ဖြစ်စေလိုသည်။ Microsoft က hosting အခြေခံအဆောက်အအုံကို လုပ်ဆောင်ပေးသည်။ ၎င်းသည် ပုံမှန်ရွေးချယ်မှုဖြစ်ပြီး အင်္ဂါရပ်အများဆုံး ပါဝင်သည်။ |
| **ကိုယ်ပိုင် AKS cluster** (ဤသင်ခန်းစာ) | မူဝါဒအရ workload များကို သင့် Kubernetes နယ်နိမိတ်အတွင်း လုပ်ဆောင်ရမည်၊ သင့်တွင် AKS governance၊ networking၊ monitoring နှင့် capacity စီမံမှု အလေ့အကျင့်များ ရှိပြီးသားဖြစ်ရမည်၊ သို့မဟုတ် agent compute အတွက် သုံးစွဲသူစီမံသော networking၊ identity၊ storage နှင့် registry လိုအပ်သည်။ |

တာဝန်ယူမှုကို **ခွဲဝေထားသည်**:

| Microsoft က စီမံသည် | သင်က စီမံသည် |
|---|---|
| Foundry Agent Service နှင့် ၎င်း၏ API များ | AKS cluster၊ node pool များ၊ Kubernetes ဗားရှင်းများနှင့် node image များ |
| သင့် cluster တွင် ထည့်သွင်းထားသော Foundry အစိတ်အပိုင်းများကို deploy လုပ်ခြင်းနှင့် update လုပ်ခြင်း | Virtual network၊ DNS၊ route၊ firewall နှင့် private endpoint များ |
| Agent orchestration နှင့် အထောက်အထားစိစစ်ထားသော invocation routing | Managed identity၊ role assignment၊ storage နှင့် Azure Container Registry |
| Foundry service ၏ ကျန်းမာရေးအခြေအနေ | Agent code၊ container image၊ cluster capacity နှင့် သင့်ကိုယ်ပိုင် monitoring |

> **အဓိကအချက်:** BYO AKS သည် **လုပ်ငန်းလည်ပတ်မှု** ကို သင့်ထံ လွှဲပေးသည်။ သင့်အသင်းတွင် node
> image များကို patch လုပ်ပြီး node pool အရွယ်အစား သတ်မှတ်လိုသူ မရှိပါက Foundry စီမံသော hosting ကို ဆက်သုံးပါ။

---

## ၂။ ၎င်းအလုပ်လုပ်ပုံ

Foundry သည် **ဝန်ဆောင်မှုသို့ ဝင်ရောက်ရာနေရာ**. အဖြစ် ဆက်လက်ရှိနေသည်။ Agent သည် သင့် cluster အတွင်းရှိ
သီးသန့် sandbox ပြုလုပ်ထားသော node pool တစ်ခုတွင် Kubernetes workload အဖြစ် လုပ်ဆောင်သည်။ Foundry ထည့်သွင်းထားသော အစိတ်အပိုင်းများ (AKS extension)
သည် agent deployment များကို Kubernetes resource များအဖြစ် ပြောင်းလဲပြီး ၎င်းတို့ထံ တောင်းဆိုမှုများကို လမ်းကြောင်းပို့ပေးသည်။

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Identity ငါးခုသည် တာဝန်များကို သီးခြားခွဲထားသည်။ ဘယ်ဟာက ဘာလဲဆိုတာ သိခြင်းဖြင့်
ပြဿနာရှာဖွေစစ်ဆေးရာတွင် အချိန်များစွာ သက်သာစေသည်။

| Identity | ရည်ရွယ်ချက် |
|---|---|
| **သင် (လုပ်ဆောင်သူ)** | Hosting configuration ကို ဖန်တီးပြီး agent များကို deploy လုပ်သည်။ လုပ်ဆောင်နေသော agent က အသုံးမပြုပါ။ |
| **Hosting managed identity** | Foundry က ၎င်းကို အသုံးပြု၍ သင့် cluster ထဲရှိ Foundry အစိတ်အပိုင်းများကို ထည့်သွင်းစီမံသည်။ |
| **Workload managed identity** | Agent workload များက session snapshot storage သို့ ဝင်ရောက်ရန် အသုံးပြုသည်။ |
| **AKS kubelet identity** | Agent image ကို Azure Container Registry မှ ဆွဲယူချိန်တွင် node ကို အထောက်အထားစိစစ်ပေးသည်။ Agent container သည် ၎င်း၏ကိုယ်ပိုင် image ကို ဆွဲယူခြင်းမပြုပါ။ |
| **Agent instance identity** | Deploy လုပ်ထားသော agent ကိုယ်တိုင်၏ identity ဖြစ်သည်။ ၎င်းသည် သင့် **model**. |

Agent session များကို ဆိုင်းငံ့ခြင်းနှင့် ပြန်လည်စတင်ခြင်းတို့ ပြုလုပ်ရာတွင် session တစ်ခုစီ၏ home directory ကို သိမ်းဆည်းထားခြင်းဖြင့်
storage account **သို့ လုပ်ဆောင်သည်။ ၎င်းကို သင်ပိုင်ဆိုင်သည်**. Microsoft က ၎င်း၏အကြောင်းအရာများကို စီမံပြီး ၎င်းတို့ကို ပြောင်းလဲခြင်း သို့မဟုတ် ဖျက်ခြင်း ပြုလုပ်နိုင်သည်
ကြိုတင်အသိပေးခြင်းမရှိဘဲ။ ၎င်းကို သင့်ကိုယ်ပိုင်ဒေတာထားရှိရာနေရာအဖြစ်မဟုတ်ဘဲ platform state အဖြစ် သဘောထားပါ။

အပြည့်အစုံကို ဖတ်ရှုရန် [ဗိသုကာဆိုင်ရာ ဆောင်းပါး](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
network လမ်းကြောင်းများ၊ အတွင်းပိုင်း TLS နှင့် certificate ကိုင်တွယ်မှုများအကြောင်း။

---

## ၃။ မတည်ဆောက်မီ ကန့်သတ်ချက်များကို စစ်ဆေးပါ

Hosted agent အင်္ဂါရပ်များစွာသည် hosting ရွေးချယ်မှုနှစ်မျိုးစလုံးတွင် အလားတူလုပ်ဆောင်သော်လည်း အားလုံးတော့ မဟုတ်ပါ။
ဤကွာခြားချက်များကို ထည့်သွင်းစဉ်းစား၍ စီစဉ်ပါ (အခြေအနေသည် ၂၀၂၆ ဒီဇင်ဘာ အစမ်းသုံးဗားရှင်းအရဖြစ်သည်။ အမြဲတမ်း ပြန်လည်စစ်ဆေးပါ
[အင်္ဂါရပ်ရရှိနိုင်မှုဆိုင်ရာ ဆောင်းပါး](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**အစမ်းသုံးဗားရှင်းတွင် မပံ့ပိုးပါ:**

- **Source code မှ deploy လုပ်ခြင်း.** သင်ခန်းစာ ၄ ၏ `azure.yaml` သည် `codeConfiguration`ကို အသုံးပြုသည်။ AKS တွင် သင်
  ကိုယ်တိုင် ပံ့ပိုးပေးရမည်မှာ **container image** ဖြစ်ပြီး ထို့ကြောင့် ဤသင်ခန်းစာတွင် ကိုယ်ပိုင်
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot နှင့် Teams သို့ တိုက်ရိုက် publish လုပ်ခြင်း။
- Session compute command များနှင့် ဖော်ထုတ်ထားသော session port များ။
- Egress အတွက် Azure Policy governance၊ startup memory snapshot နှင့် private skill catalog။
- အဆိုပါ **Microsoft Copilot harness**. သည် prompt agent များအတွက် runtime ဖြစ်သည် (ကြည့်ရန်
  [သင်ခန်းစာ ၅](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ထို့ကြောင့် ဤနေရာတွင် သက်ဆိုင်ခြင်းမရှိပါ။

**ကွာခြားချက်များဖြင့် ရရှိနိုင်သည်:**

- တစ်ပြိုင်နက်တည်းရှိ session အရေအတွက်သည် **သင့် node pool ၏ capacity**, အပေါ် မူတည်ပြီး platform ကန့်သတ်ချက်တစ်ခုအဖြစ် သတ်မှတ်ထားခြင်းမရှိပါ။
- Secret ဖြင့်ပံ့ပိုးသော header များမှလွဲ၍ network egress policy ကို အသုံးပြုနိုင်သည်။
- Terraform သည် **သီးခြား** Terraform အဖြစ် အလုပ်လုပ်သော်လည်း `azd`.
- Third-party registry များ (JFrog၊ Harbor) တို့သည် သင်
  node များတွင် ထည့်သွင်းသည့် Kubernetes credential provider မှတစ်ဆင့် အလုပ်လုပ်သည်။

**သိရှိထားသော ပြဿနာ:** Japan West၊ Poland Central၊ Switzerland West၊ UK West နှင့် West Central US တို့တွင်
Foundry မှ သင့် cluster သို့ ပို့သော traffic သည် **အများသုံး** network ကို အသုံးပြုသည်။ စိတ်ကြိုက် virtual
network သုံးထားသော်လည်း ထိုသို့ဖြစ်သည်။

---

## ၄။ အဆင့် ၁- သင့် cluster ကို စစ်ဆေးပါ

အနည်းငယ်သာ လိုအပ်ချက်မပြည့်မီသော cluster သည် နောက်ကျပြီး ဖြည်းဖြည်းချင်းပျက်ကွက်သည်။ အစမ်းသုံးဗားရှင်းတွင် သတ်မှတ်ထားသော ဆက်တင်များ လိုအပ်သောကြောင့်
၎င်းတို့ကို ဦးစွာစစ်ဆေးပါ။ ဤသင်ခန်းစာတွင် [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ပါဝင်ပြီး ၎င်းသည်
၏ ရလဒ်ကို ဖတ်ရှုပြီး `az aks show` မှတ်တမ်းတင်ထားသော လိုအပ်ချက်တစ်ခုစီကို အောက်ပါအတိုင်း ဖော်ပြပေးသည့် tool အသေးစားဖြစ်သည်။ **အောင်မြင်သည်**, **မအောင်မြင်ပါ**
သို့မဟုတ် **သတိပေးချက်**.

| ကဏ္ဍ | လိုအပ်ချက် |
|---|---|
| Cluster | AKS **Standard** (Automatic မဟုတ်ရ)၊ Kubernetes **1.31 သို့မဟုတ် နောက်ပိုင်း**, managed identity (service principal မဟုတ်ရ) |
| Networking | **Azure CNI Overlay** သို့မဟုတ် **Azure CNI Pod Subnet**, ဖြစ်ပြီး **network policy** ဖွင့်ထားရမည် (kubenet နှင့် Azure CNI Node Subnet တို့ အလုပ်မလုပ်ပါ) |
| Identity | **OIDC issuer** နှင့် **Workload Identity** ဖွင့်ထားရမည် |
| Agent pool | သီးသန့် **User** pool တစ်ခုဖြစ်ပြီး **Azure Linux** ပေါ်တွင် **`KataVmIsolation`**, အနည်းဆုံး node တစ်ခု၊ node image `AKSAzureLinux-V3katagen2-202608.14.0` သို့မဟုတ် နောက်ပိုင်းအဆင့်နှင့် label `agents.ai.azure.com/sandbox-node=true` |
| အခြေအနေ | Cluster **နှင့်** agent pool နှစ်ခုစလုံးက အောက်ပါအခြေအနေကို ပြရမည် `Succeeded` |
| Region | Cluster သည် **Foundry account နှင့် တူညီသော region** အတွင်း၊ တူညီသော subscription တွင် ရှိရမည် |

သင့် cluster ကို အသုံးပြုပြီး လုပ်ဆောင်ပါ (ဖတ်ရန်သာဖြစ်ပြီး၊ ၎င်းသည် `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

ကိုသာ ခေါ်ဆိုသည်။ သို့မဟုတ် Azure ကို လုံးဝမဝင်ရောက်ဘဲ သိမ်းထားသော output ပေါ်တွင် လုပ်ဆောင်ပါ။

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

အမှားအနည်းငယ်ရှိသော cluster တစ်ခု၏ ပုံစံမှာ ဤသို့ဖြစ်သည် (ဤသည်မှာ ဖန်တီးထားသော ဥပမာတစ်ခုဖြစ်သည်):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

ထွက်ကုဒ်သည် `0` မည်သည့်အရာမျှ မအောင်မြင်ပါက `1` လိုအပ်ချက်တစ်ခုခု မအောင်မြင်ပါက `2` နှင့် cluster ကို
ဖတ်မရပါက အသုံးပြုသော ကုဒ်များဖြစ်သည်။ ထို့ကြောင့် pipeline တစ်ခုတွင် အသုံးပြုနိုင်သည်။ Subscription သို့မဟုတ် resource ID များကို မည်သည့်အခါမျှ မဖော်ပြပါ။

> **အောင်မြင်သောရလဒ်သည် လိုအပ်သော်လည်း လုံလောက်မှုမရှိပါ.** ဤ tool သည် networking နှင့်
> firewall စည်းမျဉ်းများ၊ ခွင့်ပြုချက်များ၊ quota သို့မဟုတ် အစမ်းသုံးဗားရှင်း ဖွင့်ထားမှုကို မစစ်ဆေးပါ။

ကိုက်ညီသော cluster မရှိပါသလား။ တရားဝင်နမူနာ repository တွင်
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ပါဝင်သော `provision_aks` တစ်ခုဖန်တီးပေးသည့် script (Azure CNI Overlay၊ OIDC၊ Workload Identity
နှင့် Kata sandbox pool)ပါဝင်သည်။ ၎င်းကို `-Apply` မပါဘဲ တစ်ကြိမ်လုပ်ဆောင်၍ အစီအစဉ်ကို ဦးစွာစစ်ဆေးပြီးနောက်
ရလာဒ်ပေါ်တွင် preflight ကို လုပ်ဆောင်ပါ။

---

## ၅။ အဆင့် ၂- Networking နှင့် ခွင့်ပြုချက်များကို စီစဉ်ပါ

Foundry သည် သင့် cluster သို့ ရောက်ရှိနိုင်ရမည်ဖြစ်ပြီး သင့် agent များသည် ၎င်းတို့၏ မှီခိုရာများထံ ရောက်ရှိနိုင်ရမည်။ အောက်ပါတို့ကို လုပ်ဆောင်ပါ
[network နှင့် firewall စည်းမျဉ်းများ](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**သင်** provision မလုပ်မီ။ အရေးအကြီးဆုံးဖြစ်လေ့ရှိသောအချက်များမှာ-

- **အဝင်.** Foundry သည် `foundry-router` cluster ရှိ service သို့ ဆက်သွယ်သည်။ Private
  networking ကို အသုံးပြုပါက Foundry delegated subnet မှ TCP 443 ကို ခွင့်ပြုပါ (အနည်းဆုံး `/27` ထို့ထက်ကြီးသော subnet
  ထံသို့ delegate လုပ်ထားသော `Microsoft.App/environments`) ၎င်း၏ internal load balancer ဆီသို့။ သင့် Foundry
  account သည် private virtual network injection ကို အသုံးမပြုပါက (အောက်တွင်ဖော်ပြထားသော သိရှိထားသည့် ပြဿနာရှိသော region များတွင်),
  Foundry သည် **အများသုံး** load balancer ကို အသုံးပြုမည်ဖြစ်သည်။ ထို့ကြောင့် ၎င်း၏ IP သို့ TCP 443 ကို
  `AzureMachineLearning` service tag (`AzureCloud` မှတစ်ဆင့် East US 2 နှင့် Sweden Central တွင် ခွင့်ပြုပါ)၊ ထို့အပြင်
  ရှေ့တွင် TLS ကို အဆုံးသတ်စေသော proxy သို့မဟုတ် web application firewall ကို မထားပါနှင့်။
- **အထွက်.** AKS extension၊ Microsoft Container Registry၊ Microsoft Entra ID၊
  သင့် registry၊ session snapshot storage၊ telemetry နှင့် Foundry endpoint များသို့ ခွင့်ပြုပါ။ အောက်ပါတို့တွင်
  TLS စစ်ဆေးမှု မပြုလုပ်ပါနှင့်- AKS control plane၊ Microsoft Container Registry သို့မဟုတ် Entra sign-in။
- **ဤ endpoint များကို ပိတ်ဆို့ခြင်းကြောင့် provisioning သို့မဟုတ် extension update များ အချိန်ကုန်လွန်ပြီး မအောင်မြင်နိုင်သည်**, ထို့ကြောင့်
  ရပ်တန့်နေသော `azd provision` သည် မကြာခဏ firewall ပြဿနာဖြစ်တတ်သည်။

---

## ၆။ အဆင့် ၃- Agent နှင့် manifest ကို ဖတ်ရှုပါ

နမူနာကို ရည်ရွယ်ချက်ရှိရှိ အသေးစားပြုလုပ်ထားသည်၊ သို့မှသာ **hosting** ကို သင်ခန်းစာအဖြစ် သင်ကြားနိုင်ပြီး agent အကြောင်း မဟုတ်ပါ။

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** သည် ပုံမှန် Microsoft Agent Framework agent တစ်ခုဖြစ်ပြီး
`ResponsesHostServer`ဖြင့် ဝန်ဆောင်မှုပေးသည်။ သင်ခန်းစာ ၄ နှင့် တိတိကျကျတူသည်။ ထပ်ထည့်ထားသည်မှာ tool တစ်ခုသာဖြစ်သော
`describe_runtime`ဖြစ်ပြီး ၎င်းသည် (host name၊ Python ဗားရှင်း
နှင့် Kubernetes service variable များ ရှိ၊ မရှိကို ဖြေကြားသည့် process အကြောင်း အချက်အလက်များကို ဖော်ပြသည်)ဖြစ်သည်။ ညွှန်ကြားချက်များက model ကို အစီရင်ခံရန် ပြောထားသည်
ကိရိယာက ပြန်ပေးသည့်အရာကိုသာ အခြေခံပြီး agent သည် ဘယ်တော့မှ *ဆိုကြွားခြင်း* အထောက်အထားမရှိဘဲ AKS တွင် အလုပ်လုပ်သည်ဟု မဆိုပါ။

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** image ကို build လုပ်သည်။ Hosted-agent image သည် နားထောင်ရမည့်
port **8088** တွင် အဖြေပြန်ရမည်ဖြစ်ပြီး `/readiness`Lesson 4 ကဲ့သို့ ဖြစ်ရမည်။

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** သည် BYO AKS ပါဝင်လာသည့်နေရာဖြစ်သည်။ အရေးကြီးသော အပိုင်းသုံးခုမှာ-

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` က `azd` Foundry project ကို မည်သည့် cluster နှင့် ချိတ်ဆက်ရမည်ကို ပြောပြသည်။
  ၎င်းမပါလျှင် `azd` ထိုချိတ်ဆက်မှုကို ဖန်တီးပေးမည်မဟုတ်ပါ။ (Foundry resource ကို
  Azure portal တွင် ဖန်တီးပြီး **Connected AKS cluster**, ကို ရွေးချယ်ပါက portal က ချိတ်ဆက်မှုကို ပြုလုပ်ပေးသဖြင့်
  ဤ block ကို ဖယ်ရှားပါ။)
- `docker` ဖြင့် `remoteBuild: true` သည် **container**. မရှိပါ `codeConfiguration`,
  အကြောင်းမှာ AKS တွင် source ကို deploy လုပ်ခြင်းကို မပံ့ပိုးသောကြောင့်ဖြစ်သည်။
- Model deployment သည် `gpt-5.1`ဖြစ်ပြီး သင်ခန်းစာတွင် အသုံးပြုသည့် စံနည်းလမ်းဖြစ်သည်။ တရားဝင် Microsoft sample တွင်
  `gpt-oss-120b` ကို အသုံးပြုပြီး client library များကိုလည်း ပြောင်းသုံးထားသည်။ ဤ sample တွင်မူ အခြားသင်ခန်းစာများကဲ့သို့
  `FoundryChatClient` ကိုပင် ဆက်လက်အသုံးပြုထားသည်။

> **မှတ်ချက်.** Foundry account နှင့် AKS cluster တို့သည် **တူညီသော region** နှင့် တူညီသော
> subscription ထဲတွင် ရှိရမည်။ သတ်မှတ်ပါ `AZURE_LOCATION` ကို cluster ၏ region သို့။

---

## 7. အဆင့် 4: Provision လုပ်ပြီး deploy လုပ်ရန်

အောက်ပါတို့ကို `lesson-8-hosted-agents-on-aks`မှ လုပ်ဆောင်ပါ။ ဤအရာများသည် ကုန်ကျစရိတ်ရှိသော resource များကို ဖန်တီးသည်။ အစားထိုးပါ
နေရာလွတ်များကို သင့်ကိုယ်ပိုင်တန်ဖိုးများဖြင့်၊ ထို့အပြင် **၎င်းတို့ကို commit လုပ်ခြင်းကို ဘယ်တော့မှ မလုပ်ပါနှင့်**; `azd` environment တန်ဖိုးများကို
git က လျစ်လျူရှုထားသော `.azure/` ဖိုင်တွဲထဲတွင် သိမ်းဆည်းသည်။

**1. လုပ်ဆောင်မည့် shell ထဲတွင် preview ကို ဖွင့်ပါ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Environment တစ်ခုဖန်တီးပြီး ၎င်းကို သင့် cluster သို့ ချိတ်ဆက်ပါ:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry ကို provision လုပ်ပါ (account၊ project၊ model နှင့် AKS ချိတ်ဆက်မှု)တို့ကို ဖန်တီးပြီးနောက် agent ကို deploy လုပ်ပါ:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON တွင် `instance_identity.principal_id`ပါလာသည်အထိ ဆက်လုပ်ပါ။ ၎င်းသည် **agent instance
identity** ဖြစ်ပြီး အဆင့် 2 မှ ရရှိထားခြင်းဖြစ်သည်။

**4. Agent ကို model အသုံးပြုခွင့်ပေးပါ.** Extension သည် သင့်အစား ဤ role ကို သတ်မှတ်မပေးပါ။ အသုံးပြုပါ
သော **agent instance** principal ကို (hosting သို့မဟုတ် workload identity မဟုတ်ပါ)၊ ထို့နောက် ၎င်းကို model deployment ကို လက်ခံထားသော
Foundry account အတွက် သတ်မှတ်ပါ-

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. အဆင်သင့်ဖြစ်မှုကို စစ်ဆေးပြီး agent နှင့် စကားပြောပါ:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ဒုတိယအဖြေတွင် `ORCHID`ပါဝင်သင့်သည်။ ၎င်းက Foundry session သည်
conversation ကို ဆက်လက်ထိန်းထားကြောင်း ပြသသည်။ `azd ai agent doctor` သည် model ခေါ်ဆိုမှုများကို စမ်းသပ်ခြင်းမရှိသောကြောင့် invoke သည် အမှန်တကယ် စမ်းသပ်မှုဖြစ်သည်။
Role သတ်မှတ်မှုများ အကျိုးသက်ရောက်ရန် မိနစ်အနည်းငယ် ကြာနိုင်သည်။ ပထမအကြိမ်ခေါ်ဆိုမှုတွင်
ခွင့်ပြုချက်ဆိုင်ရာ အမှားတစ်ခု ဖြစ်ပါက ခဏစောင့်ပြီး ထပ်မံကြိုးစားပါ။

---

## 8. အဆင့် 5: စစ်ဆေးအတည်ပြုပြီး လည်ပတ်ရန်

အသုံးပြုပါ **ဖတ်ရှုရန်သာဖြစ်သော** command များကို အသုံးပြုပြီး Foundry က သင့် agent ကို မည်သို့ စီစဉ်ထားသည်ကို ကြည့်ပါ။ ဤ
resource များကို Foundry က စီမံခန့်ခွဲသောကြောင့် ကြည့်ရှုရုံသာလုပ်ပြီး မပြောင်းလဲပါနှင့်။

Kubernetes ကိရိယာ သုံးခုလုံး (`az aks get-credentials`, `kubelogin` နှင့် `kubectl`) အားလုံးသည် အောက်ပါတို့ကို အသုံးပြုရမည်
တူညီသော **kubeconfig ဖိုင်ကို**. ဤသင်ခန်းစာတွင် command များက အခြား cluster context များကို မပြောင်းလဲနိုင်စေရန် သီးသန့်ဖိုင်တစ်ခုကို အသုံးပြုပြီး
ကို သတ်မှတ်ထားသည် `KUBECONFIG` သို့မှသာ ကိရိယာတိုင်းက ၎င်းကို ရှာတွေ့နိုင်သည်။ Environment variable
သည် လက်ရှိ shell တစ်ခုတည်းအတွက်သာ အကျုံးဝင်သောကြောင့် ဤ command အားလုံးကို တစ်ကြိမ်တည်းသော session တစ်ခုအတွင်း လုပ်ဆောင်ပါ။

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

Namespace စာရင်းထဲတွင် `foundry-system` နှင့် သင့် project ၏ namespace ကို ရှာပါ။
`foundry-router` service တွင် load balancer IP ရှိရမည် (မဟုတ်ဘဲ `<pending>`) ၎င်း၏ pod သည်
ဖြစ်နေရမည် `Ready`။ `.azure/` ဖိုင်တွဲသည် git က လျစ်လျူရှုထားသဖြင့် kubeconfig သည် commit ထဲသို့ ဘယ်တော့မှ မပါဝင်ပါ။

ဖြင့် ပြထားသော session ID ကို အသုံးပြုပြီး Foundry မှတစ်ဆင့် agent ၏ ကိုယ်ပိုင် log များကို ဖတ်ပါ `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS တွင် observability အလွှာနှစ်ခုရှိသည်။ Foundry သည် **service ဘက်မှ invocation trace များကို** သင့် project နှင့် ချိတ်ဆက်ထားသော
Application Insights resource သို့ မှတ်တမ်းတင်သည်။ **သင်သည်** node၊
Kubernetes၊ network၊ registry နှင့် storage တို့၏ ကျန်းမာရေးအခြေအနေ၊ ထို့အပြင် သင်အသုံးပြုသည့် OpenTelemetry collector များအတွက် တာဝန်ရှိသည်။

**ပြဿနာဖြေရှင်းခြင်း**

| လက္ခဏာ | စစ်ဆေးရန် |
|---|---|
| `azd provision` သို့မဟုတ် extension တပ်ဆင်မှု အချိန်ကုန်ဆုံးသွားသည် | AKS extension နှင့် Microsoft Container Registry endpoint များအတွက် outbound rule များ |
| `azd provision` ခွင့်ပြုချက်ဆိုင်ရာ အမှားဖြင့် မအောင်မြင်သည် | Owner သို့မဟုတ် Contributor နှင့်အတူ Role Based Access Control Administrator လိုအပ်သည်။ မရှိပါက စီမံခန့်ခွဲသူတစ်ဦးကို [resource များကို ကိုယ်တိုင်ပြင်ဆင်ပေးရန်](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke လုပ်ရာတွင် model ခွင့်ပြုချက်ဆိုင်ရာ အမှားဖြစ်သည် | role ကို **agent instance** principal တွင် သတ်မှတ်ထားပြီး **model ကို လက်ခံထားသော account အတွက် scope သတ်မှတ်ထားသည်**; အကျိုးသက်ရောက်ရန် စောင့်ပါ |
| မရှိသေးပါ `instance_identity.principal_id` ဖြစ်သည် | Deployment မပြီးသေးပါ။ စောင့်ပြီးနောက် ထပ်မံလုပ်ဆောင်ပါ `azd ai agent show --output json` နှင့် `azd ai agent doctor` |
| Foundry သည် cluster သို့ မရောက်နိုင်ပါ | `foundry-router` တွင် load balancer IP ရှိကြောင်း၊ inbound rule က ၎င်းနှင့် ကိုက်ညီကြောင်း၊ region သည် သိရှိထားသော ပြဿနာစာရင်းတွင် မပါကြောင်း စစ်ဆေးပါ |
| AKS setting ကို `azd` | က အသိအမှတ်မပြုပါ `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` သင်သည် **ကို** ထို shell တွင် သတ်မှတ်ထားပြီး သင့် `microsoft.foundry` extension က BYO AKS ကို ပံ့ပိုးကြောင်း စစ်ဆေးပါ (တရားဝင် sample တွင် စံ bundle တွင် preview စွမ်းဆောင်ရည်တစ်ခု ပါဝင်မလာသေးနိုင်ကြောင်း မှတ်ချက်ပြုထားသည်) |
| `kubectl` သည် cluster မှားယွင်းစွာ ပြနေသည် သို့မဟုတ် sign in လုပ်ရန် တောင်းဆိုသည် | `KUBECONFIG` သင်ခန်းစာ၏ ဖိုင်ကို ညွှန်ပြထားကြောင်း စစ်ဆေးပါ **ဤ shell အတွင်း**. လုပ်ဆောင်ပါ `kubectl config current-context`ပြီးနောက် လုပ်ဆောင်ပါ `kubelogin convert-kubeconfig -l azurecli` ထပ်မံ |

ပိုမိုအသေးစိတ်စစ်ဆေးရန် တရားဝင်
[ပြဿနာဖြေရှင်းခြင်းလမ်းညွှန်](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
ကို ကြည့်ပါ။

Pull request အကဲဖြတ်ရေး gate များ၊ smoke test များနှင့် agent ဗားရှင်းများကို အဆင့်ဆင့်မြှင့်တင်ခြင်းအတွက် ကြည့်ပါ
[သင်ခန်းစာ 13: Agent များအတွက် CI/CD](../lesson-13-agent-cicd/README.md).

Pull request အကဲဖြတ်ရေး gate များ၊ smoke test များနှင့် agent ဗားရှင်းများကို အဆင့်ဆင့်မြှင့်တင်ခြင်းအတွက် ကြည့်ပါ
[သင်ခန်းစာ 13: Agent များအတွက် CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. ရှင်းလင်းဖယ်ရှားခြင်း

AKS node များ၊ registry၊ storage နှင့် model deployment တို့ကို ဖျက်မချင်း ကုန်ကျစရိတ် ဆက်လက်ဖြစ်ပေါ်နေမည်ဖြစ်သောကြောင့်
သင်ပြီးဆုံးသည့်အခါ သင့်အဖွဲ့အစည်း၏ အတည်ပြုထားသော လုပ်ငန်းစဉ်အတိုင်း၊ ဥပမာ အောက်ပါတို့ကို ကိုင်ဆောင်ထားသည့်
resource group ကို ဖျက်ခြင်းဖြင့် ရှင်းလင်းပါ-

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ဤသင်ခန်းစာအတွက် သင်ဖန်တီးထားပါက AKS cluster ကို သီးခြားဖျက်ပါ၊ ထို့အပြင် ဒေသတွင်းရှိ
kubeconfig ကိုလည်း ဖယ်ရှား၍ cluster အထောက်အထားများ ကျန်မနေစေပါနှင့်။ သင်ပိုင်ဆိုင်ခြင်းမရှိသော resource များကို မဖျက်ပါနှင့်။

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## အော့ဖ်လိုင်း အစိတ်အပိုင်းများကို စမ်းသပ်ရန်

repository ၏ root မှ-

```bash
python -m unittest -v tests.test_aks_hosting
```

စမ်းသပ်မှုများသည် ကြိုတင်စစ်ဆေးရမည့် လိုအပ်ချက်တိုင်းကို စစ်ဆေးပြီး (တစ်ခုချင်းစီ အောင်မြင်မှုမရှိနိုင်ကြောင်းကိုလည်း စစ်ဆေးသည်)၊ Azure CLI နှင့်
ARM REST property အမည်များ၊ report တွင် resource ID များကို ဘယ်တော့မှ မပြသကြောင်း၊ manifest ၏ မပြောင်းလဲရမည့် သတ်မှတ်ချက်များကို စစ်ဆေးသည်
(AKS ကို ချိတ်ဆက်ခြင်း၊ container တစ်ခု deploy လုပ်ခြင်း၊ `codeConfiguration`)မလုပ်ခြင်း၊ ထို့အပြင် agent စတင်ပြီး အဖြေပြန်ကြောင်းကိုလည်း စစ်ဆေးသည်
`/readiness` in-process အတွင်း။ CI သည် `azd ai agent doctor --local-only` ကိုလည်း manifest တွင် စမ်းသပ်လုပ်ဆောင်သည်။

---

## လက်တွေ့လေ့ကျင့်ခန်းများ

1. **အမှားကို ရှာပါ.** ၏ output ကို `az aks show` စမ်းသပ် cluster တစ်ခုအတွက် သိမ်းပြီး preflight ကို လုပ်ဆောင်ပါ။
   မအောင်မြင်သော စစ်ဆေးမှုတစ်ခုချင်းစီကို ပြင်ဆင်ပါ၊ သို့မဟုတ် ရှိပြီးသား cluster တွင် အဘယ်ကြောင့် မပြောင်းလဲနိုင်ကြောင်း ရှင်းပြပါ။
2. **hosting နည်းလမ်းတစ်ခုကို ရွေးပါ.** အောက်ပါတို့အတွက် ((a)) hackathon သရုပ်ပြမှု၊ ((b)) မူဝါဒအရ compute အားလုံးကို ၎င်း၏
   ကိုယ်ပိုင် subscription ရှိ Kubernetes အတွင်း ထားရမည့် ဘဏ်တစ်ခု၊ နှင့် ((c)) Kubernetes ကျွမ်းကျင်မှုမရှိသော အဖွဲ့တစ်ဖွဲ့အတွက် Foundry စီမံသည့် hosting နှင့် ကိုယ်ပိုင် AKS cluster တို့အနက်
   မည်သည့်တစ်ခုကို ရွေးမည်ကို ဆုံးဖြတ်ပြီး အကြောင်းပြချက်ပေးပါ။
3. **manifest ကို ဖတ်ပါ.** ထဲတွင် `azure.yaml`agent ကို မည်သည့်နေရာတွင် လုပ်ဆောင်စေမည်ကို ဆုံးဖြတ်သည့် စာကြောင်းကို ရှာပါ
   ။ ၎င်းကို ဖျက်လိုက်လျှင် တူညီသော `azure.yaml` အရာမှာ ဘာဖြစ်မည်နည်း။
4. **Identity များ၏ အခန်းကဏ္ဍကို သတ်မှတ်ပါ.** အဆင့်တစ်ခုချင်းစီအတွက် (image pull လုပ်ခြင်း၊ session snapshot ပြုလုပ်ခြင်း၊ model ခေါ်ဆိုခြင်း၊
   Foundry extension ကို တပ်ဆင်ခြင်း)တို့ကို မည်သည့် identity က လုပ်ဆောင်သည်ကို ဖော်ပြပါ။
5. **သင်ခန်းစာ 4 မှ agent တစ်ခုကို ပြောင်းလဲပါ.** သင်ခန်းစာ 4 ၏ `azure.yaml` တွင် မည်သည့်အရာများကို ပြောင်းလဲရမည်နည်း
   ၎င်း၏ agent ကို AKS တွင် deploy လုပ်ရန်၊ ထို့အပြင် သင်ခန်းစာ 4 ၏ မည်သည့်အင်္ဂါရပ်များကို ဆုံးရှုံးမည်နည်း။

---

## အရင်းအမြစ်များ

- [ကိုယ်ပိုင် AKS cluster တွင် hosted agent အသုံးပြုခြင်း (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [အမြန်စတင်လမ်းညွှန်- AKS တွင် hosted agent ကို deploy လုပ်ခြင်း (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [လိုအပ်ချက်များနှင့် AKS သတ်မှတ်ချက်များ (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ဗိသုကာပုံစံနှင့် resource များ (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [အင်္ဂါရပ်များ ရရှိနိုင်မှုနှင့် ကန့်သတ်ချက်များ (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS အတွက် network နှင့် firewall rule များကို စီစဉ်သတ်မှတ်ခြင်း (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [သင့် AKS cluster တွင် hosted agent များအတွက် resource များကို ကိုယ်တိုင်ပြင်ဆင်ခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [ကိုယ်ပိုင် AKS cluster ရှိ hosted agent များအတွက် ပြဿနာဖြေရှင်းခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [တရားဝင် sample: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service ရှိ hosted agent များ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service စာရွက်စာတမ်းများ](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->