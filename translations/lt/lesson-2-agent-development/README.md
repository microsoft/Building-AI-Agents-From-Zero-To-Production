# 2 pamoka. Agentų kūrimas

1 pamokoje susiejote įvadinius klausimus su įrankiais. Čia sukonfigūruosite savo pirmąjį vietinį agentą, patikrinsite atsakymą pagal darbuotojų katalogą ir pamatysite, kaip koordinatorius perduoda užklausą specialistui.

## Įrankiai ir sąrankos instrukcijos

### Microsoft Foundry

Pavyzdžiai veikia jūsų Python procese ir naudoja [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) modelio išvadoms ir nuotoliniu būdu teikiamiems įrankiams. Atidarius jų DevUI agentas neįdiegiamas. Siunčiant pranešimus ir saugant failus gali būti taikomi mokesčiai.

### OpenAI modeliai

Šio kurso agentų kodo pavyzdžiai sukonfigūruoti naudoti OpenAI modelius per [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Vadovaukitės instrukcijomis [Microsoft Foundry išteklių sąranka](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) kad įdiegtumėte `gpt-5.1` pokalbiams. Jei teiksite kodavimo užklausas, tame pačiame projekte taip pat įdiekite `gpt-5-codex` Užsirašykite **dieginių pavadinimus**, kurie nebūtinai sutampa su modelių pavadinimais.

### Microsoft Agent Framework

Kaip minėta anksčiau, naudosime [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) savo DI agentams kurti ir jiems koordinuoti.

Iš saugyklos šakninio katalogo sukurkite virtualiąją aplinką naudodami **Python 3.12 arba naujesnę versiją** ir ją suaktyvinkite. Tada įdiekite konkrečias kurso paketų versijas:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentifikavimas naudojant Azure

Agentai autentifikuojasi Microsoft Foundry naudodami jūsų Azure CLI kredencialus
(`AzureCliCredential`), todėl prieš paleisdami bet kurį pavyzdį turite prisijungti:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Įsitikinkite, kad jūsų paskyrai priskirtas vaidmuo **Foundry User** Foundry projekte, kad ji galėtų kurti
ir testuoti agentus. Anksčiau šis vaidmuo vadinosi **Azure AI User**; jo vaidmens ID ir pagrindinės
teisės nepasikeitė. Žr. [Foundry vaidmenimis pagrįstą prieigos kontrolę](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jei pervadinimo diegimo laikotarpiu portale vis dar rodomas senasis pavadinimas.

### .env kintamųjų sąranka

Norėdami paleisti šio kurso kodo pavyzdžius, turėsite sukurti `.env` failą šio projekto šakniniame kataloge. 

Kad būtų paprasčiau, galite nukopijuoti pateiktą `.env.example` failą:

```bash
cp .env.example .env
``` 

Užpildykite šiuos diegimo parametrus:

| Kintamasis | Aprašymas | Kur rasti |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Jūsų Foundry **projekto** galinis punktas, kurio adresas baigiasi `/api/projects/<project>` | Foundry portalas → jūsų projektas → **Apžvalga** → *Galiniai punktai* |
| `FOUNDRY_MODEL` | Modelio dieginio pavadinimas, kurį naudoja jūsų agentai (pavyzdžiui `gpt-5.1`) | Foundry portalas → **Modeliai ir galiniai punktai** |
| `FOUNDRY_CODING_MODEL` | Kodavimui naudojamas dieginys (pagal numatytuosius nustatymus yra `gpt-5-codex`) | Tas pats projektas → **Modeliai ir galiniai punktai** |

### Sukurkite darbuotojų vektorinę saugyklą

Darbuotojų agentas, perdavimo darbo eiga ir 3 pamoka ieško darbuotojų kataloge, saugomame
Microsoft Foundry **vektorinėje saugykloje**. Sukurkite ją vieną kartą ir nukopijuokite jos išspausdintą ID į savo `.env`
kaip `VECTOR_STORE_ID` (paleiskite iš saugyklos šakninio katalogo, kad būtų aptiktas jūsų `.env`):

```bash
python setup_vector_store.py
```

Abu sąrankos būdai įkelia tą patį [`data/employees.md`](../data/employees.md) į naują saugyklą; paleiskite tik vieną iš jų. Jei naudojate savo saugyklos paskyrą, patikrinkite [failų paieškos teises](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), įskaitant **Storage Blob Data Contributor** įkėlimams.

### Paleiskite pavyzdį

Kiekvienas agentas turi atskirą vietinę DevUI. Pavyzdžiui:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Atidarykite `http://localhost:8090`. Jei DevUI paprašys atpažinimo žetono, įklijuokite **vietinį DevUI žetoną** iš terminalo, o ne savo Azure ar GitHub kredencialus. Paklauskite „Kas vadovauja AI Engineering Team?“ ir patikrinkite atsakymą pagal [`data/employees.md`](../data/employees.md). Sustabdykite serverį paspausdami Ctrl+C. Pakartotinai naudokite vektorinę saugyklą 3 pamokoje; baigę kursą pašalinkite ją ir įkeltą failą iš projekto.

## Šios pamokos agentai

Kiekvienas pavyzdys yra atskiras agentas, sukurtas naudojant Microsoft Agent Framework. Kartu jie
įgyvendina scenarijus, kuriuos suplanavote [1 pamokoje](../lesson-1-agent-design/README.md):

| Pavyzdys | 1 pamokos scenarijus | Naudojamas įrankis | Prievadas |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 1 scenarijus — darbuotojų paieška | Foundry teikiama **failų paieška** vektorinėje saugykloje | 8090 |
| `task-recommendation-agent.py` | 2 scenarijus — užduočių rekomendavimas | **GitHub MCP** serveris (nuotoliniu būdu teikiamas MCP įrankis) | 8095 |
| `azure-learning-agent.py` | 3 scenarijus — kodo asistentas (tyrimas) | **Microsoft Learn MCP** serveris (nuotoliniu būdu teikiamas MCP įrankis) | 8092 |
| `coding-agent.py` | 3 scenarijus — kodo asistentas (kodas) | Tiesiogiai naudojamas kodavimo modelis; Code Interpreter įrankis nenaudojamas | 8093 |
| `learning-recommendation-agent.py` | Pagalbinis agentas | Learn MCP + samprotavimas | 8091 |
| `agent-orchestration.py` | Nukreipia klausimus apie žmones, mokymąsi ir kodavimą (nesikreipia į GitHub) | Kelių agentų **perdavimas** orkestravimas | 8094 |

Norėdami išbandyti perdavimą, paleiskite `python lesson-2-agent-development/agent-orchestration.py` ir atidarykite 8094 prievadą. Paklauskite „Parodyk Python pavyzdį, kuriame naudojama HTTP suaktyvinama Azure Function.“ Stebėkite, kaip triage perduoda užklausą mokymosi agentui, kad šis rastų dokumentaciją, o tada kodavimo agentui, kad jis pateiktų kodo fragmentą. Prieš paleisdami kodą patys, jį peržiūrėkite.

> **Pastaba apie užduočių rekomendavimo agentą.** `task-recommendation-agent.py` reikia
> `GITHUB_PERSONAL_ACCESS_TOKEN` jūsų `.env` (sukurkite jį adresu
> <https://github.com/settings/personal-access-tokens/new>). Jis skaito naujausius kūrėjo
> GitHub įrašus ir atviras problemas jūsų nurodytoje saugykloje. Naudokite ribotos apimties, trumpalaikį
> žetoną su tik skaitymo **Contents** ir **Issues** prieiga tik prie norimų saugyklų.
> Agentas perduoda žetoną per Foundry į GitHub. Neįklijuokite jo į DevUI.

Norėdami palyginti šiuos proceso viduje veikiančius agentus su versijuotu Foundry ištekliumi, pereikite prie [išsaugoto raginimo agento ir Microsoft Copilot aplinkos pavyzdžių](./saved-agents/README.md). Jei norite, kad naudotojas kalbėtų su agentu, o ne rašytų, žr. [11 pamoka: balso agentai](../lesson-11-voice-agents/README.md).

## Ištekliai

- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Raginimo agentai Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot aplinkos naudojimas su raginimo agentais (peržiūra)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot aplinkos pranešimas ir nuotoliniu būdu teikiamų agentų atsparumas](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot aplinkos valdomi agentai Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratyviųjų ir tinkintų variklių agentų, skirtų Microsoft 365 Copilot, palyginimas](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integravimas su Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Vaidmenimis pagrįsta prieigos kontrolė Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->