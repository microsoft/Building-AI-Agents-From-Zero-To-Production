# Lekcia 5: Hostovaní agenti v produkcii — úložisko, pamäť a správa

V [Lekcii 4](../lesson-4-agentdeployment/README.md) ste nasadili agenta Developer Onboarding
ako **hostovaného agenta Microsoft Foundry** a pred neho umiestnili frontend ChatKit. Táto
lekcia odpovedala na otázku *"ako nasadím agenta?"*. Táto lekcia odpovedá na nasledujúce otázky
v podnikovom prostredí: **Kde sa ukladajú údaje môjho agenta? Kto ich spravuje? Ako splním požiadavky na súlad,
sieťové pripojenie a správu?**

Najdôležitejšou myšlienkou tejto lekcie je rozdiel medzi **hostovaným agentom** a
**hostiteľom funkcií** — dvoma pojmami, ktoré sa dajú ľahko zameniť, ale riešia úplne odlišné
problémy.

## Ciele vzdelávania

Na konci tejto lekcie budete vedieť:

- Vysvetliť, čo vám poskytuje **hostovaný agent** a čo (vykonávanie spravované spoločnosťou Microsoft) a čo **neposkytuje**.
- Vybrať, kto spravuje orchestráciu: promptový agent, prostredie Microsoft Copilot **(vo verzii Preview)** vo
  Foundry alebo váš kód hostovaného agenta.
- Vysvetliť, čo je **hostiteľ funkcií** a kedy presne ho potrebujete.
- Vybrať medzi **základným nastavením agenta** (úložisko spravované spoločnosťou Microsoft) a **štandardným nastavením agenta**
  (vlastné prostriedky Azure).
- Pochopiť, ako sa uchovávajú **história konverzácií, nahrané súbory a vektorové úložiská** a ako ich
  presmerovať do vlastnej služby Azure Cosmos DB, Azure Storage a Azure AI Search.
- Uplatňovať kontroly správy: suverenitu údajov, privátne siete a **schvaľovanie nástrojov Hosted MCP**.

---

## Požiadavky

1. Dokončená [Lekcia 4](../lesson-4-agentdeployment/README.md) — máte nasadeného hostovaného agenta.
2. Projekt **Microsoft Foundry** a účet Azure s povolením vytvárať prostriedky
   (Cosmos DB, Storage, Azure AI Search) a priraďovať roly v predplatnom/a skupine prostriedkov.
3. **Azure CLI** s overením: `az login` (a `az account set --subscription <id>` ak máte
   viac než jedno predplatné).
4. Ak budete postupovať podľa voliteľného postupu zriaďovania, **Azure CLI s Bicep** a kvótu pre
   vybraný model, SKU a oblasť. Na túto lekciu nie je potrebné inštalovať žiadne balíky Pythonu.

> Táto lekcia sa zameriava najmä na koncepty a riadiacu rovinu. Môžete si ju prečítať celú bez toho, aby ste čokoľvek
> zriaďovali, a potom vykonať praktické cvičenia, keď budete pripravení nakonfigurovať
> štandardné nastavenie.

---

## 1. Hostovaní agenti: čo za vás spravuje Foundry

A **hostovaný agent** je agent, ktorého *prostredie vykonávania* spravuje v plnom rozsahu spoločnosť Microsoft
prostredníctvom Foundry Agent Service. Keď nasadíte hostovaného agenta (ako ste to urobili v Lekcii 4), Foundry poskytuje:

- **Výpočtové prostriedky** — prostredie, v ktorom sa vykonáva kód agenta a jeho nástroje.
- **Veľkosť výpočtových prostriedkov** — Foundry spravuje prideľovanie izolovaných prostredí; požiadavky z Lekcie 4 určujú `azure.yaml` požiadavky
  na procesor a pamäť pre každé izolované prostredie.
- **Identita** — spravovanú identitu agenta, vďaka ktorej sa overuje v Azure bez tajných údajov.
- **Pozorovateľnosť** — sledovanie a telemetriu (pozrite si časť o pozorovateľnosti v Lekcii 3).
- **Správa relácií** — platforma spravuje relácie hostovaného agenta. Volajúci však musia naďalej identifikovať
  konverzáciu, nadväzovať odpovede alebo odosielať históriu potrebnú pre ďalší ťah.

> **Kľúčové upozornenie:** Na spustenie **nepotrebujete** konfigurovať hostiteľa funkcií len preto, aby ste *spustili* hostovaného
> agenta. Hostovaný agent funguje bez ďalšej konfigurácie v infraštruktúre spravovanej spoločnosťou Microsoft.

> **Možnosť hostovania (vo verzii Preview).** V predvolenom nastavení spravuje výpočtové prostriedky aj Foundry. Ak vaša
> organizácia musí spúšťať úlohy agentov vo vlastnom prostredí Kubernetes, Foundry môže hostovať
> rovnakého agenta v kontajneri v klastri **AKS, ktorý vlastníte**. Správa klastra tým prechádza na vás
> a dostupné funkcie sa líšia. Pozrite si [Lekciu 8](../lesson-8-hosted-agents-on-aks/README.md).

### Prevádzka nasadeného hostovaného agenta

V **adresári s inicializovaným nasadením** z Lekcie 4 skontrolujte verziu a jej volateľný
koncový bod. `show` uvádza, či je verzia aktívna; `endpoint show` uvádza, ako sa k nej môžu klienti
pripojiť. Ani jeden príkaz neodosiela požiadavku modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Nižšie použite `agent_session_id` vrátený príkazom `create` pre `SESSION_ID` nižšie (Bash). Táto relácia je
izolované prostredie VM, **nie** prepis konverzácie. Zvyčajne sa vytvorí pri prvom vyvolaní;
vytvorte ju explicitne, ak potrebujete pripraviť súbor ešte pred prvou požiadavkou.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` uvoľní spustené výpočtové prostriedky a zachová súbory bežnej relácie; `delete` natrvalo
odstráni reláciu aj jej súbory. Ani jedna možnosť nenahrádza odstránenie konverzácie Responses.
Foundry škáluje **podľa relácie,**, nie podľa repliky: pridelené procesory a pamäť z Lekcie 4 sa účtujú
za každé aktívne izolované prostredie vrátane nečinnosti až do pozastavenia. Pred výberom oblasti nasadenia skontrolujte [regionálnu dostupnosť hostovaných agentov
a ceny](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
Nie sú potrebné žiadne prepínače verzie Preview.
Ak chcete agenta vyvolávať automaticky podľa časovača alebo udalosti, pozrite si [Lekciu 10: rutiny](../lesson-10-routines/README.md) (vo verzii Preview).
Informácie o kontrolných bránach pri vyhodnocovaní požiadaviek na zlúčenie, testoch funkčnosti, postupnom nasadzovaní a povyšovaní nájdete v
[Lekcii 13: CI/a CD pre agentov](../lesson-13-agent-cicd/README.md).

---

## 2. Hostovaný agent, promptový agent alebo prostredie Copilot?

V [Lekcii 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)ste si pred výberom podrobností nasadenia zvolili typ agenta. Pri
hostovanom agentovi **ide o** miesto, kde váš agent beží, *ale*, voľba typu a prostredia vykonávania zároveň určuje,
kto spravuje orchestráciu **Hostovanie vo Foundry**. neznamená, že Foundry určuje tok riadenia vášho kódu.
Voľba vo Foundry

| Kto spravuje orchestráciu? | Čo spravujete vy | Vyberte, ak | Promptový agent |
|---|---|---|---|
| **Foundry koordinuje nakonfigurovaný model a podporované nástroje** | Verziovaná definícia: model, pokyny a nástroje | Konfigurácia pokrýva danú úlohu | Promptový agent s prostredím Microsoft Copilot |
| **vo verzii Preview (Microsoft prevádzkuje spravovanú slučku, nástroje, zručnosti, pracovný priestor izolovaného prostredia a vstavané delegovanie na podradených agentov)** | Definíciu promptového agenta a skontrolované nástroje a zručnosti | Potrebujete viacstupňovú prácu s nástrojmi, zručnosťami, súbormi alebo príkazmi bez prevádzkovania prostredia vykonávania | Hostovaný agent |
| **Vy spravujete framework a tok riadenia aplikácie; Foundry spravuje hostovanie** | Kód, kontajner, závislosti, middleware a správanie pri obnove | Potrebujete vlastný stav, vetvenie, schvaľovanie človekom, odovzdávanie riadenia alebo orchestráciu viacerých agentov | Prostredie je |

voľba prostredia vykonávania pre promptového agenta, **nie ďalší typ agenta. Promptové agenty**, s prostredím aj bez neho sa vyvolávajú prostredníctvom rozhrania Responses API. Vyberte si hostovaného agenta, ak
potrebujete zmeniť framework, závislosti alebo model procesu namiesto konfigurácie
spravovanej slučky. Odolnosť voči dlhodobému behu hostovaných agentov sa stala všeobecne dostupnou
28. októbra 2026
**vaša aplikácia stále potrebuje kontrolné body a ochranu pred duplicitnými akciami.**; Nepovolí sa len tým, že zachováte konverzáciu.
Kľúčové upozornenie

> **Prostredie Microsoft Copilot vo Foundry je:** vo verzii Preview **(Vyberte ho iba pri)**. vytváraní agenta; prepnutie existujúceho agenta nie je podporované. Použitie vlastného modelu nie je
> podporované a Microsoft neodporúča toto prostredie Preview pre produkčné úlohy.
> Rozhodnutie o údajoch posudzujte samostatne.

Hostitelia funkcií **stále určujú, kde sa ukladajú podporované údaje Agent Service,** bez ohľadu na zvolený typ agenta; neurčujú modul orchestrácie.
Pracovný priestor konverzácie v tomto prostredí nenahrádza trvalé ukladanie výstupov a
hostiteľ funkcií nie je prepínačom na presmerovanie súborov všetkých izolovaných prostredí ani údajov externých nástrojov.
Skontrolujte hranice ukladania a schvaľovania v každej pripojenej službe.
Copilot Studio ponúka prostredie Microsoft Copilot popri svojom štandardnom prostredí.

Jeho tvorba v prirodzenom jazyku
vo verzii Preview **(a zručnosti, háky, natívny Code Interpreter a pamäť)**, vo verzii Preview
**(majú vlastnú podporu a účtovanie na základe používania prostredníctvom kreditov Copilot.)** Inovácia v Studio
vo verzii Preview **(vytvorí nového agenta s prostredím z bežného agenta namiesto)** prepnutia existujúceho agenta na mieste.
Obmedzenia verzie Preview ani predpoklady týkajúce sa účtovania vo Foundry neprenášajte na inú platformu.
3. Hostovaní agenti a hostitelia funkcií

---

## Hostovaní agenti a hostitelia funkcií riešia odlišné problémy

**Hostovaní agenti.**

**poskytujú prostredie vykonávania spravované spoločnosťou Microsoft vrátane výpočtových prostriedkov, škálovania,** identity, pozorovateľnosti a správy relácií. Na spustenie
nepotrebujete **hostiteľov funkcií** len preto, aby ste spustili hostovaného agenta.
Hostitelia funkcií

**sú potrební iba vtedy, keď chcete, aby Agent Service používala** vlastné **prostriedky
namiesto úložiska spravovaného spoločnosťou Microsoft. Ak vám vyhovuje predvolené** úložisko spravované spoločnosťou Microsoft, vektorové vyhľadávanie a uchovávanie konverzácií,
konfigurácia hostiteľa funkcií **nie je potrebná
Ak vaša organizácia vyžaduje.**

suverenitu údajov, kontroly súladu alebo ukladanie vo vlastných prostriedkoch **Azure Cosmos DB, Azure Storage Account a Azure AI Search,
potom**, nakonfigurujete hostiteľov funkcií na pripojenie Agent Service k týmto prostriedkom.
Sieťové pripojenie vyberte samostatne: privátne siete sú podporované pri základnom aj štandardnom nastavení
v súlade s
požiadavkami na sieťové pripojenie [Jednou vetou:](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Hostovaný agent

> určuje, **kde váš agent beží** Hostiteľ funkcií *určuje,*. kde sa ukladajú údaje **vášho agenta** Oblasť *Hostovaný agent
> Hostiteľ funkcií*.

| Výpočtové prostriedky | škálovanie | identita |
|---------|--------------|-----------------|
| ✅ Zabezpečené / Pozorovateľnosť / sledovanie | ✅ Zabezpečená | — |
| Správa relácií konverzácie a vlákien / ✅ Zabezpečená | Presmerovanie | — |
| miesta uloženia | Kde sa ukladá história konverzácií | Predvolene spravuje Microsoft *Vaša služba Azure Cosmos DB* |
| Kde sa ukladajú nahrané súbory | Predvolene spravuje Microsoft | Váš účet Azure Storage |
| Kde sa ukladajú vektorové vloženia | Predvolene spravuje Microsoft | Vaša služba Azure AI Search |
| Je potrebný na spustenie agenta? | Iba ak si vyberiete typ hostovaného agenta | ❌ Nie — voliteľné |
| Je potrebný pre suverenitu údajov | Vlastné úložisko? | ❌ Samo osebe nestačí |
| ✅ Áno / 4. Základné a štandardné nastavenie agenta | Foundry označuje tieto dve konfigurácie údajov ako | základné |

---

## a

štandardné **nastavenie agenta.** Kedy zostať pri základnom nastavení **bez hostiteľa funkcií** Vývoj, tvorba prototypov a testovanie.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Interné nástroje, pri ktorých úložisko spravované spoločnosťou Microsoft spĺňa vaše zásady spracúvania údajov. (Chcete čo najrýchlejšie získať funkčného agenta s čo najmenšími nárokmi na infraštruktúru.)

- Kedy potrebujete štandardné nastavenie
- hostitelia funkcií
- Suverenita údajov

### — podporované údaje Agent Service musia zostať vo vašom predplatnom Azure (a oblasti.)

- **Kontrola zabezpečenia** — musíte používať vlastné účty úložiska, databázy a vyhľadávacie služby./Súlad
- **— máte regulačné alebo organizačné požiadavky na umiestnenie údajov.** Samotná privátna sieť nevyžaduje štandardné nastavenie. Základné aj štandardné nastavenie podporujú
- **vlastné virtuálne siete; štandardné nastavenie navyše umiestňuje podporované údaje agenta do vašich prostriedkov.** Odporúčanie spoločnosti Microsoft

používajte
samostatné

> **účty:** a projekty Foundry pre štandardné a *základné nastavenie. Existujúce definície agentov, súbory, konverzácie a vektorové úložiská* sa/nemigrujú
> pri prepnutí úložiska. Neexperimentujte na funkčnom projekte z Lekcie 4. **5. Ako fungujú hostitelia funkcií
> A** hostiteľ funkcií

---

## je podprostriedok, ktorý nakonfigurujete v

dvoch rozsahoch: **v účte** Foundry **a v projekte Foundry**: Hovorí Agent Service, kam ukladať a kde spracúvať údaje agenta: **históriu konverzácií, nahrané súbory a vektorové úložiská.**
Najdôležitejšie sú dve pravidlá: **Najprv účet, potom projekt**. Projektového hostiteľa funkcií nemôžete vytvoriť, pokiaľ už neexistuje
hostiteľ funkcií na úrovni účtu.

Konfigurácia sa nededí

1. **Agent Service v skutočnosti číta.** projektového
   hostiteľa funkcií, aby určila, ktoré prostriedky úložiska,
2. **konverzácií.** a **vektorového vyhľadávania použiť. Pripojenia na úrovni účtu** sa
   nepoužívajú/v projekte automaticky — projektový hostiteľ funkcií na ne musí/výslovne odkazovať.
   Pripojenia potrebné pre štandardné nastavenie *Hostitelia funkcií odkazujú na* pripojenia
   vytvorené v účte Foundry

### alebo v projekte

ktoré smerujú k vašim prostriedkom Azure: **Vlastnosť hostiteľa funkcií** (Ukladá/Váš prostriedok Azure) Definície agentov + história konverzácií
Azure Cosmos DB

| Nahrávanie súborov | úložisko objektov blob | Azure Storage Account |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Vektorové vloženia na vyhľadávanie | vyhľadávanie |
| `storageConnections` | Azure AI Search / voliteľné | Vaše vlastné nasadenia modelov |
| `vectorStoreConnections` | Azure OpenAI/Každé pripojenie musí obsahovať | služby |
| `aiServicesConnections` *(adresu URL koncového bodu)* | nie | ID prostriedku |

a musí byť vyplnené `authType`, `category`, `target` (úplné ID prostriedku Azure **inak Agent Service**, nedokáže za behu rozpoznať prostriedok.
Konfigurácia hostiteľov funkcií)v riadiacej rovine `metadata.ResourceId` (Pre nové testovacie prostredie použite šablónu Bicep spoločnosti Microsoft pre) štandardné nastavenie
Táto šablóna zriadi alebo pripojí služby úložiska, nakonfiguruje pripojenia a priradenia rolí

### a vytvorí hostiteľov funkcií v požadovanom poradí. Pred nasadením si prečítajte parametre šablóny (a)

vyberte podporovanú [verziu modelu a kapacitu pre vašu oblasť namiesto](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
prijatia predvoleného modelu a skontrolujte voliteľné prostriedky telemetrie. Môžu sa účtovať poplatky
aj vtedy, keď nikto agenta nevyvolá. Keď je to potrebné, použite **nastavenie pre privátnu sieť**
namiesto šablóny pre verejnú sieť. `gpt-5.1` Pred nasadením: vyberte podporovanú
verziu modelu a kapacitu pre vašu oblasť namiesto
prijatia predvoleného modelu a skontrolujte voliteľné prostriedky telemetrie. Môžu sa účtovať poplatky [nastavenie privátnej siete](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
namiesto šablóny pre verejnú sieť, ak sa to vyžaduje.

Nasledujúce **Azure Resource Manager** požiadavky ilustrujú iba dva hostitele schopností
zdroje; nevytvárajú **žiadne** podkladové služby, povolenia ani pripojenia. Najprv vytvorte
hostiteľa schopností pre **konto** a počkajte na úspešné zriadenie:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Potom vytvorte hostiteľa schopností pre **projekt** odkazujúceho na vaše pripojenia:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Nezabudnite na tieto obmedzenia:**
> - **Jeden Capability Host na každý rozsah.** Druhý na rovnakom rozsahu vráti chybu `409 Conflict`.
> - **Žiadne aktualizácie.** Ak chcete zmeniť konfiguráciu, musíte **odstrániť a znova vytvoriť** Capability Host.
> - **Odstránenie je deštruktívne.** Odstránením Capability Hostu sa agentom odoberie prístup k súborom,
>   konverzáciám a vektorovým úložiskám, na ktoré odkazoval.

### Overte, či všetko funguje

Po konfigurácii spustite testovaciu konverzáciu a potvrďte, že:

- Konverzácie sa zobrazujú v **vašej službe Azure Cosmos DB**.
- Nahraté súbory sa zobrazujú vo **vašom účte Azure Storage**.
- Vektorové údaje sa zobrazujú vo **vašom indexe Azure AI Search**.

---

## 6. Správa pamäte a kontextu

„Správa relácií“ (funkcia Hosted Agent) a otázka „kde sa ukladajú vlákna“ (funkcia Capability Host
sa spájajú a poskytujú agentovi) pamäť **pamäť**:

- Konverzácia vo Foundry **konverzácia** uchováva usporiadané položky chatu. Prípadne môže rozhranie Responses API
  reťaziť volania prostredníctvom `previous_response_id`, ako v testoch dymovým testom z lekcie 4. Nie je to
  to isté ako ukladanie ľubovoľného stavu procesu alebo zapamätanie si všetkých minulých chatov.
- Pri **základnom nastavení**, vlákna/sa stav konverzácie uchováva v úložisku spravovanom spoločnosťou Microsoft.
- Pri **štandardnom nastavení**, sa ten istý stav ukladá do **vašej služby Azure Cosmos DB** prostredníctvom
  `threadStorageConnections` — získate tak trvalú, vyhľadávateľnú históriu konverzácií pod vlastnou správou.

Vlákno **ChatKit** z lekcie 4 je samostatný záznam v databáze SQLite backendu. Jeho
nedávne položky sa pri ďalšej požiadavke znova prehrávajú. Capability Host **nepresúva** túto
databázu, trasovania, prevádzku MCP ani údaje externých nástrojov do Cosmos DB. Pri navrhovaní pravidiel uchovávania, prístupu a odstraňovania tieto kópie
zohľadnite samostatne.

**Dlhodobá pamäť (vo verzii Preview).** Konverzácia si pamätá jeden chat. Ak si chcete zapamätať fakty o používateľovi
naprieč samostatnými konverzáciami, použite úložisko pamäte Foundry, ktorému sa venuje
[lekcia 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Kontrolný zoznam správy a zabezpečenia

Tento kontrolný zoznam použite pri presune hostovaného agenta z prototypu do produkčného prostredia:

- [ ] **Zdokumentujte typ agenta a výber runtime;** nepoužívajte vo Foundry v produkčnom prostredí runtime vo verzii Preview, ako je
      prostredie Microsoft Copilot **(vo verzii Preview)** vo Foundry.
- [ ] **Rozhodnite sa medzi základným a štandardným nastavením** podľa otázok v §4 a zdokumentujte toto rozhodnutie.
- [ ] **Suverenita údajov:** ak sa vyžaduje, nakonfigurujte Capability Hosty tak, aby sa história konverzácií
      (v Cosmos DB), súbory v (Storage)a vektory v (AI Search) uchovávali vo vašom predplatnom/a oblasti.
- [ ] **Súkromná sieť:** vyberte podporovanú konfiguráciu virtuálnej siete BYO pre základné alebo
      štandardné nastavenie a skontrolujte odchádzajúce závislosti namiesto predpokladu, že všetka prevádzka nástrojov zostáva
      vo vašej sieti.
- [ ] **RBAC:** udeľujte iba minimálne potrebné oprávnenia. Vytváranie hostiteľov schopností vyžaduje rolu **Contributor** v
      konte účtu Foundry; priradenie prístupu k vašim prostriedkom Azure vyžaduje rolu **User Access Administrator**
      alebo **Owner**.
- [ ] **Správa nástrojov Hosted MCP:** skontrolujte každý server MCP, ktorý môže váš agent volať, a nastavte
      **režim schvaľovania** (pozrite §8). Nikdy nesprístupňujte produkčnému agentovi neskontrolovaný externý nástroj.
- [ ] **Pozorovateľnosť:** potvrďte, že trasovanie/a telemetria sú zapnuté (v lekcii 3) na auditovanie volaní nástrojov.
- [ ] **Náklady:** Prostriedky BYO (Cosmos DB, AI Search, Storage) sa účtujú do *vášho* predplatného —
      nastavte ich kapacitu a monitorujte ich. Pri základnom nastavení je úložisko súčasťou spravovanej služby.

---

## 8. Nástroje Hosted MCP a pracovné postupy schvaľovania

Agent na zaškoľovanie vývojárov z lekcie 4 už používa **nástroj Hosted MCP** —
[server MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — pridaný pomocou:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol **Model Context Protocol (MCP)** je otvorený štandard, ktorý agentovi umožňuje vyhľadávať nástroje a volať ich prostredníctvom jednotného rozhrania.
Externé nástroje **Nástroje Hosted MCP** umožňujú službe Foundry volať server MCP v mene
agenta. V produkčnom prostredí sú dôležité dva nástroje správy:

- **`approval_mode`** — určuje, či musí ľudský/volajúci schváliť každé vyvolanie nástroja.
  - `never_require` je praktické pre dôveryhodný server určený iba na čítanie, ako je Microsoft Learn.
  - V prípade serverov, ktoré môžu **zapisovať** alebo pristupovať k citlivým systémom, vyžadujte schválenie, aby sa volanie
    pred vykonaním skontrolovalo. Ide o váš **pracovný postup schvaľovania**.
- **Zoznam povolených serverov** — pripájajte iba servery MCP, ktoré ste skontrolovali a ktorým dôverujete. S adresou MCP
  zaobchádzajte ako s akoukoľvek inou závislosťou produkčného prostredia.

> **Návrhové cvičenie:** na papieri zmeňte politiku na `always_require`. Kde by ste zobrazili
> názov nástroja a jeho argumenty, overili totožnosť schvaľovateľa a odoslali jeho schválenie alebo zamietnutie
> späť agentovi? Textový adaptér ChatKit z lekcie 4 **tento** spiatočný tok nevykonáva;
> samotná zmena príznaku nevytvorí potvrdzovacie používateľské rozhranie.

---

## Čo bolo overené

Overené 10. decembra 2026 pomocou `azd` 1.40.2 a `azure.ai.agents` 1.3.1 v jednorazovom
projekte Microsoft Foundry s použitím agenta z lekcie 4.

- **Spustené naživo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` a `delete --force`.
- **Spustenie naživo prostredníctvom súpravy SDK, nie rozhrania CLI:** pri vytváraní, vypisovaní a zobrazovaní relácie. Oneskorenie pri prihlasovaní na
  testovacom počítači spôsobovalo, že zodpovedajúce volania `azd ai agent sessions create`, `list` a `show` zlyhávali prerušovane, preto
  presné príkazy uvedené v časti [Prevádzka nasadeného hostovaného agenta](#operate-a-deployed-hosted-agent) neboli
  pre tieto tri podpríkazy overené spustením naživo (hoci sa v pomocníkovi rozhrania CLI nachádzajú).
- **Nespustené:** štandardné nastavenie s Capability Hostmi (v častiach 3 až 5), úložisko BYO a
  kontrolný zoznam správy. Tieto časti považujte za návrhové usmernenia a pred spustením v prostredí skontrolujte každý príkaz na prepojenej
  stránke Learn.

---

## Praktické cvičenia

1. **Zaraďte scenár.** Pri každom z nasledujúcich prípadov rozhodnite, či zvolíte *základné* alebo *štandardné* nastavenie, a svoje rozhodnutie zdôvodnite:
   (a) ukážka na hackathone, (b) asistent na zaškoľovanie v zdravotníctve, ktorý spracúva osobné údaje, (c) interný
   bot na často kladené otázky, (d) agent banky, ktorý musí uchovávať všetky údaje v rámci oblasti.
2. **Zmapujte úložisko.** Pre agenta z lekcie 4 uveďte, ktorá vlastnosť hostiteľa schopností bude uchovávať
   jeho (a) históriu chatu, (b) nahraté súbory zamestnancov, (c) vektorové vloženia.
3. **Navrhnite pracovný postup schvaľovania.** Pridajte agentovi hypotetický nástroj MCP „vytvoriť tiket Jira“.
   Čo `approval_mode` by ste použili a prečo?
4. **Kompromis v nákladoch.** Napíšte dve alebo tri vety o nákladoch spojených s prechodom zo základného
   na štandardné nastavenie pre agenta s vysokou prevádzkou.
5. **Zaraďte scenár: agent s promptom, agent s promptom + prostredie Copilot alebo hostovaný agent.**
   Vyberte možnosť pre (a) FAQ s podporovanými vyhľadávacími nástrojmi, (b) experiment dostupný iba vo verzii Preview, ktorý skúma
   súbory pomocou zručností a príkazov shellu, a (c) produkčný pracovný postup zaškoľovania s vlastným
   middleware, schvaľovaním a odovzdávaním špecialistom. Vysvetlite, kto riadi orchestráciu a prečo
   prostredie Microsoft Copilot **(vo verzii Preview)** vo Foundry nie je vhodnou voľbou pre produkčné prostredie.

---

## Zdroje

- [Šablóna Bicep pre štandardné nastavenie a predpoklady](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosty — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Štandardné nastavenie agenta (so vstavanou pripravenosťou na podnikové nasadenie)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Použitie vlastných prostriedkov](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Nastavenie prostredia agenta (základné alebo štandardné)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Nastavenie súkromnej siete pre Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Pridanie pripojenia do projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s promptmi v službe Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie prostredia Microsoft Copilot s agentmi s promptmi (vo verzii Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie o prostredí Microsoft Copilot a odolnosť hostovaného agenta](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci prostredie Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným modulom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Odolnosť dlho bežiacich hostovaných agentov](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Možnosti sietí pre Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostovaný agent vo vlastnom klastri AKS (vo verzii Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — pozrite [lekciu 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Prostredia v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Prechod na prostredie Microsoft Copilot v Copilot Studio (vo verzii Preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Odstránenie prostriedkov:** Ak ste zriadili vyhradené laboratórne prostredie, skontrolujte jeho prostriedky a po dokončení odstráňte skupinu
prostriedkov laboratórneho prostredia. Odstránením iba agenta sa nezastaví účtovanie za jeho prostriedky BYO na
vyhľadávanie, databázu, úložisko ani monitorovanie. Neodstraňujte zdieľané prostriedky.

**Predchádzajúca lekcia:** [Lekcia 4 — Nasadenie agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Nasledujúca lekcia:** [Lekcia 6 — Súprava nástrojov Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->