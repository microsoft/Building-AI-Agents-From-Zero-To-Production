# 6 pamoka&#58; „Microsoft Toolbox“ — valdomi įrankiai agentams

Autorius [5 pamoka](../lesson-5-hosted-agents-production/README.md) vykdomas jūsų priglobtas agentas
gamybinėje aplinkoje su jūsų organizacijai reikalinga saugyklos ir valdymo konfigūracija&#46; Tačiau prisiminkite
4 pamokos agentą&#58; kiekvienas įrankis buvo **įkoduotas** į `main.py` — Microsoft Learn MCP URL,
failų paieškos vektorinė saugykla ir t&#46; t&#46; Tai veikia vienam agentui&#46; Tačiau tai **ne** plečiasi iki
organizacijos, kurioje yra dešimtys agentų ir komandų&#46;

Šioje pamokoje pristatomas **Microsoft Toolbox**: — Foundry būdas apibrėžti kuruojamą
įrankių rinkinį **vieną kartą,**, valdyti juos **centralizuotai**, ir pateikti bet kuriam agentui per **vieną
valdomą galinį punktą**. Paslauga [„Toolbox“ yra visuotinai prieinama](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
atskirų įrankių ir klientų integracijų leidimo būsena gali skirtis&#46;

## Mokymosi tikslai

Baigę šią pamoką galėsite&#58;

- Paaiškinti, kokią įrankių gausėjimo problemą sprendžia „Toolbox“&#46;
- Apibūdinti, kaip kurti, aptikti, naudoti ir valdyti „Toolbox“ įrankius&#46;
- **Sukurti** įrankių rinkinio versiją naudojant „Foundry“ SDK&#46;
- **Naudoti** įrankių rinkinį iš vietinio „Microsoft Agent Framework“ agento per vieną MCP galinį punktą&#46;
- Taikyti **versijų valdymą** įrankių pakeitimams pateikti nekeičiant agento kodo ir jo iš naujo neįdiegiant&#46;
- Taikyti **valdymo**: RBAC, kredencialų įterpimo ir apsaugos priemonių (RAI) strategijas&#46;

---

## Būtinosios sąlygos

1. Baigta [4 pamoka](../lesson-4-agentdeployment/README.md) ir, pageidautina,
   [5 pamoka](../lesson-5-hosted-agents-production/README.md).
2. „Microsoft Foundry“ **projektas** su leidimu kurti ir valdyti įrankių rinkinio išteklius&#46;
3. **„Azure CLI“** autentifikuota&#58; `az login`&#46; Pavyzdyje prašoma prieigos raktų, skirtų
   `https://ai.azure.com/.default` naudojant jūsų kūrėjo tapatybę&#46;
4. **Python 3.12+** su įdiegtomis kurso priklausomybėmis (`python -m pip install -r requirements.txt`
   iš saugyklos šakninio katalogo).
5. Modelio diegimas (pavyzdžiui, `gpt-5.1`)&#46; Šakniniame kataloge `.env`nustatykite `FOUNDRY_PROJECT_ENDPOINT`
   į savo projekto galinį punktą, o `FOUNDRY_MODEL` į **diegimo pavadinimą**.

---

## 1&#46; Problema&#58; įrankių gausa

Vienas agentas gali priklausyti nuo daugelio įrankių — REST API, MCP serverių, jungčių ir srautų — kurių kiekvienas
turi savo autentifikavimo modelį ir už jį atsakingą komandą&#46; Plečiant sprendimą visoje organizacijoje&#58;

- Komandos **iš naujo įgyvendina tuos pačius įrankius** savarankiškai&#46;
- **Kredencialai dubliuojami** agentuose ir saugyklose&#46;
- **Valdymas tampa nenuoseklus** — kiekvienas agentas pats taiko (arba pamiršta) strategiją&#46;
- Be to, **trūksta matomumo** apie tai, kokie įrankiai yra ir kas juos naudoja&#46;

Kūrėjų darbas stringa — ne todėl, kad modeliai būtų nepakankamai pajėgūs, o todėl, kad **įrankių integravimas tampa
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

Įmonės jau turi infrastruktūrą — šliuzus, kredencialų saugyklas, strategijas ir stebėsenos priemones&#46;
Trūko kūrėjams skirtos patirties, kuri visa tai supakuotų į ką nors **pakartotinai naudojamo,
aptinkamo ir pagal numatytuosius nustatymus valdomo**. Tai ir yra „Toolbox“&#46;

---

## 2&#46; Kas yra „Toolbox“

„ **Toolbox** “ yra **valdomas „Foundry“ išteklius**. Vieną kartą apibrėžiate kuruojamą įrankių rinkinį, tvarkote
jį centralizuotai „Foundry“ aplinkoje ir pateikiate per **vieną su MCP suderinamą galinį punktą,** kurį gali naudoti bet kuris
agentas&#46; Vykdymo metu platforma pasirūpina **kredencialų įterpimu, prieigos raktų atnaujinimu ir
įmonės strategijų vykdymu**.

Kadangi įrankių rinkinys yra valdomas išteklius, įrankius galite pridėti, pašalinti arba perkonfigūruoti **nekeisdami
agento kodo** — agentas visada jungiasi prie to paties galinio punkto&#46;

„ [Toolbox“ apžvalgoje](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
aprašomi keturi darbo su įrankiais būdai&#58;

| Sritis | Ką suteikia |
|--------|-----------------|
| **Kūrimas** | Pasirinkite įrankius, sukonfigūruokite jų ryšius ir publikuokite versiją&#46; |
| **Aptikimas** | Naudokite įrankių paiešką, kad rastumėte tinkamus įrankius, nepateikdami kiekvienos apibrėžties kiekvienoje modelio užklausoje&#46; |
| **Naudojimas** | Prijunkite agentą prie vieno su MCP suderinamo galinio punkto, kad jis galėtų aptikti įrankius ir juos iškviesti&#46; |
| **Valdymas** | Centralizuotai tvarkykite prieigą, strategijas ir versijų perkėlimą į numatytąją&#46; |

Naudojimo sąsaja yra **atvira**: įrankių rinkinį gali naudoti bet kuri su MCP suderinama vykdymo aplinka ar klientas —
„Microsoft Agent Framework“, „LangGraph“, „GitHub Copilot“, „Claude Code“, „Microsoft Copilot Studio“ arba
pasirinktinis kodas&#46;

Įrankių rinkiniai bendrinami tarp skirtingų tipų agentų, jie nėra skirti tik priglobtiems agentams&#46;
Raginimų agentas, naudojantis „Microsoft Copilot“ karkasą, **(peržiūros)** versijoje gali iškviesti įrankių rinkinį, tačiau jo paties
egzemplioriaus tapatybei reikia priskirti projekto **„Foundry User“** vaidmenį, atskirai nuo jūsų naudotojo vaidmens&#46;
Priskirkite šį vaidmenį tik sukūrę agentą; žr&#46;
[karkaso tapatybės būtinosios sąlygos](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Įrankių tipai, kuriuos gali turėti įrankių rinkinys

„Web Search“ · MCP · „Azure AI Search“ · „Code Interpreter“ · „File Search“ · „OpenAPI“ · **„Agent&#45;to&#45;Agent“
(A2A)** · „Fabric IQ“ · „Tool Search“ · „Work IQ“ · naršyklės automatizavimas · įgūdžių nuorodos (peržiūros)versijoje, taip pat
**apsaugos priemonė (RAI) strategija,** taikoma įrankių rinkinio lygmeniu&#46;

> **Patarimas:** Naudokite skirtingus pavadinimus ir aiškius aprašus, kad modelis galėtų atskirti panašius įrankius&#46;
> Informacijos apie [įrankių rinkinio vadovą](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ir įrankių palaikymą pagal įrankį, regioną, modelį bei klientą rasite čia&#46;

---

## 3&#46; Įrankių rinkinio kūrimas

Naudodami kurso `azure-ai-projects` paketą, naudokite `project.toolboxes.create_version` ir įrankių rinkiniams skirtą įrankio klasę&#46; Toliau pateiktame pavyzdyje publikuojama versija, kurioje yra tik skaitymo
„Microsoft Learn“ dokumentacijos paieška&#46;
Paleidus šį pavyzdį, įrašoma į jūsų „Foundry“ projektą&#46; **Jei jau**. turite įrankių rinkinį, praleiskite šį veiksmą ir naudokite jo vartotojo galinį punktą&#46;
Viešajam „Learn“ MCP serveriui nereikia tolesnio kredencialo&#46; Jei naudojate apsaugotą serverį,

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

sukonfigūruokite „Foundry“
ryšį **ir nurodykite jo** ; neįrašykite API `project_connection_id`rakto į agentą&#46; Įrankių rinkinius taip pat galite valdyti naudodami REST API,
arba „Foundry Toolkit“&#46; `azd`4&#46; Įrankių rinkinio naudojimas agente

---

## Įrankių rinkinys pateikia

MCP galinį punktą **Yra du naudojimo būdai&#58;**. Vaidmuo

| Galinis punktas | Kada naudoti | Įrankių rinkinio vartotojas |
|------|----------|-------------|
| **Prijunkite agentus&#46; Visada pateikia** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | numatytąją versiją **Įrankių rinkinio kūrėjas**. |
| **Išbandykite konkrečią versiją prieš perkeldami ją į numatytąją&#46;** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Prijunkite agentus prie |

> **vartotojo *galinio punkto* Kadangi jame visada pateikiama numatytoji versija, galite.** perkelti naujas versijas į numatytąją
> nekeisdami agento kodo ir jo neįdiegdami iš naujo **Vietinio agento prijungimas**.

### naudoja

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) , pateikiamą `FoundryToolbox`išankstinio leidimo
paketo&#46; Skirtingai nei modelio tarnybos iškviečiamas priglobtas MCP įrankis, `agent-framework-foundry-hosting` šis adapteris veikia jūsų agento procese&#46; Jis autentifikuoja
ir **įrankių aptikimą, ir įrankių iškvietimus** bei susieja kiekvieno įrankio patvirtinimo parametrus su „Agent Framework“ patvirtinimo užklausomis&#46;
Nustatykite šiuos kintamuosius šakniniame kataloge

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

&#46; Naudokite patikimą jūsų įrankių rinkinio HTTPS galinį punktą&#58; `.env`adapteris siunčia šiuo URL „Foundry“ nešėjo prieigos raktą&#46;
Pirmiausia patikrinkite

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Naudokite autentifikuotą MCP klientą su konkrečios versijos.** galiniu punktu ir **patikrinkite įrankių pavadinimus&#46; Sąrašas įrodo, kad aptikimas veikia, bet ne tai, kad veikia tolesnė prieiga&#58; prieš perkeldami versiją į numatytąją išbandykite** tik skaitymo įrankio iškvietimą&#46;
> `tools/list` Vartojimo pavyzdžio paleidimas
> Iš saugyklos šakninio katalogo&#58;

### Atidarykite vietinį „DevUI“ URL, nurodytą prievadui

Jei prašoma, naudokite terminale nurodytą „DevUI“ prieigos raktą; jis skirtas tik šiai vietinei sesijai&#46; Pateiktame pavyzdyje paprašykite&#58; „Ieškokite „Microsoft

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Learn“ informacijos apie būtinas įrankių rinkinio „Foundry“ sąlygas&#46;“ Prieš **8096**. patvirtindami paiešką, peržiūrėkite įrankio pavadinimą ir argumentus&#46; Jei aptikimas arba iškvietimas grąžina
arba
, patikrinkite, kuri tapatybė
pasiekia įrankių rinkinį ir atskirai — kuris ryšys pasiekia jo tolesnę paslaugą&#46; `401` Pavyzdžio konfigūracijai patikrinti `403`be „Azure“
paleiskite

Jis naudoja grįžtamojo ryšio MCP serverį ir sintetinį prieigos raktą, o ne „Foundry“ projektą&#46; **5&#46; Versijų valdymas&#58; saugiai pateikite įrankių pakeitimus**, Įrankių rinkinio versijų valdymas leidžia aiškiai nustatyti, kada pakeitimai įsigalioja&#58; `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Sukurkite

---

## naują įrankių rinkinio versiją su atnaujintu įrankių rinkiniu&#46;

Išbandykite

1. **ją konkrečiai versijai skirtame** kūrėjo
2. **galiniame punkte&#46;** Perkelkite (ją į) numatytąją versiją, kai būsite pasirengę&#46;
3. **Kiekvienas agentas, prijungtas prie** vartotojo `default_version` galinio punkto, automatiškai pradeda naudoti į numatytąją perkeltą versiją —

jokių **kodo pakeitimų ir jokio diegimo iš naujo** Pirmoji sukurta versija automatiškai perkeliama į numatytąją&#46; **Tai įrankių valdymo atitikmuo mėlynosios ir
žaliosios versijos diegimui&#58; pakeitimą patikrinate izoliuotoje aplinkoje,**. (tada vienu metu pakeičiate numatytąją versiją visiems vartotojams&#46;)

6&#46; Valdymas&#58; kaip „Toolbox“ pagerina kontrolę/„Toolbox“ yra
valdomas pagal numatytuosius nustatymus

---

## Štai pagrindinės valdymo priemonės, kurias verta žinoti&#58;

RBAC **Priskirkite projekto „Foundry User“**. vaidmenį įrankių rinkinio kūrėjui, kuris

- **valdo versijas, o naudojant OAuth srautus — kiekvienam.** galutiniam naudotojui, **kurio tapatybė naudojama kaip tarpinė&#46;** Raginimų agentams šį vaidmenį taip pat reikia priskirti jų egzemplioriaus tapatybei&#46; Jei agentai priglobti, **patikrinkite iškvietimo tapatybės ir ryšio autentifikavimo reikalavimus, o ne manykite,** kad jūsų kūrėjo teisės taikomos ir vykdymo aplinkoje&#46;
  Centralizuoti kredencialai **Įrankių kredencialai saugomi „Foundry“** ryšiuose,
  o ne agento kode
  arba failuose&#46; Platforma juos įterpia ir vykdymo metu atnaujina prieigos raktus&#46;
  Apsaugos priemonės
- **RAI strategija.** Priskirkite pavadintą atsakingojo DI strategiją įrankių rinkinio versijai naudodami **&#46; Ji veikia**, įrankių rinkinio lygmeniu,
  nepriklausomai nuo bet kokio `.env` modelio lygmens turinio filtro; ji tikrina įrankių įvestis ir išvestis&#46;
- **MCP patvirtinimas (nurodo kiekvieno įrankio strategiją&#46; Įrankių rinkinio galinis punktas).** pats
  `policies.rai_config.rai_policy_name`neblokuoja **iškvietimų**, &#58;
  agento vykdymo aplinka
- **turi pristabdyti veikimą ir laukti.** `tools/list` naudotojo sprendimo prieš kiekvieną iškvietimą&#46; Nepakeiskite adapterio metaduomenų strategijos universaliu nustatymu „niekada nereikalauti“&#46; Žr&#46; **Įrankių patvirtinimo vykdymas**
  Privatusis tinklas `tools/call` „Toolbox“ palaiko virtualiųjų tinklų konfigūracijas įmonėms, kurios `require_approval="always"`nori, kad srautas liktų jų tinkle&#46; **Matomumas** Kadangi įrankiai kataloguojami centralizuotai, pagaliau galite matyti, kas
  egzistuoja ir kas tai naudoja&#46;
  Praktinės užduotys [Pertvarkykite 4 pamokos pavyzdį](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **4 pamokos agentas tiesiogiai kode nurodo „Microsoft Learn“ MCP įrankį&#46; Nubrėžkite, kaip.** perkeltumėte šį įrankį į
  įrankių rinkinį ir nukreiptumėte
- **į įrankių rinkinio vartotojo.** galinį punktą&#46; Kas pasikeičia
  ? Kas ten nebesaugoma?

---

## Sukurkite versijos atnaujinimo planą

1. **Prie veikiančio įrankių rinkinio, kurį naudoja penki.** agentai, reikia pridėti „Web Search“ įrankį&#46; Aprašykite kūrimo → testavimo → perkėlimo į numatytąją versiją seką ir paaiškinkite, kodėl nė vieno iš penkių agentų nereikia įdiegti iš naujo&#46;
   Pasirinkite autentifikavimo tapatybes `agent-tools` Priglobtam agentui, kuris per `main.py` įrankių rinkinį iškviečia OAuth pagrįstą MCP įrankį, išvardykite, kurioms tapatybėms reikia
   „Foundry User“ `main.py`vaidmens, ir paaiškinkite kodėl&#46;
2. **Apsaugos priemonės taikymo vieta.** Paaiškinkite, kuo skiriasi modelio lygmens turinio filtras ir
   įrankių rinkinio apsaugos priemonė, ir pateikite atvejį, kai konkrečiai reikia įrankių rinkinio apsaugos priemonės&#46;
   Susiję&#58; įgūdžiai
3. **Įrankių rinkinys bendrina.** įrankius
   — tai, ką agentas gali iškviesti **&#46;** Įgūdis
4. **bendrina.** instrukcijas
   — versijuojamą žinių paketą, kuriuo vadovaujasi agentas

---

## 14 pamokoje

&#40;peržiūros versija&#41; **lyginami šie du dalykai ir parodoma, kaip sukurti įgūdį bei valdyti jo versijas&#46;** (Ištekliai)Įrankių rinkinio kūrimas, testavimas ir diegimas „Foundry“ aplinkoje **Įrankių katalogas — „Foundry Agent Service“** „Microsoft Agent Framework“ — „Microsoft Foundry“ teikėjas **įrankiai** (Apsaugos priemonių apžvalga). [Darbo su „Foundry“ pradžia „VS Code“ aplinkoje](../lesson-14-memory-and-skills/README.md) („Foundry Toolkit“) Model Context Protocol

---

## „Foundry Agent Service“ apžvalga

- [Raginimų agentai „Foundry Agent Service“](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [„Microsoft Copilot“ karkaso naudojimas su raginimų agentais](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [peržiūros versija („Microsoft Copilot“ karkaso pristatymas ir priglobtų agentų atsparumas)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [„Microsoft Copilot“ karkasu pagrįsti agentai „Copilot Studio“ aplinkoje&#46;](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Kiekvienas agentas, prijungtas prie (vartotojo)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [galinio punkto, automatiškai naudoja į numatytąją perkeltą versiją —](https://modelcontextprotocol.io/)
- [jokių](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [kodo pakeitimų ir jokio diegimo iš naujo](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Susiję&#58; įgūdžiai (Įrankių rinkinys bendrina)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [įrankius](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [— tai, ką agentas gali iškviesti](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Palyginkite deklaratyviuosius ir pasirinktinių variklių agentus, skirtus Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integravimas su Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Ankstesnė:** [5 pamoka — Gamybinėje aplinkoje talpinami agentai](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Kita:** [7 pamoka — Keli agentai ir A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->