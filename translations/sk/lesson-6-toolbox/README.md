# Lekcia 6&#58; Microsoft Toolbox — spravované nástroje pre agentov

Autor&#58; [Lekcia 5](../lesson-5-hosted-agents-production/README.md) váš hosťovaný agent funguje v
produkčnom prostredí s úložiskom a správou, ktoré vaša organizácia potrebuje&#46; Pozrime sa však späť na agenta z
Lekcie 4&#58; každý nástroj bol **pevne zakódovaný** doňho `main.py` — URL MCP servera Microsoft Learn, vektorové úložisko na vyhľadávanie súborov a podobne&#46; To funguje pre jedného agenta&#46; Nedá sa to však
škálovať na **organizáciu s desiatkami agentov a tímov&#46;** Táto lekcia predstavuje
Microsoft Toolbox,

spôsob, akým vám Foundry umožňuje definovať vybranú súpravu **nástrojov**: raz,
spravovať ich **centrálne**, a sprístupniť ich ľubovoľnému agentovi prostredníctvom **jedného**, spravovaného koncového bodu **Služba
Toolbox je všeobecne dostupná**. jednotlivé nástroje a integrácie klientov však môžu mať odlišný stav vydania&#46; [Ciele vzdelávania](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
Na konci tejto lekcie budete vedieť&#58;

## Predpoklady

Vysvetliť problém nekontrolovaného rozrastania nástrojov, ktorý Toolbox rieši&#46;

- Opísať, ako vytvárať, vyhľadávať, používať a spravovať nástroje Toolbox&#46;
- Vytvoriť
- **verziu toolboxu pomocou Foundry SDK&#46;** Použiť
- **toolbox z lokálneho agenta Microsoft Agent Framework prostredníctvom jediného koncového bodu MCP&#46;** Využiť
- správu verzií **na nasadenie zmien nástrojov bez úprav kódu agenta alebo jeho opätovného nasadenia&#46;** Uplatňovať
- správu **RBAC, vkladanie poverení a pravidlá ochranných mechanizmov**: RAI&#46; (Dokončená) Lekcia 4

---

## a ideálne aj

1. Lekcia 5 [Projekt](../lesson-4-agentdeployment/README.md) Microsoft Foundry
   [s povolením vytvárať a spravovať zdroje toolboxu&#46;](../lesson-5-hosted-agents-production/README.md).
2. Azure CLI **s autentifikáciou&#58;** &#46; Ukážka vyžaduje tokeny pre
3. **pomocou vašej vývojárskej identity&#46;** Python 3&#46;12 `az login`s nainštalovanými závislosťami kurzu
   `https://ai.azure.com/.default` z koreňového adresára úložiska
4. **Nasadený model+** napríklad (`python -m pip install -r requirements.txt`
   &#46; V koreňovom adresári).
5. nastavte (na koncový bod projektu a `gpt-5.1`)na názov `.env`nasadenia `FOUNDRY_PROJECT_ENDPOINT`
   1&#46; Problém&#58; nekontrolované rozrastanie nástrojov `FOUNDRY_MODEL` Jeden agent môže závisieť od mnohých nástrojov — rozhraní REST API, serverov MCP, konektorov a tokov — pričom každý **má vlastný model overovania a tím zodpovedný za jeho správu&#46; Pri rozširovaní v rámci organizácie&#58;**.

---

## Tímy

opakovane vytvárajú tie isté nástroje
nezávisle od seba&#46;

- Poverenia sa duplikujú **medzi agentmi a repozitármi&#46;** Správa je nekonzistentná
- **— každý agent si pravidlá presadzuje** alebo na ne zabúda
- **sám&#46;** Je tu (len malý prehľad) o tom, ktoré nástroje existujú a kto ich používa&#46;
- Vývojári sa zasekávajú — nie preto, že by modely neboli schopné, ale preto, že **integrácia nástrojov sa stáva** úzkym hrdlom

Podniky už majú potrebnú infraštruktúru — brány, trezory poverení, pravidlá, monitorovateľnosť&#46; **Chýbalo používateľské prostredie pre vývojárov, ktoré by to zabalilo do niečoho
opätovne použiteľného,**.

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

vyhľadateľného a štandardne spravovaného
Tým je Toolbox&#46; **2&#46; Čo je Toolbox
A**. Toolbox

---

## je

spravovaný zdroj Foundry **Definujete vybranú súpravu nástrojov raz, spravujete** ich centrálne vo Foundry a sprístupňujete ich prostredníctvom **jediného koncového bodu kompatibilného s MCP**. ktorý môže používať ľubovoľný
agent&#46; Platforma za behu zabezpečuje **vkladanie poverení, obnovovanie tokenov a** presadzovanie podnikových pravidiel
Keďže toolbox je spravovaný zdroj, môžete pridávať, odstraňovať alebo meniť konfiguráciu nástrojov **bez
zmien kódu agenta**.

— agent sa vždy pripája k tomu istému koncovému bodu&#46; **Prehľad
Toolbox** opisuje štyri spôsoby práce s nástrojmi&#58;

Pilier [Čo umožňuje](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
Vytváranie

| Vybrať nástroje, nakonfigurovať ich pripojenia a publikovať verziu&#46; | Vyhľadávanie |
|--------|-----------------|
| **Pomocou vyhľadávania nástrojov nájsť relevantné nástroje bez vypisovania každej definície v každej požiadavke modelu&#46;** | Používanie |
| **Pripojiť agenta k jedinému koncovému bodu kompatibilnému s MCP, aby mohol vyhľadávať a volať nástroje&#46;** | Správa |
| **Centrálne spravovať prístup, pravidlá a povyšovanie verzií&#46;** | Rozhranie na používanie je |
| **otvorené** | toolbox môže používať akýkoľvek modul runtime alebo klient kompatibilný s MCP — |

Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio alebo **vlastný kód&#46;**: Toolboxy sa zdieľajú medzi rôznymi typmi agentov a nie sú vyhradené pre hosťovaných agentov&#46;
Prompt agent využívajúci Microsoft Copilot harness
vo verzii preview

môže volať toolbox, ale jeho vlastná
identita inštancie potrebuje rolu **(Foundry User)** v projekte, nezávisle od roly vášho používateľa&#46;
Túto rolu priraďte až po vytvorení agenta; pozrite si **predpoklady identity harnessu** Typy nástrojov, ktoré môže toolbox obsahovať
Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI ·
[Agent&#45;to&#45;Agent](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### A2A

· Fabric IQ · Tool Search · Work IQ · Browser Automation · odkazy na zručnosti **preview
(a tiež)** Guardrail (zásady)RAI
**uplatňované na úrovni toolboxu&#46; (Tip) Používajte odlišné názvy a jasné opisy, aby model dokázal rozlíšiť podobné nástroje&#46;** Informácie o podpore jednotlivých nástrojov, oblastí, modelov a klientov nájdete v

> **príručke k toolboxu:** 3&#46; Vytvorenie toolboxu
> Pomocou balíka kurzu [použite](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> a triedu nástroja špecifickú pre toolbox&#46; Nasledujúci príklad publikuje verziu obsahujúcu vyhľadávanie dokumentácie

---

## Microsoft Learn, ktoré umožňuje iba čítanie&#46;

Spustením sa zapíše do vášho projektu Foundry&#46; `azure-ai-projects` Ak už `project.toolboxes.create_version` máte toolbox, tento krok preskočte a použite jeho koncový bod pre klientov&#46;
Verejný server Learn MCP nevyžaduje poverenia pre nadväzujúcu službu&#46; V prípade chráneného servera
nakonfigurujte pripojenie Foundry **a odkazujte naň; nevkladajte kľúč API**. do svojho agenta&#46; Toolboxy môžete spravovať aj pomocou rozhrania REST API,
alebo Foundry Toolkit&#46;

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

4&#46; Použitie toolboxu z agenta
Toolbox sprístupňuje **koncový bod MCP** Existujú dva vzory&#58; `project_connection_id`Rola
Koncový bod `azd`Kedy ho použiť

---

## Klient toolboxu

Pripájajte agentov&#46; Vždy poskytuje **predvolenú verziu**. Vývojár toolboxu

| Otestujte konkrétnu verziu pred jej povýšením&#46; | Pripojte agentov ku | klientskému |
|------|----------|-------------|
| **koncovému bodu** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Keďže vždy poskytuje predvolenú verziu, môžete **povyšovať nové verzie**. |
| **bez zmeny kódu agenta alebo jeho opätovného nasadenia** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Pripojte lokálneho agenta |

> **používa *z balíka* s predbežným vydaním&#46; Na rozdiel od hosťovaného nástroja MCP vyvolaného službou modelu.** tento adaptér beží v procese vášho agenta&#46; Overuje
> tak **vyhľadávanie nástrojov, ako aj ich volanie**.

### a mapuje nastavenia schvaľovania jednotlivých nástrojov v toolboxe na požiadavky na schválenie v Agent Framework&#46;

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) Tieto premenné nastavte v koreňovom adresári `FoundryToolbox`&#46; Použite dôveryhodný koncový bod HTTPS svojho toolboxu&#58;
adaptér odosiela na túto URL nosný token Foundry&#46; `agent-framework-foundry-hosting` Najprv overte
Pomocou autentifikovaného klienta MCP s **koncovým bodom špecifickým pre danú verziu** skontrolujte názvy nástrojov&#46; Výpis potvrdzuje ich vyhľadanie, nie prístup k nadväzujúcim službám&#58; pred povýšením verzie otestujte
volanie nástroja iba na čítanie&#46;

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Spustenie ukážky používania `.env`Z koreňového adresára úložiska&#58;
Otvorte lokálnu URL adresu DevUI vypísanú pre port

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Ak sa zobrazí výzva, použite token DevUI vypísaný v.** termináli; platí iba pre túto lokálnu reláciu&#46; V prípade uvedenom vyššie sa opýtajte&#58; „Vyhľadaj v Microsoft **Learn predpoklady pre toolbox Foundry&#46;“ Pred** schválením vyhľadávania skontrolujte názov a argumenty nástroja&#46; Ak vyhľadanie alebo volanie vráti
> `tools/list` alebo
> , skontrolujte, ktorá identita pristupuje k toolboxu a ktorá identita a pripojenie pristupujú k jeho nadväzujúcej službe&#46;

### Kontrola zapojenia ukážky

bez Azure

```bash
python lesson-6-toolbox/toolbox_agent.py
```

spustite **8096**. Používa lokálny server MCP a syntetický token, nie projekt Foundry&#46;
5&#46; Správa verzií&#58; bezpečné nasadzovanie zmien nástrojov
Správa verzií toolboxu vám dáva výslovnú kontrolu nad tým, kedy sa zmeny prejavia&#58;
Vytvorte `401` novú verziu toolboxu s aktualizovanou súpravou nástrojov&#46; `403`Otestujte
ju pomocou koncového bodu špecifického pre verziu určeného pre

vývojárov&#46; **Povýšte**, ju na `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
keď budete pripravení&#46;

---

## Každý agent pripojený ku

klientskému

1. **koncovému bodu automaticky prevezme povýšenú verziu —** bez
2. **zmien kódu a opätovného nasadenia** Prvá vytvorená verzia sa automaticky povýši na predvolenú&#46; (Je to ekvivalent správy nástrojov k nasadeniu blue) green&#58; zmenu overíte oddelene,
3. **a potom zmeníte predvolenú verziu pre všetkých klientov naraz&#46;** 6&#46; Správa&#58; ako Toolbox zlepšuje kontrolu `default_version` Toolbox je

štandardne spravovaný **Páky na správu, ktoré by ste mali poznať&#58;** RBAC **Priraďte rolu
Foundry User**. (v projekte toolboxu)

vývojárovi, ktorý/spravuje verzie a v prípade tokov OAuth aj každému
koncovému používateľovi

---

## ktorého identita sa sprostredkúva&#46;

Prompt agenti potrebujú priradenie aj k vlastnej identite inštancie&#46; V prípade hosťovaných agentov **overte identitu volajúceho a požiadavky na overovanie pripojenia namiesto predpokladu, že**. oprávnenia vývojára sa prenášajú aj do runtime&#46;

- **Centralizované poverenia.** Poverenia nástrojov sa ukladajú do **pripojení** vo Foundry, nie do kódu agenta **ani do** súborov&#46; Platforma ich vkladá a obnovuje tokeny za behu&#46;
  Ochranné mechanizmy **zásady RAI** Pripojte k verzii toolboxu pomenované zásady zodpovednej umelej inteligencie pomocou
  &#46; Spúšťajú sa na
  úrovni toolboxu
  nezávisle od akéhokoľvek
- **filtra obsahu na úrovni modelu a kontrolujú vstupy a výstupy nástrojov&#46;.** Schvaľovanie MCP **uvádza pravidlá pre jednotlivé nástroje&#46; Koncový bod toolboxu**, ne
  blokuje `.env` volania&#58;
- **runtime agenta (musí pozastaviť činnosť a pred každým volaním počkať na rozhodnutie používateľa&#46; Neprepisujte pravidlá metadát adaptéra nastavením všeobecného pravidla „nikdy nevyžadovať“&#46; Pozrite si).** Vynútenie schvaľovania nástrojov
  `policies.rai_config.rai_policy_name`Súkromné siete **Toolbox podporuje konfigurácie virtuálnej siete pre podniky, ktoré chcú**, udržiavať prevádzku vo vlastnej sieti&#46;
  Prehľadnosť
- **Keďže sú nástroje katalogizované centrálne, konečne máte prehľad o tom, čo.** `tools/list` existuje a kto to používa&#46; **Praktické cvičenia**
  Refaktorovanie Lekcie 4 `tools/call` Agent z Lekcie 4 má natvrdo zakódovaný nástroj MCP Microsoft Learn&#46; Načrtnite, ako by ste `require_approval="always"`presunuli tento nástroj do **toolboxu a presmerovali** na klientsky
  koncový bod toolboxu&#46; Čo sa zmení v
  ? Čo tam už nebude? [Navrhnutie zvýšenia verzie](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Do živého toolboxu, ktorý používa päť.** agentov, potrebujete pridať nástroj Web Search&#46; Opíšte postup vytvorenie → testovanie → povýšenie a vysvetlite, prečo žiadneho z piatich agentov netreba opätovne nasadiť&#46;
  Výber identít na overovanie
- **Pre hosťovaného agenta, ktorý volá nástroj MCP založený na OAuth prostredníctvom.** toolboxu, uveďte, ktoré identity potrebujú rolu
  Foundry User

---

## a prečo&#46;

1. **Umiestnenie ochranných mechanizmov.** Vysvetlite rozdiel medzi filtrom obsahu na úrovni modelu a
   ochranným mechanizmom toolboxu a uveďte jeden prípad, keď potrebujete konkrétne ochranný mechanizmus toolboxu&#46; `agent-tools` Súvisiace&#58; zručnosti `main.py` Toolbox zdieľa
   nástroje `main.py`— veci, ktoré môže agent volať
2. **&#46;.** Zručnosť
   zdieľa
   pokyny
3. **— verzionovaný balík znalostí, ktorými sa agent riadi.** Lekcia 14
   vo verzii preview **porovnáva tieto dve možnosti a ukazuje, ako vytvoriť zručnosť a spravovať jej verzie&#46;** Zdroje
4. **Vytvorenie, testovanie a nasadenie toolboxu vo Foundry.** Katalóg nástrojov — Foundry Agent Service
   Microsoft Agent Framework — poskytovateľ Microsoft Foundry

---

## nástroje

Prehľad ochranných mechanizmov **Začíname s Foundry vo VS Code** (Foundry Toolkit)Model Context Protocol **Prehľad Foundry Agent Service** Prompt agenti vo Foundry Agent Service **Používanie Microsoft Copilot harness s prompt agentmi** (preview). [Oznámenie Microsoft Copilot harness a odolnosť hosťovaných agentov](../lesson-14-memory-and-skills/README.md) (Agenti využívajúci Microsoft Copilot harness v Copilot Studio) Microsoft Copilot harness s prompt agentmi

---

## Toolbox

- [spravuje](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [vytvárať, vyhľadávať, používať a spravovať nástroje](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [vytvoriť (použiť)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [verzií](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [a uplatňovať (centrálne)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [jediného](https://modelcontextprotocol.io/)
- [predpoklady](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [pripojenie](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [identitu (prevádzkovú identitu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [spustiť ukážku](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [predvolené verzie](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnajte deklaratívnych agentov a agentov s vlastným modulom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Predchádzajúca:** [Lekcia 5 — Agenti hostovaní v produkčnom prostredí](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Nasledujúca:** [Lekcia 7 — Viacerí agenti a A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->