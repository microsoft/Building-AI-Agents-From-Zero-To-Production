# 6 pamoka: „Microsoft Toolbox“ — valdomi įrankiai agentams

Po [5 pamokos](../lesson-5-hosted-agents-production/README.md) jūsų priglobtas agentas veikia
gamybinėje aplinkoje su jūsų organizacijai reikalingomis saugojimo ir valdymo nuostatomis. Tačiau prisiminkite
4 pamokos agentą: kiekvienas įrankis buvo **įrašytas tiesiogiai** į `main.py` — „Microsoft Learn“ MCP URL,
vektorinių duomenų saugykla paieškai pagal failus ir pan. Vienam agentui to pakanka. Tačiau tai **neveiks** organizacijoje,
kurioje yra dešimtys agentų ir komandų.

Šioje pamokoje pristatomas **„Microsoft Toolbox“**: būdas, kuriuo „Foundry“ leidžia apibrėžti kuruojamą įrankių rinkinį
**vieną kartą**, tvarkyti jį **centralizuotai** ir pateikti bet kuriam agentui per **vieną,
valdomą galinį punktą**.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti, kokią įrankių gausos problemą sprendžia „Toolbox“.
- Apibūdinti **Kūrimo** ir **Naudojimo** pagrindinius aspektus bei įrankių tipus, kuriuos gali apimti įrankių rinkinys.
- **Sukurti** įrankių rinkinio versiją naudodami „Foundry“ SDK.
- **Naudoti** įrankių rinkinį iš „Microsoft Agent Framework“ priglobto agento per vieną MCP galinį punktą.
- Naudoti **versijavimą**, kad įrankių pakeitimus galėtumėte pristatyti nekeisdami agento kodo ir jo iš naujo neįdiegdami.
- Taikyti **valdymo priemones**: RBAC, kredencialų įterpimą ir apsaugos (RAI) strategijas.

---

## Būtinosios sąlygos

1. Baigta [4 pamoka](../lesson-4-agentdeployment/README.md) ir, pageidautina,
   [5 pamoka](../lesson-5-hosted-agents-production/README.md).
2. **„Microsoft Foundry“** projektas ir teisė kurti bei tvarkyti įrankių rinkinio išteklius.
3. Autentifikuota **Azure CLI**: `az login`. „Foundry“ įrankių rinkinio API reikia
   `https://ai.azure.com/.default` atpažinimo rakto aprėpties (parodyta toliau pateiktame kode).
4. **Python 3.12+** su įdiegtomis kurso priklausomybėmis (`pip install -r ../requirements.txt`).
5. Dabartinis, ne nebenaudojamas modelio diegimas (pavyzdžiui, `gpt-5.1`). Nenaudokite nebenaudojamų GPT-4o / GPT-4.1.

---

## 1. Problema: įrankių gausa

Vienas agentas gali priklausyti nuo daugybės įrankių — REST API, MCP serverių, jungčių ir srautų — ir kiekvienas
turi atskirą autentifikavimo modelį bei atsakingą komandą. Plečiant mastą organizacijoje:

- Komandos **iš naujo įgyvendina tuos pačius įrankius** savarankiškai.
- **Kredencialai dubliuojami** tarp agentų ir saugyklų.
- **Valdymas tampa nenuoseklus** — kiekvienas agentas savarankiškai taiko (arba pamiršta taikyti) strategijas.
- **Trūksta matomumo** apie esamus įrankius ir jų naudotojus.

Kūrėjų darbas sustoja — ne dėl to, kad modeliai nepajėgūs, o dėl to, kad **įrankių integravimas tampa
kliūtimi**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Įmonės jau turi infrastruktūrą — šliuzus, kredencialų saugyklas, strategijas, stebėseną.
Trūko kūrėjams skirtos aplinkos, kuri visa tai supakuotų į tai, ką būtų galima **naudoti pakartotinai,
lengvai rasti ir valdyti pagal numatytąsias nuostatas**. Tai ir yra „Toolbox“.

---

## 2. Kas yra „Toolbox“

**„Toolbox“** yra **valdomas „Foundry“ išteklius**. Vieną kartą apibrėžiate kuruojamą įrankių rinkinį, tvarkote
jį centralizuotai „Foundry“ ir pateikiate per **vieną su MCP suderinamą galinį punktą**, kurį gali naudoti bet kuris
agentas. Veikimo metu platforma pasirūpina **kredencialų įterpimu, atpažinimo raktų atnaujinimu ir
įmonės strategijų vykdymu**.

Kadangi įrankių rinkinys yra valdomas išteklius, galite pridėti, pašalinti arba iš naujo sukonfigūruoti įrankius **nekeisdami
agento kodo** — agentas visada jungiasi prie to paties galinio punkto.

„Toolbox“ apima įrankių gyvavimo ciklą keturiais pagrindiniais aspektais; **Kūrimas** ir **Naudojimas** prieinami
jau dabar:

| Pagrindinis aspektas | Būsena | Ką suteikia |
|--------|--------|-----------------|
| **Kūrimas** | Prieinama jau dabar | Pasirinkite įrankius, centralizuotai sukonfigūruokite autentifikavimą ir paskelbkite pakartotinai naudojamą įrankių rinkinį, kurį gali naudoti bet kuri komanda. |
| **Naudojimas** | Prieinama jau dabar | Prijunkite bet kurį agentą prie vieno su MCP suderinamo galinio punkto, kad jis galėtų dinamiškai rasti ir iškviesti visus įrankių rinkinio įrankius. |

Naudojimo sąsaja yra **atvira**: įrankių rinkinį gali naudoti bet kuri su MCP suderinama vykdymo aplinka ar klientas —
„Microsoft Agent Framework“, „LangGraph“, „GitHub Copilot“, „Claude Code“, „Microsoft Copilot Studio“ arba
pasirinktinis kodas.

### Įrankių tipai, kuriuos gali apimti įrankių rinkinys

Žiniatinklio paieška · MCP · „Azure AI Search“ · Kodo interpretatorius · Failų paieška · „OpenAPI“ · **Agentų tarpusavio
ryšys (A2A)** · „Fabric IQ“ · Įrankių paieška · „Work IQ“ · Naršyklės automatizavimas · Įgūdžių nuorodos, taip pat
**Apsaugos (RAI) strategija**, taikoma įrankių rinkinio lygmeniu.

> **Patarimas:** Pridėkite `description` prie **kiekvieno** įrankio, kad modelis galėtų pasirinkti tinkamą. Įrankių rinkinys
> leidžia turėti ne daugiau kaip **vieną neįvardytą įrankį kiekvienam tipui** — kiekvienam papildomam to paties tipo egzemplioriui suteikite
> unikalų `name`, antraip gausite `invalid_payload` klaidą.

---

## 3. Sukurkite įrankių rinkinį

Įrankių rinkiniai tvarkomi naudojant „Foundry“ SDK (Python/.NET/JavaScript), REST API, `azd` ir
**„Microsoft Foundry Toolkit“, skirtą VS Code**. Toliau pateikiamas Python (`azure-ai-projects`) šablonas:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

Atkreipkite dėmesį, ko **nedarote**: agento kodas neapima jokių paslapčių. Kredencialai saugomi „Foundry“
**jungtyje** (`project_connection_id`), o platforma juos įterpia iškvietimo metu.

> **Pastaba apie peržiūros versiją.** „Toolbox“ **valdymas** (versijų kūrimas ir atnaujinimas) yra peržiūros funkcija.
> Aukščiau pateiktos `project.toolboxes.*` operacijos pateikiamos peržiūros versijos SDK rinkiniuose, REST API, `azd`
> ir **„Foundry Toolkit“, skirtą VS Code** — jų **nėra** šiame kurse naudojamoje fiksuotoje `azure-ai-projects` versijoje.
> Laikykite aukščiau pateiktą fragmentą Kūrimo etapo pavyzdžiu; jei norite atlikti veiksmus sąsajoje,
> sukurkite įrankių rinkinį **„Foundry“ portale** arba **„Foundry Toolkit“**. Toliau aprašytas
> **Naudojimo** etapas veikia su šiuo metu kurse naudojamu fiksuotu SDK.

---

## 4. Naudokite įrankių rinkinį savo agente

Įrankių rinkinys pateikia **MCP galinį punktą**. Galimi du šablonai:

| Vaidmuo | Galinis punktas | Kada naudoti |
|------|----------|-------------|
| **Įrankių rinkinio naudotojas** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Agentams prijungti. Visada pateikia **numatytąją versiją**. |
| **Įrankių rinkinio kūrėjas** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Konkrečiai versijai išbandyti prieš ją paskelbiant numatytąja. |

> **Prijunkite agentus prie *naudotojo* galinio punkto.** Kadangi jis visada pateikia numatytąją versiją, galite
> paskelbti naujas versijas **nekeisdami agento kodo ir jo iš naujo neįdiegdami**.

### Integravimas su „Microsoft Agent Framework“ priglobtu agentu

Prisiminkite, kad 4 pamokos agentas pridėjo vieną tiesiogiai įrašytą MCP įrankį naudodamas `client.get_mcp_tool(...)`. Naudojant
„Toolbox“, vietoje to pakanka nukreipti **vieną** `MCPStreamableHTTPTool` į įrankių rinkinio galinį punktą — agentas
gaus **visus** įrankių rinkinio įrankius, valdomus centralizuotai:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

Atitinkamas `.env` (pastaba: naudokite **dabartinį** modelį, pavyzdžiui, `gpt-5.1`, o **ne** nebenaudojamą
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Pirmiausia patikrinkite.** Prieš prijungdami visą agentą, prijunkite MCP kliento SDK (`pip install mcp`) prie
> konkrečios **versijos** galinio punkto ir išvardykite įrankius, kad patvirtintumėte, jog jie įkeliami taip, kaip tikėtasi.

### Paleiskite naudojimo pavyzdį

Šioje pamokoje pateikiamas paleidžiamas naudojimo pusės pavyzdys [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). Jame naudojamas
tas pats `FoundryChatClient.get_mcp_tool(...)` šablonas, kurį išmokote 2 pamokoje, tačiau vienas
MCP įrankis nukreipiamas į jūsų **įrankių rinkinio** galinį punktą — taigi agentas gauna visus valdomus įrankių rinkinio įrankius:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Atidarykite išspausdintą `http://localhost:8096` URL ir užduokite klausimą, kuriam atsakyti reikia vieno iš jūsų
įrankių rinkinio įrankių. Pridėkite įrankį į įrankių rinkinį arba jį atnaujinkite ir užduokite klausimą dar kartą — **nekeisdami šio
kodo** — kad pamatytumėte centralizuotą valdymą ir versijavimą.

---

## 5. Versijavimas: saugiai pristatykite įrankių pakeitimus

Įrankių rinkinio versijavimas leidžia aiškiai kontroliuoti, kada pakeitimai įsigalioja:

1. **Sukurkite** naują įrankių rinkinio versiją su atnaujintu įrankių rinkiniu.
2. **Išbandykite** ją konkrečiai versijai skirtame (kūrėjo) galiniame punkte.
3. Kai būsite pasiruošę, **paskelbkite** ją kaip `default_version`.

Kiekvienas agentas, prijungtas prie **naudotojo** galinio punkto, automatiškai pradeda naudoti paskelbtą versiją — **nereikia
keisti kodo ar iš naujo diegti**. (Pirmoji sukurta versija automatiškai paskelbiama kaip numatytoji.)

Tai įrankių valdymo atitikmuo „blue/green“ diegimui: pakeitimą patikrinate atskirai,
tada vienu veiksmu pakeičiate numatytąją versiją visiems naudotojams.

---

## 6. Valdymas: kaip „Toolbox“ pagerina kontrolę

„Toolbox“ **valdomas pagal numatytąsias nuostatas**. Turėtumėte žinoti šias valdymo priemones:

- **RBAC.** Suteikite kiekvienai tapatybei projekto **„Foundry User“** vaidmenį: **kūrėjui**, kuris
  tvarko įrankių rinkinio versijas, **agento valdomai tapatybei** (kai priglobti agentai iškviečia įrankius
  vykdymo metu) ir, naudojant „OAuth“ srautus, **galutiniam naudotojui**, kurio tapatybė naudojama kaip tarpinė.
- **Centralizuoti kredencialai.** Įrankių kredencialai saugomi „Foundry“ **jungtyse**, o ne agento kode
  ar `.env` failuose. Platforma juos įterpia ir atnaujina atpažinimo raktus vykdymo metu.
- **Apsaugos priemonės (RAI strategija).** Pridėkite įrankių rinkinio versijai įvardytą atsakingo DI strategiją naudodami
  `policies.rai_config.rai_policy_name`. Ji veikia **įrankių rinkinio lygmeniu**, nepriklausomai nuo bet kokio
  modelio lygmens turinio filtro, ir tikrina įrankių įvestis bei išvestis.
- **MCP patvirtinimas.** Kiekvieno įrankio `require_approval` nustato, ar MCP įrankio iškvietimui reikia patvirtinimo —
  tai ta pati patvirtinimo darbo eigos sąvoka, kurią matėte [5 pamokos §7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Privatus tinklas.** „Toolbox“ palaiko virtualiojo tinklo konfigūracijas įmonėms, kurios
  užtikrina, kad srautas liktų jų tinkle.
- **Matomumas.** Kadangi įrankiai kataloguojami centralizuotai, pagaliau galite matyti, kokie įrankiai
  yra ir kas juos naudoja.

---

## Praktinės užduotys

1. **Pertvarkykite 4 pamokos agentą.** 4 pamokos agente „Microsoft Learn“ MCP įrankis įrašytas tiesiogiai. Aprašykite, kaip
   perkeltumėte šį įrankį į `agent-tools` įrankių rinkinį ir nukreiptumėte `main.py` į įrankių rinkinio naudotojo
   galinį punktą. Kas pasikeistų `main.py`? Ko jame nebeliktų?
2. **Suplanuokite versijos atnaujinimą.** Reikia įtraukti žiniatinklio paieškos įrankį į naudojamą įrankių rinkinį, kuriuo naudojasi penki
   agentai. Aprašykite kūrimo → tikrinimo → paskelbimo seką ir paaiškinkite, kodėl nė vieno iš penkių agentų
   nereikia įdiegti iš naujo.
3. **Parinkite autentifikavimo tapatybes.** Priglobtam agentui, kuris per įrankių rinkinį iškviečia „OAuth“ pagrindu veikiantį MCP įrankį,
   išvardykite, kurioms tapatybėms reikia **„Foundry User“** vaidmens ir kodėl.
4. **Apsaugos priemonės taikymo vieta.** Paaiškinkite, kuo skiriasi modelio lygmens turinio filtras ir
   įrankių rinkinio apsaugos priemonė, ir pateikite vieną atvejį, kai konkrečiai reikia įrankių rinkinio apsaugos priemonės.

---

## Ištekliai

- [Įrankių rinkinio kūrimas, tikrinimas ir diegimas „Foundry“](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Įrankių katalogas — „Foundry Agent Service“](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [„Microsoft Agent Framework“ — „Microsoft Foundry“ teikėjas (įrankiai)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Apsaugos priemonių apžvalga](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Darbo su „Foundry“ pradžia VS Code („Foundry Toolkit“)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Modelio konteksto protokolas](https://modelcontextprotocol.io/)

---

**Ankstesnė:** [5 pamoka — Gamybinėje aplinkoje veikiantys priglobti agentai](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Kita:** [7 pamoka — Keli agentai ir A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->