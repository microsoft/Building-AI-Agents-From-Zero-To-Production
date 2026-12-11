# 6 pamoka: Microsoft Toolbox — valdomi agentų įrankiai

Autorius: [5 pamoka](../lesson-5-hosted-agents-production/README.md) jūsų priglobtas agentas veikia
gamybinėje aplinkoje, užtikrinant organizacijai reikalingą saugyklos ir valdymo lygį. Tačiau prisiminkime
4 pamokos agentą: visi įrankiai buvo **įrašyti tiesiai į kodą** įskaitant `main.py` Microsoft Learn MCP URL,
failų paieškos vektorinę saugyklą ir kitus. Tai tinka vienam agentui. Tačiau taip **ne** įmanoma plėstis iki
organizacijos, kurioje yra dešimtys agentų ir komandų.

Šioje pamokoje pristatomas **Microsoft Toolbox**: Foundry būdas apibrėžti atrinktą
įrankių rinkinį **vieną kartą,**, valdyti juos **centralizuotai**, ir pateikti bet kuriam agentui per vieną **valdomą
galinį tašką**. Paslauga [Toolbox paslauga yra visuotinai prieinama](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
atskirų įrankių ir klientų integracijų leidimo būsena gali skirtis.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti, kokią įrankių išsibarstymo problemą sprendžia Toolbox.
- Apibūdinti, kaip kurti, rasti, naudoti ir valdyti Toolbox įrankius.
- **Sukurti** Toolbox versiją naudojant Foundry SDK.
- **Naudoti** Toolbox iš vietinio Microsoft Agent Framework agento per vieną MCP galinį tašką.
- Taikyti **versijų kūrimą** įrankių pakeitimams diegti nekeičiant agento kodo ir jo iš naujo neįdiegiant.
- Taikyti **valdymo**: RBAC, prisijungimo duomenų įterpimo ir apsaugos mechanizmų (RAI) strategijas.

---

## Būtinosios sąlygos

1. Baigta [4 pamoka](../lesson-4-agentdeployment/README.md) ir pageidautina
   [5 pamoka](../lesson-5-hosted-agents-production/README.md).
2. „Microsoft Foundry“ **„Microsoft Foundry“** projektas, kuriame turite teisę kurti ir valdyti Toolbox išteklius.
3. **Azure CLI** autentifikuotas: `az login`. Pavyzdyje prašoma prieigos raktų, skirtų
   `https://ai.azure.com/.default` naudojant jūsų kūrėjo tapatybę.
4. **Python 3.12+** su įdiegtomis kurso priklausomybėmis (`python -m pip install -r requirements.txt`
   iš saugyklos šakninio katalogo).
5. Modelio diegimas (pavyzdžiui `gpt-5.1`). Šakniniame kataloge `.env`nustatykite `FOUNDRY_PROJECT_ENDPOINT`
   į savo projekto galinį tašką, o `FOUNDRY_MODEL` į **diegimo pavadinimą**.

---

## 1. Problema: įrankių išsibarstymas

Vienas agentas gali priklausyti nuo daugybės įrankių — REST API, MCP serverių, jungčių ir srautų — kurių kiekvienas
turi atskirą autentifikavimo modelį ir už jį atsakingą komandą. Plečiant mastą visoje organizacijoje:

- Komandos **iš naujo įgyvendina tuos pačius įrankius** kiekviena savarankiškai.
- **Prisijungimo duomenys dubliuojami** skirtinguose agentuose ir saugyklose.
- **Valdymas tampa nenuoseklus** — kiekvienas agentas atskirai taiko (arba pamiršta) strategiją.
- Be to, **trūksta matomumo** apie tai, kokie įrankiai yra ir kas juos naudoja.

Kūrėjų darbas stringa — ne dėl to, kad modeliai nepajėgūs, o todėl, kad **įrankių integravimas tampa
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

Įmonės jau turi infrastruktūrą — šliuzus, prisijungimo duomenų saugyklas, strategijas ir stebėsenos priemones.
Trūko patogios kūrimo aplinkos, kuri visa tai supakuotų į **pakartotinai naudojamą,
randamą ir pagal numatytuosius nustatymus valdomą sprendimą**. Tai ir yra Toolbox.

---

## 2. Kas yra Toolbox

„ **Toolbox** “ yra **valdomas Foundry išteklius**. Apibrėžiate atrinktą įrankių rinkinį vieną kartą, valdote
jį centralizuotai Foundry ir pateikiate per **vieną su MCP suderinamą galinį tašką** kurį gali naudoti bet kuris
agentas. Vykdymo metu platforma tvarko **prisijungimo duomenų įterpimą, prieigos raktų atnaujinimą ir
įmonės strategijų vykdymą**.

Kadangi Toolbox yra valdomas išteklius, galite pridėti, pašalinti ar iš naujo sukonfigūruoti įrankius **nekeisdami
agento kodo** — agentas visada jungiasi prie to paties galinio taško.

Dokumente [„Toolbox“ apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
aprašyti keturi darbo su įrankiais būdai:

| Sritis | Ką suteikia |
|--------|-----------------|
| **Kūrimas** | Pasirinkite įrankius, sukonfigūruokite jų ryšius ir publikuokite versiją. |
| **Paieška** | Naudokite įrankių paiešką, kad rastumėte tinkamus įrankius, neįtraukdami kiekvieno aprašo į kiekvieną modelio užklausą. |
| **Naudojimas** | Prijunkite agentą prie vieno su MCP suderinamo galinio taško, kad jis galėtų rasti įrankius ir juos iškviesti. |
| **Valdymas** | Centralizuotai tvarkykite prieigą, strategijas ir versijų perkėlimą į aktyvią aplinką. |

Naudojimo sąsaja yra **atvira:**: Toolbox gali naudoti bet kuri su MCP suderinama vykdymo aplinka ar klientas —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio arba
pasirinktinis kodas.

Toolbox galima naudoti su įvairių tipų agentais; jie nėra skirti vien priglobtiems agentams.
Raginimo agentas, naudojantis Microsoft Copilot aplinką, **(peržiūros versijoje,)** gali iškviesti Toolbox, tačiau jo paties
egzemplioriaus tapatybei reikia **Foundry User** vaidmens projekte, atskirai nuo jūsų vartotojo vaidmens.
Priskirkite šį vaidmenį tik sukūrę agentą; žr.
[būtinas aplinkos tapatybės sąlygas](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox galimi įrankių tipai

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill nuorodos (peržiūros versijoje), taip pat
**Guardrail (RAI) strategija,** taikoma Toolbox lygmeniu.

> **Patarimas:** Naudokite skirtingus pavadinimus ir aiškius aprašus, kad modelis galėtų atskirti panašius įrankius.
> Peržiūrėkite [Toolbox vadovą](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ir sužinokite apie įrankių, regionų, modelių ir klientų palaikymą.

---

## 3. Toolbox kūrimas

Naudodami kurso `azure-ai-projects` paketą, pasirinkite `project.toolboxes.create_version` ir konkrečią Toolbox įrankių klasę. Toliau pateiktame pavyzdyje publikuojama versija, kurioje yra tik skaitymui skirta
Microsoft Learn dokumentacijos paieška.
Ją paleidus duomenys įrašomi į jūsų Foundry projektą. **Jei jau**. turite Toolbox, praleiskite šį veiksmą ir naudokite jo vartotojo galinį tašką.
Viešajam Learn MCP serveriui nereikia prisijungimo duomenų prie tolesnės paslaugos. Jei serveris apsaugotas,

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

sukonfigūruokite Foundry
jungtį **ir nurodykite jos** ; nedėkite API `project_connection_id`rakto į agentą. Toolbox taip pat galite valdyti naudodami REST API,
arba Foundry Toolkit. `azd`4. Toolbox naudojimas iš agento

---

## Toolbox pateikia

MCP galinį tašką **Yra du naudojimo būdai:**. Vaidmuo

| Galinio taško tipas | Kada naudoti | Toolbox vartotojas |
|------|----------|-------------|
| **Prijunkite agentus. Visada pateikiama** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | numatytoji versija **Toolbox kūrėjas**. |
| **Prieš aktyvuodami išbandykite konkrečią versiją.** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Prijunkite agentus prie |

> **vartotojo *galinio taško* Kadangi jame visada pateikiama numatytoji versija, galite.** aktyvuoti naujas versijas
> nekeisdami agento kodo ir neįdiegdami jo iš naujo **Vietinio agento prijungimas**.

### naudoja

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) , pateikiamą išankstinio leidimo `FoundryToolbox`paketo. Skirtingai nuo priglobto MCP įrankio, kurį iškviečia modelio tarnyba,
šis adapteris veikia jūsų agento procese. Jis autentifikuoja `agent-framework-foundry-hosting` ir
įrankių paiešką, ir jų iškvietimus **bei susieja kiekvieno Toolbox įrankio patvirtinimo parametrus su Agent Framework patvirtinimo užklausomis.** Nustatykite šiuos kintamuosius šakniniame
. Naudokite savo Toolbox patikimą HTTPS galinį tašką:

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

adapteris į šį URL siunčia Foundry turėtojo prieigos raktą. `.env`Pirmiausia patikrinkite
Naudodami autentifikuotą MCP klientą su konkrečiai versijai skirtu

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **galiniu tašku ir.** patikrinkite įrankių pavadinimus. Sąrašo gavimas patvirtina, kad įrankiai randami, bet ne jų pasiekiamumą: prieš aktyvuodami versiją išbandykite **tik skaitymui skirtą įrankio iškvietimą.** Vartojimo pavyzdžio paleidimas
> `tools/list` Iš saugyklos šakninio katalogo:
> Atidarykite vietinį DevUI URL, nurodytą 8096 prievadui.

### Jei paprašoma, naudokite terminale parodytą DevUI prieigos raktą; jis galioja tik šiai vietinei sesijai. Pavyzdžiui, paprašykite „Microsoft Learn ieškoti Foundry Toolbox būtinųjų sąlygų“. Prieš patvirtindami paiešką peržiūrėkite įrankio pavadinimą ir argumentus. Jei įrankių paieška ar iškvietimas grąžina

arba

```bash
python lesson-6-toolbox/toolbox_agent.py
```

, patikrinkite, kuri tapatybė pasiekia Toolbox ir atskirai — kuri jungtis pasiekia jo tolesnę paslaugą. **8096**. Norėdami patikrinti pavyzdžio sąranką
be Azure
paleiskite
Jame naudojamas ciklinis MCP serveris ir sintetinis prieigos raktas, o ne Foundry projektas. `401` 5. Versijų kūrimas: saugus įrankių pakeitimų diegimas `403`Toolbox versijų kūrimas leidžia aiškiai valdyti, kada pakeitimai įsigalioja:
Sukurkite

naują Toolbox versiją su atnaujintu įrankių rinkiniu. **Išbandykite**, ją su konkrečiai versijai skirtu `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
kūrėjo

---

## galiniu tašku.

Aktyvuokite

1. **ją naudodami** kai būsite pasiruošę.
2. **Kiekvienas agentas, prijungtas prie** vartotojo (galinio taško, automatiškai pradeda naudoti aktyvuotą versiją —) nereikia
3. **keisti kodo ar iš naujo diegti** Pirmoji sukurta versija automatiškai aktyvuojama kaip numatytoji. `default_version` Tai įrankių valdymo atitikmuo „blue-green“ diegimui: pakeitimą patikrinate atskirai,

tada vienu metu pakeičiate numatytąją versiją visiems vartotojams. **6. Valdymas: kaip Toolbox pagerina kontrolę** Toolbox yra **valdomas pagal numatytuosius nustatymus
Štai svarbiausi valdymo būdai:**. (RBAC)

Priskirkite/Foundry User
vaidmenį Toolbox projekto kūrėjui, kuris

---

## valdo

versijas, o naudojant OAuth srautus — kiekvienam **galutiniam vartotojui,**. kurio tapatybė perduodama.

- **Raginimo agentams šį vaidmenį taip pat reikia priskirti jų egzemplioriaus tapatybei. Priglobtų agentų atveju.** patikrinkite skambinančią tapatybę ir jungties autentifikavimo reikalavimus, o ne manykite, **kad jūsų kūrėjo teisės galioja ir vykdymo aplinkoje.** Centralizuoti prisijungimo duomenys **Įrankių prisijungimo duomenys saugomi Foundry** jungtyse,
  o ne agento kode **ar** failuose. Platforma juos įterpia ir vykdymo metu atnaujina prieigos raktus.
  Apsaugos mechanizmai
  RAI strategija
  Prie Toolbox versijos pridėkite pavadintą atsakingo DI strategiją naudodami
- **. Ji veikia.** Toolbox lygmeniu **nepriklausomai nuo bet kokio**, modelio lygmens turinio filtro, tikrindama įrankių įvestis ir išvestis.
  MCP patvirtinimas `.env` pateikia kiekvieno įrankio strategijos informaciją. Toolbox galinis taškas
- **ne (blokuoja).** šį veiksmą:
  `policies.rai_config.rai_policy_name`agento vykdymo aplinka **prieš kiekvieną iškvietimą turi sustabdyti procesą ir palaukti naudotojo sprendimo. Neperrašykite adapterio metaduomenų strategijos bendru nustatymu „niekada nereikalauti“. Žr.**, Įrankio patvirtinimo užtikrinimas
  Privatusis tinklas
- **Toolbox palaiko virtualiojo tinklo konfigūracijas įmonėms, kurios.** `tools/list` nori, kad srautas liktų jų tinkle. **Matomumas**
  Kadangi įrankiai centralizuotai kataloguojami, pagaliau galima matyti, kokie įrankiai `tools/call` yra ir kas juos naudoja. `require_approval="always"`Praktinės užduotys **Pertvarkykite 4 pamokos pavyzdį** 4 pamokos agentas tiesiogiai įrašo Microsoft Learn MCP įrankį. Nubrėžkite, kaip
  perkeltumėte šį įrankį į
  Toolbox ir nukreiptumėte [į Toolbox vartotojo](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **galinį tašką. Kas pasikeičia.** ? Kas ten nebesaugoma?
  Suprojektuokite versijos atnaujinimą
- **Reikia įtraukti Web Search įrankį į aktyvų Toolbox, kurį naudoja penki.** agentai. Aprašykite kūrimo → testavimo → aktyvavimo eigą ir paaiškinkite, kodėl nė vieno iš penkių agentų nereikia diegti iš naujo.
  Pasirinkite autentifikavimo tapatybes

---

## Priglobtam agentui iškviečiant OAuth pagrįstą MCP įrankį per

1. **Toolbox, išvardykite, kurioms tapatybėms reikia.** Foundry User
   vaidmens ir kodėl. `agent-tools` Apsaugos strategijos vieta `main.py` Paaiškinkite, kuo modelio lygmens turinio filtras skiriasi nuo
   Toolbox apsaugos strategijos, ir pateikite atvejį, kai konkrečiai reikia Toolbox strategijos. `main.py`Susijusi tema: įgūdžiai
2. **Toolbox bendrina.** įrankius
   dalykus, kuriuos agentas gali iškviesti
   . O
3. **įgūdis.** bendrina
   instrukcijas **— versijuotą žinių paketą, kuriuo vadovaujasi agentas.** 14 pamokoje
4. **peržiūros versijoje.** palyginami šie du sprendimai ir parodoma, kaip kurti įgūdį bei tvarkyti jo versijas.
   Ištekliai

---

## Toolbox kūrimas, testavimas ir diegimas Foundry

Įrankių katalogas — Foundry Agent Service **Microsoft Agent Framework — Microsoft Foundry teikėjas** (įrankiai)Apsaugos mechanizmų apžvalga **Darbo su Foundry pradžia programoje VS Code** Foundry Toolkit **Model Context Protocol** (Foundry Agent Service apžvalga). [Raginimo agentai Foundry Agent Service](../lesson-14-memory-and-skills/README.md) (Microsoft Copilot aplinkos naudojimas su raginimo agentais) peržiūros versija

---

## Microsoft Copilot aplinkos pranešimas ir priglobtų agentų atsparumas

- [Microsoft Copilot aplinka pagrįsti agentai Copilot Studio aplinkoje](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Toolbox kūrimas, testavimas ir diegimas Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Įrankių katalogas — Foundry Agent Service (Microsoft Agent Framework — Microsoft Foundry teikėjas)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [įrankiai](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Apsaugos mechanizmų apžvalga (Darbo su Foundry pradžia programoje VS Code)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Foundry Toolkit](https://modelcontextprotocol.io/)
- [Model Context Protocol](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Raginimo agentai Foundry Agent Service (Microsoft Copilot aplinkos naudojimas su raginimo agentais)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [peržiūros versija](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot aplinkos pranešimas ir priglobtų agentų atsparumas](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Palyginkite deklaratyviuosius ir pasirinktinius „Microsoft 365 Copilot“ agentus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [„Microsoft Agent Framework“ integracija su „Foundry Agent Service“](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Ankstesnė:** [5 pamoka — gamybinėje aplinkoje talpinami agentai](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Kita:** [7 pamoka — keli agentai ir A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->