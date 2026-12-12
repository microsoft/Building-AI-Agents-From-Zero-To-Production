# သင်ခန်းစာ 8: ကိုယ်ပိုင် AKS Cluster ပေါ်ရှိ Hosted Agents (အကြိုကြည့်ရှုမှု)

တွင် [သင်ခန်းစာ 4](../lesson-4-agentdeployment/README.md) သင်သည် hosted agent တစ်ခုကို deploy လုပ်ခဲ့ပြီး Microsoft
တွင် [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md) တွင် သင်
၎င်းကို မည်သို့စီမံခန့်ခွဲရမည်ကို လေ့လာခဲ့သည်။ အဖွဲ့များစွာအတွက် ထိုနေရာတွင် ရပ်နားခြင်းက သင့်လျော်သည်။

အဖွဲ့အစည်းအချို့တွင် နောက်ထပ်လိုအပ်ချက်တစ်ခု ရှိသည်- **agent workload များကို ၎င်းတို့ လည်ပတ်နေပြီးသား
Kubernetes နယ်နိမိတ်အတွင်းတွင် လုပ်ဆောင်ရမည်**, ကိုယ်ပိုင်ကွန်ရက်ချိတ်ဆက်မှု၊ မူဝါဒများ၊ စောင့်ကြည့်မှုနှင့်
စွမ်းဆောင်ရည်စီမံကိန်းရေးဆွဲမှုတို့နှင့်အတူ ဖြစ်သည်။ Foundry ၏ **ကိုယ်ပိုင် AKS cluster ပေါ်ရှိ hosted agent** အင်္ဂါရပ်၊ ၎င်းကို
**ကိုယ်ပိုင် AKS ကို ယူဆောင်လာခြင်း (BYO AKS)**, ဟုလည်း ခေါ်ပြီး ထိုအခြေအနေအတွက် တည်ဆောက်ထားသည်။ သင့် agent သည် သင်ပိုင်ဆိုင်သော Azure
Kubernetes Service (AKS) cluster ပေါ်တွင် လုပ်ဆောင်ပြီး **Foundry Agent Service သည် ၎င်းကို
deploy လုပ်ရန်၊ ဗားရှင်းထိန်းရန်နှင့် ခေါ်ယူအသုံးပြုရန် နေရာအဖြစ် ဆက်လက်ရှိနေသည်**.

> **အကြိုကြည့်ရှုမှု.** ကိုယ်ပိုင် AKS cluster ပေါ်ရှိ hosted agent သည် **အများပြည်သူအတွက် အကြိုကြည့်ရှုမှု**. ဖြစ်သည်။
> [Microsoft Azure အကြိုကြည့်ရှုမှုများအတွက် ဖြည့်စွက်အသုံးပြုမှုစည်းမျဉ်းများ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> အကျုံးဝင်ပြီး အင်္ဂါရပ်များ ပြောင်းလဲနိုင်သည်။ Microsoft ၏ ကိုယ်ပိုင်နမူနာကိုလည်း *မဟုတ်* သော
> ထုတ်လုပ်မှုအတွက် အသင့်ဖြစ်သည့် template အဖြစ် ဖော်ပြမထားပါ။ ထို့အပြင် အကြိုကြည့်ရှုမှုအတွက် ဖွင့်ပေးထားသော subscription နှင့် region တစ်ခု လိုအပ်သည်။ AKS node များ၊ model deployment၊ container registry၊ storage နှင့် telemetry တို့အတွက်
> Azure ကုန်ကျစရိတ်များ
> **ကျသင့်သည်**.

> **ဤ repository တွင် အတည်ပြုထားသည့်အရာများ.** preflight tool၊ နမူနာ agent၊
> manifest နှင့် ဤသင်ခန်းစာရှိ စမ်းသပ်မှုများကို Azure account မလိုအပ်ဘဲ offline CI စစ်ဆေးမှုများဖြင့် လွှမ်းခြုံထားသည်။
> container image ကို စက်တွင်းတွင် တည်ဆောက်ခဲ့သည်- `/readiness` HTTP 200 ကို ပြန်ပေးပြီး Docker health
> စစ်ဆေးမှုလည်း အောင်မြင်ခဲ့သည်။ GitHub-hosted workflow ကို မလုပ်ဆောင်ရသေးပါ။
> provisioning၊ deployment နှင့် cluster အတည်ပြုခြင်းအဆင့်များသည် Microsoft Learn နှင့်
> တရားဝင်နမူနာကို လိုက်နာထားသော်လည်း ဤသင်တန်းတွင် ၎င်းတို့ကို **အစမှအဆုံး လုပ်ဆောင်မထားပါ**: ၎င်းတို့အတွက် အကြိုကြည့်ရှုမှုဖွင့်ထားသော
> subscription နှင့် ငွေကျသင့်သော AKS node များ လိုအပ်သည်။ အထူးသဖြင့် `gpt-5.1` နှင့်အတူ deployment လုပ်ခြင်းသည်
> `FoundryChatClient` ဤသင်တန်းက ရွေးချယ်ထားသည့်နည်းလမ်းဖြစ်သည်။ တရားဝင်နမူနာတွင် `gpt-oss-120b`ကို အသုံးပြုထားသည်။
> [အင်္ဂါရပ်ရရှိနိုင်မှု ဆောင်းပါး](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ကို စစ်ဆေးပြီးမှ အင်္ဂါရပ်တစ်ခုကို အခြေခံ၍ အစီအစဉ်ချပါ။

## သင်ယူမှု ရည်မှန်းချက်များ

ဤသင်ခန်းစာအပြီးတွင် သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည်-

- agent တစ်ခုကို **ကိုယ်ပိုင် AKS cluster ပေါ်တွင်** Foundry စီမံထားသော hosting အစား မည်သည့်အချိန်တွင် host လုပ်သင့်သည်ကို ဆုံးဖြတ်နိုင်မည်။
- မည်သူက မည်သည့်အရာကို **လည်ပတ်စီမံသည်** (Foundry၊ သင်နှင့် Azure) နှင့် မည်သည့် **အထောက်အထားများ** ပါဝင်သည်ကို ရှင်းပြနိုင်မည်။
- အကြိုကြည့်ရှုမှု၏ **ကန့်သတ်ချက်များ** တည်ဆောက်မှုမစမီ သင့်ဒီဇိုင်းအပေါ် သက်ရောက်မှုရှိသည့်အရာများကို စာရင်းပြုစုနိုင်မည်။
- **AKS cluster တစ်ခုကို** လုပ်ဆောင်နိုင်သော preflight tool ဖြင့် မှတ်တမ်းတင်ထားသည့် လိုအပ်ချက်များနှင့် ကိုက်ညီမှု စစ်ဆေးနိုင်မည်။
- Foundry project တစ်ခုကို cluster နှင့် ချိတ်ဆက်ပြီး `azure.yaml` container တစ်ခုကို deploy လုပ်သည့် **container**
  hosted agent နှင့် ဆက်စပ်သော ဖိုင်ကို ဖတ်ရှုနိုင်မည်။
- agent ကို deploy လုပ်ခြင်း၊ ခေါ်ယူခြင်းနှင့် စောင့်ကြည့်ခြင်း၊ ထို့အပြင် မည်သည့်အပိုင်းများကို ကိုယ်တိုင်စောင့်ကြည့်ရမည်ကို သိရှိနိုင်မည်။

---

## ကြိုတင်လိုအပ်ချက်များ

1. ပြီးစီးထားသည် [သင်ခန်းစာ 4](../lesson-4-agentdeployment/README.md) (ကို ပြီးမြောက်ထားပြီး hosted agent ဆိုသည်မှာ ဘာလဲဆိုတာကို သိရှိထားသည်)
   နှင့် [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md).
2. Azure subscription နှင့် region တစ်ခုသည် **BYO AKS အကြိုကြည့်ရှုမှုအတွက် ဖွင့်ပေးထားရမည်**. Foundry က ၎င်း၏ ပံ့ပိုးပေးသည့်
   အထောက်အထားများနှင့် role assignment များကို ဖန်တီးခွင့်ပြုရန် သင့် account တွင် **Owner**, သို့မဟုတ်
   **Contributor** အပြင် **Role Based Access Control Administrator**, အခွင့်အရေးများကို subscription အဆင့်တွင် ရှိရမည်။
   စီမံခန့်ခွဲသူတစ်ဦးက ၎င်းတို့ကို ကြိုတင်ပြင်ဆင်ပေးနိုင်သည်။ ကြည့်ရန်-
   [အရင်းအမြစ်များကို ကိုယ်တိုင်ကြိုတင်ပြင်ဆင်ခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard deployment နှင့် AKS agent node pool အတွက် `gpt-5.1` quota လိုအပ်သည်။
4. စက်တွင်းကိရိယာများ- Azure CLI၊ **Azure Developer CLI (`azd`) 1.27.1 သို့မဟုတ် နောက်ပိုင်း**, Python 3.13၊
   `kubectl` နှင့် Azure `kubelogin`.
5. အကြိုကြည့်ရှုမှုက အသုံးပြုသည့် extension များ-

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ဤသင်ခန်းစာ၏ offline အပိုင်းများအတွက် (preflight tool နှင့် စမ်းသပ်မှုများ) သင်သည် သင်တန်း၏
repository root မှ dependency များကိုသာ လိုအပ်သည် (`python -m pip install -r requirements.txt`).

---

## 1. ကိုယ်ပိုင် AKS cluster ပေါ်တွင် agent များကို ဘာကြောင့် host လုပ်သနည်း။

၎င်းကို ရွေးချယ်ခြင်းတစ်ခုအဖြစ် စဉ်းစားပါ- **compute ကို မည်သည့်နေရာတွင် လုပ်ဆောင်စေမည်နည်း**. Agent code၊ Responses protocol နှင့်
agent ကို ခေါ်ယူအသုံးပြုပုံတို့မှာ အတူတူပင်ဖြစ်သည်။ အောက်ခံစက်များ၏ ပိုင်ရှင်သာ ပြောင်းလဲသည်။

| ရွေးချယ်ရန်... | အခြေအနေ |
|---|---|
| **Foundry စီမံထားသော hosting** (သင်ခန်းစာ 4 နှင့် 5) | လုပ်ငန်းလည်ပတ်မှု အနည်းဆုံးကို လိုချင်သည်။ Microsoft က hosting အခြေခံအဆောက်အအုံကို လည်ပတ်ပေးသည်။ ဤနည်းလမ်းသည် မူလသတ်မှတ်ချက်ဖြစ်ပြီး အင်္ဂါရပ်အများဆုံး ပါဝင်သည်။ |
| **ကိုယ်ပိုင် AKS cluster** (ဤသင်ခန်းစာ) | မူဝါဒအရ workload များကို သင့် Kubernetes နယ်နိမိတ်အတွင်း လုပ်ဆောင်ရမည်။ သင့်တွင် AKS governance၊ networking၊ monitoring နှင့် capacity အလေ့အကျင့်များ ရှိပြီးသားဖြစ်သည်။ သို့မဟုတ် agent compute အတွက် ဖောက်သည်က စီမံသော networking၊ identities၊ storage နှင့် registry လိုအပ်သည်။ |

တာဝန်ကို **မျှဝေထားသည်**:

| Microsoft က စီမံသည် | သင်က စီမံသည် |
|---|---|
| Foundry Agent Service နှင့် ၎င်း၏ API များ | AKS cluster၊ node pool များ၊ Kubernetes ဗားရှင်းများနှင့် node image များ |
| သင့် cluster တွင် ထည့်သွင်းထားသော Foundry component များကို deploy လုပ်ခြင်းနှင့် အပ်ဒိတ်လုပ်ခြင်း | Virtual network များ၊ DNS၊ route များ၊ firewall များနှင့် private endpoint များ |
| Agent orchestration နှင့် အထောက်အထားဖြင့် ခေါ်ယူအသုံးပြုမှု လမ်းကြောင်းသတ်မှတ်ခြင်း | Managed identity များ၊ role assignment များ၊ storage နှင့် Azure Container Registry |
| Foundry service ၏ ကျန်းမာရေးအခြေအနေ | Agent code၊ container image များ၊ cluster capacity နှင့် သင့်ကိုယ်ပိုင် monitoring |

> **အဓိကအချက်:** BYO AKS သည် **လုပ်ငန်းလည်ပတ်မှု** တာဝန်ကို သင့်ထံသို့ လွှဲပြောင်းပေးသည်။ သင့်အဖွဲ့တွင် node
> image များကို patch လုပ်ပြီး node pool အရွယ်အစားသတ်မှတ်လိုသူ မရှိပါက Foundry စီမံထားသော hosting ကို ဆက်လက်အသုံးပြုပါ။

---

## 2. အလုပ်လုပ်ပုံ

Foundry သည် **ဝန်ဆောင်မှုသို့ ဝင်ရောက်ရာနေရာ**. အဖြစ် ဆက်လက်ရှိနေသည်။ Agent သည်
သင့် cluster အတွင်းရှိ သီးသန့် sandbox ပြုလုပ်ထားသော node pool တစ်ခုတွင် Kubernetes workload အဖြစ် လုပ်ဆောင်သည်။ Foundry က ထည့်သွင်းထားသော component များ (AKS extension တစ်ခု)
သည် agent deployment များကို Kubernetes resource များအဖြစ် ပြောင်းလဲပြီး တောင်းဆိုမှုများကို ၎င်းတို့ထံ လမ်းကြောင်းပို့ပေးသည်။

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

တာဝန်များကို ခွဲခြားထားရန် identity ငါးမျိုးကို အသုံးပြုသည်။ မည်သည့်အရာက ဘာလဲဆိုတာ သိထားခြင်းက
debugging အတွက် နာရီပေါင်းများစွာ သက်သာစေသည်-

| Identity | ရည်ရွယ်ချက် |
|---|---|
| **သင် (အော်ပရေတာ)** | Hosting configuration ကို ဖန်တီးပြီး agent များကို deploy လုပ်သည်။ လုပ်ဆောင်နေသော agent က အသုံးမပြုပါ။ |
| **Hosting managed identity** | Foundry သည် ၎င်းကို အသုံးပြု၍ သင့် cluster အတွင်းရှိ Foundry component များကို ထည့်သွင်းစီမံသည်။ |
| **Workload managed identity** | Agent workload များက session snapshot storage သို့ ဝင်ရောက်ရန် အသုံးပြုသည်။ |
| **AKS kubelet identity** | Azure Container Registry မှ သင့် agent image ကို ဆွဲယူစဉ် node က အထောက်အထားပြရန် အသုံးပြုသည်။ Agent container သည် ၎င်း၏ကိုယ်ပိုင် image ကို မဆွဲယူပါ။ |
| **Agent instance identity** | Deploy လုပ်ထားသော agent ကိုယ်တိုင်၏ identity ဖြစ်သည်။ ၎င်းသည် သင့် **model**. |

Agent session များကို ဆိုင်းငံ့ပြီး ပြန်လည်စတင်ရာတွင် session တစ်ခုစီ၏ home directory ကို
သင်ပိုင်ဆိုင်သော **storage account**. သို့ သိမ်းဆည်းခြင်းဖြင့် လုပ်ဆောင်သည်။ Microsoft က ၎င်း၏ အကြောင်းအရာများကို စီမံပြီး ၎င်းတို့သည် ပြောင်းလဲနိုင်သကဲ့သို့ ဖျက်ပစ်ခံရနိုင်သည်
ကြိုတင်အသိပေးခြင်းမရှိဘဲ။ ၎င်းကို ကိုယ်ပိုင်ဒေတာသိမ်းဆည်းရာနေရာအဖြစ်မဟုတ်ဘဲ platform state အဖြစ် သဘောထားပါ။

ကွန်ရက်စီးဆင်းမှုများ၊ အတွင်းပိုင်း TLS နှင့် certificate ကိုင်တွယ်မှုတို့အတွက် [ဗိသုကာဆိုင်ရာ ဆောင်းပါးအပြည့်အစုံ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
ကို ဖတ်ရှုပါ။

---

## 3. တည်ဆောက်မှုမစမီ ကန့်သတ်ချက်များကို စစ်ဆေးပါ

hosted-agent အင်္ဂါရပ်များစွာသည် hosting ရွေးချယ်စရာနှစ်ခုလုံးတွင် အတူတူအလုပ်လုပ်သော်လည်း အားလုံးတော့ မဟုတ်ပါ။ ဤကွာခြားချက်များကို
ထည့်သွင်းစဉ်းစားပြီး စီစဉ်ပါ (2026 ဒီဇင်ဘာလ အကြိုကြည့်ရှုမှုအခြေအနေအရ၊ အမြဲတမ်း
[အင်္ဂါရပ်ရရှိနိုင်မှု ဆောင်းပါး](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**ကို ပြန်လည်စစ်ဆေးပါ။:**

- **အကြိုကြည့်ရှုမှုတွင် မပံ့ပိုးပါ.** သင်ခန်းစာ 4 ၏ `azure.yaml` သည် `codeConfiguration`ကို အသုံးပြုသည်။ AKS တွင်
  သင်ကိုယ်တိုင် ပေးရမည်မှာ **container image** ဖြစ်သည်။ ထို့ကြောင့် ဤသင်ခန်းစာတွင် သီးခြား
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot နှင့် Teams သို့ တိုက်ရိုက်ထုတ်ဝေခြင်း။
- Session compute command များနှင့် ဖော်ထုတ်ထားသော session port များ။
- Egress အတွက် Azure Policy governance၊ startup memory snapshot များနှင့် private skill catalog။
- အဆိုပါ **Microsoft Copilot harness**. သည် prompt agent များအတွက် runtime ဖြစ်သည် (ကြည့်ရန်
  [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ဖြစ်သောကြောင့် ဤနေရာတွင် သက်ဆိုင်ခြင်းမရှိပါ။

**ကွာခြားချက်များဖြင့် ရရှိနိုင်သည်:**

- တစ်ပြိုင်နက်တည်း လုပ်ဆောင်နိုင်သော session အရေအတွက်သည် **သင့် node-pool capacity**, အပေါ် မူတည်ပြီး platform က သတ်မှတ်ထားသော ကန့်သတ်ချက်မရှိပါ။
- Secret ဖြင့် ပံ့ပိုးထားသော header များမှအပ network egress policy ကို ရရှိနိုင်သည်။
- Terraform ကို **သီးခြား** Terraform အဖြစ် အသုံးပြုနိုင်သော်လည်း `azd`.
- မှတစ်ဆင့် မရပါ။ (JFrog၊ Harbor) ကဲ့သို့သော Third-party registry များသည် Kubernetes credential provider တစ်ခုကို
  node များပေါ်တွင် သင်ထည့်သွင်းပါက အလုပ်လုပ်သည်။

**သိရှိထားသော ပြဿနာ:** Japan West၊ Poland Central၊ Switzerland West၊ UK West နှင့် West Central US တွင်
Foundry မှ သင့် cluster သို့ သွားသော traffic သည် **အများသုံး** ကွန်ရက်ကို အသုံးပြုသည်၊ custom virtual
network ရှိသော်လည်း ဖြစ်သည်။

---

## 4. အဆင့် 1- သင့် cluster ကို စစ်ဆေးပါ

အများအားဖြင့် မှန်ကန်သော်လည်း အနည်းငယ်လွဲနေသော cluster သည် နောက်ကျမှ ဖြည်းဖြည်းချင်း ပျက်ကွက်တတ်သည်။ အကြိုကြည့်ရှုမှုတွင် သတ်မှတ်ထားသော setting များ လိုအပ်သောကြောင့်
၎င်းတို့ကို ဦးစွာစစ်ဆေးပါ။ ဤသင်ခန်းစာတွင် [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ပါဝင်ပြီး ၎င်းသည်
၏ output ကို ဖတ်ရှုပြီး `az aks show` မှတ်တမ်းတင်ထားသော လိုအပ်ချက်တစ်ခုစီကို **အောင်မြင်**, **မအောင်မြင်**
သို့မဟုတ် **သတိပေးချက်**.

| အဖြစ် အစီရင်ခံသော ကိရိယာငယ်တစ်ခုဖြစ်သည်။ | နယ်ပယ် |
|---|---|
| လိုအပ်ချက် | Cluster **AKS** (Standard)ဖြစ်ရမည်၊ Automatic မဖြစ်ရပါ။ Kubernetes **1.31 သို့မဟုတ် နောက်ပိုင်း**, managed identity (ဖြစ်ရမည်၊ service principal မဖြစ်ရပါ။) |
| ကွန်ရက်ချိတ်ဆက်မှု | **Azure CNI Overlay** သို့မဟုတ် **Azure CNI Pod Subnet**, ကို **network policy** ဖွင့်ထားပြီး အသုံးပြုရမည်။ (kubenet နှင့် Azure CNI Node Subnet တို့သည် မအောင်မြင်ပါ။) |
| Identity | **OIDC issuer** နှင့် **Workload Identity** ဖွင့်ထားရမည်။ |
| Agent pool | သီးသန့် **User** pool တစ်ခုကို **Azure Linux** ပေါ်တွင် အနည်းဆုံး node တစ်ခု၊ node image **`KataVmIsolation`**, သို့မဟုတ် နောက်ပိုင်းနှင့် label `AKSAzureLinux-V3katagen2-202608.14.0` တို့ပါဝင်ရမည်။ `agents.ai.azure.com/sandbox-node=true` |
| အခြေအနေ | Cluster **နှင့်** agent pool နှစ်ခုလုံးတွင် `Succeeded` |
| Region | Cluster သည် Foundry account နှင့် **တူညီသော region** တစ်ခုတည်း၊ တူညီသော subscription အတွင်းတွင် ရှိရမည်။ |

သင့် cluster ကို စစ်ဆေးပါ (ဖတ်ရှုရန်သာဖြစ်ပြီး၊ ၎င်းသည် `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

ကိုသာ ခေါ်ဆိုသည်။

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

သို့မဟုတ် Azure သို့ ဝင်ရောက်ခွင့်မရှိဘဲ သိမ်းဆည်းထားသော output ပေါ်တွင် လုပ်ဆောင်ပါ- (အမှားအနည်းငယ်ပါသော cluster ၏ ပုံစံမှာ ဤသို့ဖြစ်သည်):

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

ဤသည်မှာ စမ်းသပ်ဖန်တီးထားသော ဥပမာဖြစ်သည်။ `0` ဘာမျှမအောင်မြင်မှသာ ထွက်ကုဒ်သည် `1` လိုအပ်ချက်တစ်ခု မအောင်မြင်ပါက `2` နှင့် cluster ကို
ဖတ်မရပါက ဖြစ်သည်။ ထို့ကြောင့် ၎င်းကို pipeline တစ်ခုတွင် အသုံးပြုနိုင်သည်။ ၎င်းသည် subscription သို့မဟုတ် resource ID များကို မည်သည့်အခါမျှ မဖော်ပြပါ။

> **အောင်မြင်သောရလဒ်သည် မဖြစ်မနေလိုအပ်သော်လည်း လုံလောက်မှုမရှိပါ.** ဤကိရိယာသည် ကွန်ရက်နှင့်
> firewall စည်းမျဉ်းများ၊ ခွင့်ပြုချက်များ၊ quota သို့မဟုတ် အကြိုကြည့်ရှုမှုဖွင့်ထားခြင်းတို့ကို မစစ်ဆေးပါ။

ကိုက်ညီသော cluster မရှိဘူးလား။ တရားဝင်နမူနာ repository
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
တွင် `provision_aks` cluster တစ်ခု ဖန်တီးပေးသည့် script တစ်ခု ပါဝင်သည်။ (Azure CNI Overlay၊ OIDC၊ Workload Identity
နှင့် Kata sandbox pool တို့ကို ဖန်တီးပေးသည်။)ကို မသုံးဘဲ တစ်ကြိမ်လုပ်ဆောင်၍ `-Apply` အစီအစဉ်ကို ဦးစွာပြန်လည်သုံးသပ်ပြီးနောက်
ရလဒ်ပေါ်တွင် preflight ကို လုပ်ဆောင်ပါ။

---

## 5. အဆင့် 2- ကွန်ရက်ချိတ်ဆက်မှုနှင့် ခွင့်ပြုချက်များကို စီစဉ်ပါ

Foundry သည် သင့် cluster ကို ဆက်သွယ်နိုင်ရမည်ဖြစ်ပြီး သင့် agent များက ၎င်းတို့၏ မှီခိုရာများကို ဆက်သွယ်နိုင်ရမည်။ အောက်ပါတို့ကို
[ကွန်ရက်နှင့် firewall စည်းမျဉ်းများ](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ကို** resource များ provision မလုပ်မီ စီစဉ်ပါ။ မကြာခဏ အရေးပါလေ့ရှိသည့်အချက်များမှာ-

- **အဝင်.** Foundry သည် cluster အတွင်းရှိ `foundry-router` service ကို ဆက်သွယ်သည်။ Private
  ကွန်ရက်အသုံးပြုပါက Foundry delegated subnet မှ TCP 443 ကို ခွင့်ပြုပါ (ဖြစ်သော `/27` သို့မဟုတ် ပိုကြီးသော subnet
  တစ်ခုကို `Microsoft.App/environments`) ၎င်း၏ internal load balancer သို့ delegate လုပ်ထားပါ။ သင့် Foundry
  account တွင် private virtual network injection ကို အသုံးမပြုပါက (နှင့် အောက်တွင်ဖော်ပြထားသော သိရှိပြီးသားပြဿနာရှိသည့် region များတွင်),
  Foundry သည် **အများသုံး** load balancer ကို အစားထိုးအသုံးပြုသည်။ ၎င်း၏ IP သို့ TCP 443 ကို
  `AzureMachineLearning` service tag (`AzureCloud` မှ ခွင့်ပြုပါ)East US 2 နှင့် Sweden Central တွင်ဖြစ်ပြီး
  ၎င်းရှေ့တွင် TLS ကို အဆုံးသတ်ပေးသော proxy သို့မဟုတ် web application firewall ကို မထားပါနှင့်။
- **အထွက်.** AKS extension၊ Microsoft Container Registry၊ Microsoft Entra ID၊
  သင့် registry၊ session snapshot storage၊ telemetry နှင့် Foundry endpoint များကို ခွင့်ပြုပါ။
  AKS control plane၊ Microsoft Container Registry သို့မဟုတ် Entra sign-in တွင် TLS စစ်ဆေးခြင်း မပြုလုပ်ပါနှင့်။
- **ဤ endpoint များကို ပိတ်ဆို့ပါက provisioning သို့မဟုတ် extension အပ်ဒိတ်များ အချိန်ကုန်ဆုံးပြီး မအောင်မြင်နိုင်သည်။**, ထို့ကြောင့်
  ရပ်တန့်နေသော `azd provision` သည် မကြာခဏ firewall ပြဿနာကြောင့် ဖြစ်သည်။

---

## 6. အဆင့် 3- agent နှင့် manifest ကို ဖတ်ရှုပါ

နမူနာကို ရည်ရွယ်ချက်ရှိရှိ ရိုးရှင်းစွာ ပြုလုပ်ထားသည်။ ထို့ကြောင့် **hosting** သည် သင်ခန်းစာ၏ အဓိကအကြောင်းအရာဖြစ်ပြီး agent မဟုတ်ပါ။

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** သည် ပုံမှန် Microsoft Agent Framework agent တစ်ခုဖြစ်ပြီး
`ResponsesHostServer`ဖြင့် ဝန်ဆောင်မှုပေးထားသည်။ သင်ခန်းစာ 4 နှင့် အတိအကျတူသည်။ ထပ်တိုးထားသည့်အရာမှာ tool တစ်ခုသာဖြစ်ပြီး
`describe_runtime`ဖြစ်သည်။ ၎င်းက (host အမည်၊ Python ဗားရှင်း
နှင့် Kubernetes service variable များ ရှိမရှိတို့ကို အစီရင်ခံသည်။)ညွှန်ကြားချက်များက model ကို အစီရင်ခံရန် ပြောထားသည်။
tool က ပြန်ပေးသည့်အရာများကိုသာ အသုံးပြုသောကြောင့် agent သည် ဘယ်တော့မှ *အခိုင်အမာ မဆို* အထောက်အထားမရှိဘဲ AKS ပေါ်တွင် အလုပ်လုပ်သည်ဟု။

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** image ကို တည်ဆောက်သည်။ Hosted-agent image တစ်ခုသည် နားထောင်ရမည့်
port **8088** တွင်ရှိပြီး `/readiness`ကို ပြန်ဖြေရသည်။ Lesson 4 ၏ image သည်လည်း ထိုသို့ဖြစ်သည်။

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** တွင် BYO AKS ကို တွေ့ရသည်။ အရေးကြီးသည့် အပိုင်းသုံးခုမှာ-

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

- `agentHosting.clusterResourceId` က `azd` Foundry project ကို မည်သည့် cluster နှင့် ချိတ်ဆက်ရမည်ကို သတ်မှတ်ပေးသည်။
  ၎င်းမရှိပါက `azd` ထိုချိတ်ဆက်မှုကို မပြုလုပ်ပါ။ (Foundry resource ကို
  Azure portal တွင် ဖန်တီးပြီး **Connected AKS cluster**, ကို ရွေးချယ်ပါက portal က ချိတ်ဆက်မှုကို ပြုလုပ်ပေးမည်ဖြစ်ပြီး၊ သင်သည်
  ဤအပိုင်းကို ဖယ်ရှားပါ။)
- `docker` နှင့် `remoteBuild: true` ကို အသုံးပြုပြီး **container**. မရှိပါ။ `codeConfiguration`,
  အကြောင်းမှာ AKS တွင် source မှ deployment လုပ်ခြင်းကို မပံ့ပိုးသောကြောင့် ဖြစ်သည်။
- Model deployment သည် `gpt-5.1`ဖြစ်ပြီး၊ သင်ခန်းစာတွင် သုံးသည့် စံနည်းလမ်းဖြစ်သည်။ Microsoft ၏ တရားဝင် sample တွင်
  `gpt-oss-120b` ကို အသုံးပြုပြီး ၎င်းအတွက် client library များကို ပြောင်းသုံးထားသည်။ ဤ sample တွင်မူ သင်ခန်းစာ၏ အခြားအပိုင်းများကဲ့သို့
  `FoundryChatClient` တူညီသော

> **သတိပြုရန်.** Foundry account နှင့် AKS cluster သည် **တူညီသော region** နှင့် တူညီသော
> subscription တွင် ရှိရမည်။ `AZURE_LOCATION` ကို cluster ၏ region သို့ သတ်မှတ်ပါ။

---

## 7. အဆင့် 4: Provision လုပ်ပြီး deploy လုပ်ခြင်း

ဤ command များကို `lesson-8-hosted-agents-on-aks`မှ လုပ်ဆောင်ပါ။ ၎င်းတို့သည် ကုန်ကျစရိတ်ရှိသော resource များကို ဖန်တီးသည်။
နေရာယူစာသားများကို သင့်တန်ဖိုးများဖြင့် အစားထိုးပြီး **၎င်းတို့ကို commit လုပ်ခြင်းကို ဘယ်တော့မှ မပြုလုပ်ပါနှင့်။**; `azd` environment တန်ဖိုးများကို
git က လျစ်လျူရှုထားသော `.azure/` ဖိုလ်ဒါတွင် သိမ်းဆည်းသည်။

**1. လုပ်ဆောင်နေသော shell တွင် preview ကို ဖွင့်ပါ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Environment တစ်ခု ဖန်တီးပြီး သင့် cluster ကို ညွှန်ပြပါ:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry ကို provision လုပ်ပါ (account၊ project၊ model နှင့် AKS ချိတ်ဆက်မှု)တို့ကို ဖန်တီးပြီး agent ကို deploy လုပ်ပါ:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON တွင် `instance_identity.principal_id`ပါလာသည်အထိ ဆက်လုပ်ပါ။ ၎င်းသည် **agent instance
၏** identity ဖြစ်ပြီး အဆင့် 2 မှ ရရှိထားခြင်းဖြစ်သည်။

**4. Agent ကို model အသုံးပြုခွင့်ပေးပါ.** Extension က ဤ role ကို သင့်အစား သတ်မှတ်မပေးပါ။
အဆင့် 2 မှ ရရှိသော **agent instance** principal ကို အသုံးပြုပြီး ၎င်း၏ scope ကို model deployment ရှိသော
Foundry account သို့ သတ်မှတ်ပါ-

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. အသင့်ဖြစ်မှုကို စစ်ဆေးပြီး agent နှင့် ဆက်သွယ်ပါ:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ဒုတိယအဖြေတွင် `ORCHID`ပါသင့်သည်။ ၎င်းက Foundry session သည်
စကားဝိုင်းကို ထိန်းသိမ်းထားကြောင်း ပြသသည်။ `azd ai agent doctor` သည် model ကို ခေါ်ဆိုမှုများအား မစမ်းသပ်ပါ၊ ထို့ကြောင့် invoke လုပ်ခြင်းက အမှန်တကယ် စမ်းသပ်မှုဖြစ်သည်။
Role assignment များ အကျိုးသက်ရောက်ရန် မိနစ်အနည်းငယ် ကြာနိုင်သည်။ ပထမဆုံးခေါ်ဆိုမှုတွင်
ခွင့်ပြုချက်ဆိုင်ရာ အမှားတစ်ခု ရပါက ခဏစောင့်ပြီး ထပ်ကြိုးစားပါ။

---

## 8. အဆင့် 5: အတည်ပြုပြီး လည်ပတ်ဆောင်ရွက်ခြင်း

Foundry က သင့် agent ကို မည်သို့ထားရှိထားကြောင်း ကြည့်ရန် **ဖတ်ရှုရန်သာ သုံးနိုင်သော** command များကို အသုံးပြုပါ။ ဤ
resource များကို Foundry က စီမံခန့်ခွဲသောကြောင့် ကြည့်ရှုရုံသာလုပ်ပြီး မပြောင်းလဲပါနှင့်။

Kubernetes tool သုံးခုစလုံး (`az aks get-credentials`, `kubelogin` နှင့် `kubectl`) အားလုံးသည်
တူညီသော **kubeconfig ဖိုင်ကို အသုံးပြုရမည်။**. ဤသင်ခန်းစာတွင် command များက သင့်
အခြား cluster context များကို မပြောင်းလဲနိုင်စေရန် သီးသန့်ဖိုင်တစ်ခုကို သုံးပြီး၊ `KUBECONFIG` ကို သတ်မှတ်ထားသည်။ ထို့ကြောင့် tool တိုင်းက ၎င်းကို ရှာတွေ့နိုင်သည်။ Environment variable တစ်ခုသည်
လက်ရှိ shell အတွက်သာ သက်တမ်းရှိသောကြောင့် ဤ command အားလုံးကို session တစ်ခုတည်းတွင် လုပ်ဆောင်ပါ။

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

Namespace စာရင်းတွင် `foundry-system` နှင့် သင့် project ၏ namespace ကို ရှာပါ။
`foundry-router` service တွင် load balancer IP တစ်ခု ရှိရမည် (မဟုတ်ဘဲ `<pending>`) ၎င်း၏ pod သည်
ဖြစ်နေရမည် `Ready`. `.azure/` ဖိုလ်ဒါကို git က လျစ်လျူရှုထားသောကြောင့် kubeconfig သည် commit ထဲသို့ ဘယ်တော့မှ မပါဝင်ပါ။

မှ ပုံနှိပ်ဖော်ပြသည့် session ID ကို အသုံးပြုပြီး Foundry မှတစ်ဆင့် agent ၏ ကိုယ်ပိုင် log များကို ဖတ်ပါ။ `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS တွင် observability ကို အလွှာနှစ်ခုဖြင့် ဆောင်ရွက်သည်။ Foundry သည် **service ဘက်ရှိ invocation trace များကို မှတ်တမ်းတင်ပြီး** ၎င်းတို့ကို
သင့် project နှင့် ချိတ်ဆက်ထားသော Application Insights resource သို့ ပို့သည်။ **သင်သည်** node၊
Kubernetes၊ network၊ registry နှင့် storage ကျန်းမာရေးအခြေအနေများ၊ ထို့အပြင် သင်အသုံးပြုသည့် OpenTelemetry collector များအတွက် တာဝန်ရှိသည်။

**ပြဿနာဖြေရှင်းခြင်း**

| လက္ခဏာ | စစ်ဆေးရန် |
|---|---|
| `azd provision` သို့မဟုတ် extension တပ်ဆင်မှု အချိန်ကုန်သွားသည် | AKS extension နှင့် Microsoft Container Registry endpoint များအတွက် အပြင်ထွက် traffic စည်းမျဉ်းများကို စစ်ဆေးပါ။ |
| `azd provision` ခွင့်ပြုချက်အမှားဖြင့် မအောင်မြင်သည် | Owner လိုအပ်သည်၊ သို့မဟုတ် Contributor နှင့် Role Based Access Control Administrator လိုအပ်သည်။ မဟုတ်ပါက administrator တစ်ဦးအား [resource များကို ကိုယ်တိုင်ပြင်ဆင်ခိုင်းပါ။](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Model authorization အမှားကြောင့် invoke မအောင်မြင်သည် | Role ကို **agent instance** principal တွင် သတ်မှတ်ပြီး **model ကို လက်ခံဆောင်ရွက်ပေးသည့် account အတွက် scope သတ်မှတ်ထားရမည်။**; အကျိုးသက်ရောက်ရန် စောင့်ပါ။ |
| မရှိသေးပါ `instance_identity.principal_id` ။ | Deployment မပြီးသေးပါ။ စောင့်ပြီးနောက် ထပ်မံလုပ်ဆောင်ပါ `azd ai agent show --output json` နှင့် `azd ai agent doctor` |
| Foundry သည် cluster ကို မရောက်ရှိနိုင်ပါ | `foundry-router` တွင် load balancer IP ရှိကြောင်း၊ inbound rule က ၎င်းနှင့် ကိုက်ညီကြောင်း၊ region သည် သိရှိထားသော ပြဿနာစာရင်းတွင် မပါကြောင်း စစ်ဆေးပါ။ |
| AKS setting ကို `azd` | က အသိအမှတ်မပြုပါ `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ကို **ထို** shell တွင် သတ်မှတ်ထားပြီး သင့် `microsoft.foundry` extension က BYO AKS ကို ပံ့ပိုးကြောင်း စစ်ဆေးပါ။ (တရားဝင် sample တွင် ပုံမှန် bundle ၌ preview စွမ်းရည် မပါဝင်သေးနိုင်ကြောင်း မှတ်ချက်ပြုထားသည်။) |
| `kubectl` မှားယွင်းသော cluster ကို ပြသသည် သို့မဟုတ် sign in လုပ်ရန် တောင်းဆိုသည် | `KUBECONFIG` သည် ဤသင်ခန်းစာ၏ ဖိုင်ကို ညွှန်ပြထားကြောင်း စစ်ဆေးပါ။ **ဤ shell တွင်**. ကို လုပ်ဆောင်ပြီး `kubectl config current-context`ကို လုပ်ဆောင်ပါ၊ ထို့နောက် `kubelogin convert-kubeconfig -l azurecli` ကို ထပ်မံလုပ်ဆောင်ပါ။ |

အသေးစိတ်စစ်ဆေးရန် တရားဝင်
[ပြဿနာဖြေရှင်းရေးလမ်းညွှန်](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
ကို ကြည့်ပါ။

Pull request အတွက် evaluation gate များ၊ smoke test များနှင့် agent version များကို အဆင့်လိုက် မြှင့်တင်ခြင်းအကြောင်းကို
[သင်ခန်းစာ 13: Agent များအတွက် CI/CD](../lesson-13-agent-cicd/README.md).

Pull request အတွက် evaluation gate များ၊ smoke test များနှင့် agent version များကို အဆင့်လိုက် မြှင့်တင်ခြင်းအကြောင်းကို
[သင်ခန်းစာ 13: Agent များအတွက် CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. ရှင်းလင်းဖျက်သိမ်းခြင်း

AKS node များ၊ registry၊ storage နှင့် model deployment တို့သည် သင်မဖျက်မချင်း ကုန်ကျစရိတ် ဆက်လက်ဖြစ်ပေါ်စေသည်။
သင်ပြီးဆုံးသည့်အခါ သင့်အဖွဲ့အစည်း၏ အတည်ပြုထားသော လုပ်ငန်းစဉ်အတိုင်း လုပ်ဆောင်ပါ။ ဥပမာအားဖြင့်
Foundry resource များပါဝင်သော resource group ကို ဖျက်ခြင်း-

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ဤသင်ခန်းစာအတွက် ဖန်တီးထားပါက AKS cluster ကို သီးခြားဖျက်ပြီး ဒေသတွင်း
kubeconfig ကိုလည်း ဖယ်ရှားပါ၊ သို့မှသာ cluster အထောက်အထားများ မကျန်ရှိတော့ပါ။ သင်ပိုင်ဆိုင်ခြင်းမရှိသော resource များကို မဖျက်ပါနှင့်။

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## အော့ဖ်လိုင်းအပိုင်းများကို စမ်းသပ်ပါ

repository ၏ root မှ-

```bash
python -m unittest -v tests.test_aks_hosting
```

စမ်းသပ်မှုများသည် ကြိုတင်လိုအပ်ချက်အားလုံးကို စစ်ဆေးပြီး (တစ်ခုချင်းစီ မအောင်မြင်နိုင်ကြောင်းကိုလည်း စစ်ဆေးသည်); Azure CLI နှင့်
ARM REST property အမည်ပေးပုံများ၊ report တွင် resource ID များ မဖော်ပြကြောင်း၊ manifest ၏ မပြောင်းလဲရမည့်အချက်များ
(AKS ကို ချိတ်ဆက်ခြင်း၊ container တစ်ခု deploy လုပ်ခြင်း၊ `codeConfiguration`)မရှိခြင်းနှင့် agent စတင်ပြီး အဖြေပေးခြင်း
`/readiness` in-process အနေဖြင့် စမ်းသပ်သည်။ CI သည် `azd ai agent doctor --local-only` manifest အပေါ်တွင်လည်း လုပ်ဆောင်သည်။

---

## လက်တွေ့လေ့ကျင့်ခန်းများ

1. **အမှားကို ရှာပါ.** ၏ output ကို `az aks show` စမ်းသပ်မည့် cluster အတွက် သိမ်းဆည်းပြီး preflight ကို လုပ်ဆောင်ပါ။
   မအောင်မြင်သော စစ်ဆေးမှုတစ်ခုချင်းစီကို ပြင်ဆင်ပါ၊ သို့မဟုတ် ရှိပြီးသား cluster တွင် အဘယ်ကြောင့် မပြောင်းလဲနိုင်ကြောင်း ရှင်းပြပါ။
2. **Hosting နည်းလမ်းကို ရွေးပါ.** အောက်ပါအခြေအနေများအတွက် (a) hackathon သရုပ်ပြမှု၊ (b) compute အားလုံးကို မိမိတို့၏
   ကိုယ်ပိုင် subscription ရှိ Kubernetes အတွင်းတွင်သာ ထားရန် မူဝါဒသတ်မှတ်ထားသော ဘဏ်တစ်ခု၊ နှင့် (c) Kubernetes ကျွမ်းကျင်မှုမရှိသော အဖွဲ့တစ်ဖွဲ့တို့အတွက်
   Foundry က စီမံပေးသော hosting နှင့် ကိုယ်ပိုင် AKS cluster တို့အနက် တစ်ခုကို ရွေးချယ်ပြီး အကြောင်းပြချက်ပေးပါ။
3. **Manifest ကို ဖတ်ပါ.** တွင် `azure.yaml`agent ကို မည်သည့်နေရာတွင် အလုပ်လုပ်စေမည်ကို ဆုံးဖြတ်သည့် စာကြောင်းကို ရှာပါ။
   ထိုတူညီသော `azure.yaml` ကို ဖျက်လိုက်ပါက ဘာဖြစ်မည်နည်း။
4. **Identity များကို ခွဲခြားသတ်မှတ်ပါ.** အဆင့်တစ်ခုစီအတွက် (image ဆွဲယူခြင်း၊ session snapshot၊ model ခေါ်ဆိုမှု၊
   Foundry extension တပ်ဆင်ခြင်း)တို့ကို လုပ်ဆောင်သည့် identity ကို ဖော်ပြပါ။
5. **Lesson 4 agent ကို ပြောင်းလဲပါ.** Lesson 4 ၏ `azure.yaml` တွင် မည်သည့်အရာများကို ပြောင်းလဲရမည်နည်း
   agent ကို AKS ပေါ်တွင် deploy လုပ်ရန်၊ ထို့ပြင် Lesson 4 ၏ မည်သည့်အင်္ဂါရပ်များကို ဆုံးရှုံးမည်နည်း။

---

## အရင်းအမြစ်များ

- [ကိုယ်ပိုင် AKS cluster ပေါ်ရှိ hosted agent (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [အမြန်စတင်လမ်းညွှန်: AKS သို့ hosted agent တစ်ခု deploy လုပ်ခြင်း (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ကြိုတင်လိုအပ်ချက်များနှင့် AKS လိုအပ်ချက်များ (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ဗိသုကာနှင့် resource များ (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [အင်္ဂါရပ်ရရှိနိုင်မှုနှင့် ကန့်သတ်ချက်များ (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS အတွက် network နှင့် firewall စည်းမျဉ်းများကို ပြင်ဆင်ခြင်း (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [ကိုယ်ပိုင် AKS cluster ပေါ်ရှိ hosted agent များအတွက် resource များကို ကိုယ်တိုင်ပြင်ဆင်ခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [ကိုယ်ပိုင် AKS cluster ပေါ်ရှိ hosted agent များအတွက် ပြဿနာဖြေရှင်းခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [တရားဝင် sample: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service ရှိ hosted agent များ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service စာရွက်စာတမ်း](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->