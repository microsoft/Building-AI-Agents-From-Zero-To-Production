# 2 pamoka Agentų kūrimas

1-oje pamokoje susiejote įvadinius klausimus su įrankiais. Čia sukonfigūruosite savo pirmąjį vietinį agentą, patikrinsite atsakymą pagal darbuotojų katalogą ir pamatysite, kaip koordinatorius perduoda užklausą specialistui.

## Įrankiai ir nustatymo instrukcijos

### Microsoft Foundry

Pavyzdžiai veikia jūsų Python procese ir naudoja [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) modelių išvadoms ir priglobtiems įrankiams. Atidarius jų DevUI, agentas neįdiegiamas. Už pranešimų siuntimą ir failų saugojimą gali būti taikomi mokesčiai.

### OpenAI modeliai

Šio kurso agentų kodo pavyzdžiai sukonfigūruoti naudoti OpenAI modelius per [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Vadovaukitės [„Microsoft Foundry“ išteklių nustatymas](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) norėdami įdiegti `gpt-5.1` pokalbiams. Jei prašote generuoti kodą, taip pat įdiekite `gpt-5-codex` tame pačiame projekte. Užsirašykite **diegimo pavadinimus**, kurie nebūtinai sutampa su modelių pavadinimais.

### Microsoft Agent Framework

Kaip minėta anksčiau, naudosime [Microsoft Agent Framework](https://github.com/microsoft/agent-framework), kad sukurtume ir koordinuotume savo AI agentus.

Iš saugyklos šakninio katalogo sukurkite virtualiąją aplinką naudodami **Python 3.12 arba naujesnę versiją** ir ją aktyvinkite. Tada įdiekite kurso paketus, kurių versijos yra užfiksuotos:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentifikacija su Azure

Agentai autentifikuojasi Microsoft Foundry naudodami jūsų Azure CLI kredencialus
(`AzureCliCredential`), todėl prieš paleisdami bet kurį pavyzdį turite prisijungti:

```bash
az login
# Jei turite daugiau nei vieną prenumeratą, pasirinkite tą, kuri yra susijusi su jūsų Foundry projektu:
az account set --subscription "<your-subscription-id>"
```

Įsitikinkite, kad jūsų paskyra turi **Foundry User** vaidmenį Foundry projekte, kad ji galėtų kurti
ir testuoti agentus. Anksčiau šis vaidmuo vadinosi **Azure AI User**; jo vaidmens ID ir pagrindinės
teisės nepasikeitė. Žr. [Foundry vaidmenimis pagrįstas prieigos valdymas](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jei pervadinimo diegimo metu portale vis dar rodomas senasis pavadinimas.

### .env kintamųjų nustatymas

Norėdami paleisti šio kurso kodo pavyzdžius, turėsite sukurti `.env` failą projekto šakniniame kataloge.

Norėdami palengvinti darbą, galite nukopijuoti pateiktą `.env.example` failą:

```bash
cp .env.example .env
``` 

Užpildykite šiuos diegimo nustatymus:

| Kintamasis | Kas tai | Kur jį rasti |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Jūsų Foundry **projekto** galinis punktas, pasibaigiantis `/api/projects/<project>` | Foundry portalas → jūsų projektas → **Apžvalga** → *Galinių punktų* |
| `FOUNDRY_MODEL` | Modelio diegimo pavadinimas, kurį naudoja jūsų agentai (pavyzdžiui `gpt-5.1`) | Foundry portalas → **Modeliai + galiniai punktai** |
| `FOUNDRY_CODING_MODEL` | Diegimas, naudojamas programavimui (pagal numatytuosius nustatymus yra `gpt-5-codex`) | Tas pats projektas → **Modeliai + galiniai punktai** |

### Sukurkite darbuotojų vektorių saugyklą

Darbuotojų agentas, perdavimo darbo eiga ir 3 pamoka ieško darbuotojų katalogo, saugomo
Microsoft Foundry **vektorių saugykloje**. Sukurkite jį vieną kartą ir nukopijuokite jo išvestą ID į savo `.env`
kaip `VECTOR_STORE_ID` (paleiskite iš saugyklos šakninio katalogo, kad jis aptiktų jūsų `.env`):

```bash
python setup_vector_store.py
```

Abu sąrankos būdai įkelia tą patį [`data/employees.md`](../data/employees.md) į naują saugyklą; vykdykite tik vieną. Jei naudojate savo saugyklos paskyrą, patikrinkite [failų paieškos leidimus](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), įskaitant **Storage Blob Data Contributor** vaidmenį, skirtą įkėlimams.

### Paleiskite pavyzdį

Kiekvienas agentas paleidžia savo vietinį DevUI. Pavyzdžiui:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Atidarykite `http://localhost:8090`. Jei DevUI paprašo „Bearer“ prieigos rakto, įklijuokite **vietinį DevUI prieigos raktą** iš terminalo, o ne savo Azure ar GitHub prisijungimo duomenis. Pabandykite paklausti „Kas vadovauja AI Engineering Team?“ ir patikrinkite atsakymą pagal [`data/employees.md`](../data/employees.md). Sustabdykite serverį paspausdami Ctrl+C. Pakartotinai naudokite vektorių saugyklą 3 pamokai; baigę kursą pašalinkite ją ir į projektą įkeltą failą.

## Šios pamokos agentai

Kiekvienas pavyzdys yra savarankiškas agentas, sukurtas naudojant Microsoft Agent Framework. Kartu jie
įgyvendina scenarijus, kuriuos sukūrėte [1 pamokoje](../lesson-1-agent-design/README.md):

| Pavyzdys | 1 pamokos scenarijus | Naudotas įrankis | Prievadas |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 1 scenarijus — darbuotojų paieška | Foundry priglobta **failų paieška** vektorinėje saugykloje | 8090 |
| `task-recommendation-agent.py` | 2 scenarijus — užduočių rekomendavimas | **GitHub MCP** serveris (priglobtas MCP įrankis) | 8095 |
| `azure-learning-agent.py` | 3 scenarijus — kodo asistentas (tyrimo) | **Microsoft Learn MCP** serveris (priglobtas MCP įrankis) | 8092 |
| `coding-agent.py` | 3 scenarijus — kodo asistentas (programavimo) | Programavimo modelis tiesiogiai; nėra Code Interpreter įrankio | 8093 |
| `learning-recommendation-agent.py` | Pagalbinis agentas | Learn MCP + samprotavimas | 8091 |
| `agent-orchestration.py` | Nukreipia klausimus apie žmones, mokymąsi ir programavimą (nesikreipia į GitHub) | Kelių agentų **perdavimo** orkestravimas | 8094 |

Norėdami išbandyti perdavimą, paleiskite `python lesson-2-agent-development/agent-orchestration.py` ir atidarykite 8094 prievadą. Paklauskite „Parodyk man Python pavyzdį, kaip suaktyvinti Azure funkciją per HTTP.“ Stebėkite, kaip užklausų pirminio rūšiavimo agentas perduoda užduotį mokymosi agentui, kad šis parengtų dokumentaciją, o tada kodavimo agentui, kad šis pateiktų kodo fragmentą. Prieš patys vykdydami, peržiūrėkite sugeneruotą kodą.

> **Pastaba apie užduočių rekomendavimo agentą.** `task-recommendation-agent.py` reikalauja
> `GITHUB_PERSONAL_ACCESS_TOKEN` jūsų `.env` (sukurkite jį adresu
> <https://github.com/settings/personal-access-tokens/new>). Ji nuskaito naujausius kūrėjo
> GitHub commitus ir atviras problemas jūsų nurodytoje saugykloje. Naudokite smulkios apimties, trumpalaikį
> prieigos raktą, suteikiantį tik skaitymo teises į **Contents** ir **Issues** tik norimose saugyklose.
> Agentas perduoda prieigos raktą per Foundry į GitHub. Nekopijuokite jo į DevUI.

Norėdami palyginti šiuos tame pačiame procese veikiančius agentus su versijuotu „Foundry“ ištekliumi, pereikite prie [išsaugoto raginimo agento ir „Microsoft Copilot“ testavimo aplinkos pavyzdžių](./saved-agents/README.md). Jei norite, kad naudotojas galėtų kalbėtis su agentu, o ne rašyti, žr. [11 pamoką: balso agentai](../lesson-11-voice-agents/README.md).

## Ištekliai

- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Raginimų agentai Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Naudokite Microsoft Copilot vykdymo aplinką su raginimų agentais (peržiūra)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot vykdymo aplinkos pristatymas ir priglobtų agentų atsparumas](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentai, pagrįsti Microsoft Copilot vykdymo aplinka, programoje Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratyviųjų ir pasirinktinio variklio agentų, skirtų Microsoft 365 Copilot, palyginimas](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integravimas su Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Vaidmenimis pagrįsta prieigos kontrolė platformoje Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->