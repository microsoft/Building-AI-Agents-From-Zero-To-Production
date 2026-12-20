# Lekcia 6&#58; Microsoft Toolbox — spravované nástroje pre agentov

Autor&#58; [Lekcia 5](../lesson-5-hosted-agents-production/README.md) váš hosťovaný agent beží v
produkčnom prostredí s úložiskom a spôsobom správy, ktoré vaša organizácia potrebuje&#46; Pozrime sa však späť na agenta z
Lekcie 4&#58; každý nástroj bol **pevne zakódovaný** do `main.py` — adresy URL Microsoft Learn MCP, vektorového úložiska na vyhľadávanie súborov a podobne&#46; Pri jednom agentovi to funguje&#46; Nedá sa to však
škálovať na **organizáciu s desiatkami agentov a tímov&#46;** Táto lekcia predstavuje
Microsoft Toolbox

spôsob, akým vám Foundry umožňuje definovať kurátorovanú skupinu **nástrojov**: raz
spravovať ich **centrálne**, a sprístupniť ich ľubovoľnému agentovi prostredníctvom **jedného**, spravovaného koncového bodu **Služba
Toolbox je všeobecne dostupná**. jednotlivé nástroje a integrácie klientov môžu mať odlišný stav vydania&#46; [Ciele vzdelávania](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
Na konci tejto lekcie budete vedieť&#58;

## Vysvetliť problém rozrastania počtu nástrojov, ktorý Toolbox rieši&#46;

Opísať, ako vytvárať, vyhľadávať, používať a spravovať nástroje Toolbox&#46;

- Vytvoriť
- verziu toolboxu pomocou súpravy Foundry SDK&#46;
- **Použiť** toolbox z lokálneho agenta Microsoft Agent Framework prostredníctvom jediného koncového bodu MCP&#46;
- **Využiť** verziovanie
- na nasadenie zmien nástrojov bez úprav kódu agenta alebo jeho opätovného nasadenia&#46; **Uplatniť** správu
- RBAC, vkladanie poverení a pravidlá ochranných mechanizmov **RAI**: &#46; (Požiadavky) Dokončená

---

## Lekcia 4

1. a ideálne aj [Lekcia 5](../lesson-4-agentdeployment/README.md) Projekt
   [Microsoft Foundry](../lesson-5-hosted-agents-production/README.md).
2. s povolením vytvárať a spravovať zdroje toolboxu&#46; **Azure CLI** s overenou identitou&#58;
3. **&#46; Ukážka žiada o tokeny pre** s použitím vašej vývojárskej identity&#46; `az login`Python 3&#46;12
   `https://ai.azure.com/.default` s nainštalovanými závislosťami kurzu
4. **z koreňového adresára úložiska+** Nasadený model (`python -m pip install -r requirements.txt`
   napríklad).
5. &#46; V koreňovom adresári (nastavte `gpt-5.1`)na koncový bod vášho projektu a `.env`na názov `FOUNDRY_PROJECT_ENDPOINT`
   nasadenia `FOUNDRY_MODEL` 1&#46; Problém&#58; rozrastanie počtu nástrojov **Jeden agent môže závisieť od mnohých nástrojov — rozhraní REST API, serverov MCP, konektorov a tokov — pričom každý má**.

---

## vlastný model overovania a zodpovedný tím&#46; Pri rozširovaní v rámci organizácie&#58;

Tímy
nezávisle

- opätovne implementujú tie isté nástroje&#46; **Poverenia sa duplikujú** medzi agentmi a úložiskami kódu&#46;
- **Správa je nekonzistentná** — každý agent uplatňuje
- **alebo zabúda na** pravidlá samostatne&#46; (Je) malá prehľadnosť
- v tom, aké nástroje existujú a kto ich používa&#46; **Vývojári sa zasekávajú — nie pre nedostatočné schopnosti modelov, ale pretože** integrácia nástrojov sa stáva

úzkym hrdlom **Podniky už majú potrebnú infraštruktúru — brány, trezory poverení, pravidlá a pozorovateľnosť&#46;
Chýbalo používateľské prostredie pre vývojárov, ktoré by to zabalilo do niečoho**.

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

opätovne použiteľného,
objaviteľného a štandardne spravovaného **Tým je Toolbox&#46;
2&#46; Čo je Toolbox**. Služba

---

## Toolbox

je **spravovaný zdroj Foundry** &#46; Definujete kurátorovanú skupinu nástrojov, spravujete **ich centrálne vo Foundry a sprístupňujete ich cez**. jeden koncový bod kompatibilný s MCP
, ktorý môže používať ľubovoľný **agent&#46; Platforma za behu zabezpečuje** vkladanie poverení, obnovovanie tokenov a
vynucovanie podnikových pravidiel **&#46;
Keďže toolbox je spravovaný zdroj, môžete pridávať, odstraňovať alebo meniť konfiguráciu nástrojov**.

bez toho, aby ste **menili kód agenta
— agent sa vždy pripája k tomu istému koncovému bodu&#46;** Prehľad

Toolbox [opisuje štyri spôsoby práce s nástrojmi&#58;](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
Pilier

| Čo umožňuje | Vytváranie |
|--------|-----------------|
| **Vybrať nástroje, nakonfigurovať ich pripojenia a publikovať verziu&#46;** | Vyhľadávanie |
| **Pomocou vyhľadávania nástrojov nájsť relevantné nástroje bez uvádzania každej definície v každej požiadavke modelu&#46;** | Používanie |
| **Pripojiť agenta k jedinému koncovému bodu kompatibilnému s MCP, aby mohol vyhľadávať a volať nástroje&#46;** | Správa |
| **Centrálne spravovať prístup, pravidlá a povyšovanie verzií&#46;** | Rozhranie na používanie je |

otvorené **toolbox môže používať akékoľvek prostredie alebo klient kompatibilný s MCP —**: Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio alebo
vlastný kód&#46;
Toolboxy sa zdieľajú medzi rôznymi typmi agentov a nie sú vyhradené hosťovaným agentom&#46;

Prompt agent používajúci prostredie Microsoft Copilot harness
vo verzii preview **(môže volať toolbox, ale jeho vlastná)** identita inštancie potrebuje rolu
Foundry User **v projekte, oddelene od roly vášho používateľského účtu&#46;** Túto rolu priraďte až po vytvorení agenta; pozrite si
požiadavky na identitu prostredia harness
[&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Typy nástrojov, ktoré môže toolbox obsahovať

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · odkazy na zručnosti (vo verzii preview), ako aj
**pravidlo (RAI) ochranného mechanizmu** uplatnené na úrovni toolboxu&#46;

> **Tip:** Používajte jedinečné názvy a jasné opisy, aby model dokázal rozlíšiť podobné nástroje&#46;
> Podporu jednotlivých nástrojov, oblastí, modelov a klientov nájdete v [sprievodcovi toolboxom](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> &#46;

---

## 3&#46; Vytvorenie toolboxu

S balíkom `azure-ai-projects` kurzu použite `project.toolboxes.create_version` a triedu nástrojov určenú pre toolbox&#46; Nasledujúca ukážka publikuje verziu obsahujúcu vyhľadávanie dokumentácie
Microsoft Learn iba na čítanie&#46;
Spustením sa zapíšu údaje do vášho projektu Foundry **&#46; Ak už**. máte toolbox, tento krok preskočte a použite jeho koncový bod pre klientov&#46;
Verejný server Learn MCP nepotrebuje prihlasovacie údaje pre nadväzujúcu službu&#46; V prípade chráneného servera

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

nakonfigurujte pripojenie Foundry
a odkážte naň pomocou **; do agenta nevkladajte kľúč API** &#46; Toolboxy môžete spravovať aj pomocou rozhrania REST API, `project_connection_id`alebo nástroja Foundry Toolkit&#46;
4&#46; Použitie toolboxu v agentovi `azd`Toolbox sprístupňuje koncový bod

---

## MCP

&#46; Existujú dva vzory&#58; **Rola**. Koncový bod

| Kedy použiť | Klient toolboxu | Pripojenie agentov&#46; Vždy poskytuje |
|------|----------|-------------|
| **predvolenú verziu** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Vývojár toolboxu **Testovanie konkrétnej verzie pred jej povýšením&#46;**. |
| **Pripojte agentov ku koncovému bodu** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | pre klientov |

> **&#46; Keďže vždy poskytuje predvolenú verziu, môžete *povyšovať nové verzie* bez zmeny kódu agenta alebo jeho opätovného nasadenia.** Pripojenie lokálneho agenta
> používa **, ktorú poskytuje predbežná verzia balíka**.

### &#46; Na rozdiel od hosťovaného nástroja MCP, ktorý vyvoláva služba modelu, tento adaptér beží v procese vášho agenta&#46; Overuje

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) vyhľadávanie nástrojov aj ich volanie `FoundryToolbox`a mapuje nastavenia schvaľovania jednotlivých nástrojov toolboxu na požiadavky na schválenie v Agent Framework&#46;
Nastavte tieto premenné v koreňovom adresári `agent-framework-foundry-hosting` &#46; Použite dôveryhodný koncový bod HTTPS vlastného toolboxu&#58;
adaptér odosiela na túto URL bearer token Foundry&#46; **Najprv overte** Pomocou overeného klienta MCP a
koncového bodu pre konkrétnu verziu

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

skontrolujte názvy nástrojov&#46; Výpis potvrdzuje ich vyhľadanie, nie prístup k nadväzujúcej službe&#58; pred povýšením verzie otestujte `.env`volanie nástroja iba na čítanie&#46;
Spustenie ukážky použitia

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **V koreňovom adresári úložiska&#58;.** Otvorte lokálnu adresu URL DevUI vypísanú pre port **&#46; Ak sa zobrazí výzva, použite token DevUI vypísaný v** termináli; platí iba pre túto lokálnu reláciu&#46; V prípade vyššie uvedeného príkladu zadajte „Search Microsoft
> `tools/list` Learn for the prerequisites for a Foundry toolbox&#46;“ Pred
> schválením vyhľadávania skontrolujte názov nástroja a argumenty&#46; Ak vyhľadanie alebo volanie vráti

### alebo

, skontrolujte, ktorá identita pristupuje k toolboxu a osobitne, ktoré pripojenie pristupuje k jeho nadväzujúcej službe&#46;

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Ak chcete skontrolovať konfiguráciu ukážky **8096**. bez Azure,
spustite
&#46; Používa slučkový server MCP a syntetický token, nie projekt Foundry&#46;
5&#46; Verziovanie&#58; bezpečné nasadzovanie zmien nástrojov `401` Verziovanie toolboxu poskytuje výslovnú kontrolu nad tým, kedy sa zmeny prejavia&#58; `403`Vytvorte
novú verziu toolboxu s aktualizovanou skupinou nástrojov&#46;

Otestujte **ju na koncovom bode pre konkrétnu verziu určenom pre vývojárov&#46;**, Povýšte `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
ju na

---

## keď budete pripravení&#46;

Každý agent pripojený ku koncovému bodu

1. **pre klientov** automaticky prevezme povýšenú verziu — bez
2. **zmien** kódu a bez opätovného nasadenia (&#46;) Prvá vytvorená verzia sa automaticky povýši na predvolenú&#46;
3. **Ide o nástroj správy nástrojov, ktorý zodpovedá nasadeniu blue** green&#58; zmenu overíte izolovane `default_version` a potom naraz prepnete predvolenú verziu pre všetkých klientov&#46;

6&#46; Správa&#58; ako Toolbox zlepšuje kontrolu **Toolbox je** štandardne spravovaný **&#46; Tu sú dôležité nástroje na správu&#58;
RBAC**. (Priraďte rolu)

Foundry User/v projekte toolboxu
vývojárovi

---

## , ktorý

spravuje verzie, a v prípade tokov OAuth každému **koncovému používateľovi**. , ktorého identita sa sprostredkúva&#46;

- **Prompt agenti potrebujú toto priradenie aj pre vlastnú identitu inštancie&#46; V prípade hosťovaných agentov.** overte požiadavky na overovanie volajúcej identity a pripojenia namiesto predpokladu, že sa oprávnenia **vývojára prenesú aj do behového prostredia&#46;** Centralizované poverenia **Poverenia nástrojov sú uložené v** pripojeniach Foundry,
  nie v kóde agenta **ani v** súboroch&#46; Platforma ich vkladá a obnovuje tokeny za behu&#46;
  Ochranné mechanizmy
  Pravidlo RAI
  Pripojte pomenované pravidlo zodpovednej umelej inteligencie k verzii toolboxu prostredníctvom
- **&#46; Uplatňuje sa na.** úrovni toolboxu **nezávisle od akéhokoľvek**, filtra obsahu na úrovni modelu a kontroluje vstupy a výstupy nástrojov&#46;
  Schvaľovanie MCP `.env` poskytuje informácie o pravidlách pre jednotlivé nástroje&#46; Koncový bod toolboxu ich
- **neblokuje (pre).** &#58; behové prostredie agenta
  `policies.rai_config.rai_policy_name`musí pozastaviť vykonávanie a pred každým volaním počkať na rozhodnutie používateľa&#46; Neprepisujte metadáta pravidiel adaptéra nastavením **plošného pravidla „nikdy nevyžadovať“&#46; Pozrite si**, Vynucovanie schvaľovania nástrojov
  &#46;
- **Súkromná sieť.** `tools/list` Toolbox podporuje konfigurácie virtuálnych sietí pre podniky, ktoré **chcú udržať prevádzku vo svojej sieti&#46;**
  Prehľadnosť `tools/call` Keďže nástroje sú centrálne katalogizované, konečne získate prehľad o tom, čo `require_approval="always"`existuje a kto to používa&#46; **Praktické cvičenia** Refaktorovanie Lekcie 4
  Agent z Lekcie 4 má nástroj Microsoft Learn MCP pevne zakódovaný&#46; Načrtnite, ako by ste
  presunuli tento nástroj do [toolboxu a presmerovali](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **na koncový bod toolboxu pre klientov&#46; Čo sa zmení v.** ? Čo v ňom už nebude?
  Návrh zvýšenia verzie
- **Do živého toolboxu, ktorý používa päť.** agentov, potrebujete pridať nástroj Web Search&#46; Opíšte postup vytvorenia → testovania → povýšenia a vysvetlite, prečo netreba opätovne nasadiť ani jedného z piatich agentov&#46;
  Výber identít na overovanie

---

## Pri hosťovanom agentovi, ktorý volá nástroj MCP založený na OAuth prostredníctvom

1. **toolboxu, uveďte, ktoré identity potrebujú rolu.** Foundry User
   a prečo&#46; `agent-tools` Umiestnenie ochranného mechanizmu `main.py` Vysvetlite rozdiel medzi filtrom obsahu na úrovni modelu a
   ochranným mechanizmom toolboxu a uveďte jeden scenár, v ktorom potrebujete konkrétne ochranný mechanizmus toolboxu&#46; `main.py`Súvisiace&#58; zručnosti
2. **Toolbox zdieľa.** nástroje —
   veci, ktoré môže agent volať
   &#46;
3. **Zručnosť zdieľa.** pokyny —
   verziovaný balík znalostí, ktorými sa agent riadi **&#46;** Lekcia 14
4. **vo verzii preview.** porovnáva tieto dva prvky a ukazuje, ako vytvoriť a verziovať zručnosť&#46;
   Zdroje

---

## Vytvorenie, testovanie a nasadenie toolboxu vo Foundry

Katalóg nástrojov — Foundry Agent Service **Microsoft Agent Framework — poskytovateľ Microsoft Foundry** (nástroje)Prehľad ochranných mechanizmov **Začíname s Foundry vo VS Code** Foundry Toolkit **Model Context Protocol** (Prehľad Foundry Agent Service). [Prompt agenti vo Foundry Agent Service](../lesson-14-memory-and-skills/README.md) (Použitie prostredia Microsoft Copilot harness s prompt agentmi) vo verzii preview

---

## Oznámenie prostredia Microsoft Copilot harness a odolnosť hosťovaných agentov

- [Agenti využívajúci prostredie Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Microsoft Learn](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Azure AI (Služba)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Microsoft](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Azure (Microsoft Foundry)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Agent](https://modelcontextprotocol.io/)
- [Rámec](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [nástrojov](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [koncový bod (verzia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Toolbox](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným enginom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Predchádzajúca:** [Lekcia 5 — Hostovaní agenti v produkčnom prostredí](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Nasledujúca:** [Lekcia 7 — Viacerí agenti a A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->