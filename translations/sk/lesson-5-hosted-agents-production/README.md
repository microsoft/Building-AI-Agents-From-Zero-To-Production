# Lekcia 5: Produkčné hostované agenty — úložisko, pamäť a správa

V [Lekcii 4](../lesson-4-agentdeployment/README.md) ste nasadili agenta Developer Onboarding
ako **hostovaného agenta Microsoft Foundry** a pred neho umiestnili frontend ChatKit. Táto
lekcia odpovedala na otázku *"ako nasadiť agenta?"*. Táto lekcia odpovedá na ďalšie otázky
v podnikovom prostredí: **Kde sa ukladajú údaje môjho agenta? Kto ich spravuje? Ako splním požiadavky na súlad,
sieťové pripojenie a správu?**

Najdôležitejším poznatkom tejto lekcie je rozdiel medzi **hostovaným agentom** a
**hostiteľom schopností** — dvoma pojmami, ktoré si možno ľahko pomýliť, no riešia úplne odlišné
problémy.

## Ciele vzdelávania

Na konci tejto lekcie budete vedieť:

- Vysvetliť, čo vám poskytuje **hostovaný agent** — (vykonávanie spravované spoločnosťou Microsoft) — a čo **neposkytuje**.
- Vybrať, kto spravuje orchestráciu: promptový agent, ukážkový **(preview)** modul Microsoft Copilot
  vo Foundry alebo váš kód hostovaného agenta.
- Vysvetliť, čo je **hostiteľ schopností** a kedy ho presne potrebujete.
- Vybrať si medzi **základným nastavením agenta** (s úložiskom spravovaným spoločnosťou Microsoft) a **štandardným nastavením agenta**
  (s vlastnými prostriedkami Azure).
- Porozumieť tomu, ako sa ukladajú **história konverzácií, nahraté súbory a vektorové úložiská** a ako ich
  presmerovať do vlastných služieb Azure Cosmos DB, Azure Storage a Azure AI Search.
- Používať riadiace mechanizmy: suverenitu údajov, súkromné sieťové pripojenie a **schvaľovanie nástrojov Hosted MCP**.

---

## Požiadavky

1. Dokončili ste [Lekciu 4](../lesson-4-agentdeployment/README.md) — máte nasadeného hostovaného agenta.
2. Projekt **Microsoft Foundry** a konto Azure s povoleniami na vytváranie prostriedkov
   (Cosmos DB, Storage, Azure AI Search) a priraďovanie rolí v predplatnom/a skupine prostriedkov.
3. **Azure CLI** s overením: `az login` (a `az account set --subscription <id>` ak máte
   viac než jedno predplatné).
4. Ak budete postupovať podľa voliteľného postupu zriaďovania, **Azure CLI s Bicep** a kvótu pre
   vybratý model, SKU a oblasť. Na túto lekciu nie je potrebné inštalovať žiadne balíky Pythonu.

> Táto lekcia sa zameriava najmä na koncepty a riadiacu rovinu. Môžete si ju prečítať celú bez toho, aby ste
> čokoľvek zriaďovali, a potom, keď budete pripravení nakonfigurovať
> štandardné nastavenie, vyskúšať praktické cvičenia.

---

## 1. Hostovaní agenti: čo za vás spravuje Foundry

A **hostovaný agent** je agent, ktorého *prostredie vykonávania* spravuje spoločnosť Microsoft
prostredníctvom služby Foundry Agent Service. Keď nasadíte hostovaného agenta (tak, ako ste to urobili v Lekcii 4), Foundry poskytuje:

- **Výpočtové prostriedky** — prostredie, v ktorom sa vykonáva kód a nástroje vášho agenta.
- **Veľkosť výpočtových prostriedkov** — Foundry spravuje prideľovanie izolovaných prostredí; `azure.yaml` požiadavky
  Lekcie 4 určujú procesor a pamäť pre každé izolované prostredie.
- **Identita** — spravovanú identitu agenta, vďaka ktorej sa overuje v službe Azure bez tajných údajov.
- **Pozorovateľnosť** — trasovanie a telemetriu (pozrite si časť o pozorovateľnosti v Lekcii 3).
- **Správa relácií** — platforma spravuje relácie hostovaného agenta. Volajúci však stále musia identifikovať
  konverzáciu, nadväzovať na odpovede alebo odoslať históriu potrebnú pre ďalší ťah.

> **Kľúčový bod:** Na **spustenie** hostovaného agenta nepotrebujete nakonfigurovať hostiteľa schopností len preto, aby ste *spustili* hostovaného
> agenta. Hostovaný agent funguje hneď po vybalení v infraštruktúre spravovanej spoločnosťou Microsoft.

> **Možnosť hostovania (ukážková verzia).** Predvolene spravuje výpočtové prostredie aj Foundry. Ak vaša
> organizácia musí prevádzkovať pracovné zaťaženia agentov vo vlastnej hranici Kubernetes, Foundry môže hostovať
> rovnakého kontajnerového agenta v klastri **AKS, ktorý vlastníte**. Tým sa správa klastra prenáša na vás
> a niektoré funkcie sa líšia. Pozrite si [Lekciu 8](../lesson-8-hosted-agents-on-aks/README.md).

### Prevádzka nasadeného hostovaného agenta

V **adresári nasadenia, ktorý ste inicializovali** v Lekcii 4, skontrolujte verziu a jej volateľný
koncový bod. `show` uvádza, či je verzia aktívna; `endpoint show` uvádza, ako sa k nej môžu klienti
pripojiť. Ani jeden príkaz neodosiela požiadavku modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Na nižšie uvedený `agent_session_id` použite hodnotu vrátenú príkazom `create` pre `SESSION_ID` nižšie (Bash). Táto relácia je
izolované prostredie vo virtuálnom počítači, **nie** prepis. Zvyčajne sa vytvorí pri prvom vyvolaní;
vytvorte ju explicitne, ak pred prvou požiadavkou potrebujete pripraviť súbor.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` uvoľní spustené výpočtové prostriedky a zachová súbory bežnej relácie; `delete` natrvalo
odstráni reláciu aj jej súbory. Ani jeden príkaz nenahrádza odstránenie konverzácie Responses.
Foundry škáluje **podľa relácie,**, nie podľa repliky: alokácia procesora a pamäte z Lekcie 4 sa účtuje
za každé aktívne izolované prostredie vrátane nečinnosti až do pozastavenia. Pred výberom oblasti nasadenia si overte [regionálnu dostupnosť hostovaných agentov
a ceny](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
Nie sú potrebné žiadne prepínače ukážkových funkcií.
Ak chcete agenta vyvolať automaticky podľa časovača alebo udalosti, pozrite si [Lekciu 10: rutiny](../lesson-10-routines/README.md) (ukážková verzia).
Informácie o kontrolných bránach pri vyhodnocovaní požiadaviek na zlúčenie, testoch funkčnosti a fázovanom nasadení a propagácii nájdete v
[Lekcii 13: CI/CD pre agentov](../lesson-13-agent-cicd/README.md).

---

## 2. Hostovaný agent, promptový agent alebo modul Copilot?

V [Lekcii 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)ste si vybrali typ agenta
ešte pred výberom podrobností nasadenia. O **hostovaného agenta** ide z hľadiska *miesta, kde sa agent vykonáva,*, no
výber typu a prostredia vykonávania určuje aj **to, kto spravuje orchestráciu**. Hostovanie vo Foundry
neznamená, že Foundry určuje riadiaci tok vášho kódu.

| Výber vo Foundry | Kto spravuje orchestráciu? | Čo spravujete vy | Vyberte ho, keď |
|---|---|---|---|
| **Promptový agent** | Foundry koordinuje nakonfigurovaný model a podporované nástroje | Verziovaná definícia: model, pokyny a nástroje | Na danú úlohu stačí konfigurácia |
| **Promptový agent s modulom Microsoft Copilot (ukážková verzia)** | Microsoft prevádzkuje spravovanú slučku, nástroje, zručnosti, pracovný priestor izolovaného prostredia a vstavané delegovanie subagentom | Definícia promptového agenta a skontrolované nástroje a zručnosti | Potrebujete prácu s viacerými krokmi, nástrojmi, zručnosťami, súbormi alebo príkazmi bez prevádzkovania prostredia vykonávania |
| **Hostovaný agent** | Vy spravujete riadiaci tok rámca a aplikácie; Foundry spravuje hostovanie | Kód, kontajner, závislosti, middleware a správanie pri obnove | Potrebujete vlastný stav, vetvenie, schvaľovanie ľuďmi, odovzdávanie riadenia alebo orchestráciu viacerých agentov |

Modul je **voľbou prostredia vykonávania pre promptového agenta,**, nie iným typom agenta. Promptoví agenti
s modulom aj bez neho sa vyvolávajú prostredníctvom rozhrania Responses API. Ak
potrebujete meniť rámec, závislosti alebo model procesu, a nie konfigurovať
spravovanú slučku, vyberte si hostovaného agenta. Odolnosť hostovaných agentov pri dlhom behu sa stala všeobecne dostupnou
**28. októbra 2026**; vaša aplikácia stále potrebuje kontrolné body a ochranu pred duplicitnými akciami.
Nepovolí sa len tým, že zachováte konverzáciu.

> **Kľúčový bod:** Modul Microsoft Copilot vo Foundry je **(ukážková verzia)**. Vyberte ho iba pri
> vytváraní agenta; prepnutie existujúceho agenta nie je podporované. Použitie vlastného modelu nie je
> podporované a Microsoft neodporúča toto ukážkové prostredie vykonávania pre produkčné pracovné zaťaženia.

Rozhodnutie o údajoch posudzujte samostatne. **Hostitelia schopností** naďalej určujú, kde sa nachádzajú podporované údaje služby Agent Service,
bez ohľadu na zvolený typ agenta; nevyberajú mechanizmus orchestrácie.
Pracovný priestor konverzácií modulu nenahrádza trvalé úložisko výstupov a
hostiteľ schopností nepresmeruje všetky súbory izolovaného prostredia ani údaje externých nástrojov.
Skontrolujte hranice úložiska a schvaľovania každej pripojenej služby.

Copilot Studio ponúka modul Microsoft Copilot aj spolu so svojím štandardným modulom.
Jeho tvorba v prirodzenom jazyku, **(ukážková verzia,)**, zručnosti, háčiky, natívny Code Interpreter a pamäť
**(ukážková verzia,)** majú vlastnú podporu a účtovanie podľa používania prostredníctvom Copilot Credits.
Aktualizácia v Studio **(ukážková verzia)** vytvorí nového agenta s modulom zo štandardného agenta namiesto toho, aby
prepínala existujúceho agenta na mieste.
Nep prenášajte obmedzenia ani predpoklady o účtovaní ukážkovej verzie Foundry na inú platformu.

---

## 3. Hostovaní agenti a hostitelia schopností

**Hostovaní agenti a hostitelia schopností riešia odlišné problémy.**

**Hostovaní agenti** poskytujú prostredie vykonávania spravované spoločnosťou Microsoft vrátane výpočtových prostriedkov, škálovania,
identity, pozorovateľnosti a správy relácií. Na spustenie hostovaného agenta **nepotrebujete** hostiteľov schopností.
Hostovaný agent

**Hostitelia schopností** sú potrební iba vtedy, keď chcete, aby služba Agent Service používala **zákazníkom vlastnené
prostriedky** namiesto úložiska spravovaného spoločnosťou Microsoft. Ak vám vyhovuje predvolené
úložisko spravované spoločnosťou Microsoft, vektorové vyhľadávanie a trvalé ukladanie konverzácií, **nie je potrebné konfigurovať
hostiteľa schopností.**

Ak vaša organizácia vyžaduje **suverenitu údajov, kontroly súladu alebo úložisko vo vlastných prostriedkoch
Azure Cosmos DB, Azure Storage Account a Azure AI Search,**, potom
nakonfigurujte hostiteľov schopností, aby sa služba Agent Service pripojila k týmto prostriedkom.
Sieťové pripojenie vyberajte samostatne: súkromné sieťové pripojenie je podporované pri základnom aj štandardnom nastavení
v súlade s [požiadavkami na sieťové pripojenie](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Jednou vetou:

> Hostovaný agent **sa týka** miesta, kde sa agent vykonáva. *Hostiteľ schopností*. sa týka **miesta, kde sa nachádzajú** údaje agenta *Oblasť záujmu
> Hostovaný agent*.

| Hostiteľ schopností | Výpočtové prostriedky | škálovanie |
|---------|--------------|-----------------|
| identita / ✅ Poskytuje sa / Pozorovateľnosť | trasovanie | — |
| ✅ Poskytuje sa / Správa relácií konverzácií a vlákien | ✅ Poskytuje sa | — |
| Presmerovanie | miesta uloženia | Kde sa ukladá história konverzácií *Predvolene spravované spoločnosťou Microsoft* |
| Vaša služba Azure Cosmos DB | Kde sa ukladajú nahraté súbory | Predvolene spravované spoločnosťou Microsoft |
| Váš účet Azure Storage | Kde sa ukladajú vektorové vloženia | Predvolene spravované spoločnosťou Microsoft |
| Vaša služba Azure AI Search | Je potrebný na spustenie agenta? | Iba ak si zvolíte typ hostovaného agenta |
| ❌ Nie — voliteľné | Je potrebný na suverenitu údajov | Vlastné úložisko? |
| ❌ Samostatne to nestačí / ✅ Áno | 4. Základné a štandardné nastavenie agenta | Foundry označuje tieto dve konfigurácie údajov ako |

---

## základné

a **štandardné** nastavenie agenta. **Kedy zostať pri základnom nastavení** bez hostiteľa schopností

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

### Vývoj, prototypovanie a testovanie. (Interné nástroje, pri ktorých úložisko spravované spoločnosťou Microsoft spĺňa zásady spracovania údajov.)

- Chcete čo najrýchlejšie získať funkčného agenta s minimom infraštruktúry.
- Kedy potrebujete štandardné nastavenie
- hostitelia schopností

### Suverenita údajov (— podporované údaje služby Agent Service musia zostať vo vašom predplatnom Azure a v jeho)

- **oblasti.** Bezpečnostné opatrenia/— musíte používať vlastné účty úložiska, databázy a vyhľadávacie služby.
- **Súlad** — máte regulačné alebo organizačné požiadavky týkajúce sa umiestnenia údajov.
- **Samotné súkromné sieťové pripojenie nevyžaduje štandardné nastavenie. Základné aj štandardné nastavenie podporujú** vlastné virtuálne siete; štandardné nastavenie navyše umiestňuje podporované údaje agentov do vašich prostriedkov.

Odporúčanie spoločnosti Microsoft
používajte

> **samostatné:** kontá *a projekty Foundry pre štandardné a* základné nastavenie. Existujúce definície agentov, súbory, konverzácie a vektorové úložiská/sa pri prepnutí úložiska
> ne **migrujú
> Neskúšajte to na funkčnom projekte z Lekcie 4.** 5. Ako fungujú hostitelia schopností

---

## Hostiteľ

schopností **je podradený prostriedok, ktorý konfigurujete na** dvoch úrovniach: **v konte Foundry**: a v projekte Foundry. **Informuje službu Agent Service o tom, kde ukladať a spracovávať údaje agenta:**
históriu konverzácií, nahraté súbory a vektorové úložiská. **Najdôležitejšie sú dve pravidlá:**. Najprv konto, potom projekt
Projektového hostiteľa schopností nemôžete vytvoriť, ak už neexistuje

hostiteľ schopností na úrovni konta.

1. **Konfigurácia sa nededí.** Projektového
   hostiteľa schopností skutočne číta služba Agent Service,
2. **aby určila, ktoré úložiská.** konverzácií **a vektorové prostriedky má používať. Pripojenia na úrovni konta** sa
   nepoužívajú automaticky v projekte — hostiteľ schopností projektu na ne musí/explicitne odkazovať./Pripojenia potrebné pre štandardné nastavenie
   Hostitelia schopností odkazujú na *pripojenia* vytvorené v projekte vášho konta Foundry
   a smerujúce na

### vaše prostriedky Azure:

Vlastnosť hostiteľa schopností **Ukladá** (Váš prostriedok Azure/Definície agentov a história konverzácií) Azure Cosmos DB
Nahraté súbory

| úložisko objektov blob | Azure Storage Account | Vektorové vloženia na vyhľadávanie |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | vyhľadávanie | Azure AI Search |
| `storageConnections` | voliteľné / Vaše vlastné nasadenia modelov | Azure OpenAI |
| `vectorStoreConnections` | Každé pripojenie musí obsahovať/službu, | URL koncového bodu, |
| `aiServicesConnections` *(nie)* | ID prostriedku, | a vyplnené |

úplné ID prostriedku Azure; inak služba Agent Service `authType`, `category`, `target` (nedokáže počas vykonávania nájsť prostriedok. **Konfigurácia hostiteľov schopností**, riadiaca rovina
Pre nové testovacie prostredie použite šablónu Bicep spoločnosti Microsoft pre)štandardné nastavenie `metadata.ResourceId` (Zriadi alebo pripojí služby úložiska, nakonfiguruje pripojenia a priradenia rolí) a vytvorí hostiteľov schopností v požadovanom poradí. Pred nasadením si prečítajte parametre šablóny:
vyberte podporovanú

### verziu modelu a kapacitu pre svoju oblasť namiesto prijatia predvoleného modelu a skontrolujte voliteľné prostriedky telemetrie. Môžu sa účtovať poplatky (aj vtedy, ak agent nikto nevyvolá. Použite)

nastavenie so súkromnou sieťou [namiesto šablóny pre verejnú sieť, ak je to potrebné.](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
x
x **x**
x `gpt-5.1` x
x
x [x](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
x

Nasledujúce **Azure Resource Manager** požiadavky znázorňujú iba dva hostiteľské prostriedky capability host
prostriedky; nevytvárajú **nie** záložné služby, povolenia ani pripojenia. Najprv
vytvorte **účet** hostiteľa capability pre účet a počkajte na úspešné zriadenie:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Potom vytvorte **projektového** hostiteľa capability, ktorý odkazuje na vaše pripojenia:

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
> - **Jeden hostiteľ capability na rozsah.** Druhý hostiteľ v rovnakom rozsahu vráti `409 Conflict`.
> - **Bez aktualizácií.** Ak chcete zmeniť konfiguráciu, musíte **odstrániť a znova vytvoriť** hostiteľa capability.
> - **Odstránenie je deštruktívne.** Odstránením hostiteľa capability sa agentom odoberie prístup k súborom,
>   konverzáciám a vektorovým úložiskám, na ktoré odkazoval.

### Overte funkčnosť

Po konfigurácii spustite testovaciu konverzáciu a potvrďte, že:

- Konverzácie sa zobrazujú v **Azure Cosmos DB**.
- Nahraté súbory sa zobrazujú vo vašom **účte Azure Storage**.
- Vektorové údaje sa zobrazujú vo vašom **indexe Azure AI Search**.

---

## 6. Správa pamäte a kontextu

„Správa relácií“ (je funkcia Hosted Agent) a „miesto ukladania vlákien“ (hostiteľ capability
spoločne zabezpečujú vášmu agentovi) kombinujú sa a poskytujú agentovi **pamäť**:

- Konverzácia Foundry **Foundry** uchováva usporiadané položky chatu. Prípadne môže rozhranie Responses API
  reťaziť volania prostredníctvom `previous_response_id`ako v dymových testoch lekcie 4. Nie je to to isté ako
  ukladanie ľubovoľného stavu procesu alebo zapamätanie všetkých minulých chatov.
- Pri **základnom nastavení**, vlákna/sa stav konverzácie nachádza v úložisku spravovanom spoločnosťou Microsoft.
- Pri **štandardnom nastavení**, sa ten istý stav ukladá do **vášho Azure Cosmos DB** prostredníctvom
  `threadStorageConnections` čo vám poskytuje trvalú, dotazovateľnú a suverénnu históriu konverzácií.

Vlákno ChatKit z **lekcie 4** je samostatný záznam v databáze SQLite backendu. Jeho
nedávne položky sa prehrajú pri ďalšej požiadavke. Hostiteľ capability **nepresúva** túto
databázu, trasovania, komunikáciu MCP ani údaje externých nástrojov do Cosmos DB. Pri navrhovaní zásad uchovávania, prístupu a odstraňovania počítajte s týmito kópiami
samostatne.

**Dlhodobá pamäť (vo verzii Preview).** Konverzácia si pamätá jeden chat. Ak si chcete pamätať fakty o používateľovi
naprieč samostatnými konverzáciami, použite úložisko pamäte Foundry, ktorému sa venuje
[lekcia 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Kontrolný zoznam správy a zabezpečenia

Pri presune hostovaného agenta z prototypu do produkcie použite tento kontrolný zoznam:

- [ ] **Zdokumentujte typ agenta a výber runtime prostredia;** do produkcie neumiestňujte runtime prostredia vo verzii Preview, ako je
      prostredie Microsoft Copilot **(vo verzii Preview)** vo Foundry.
- [ ] **Rozhodnite sa medzi základným a štandardným nastavením** podľa otázok v §4 a rozhodnutie zdokumentujte.
- [ ] **Suverenita údajov:** ak je to potrebné, nakonfigurujte hostiteľov capability tak, aby sa história konverzácií
      (v Cosmos DB)súbory (v Storage)a vektory (v AI Search) nachádzali vo vašom predplatnom/a oblasti.
- [ ] **Súkromné siete:** vyberte podporovanú konfiguráciu vlastnej virtuálnej siete pre základné alebo
      štandardné nastavenie a preskúmajte odchádzajúce závislosti, namiesto predpokladu, že všetka prevádzka nástrojov zostáva
      vo vašej sieti.
- [ ] **RBAC:** udeľujte minimálne potrebné oprávnenia. Vytvorenie hostiteľov capability vyžaduje rolu **Contributor** v účte
      Foundry; na priradenie prístupu k vašim prostriedkom Azure je potrebná rola **User Access Administrator**
      alebo **Owner**.
- [ ] **Správa nástrojov Hosted MCP:** skontrolujte každý server MCP, ktorý môže váš agent volať, a nastavte
      **režim schvaľovania** (pozri §8). Nikdy nesprístupňujte produkčnému agentovi nepreverený externý nástroj.
- [ ] **Pozorovateľnosť:** overte, že je povolené/trasovanie a telemetria (v lekcii 3) aby ste mohli auditovať volania nástrojov.
- [ ] **Náklady:** Prostriedky BYO (Cosmos DB, AI Search, Storage) sa účtujú do *vášho* predplatného —
      naplánujte ich kapacitu a monitorujte ich. Základné nastavenie zahŕňa úložisko v rámci spravovanej služby.

---

## 8. Nástroje Hosted MCP a pracovné postupy schvaľovania

Agent Developer Onboarding v lekcii 4 už používa nástroj **Hosted MCP** — server
[Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — pridaný pomocou:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(protokol kontextu modelu) (MCP)** je otvorený štandard, ktorý umožňuje agentovi vyhľadávať a volať
externé nástroje prostredníctvom jednotného rozhrania. **Nástroje Hosted MCP** umožňujú Foundry volať server MCP v mene
agenta. V produkčnom prostredí sú dôležité dva mechanizmy správy:

- **`approval_mode`** — určuje, či musí ľudský/volajúci schváliť každé vyvolanie nástroja.
  - `never_require` je vhodné pre dôveryhodný server iba na čítanie, ako je Microsoft Learn.
  - V prípade serverov, ktoré môžu **zapisovať** alebo pristupovať k citlivým systémom, vyžadujte schválenie, aby sa volanie
    pred vykonaním skontrolovalo. Toto je váš **pracovný postup schvaľovania**.
- **Zoznam povolených serverov** — pripájajte iba servery MCP, ktoré ste preverili a ktorým dôverujete. S adresou MCP
  URL zaobchádzajte ako s každou inou produkčnou závislosťou.

> **Návrhové cvičenie:** zmeňte politiku na papieri na `always_require`. Kde by ste zobrazili
> názov nástroja a argumenty, overili totožnosť schvaľovateľa a poslali jeho schválenie alebo zamietnutie
> späť agentovi? Textový adaptér ChatKit z lekcie 4 **tento** obojstranný tok nerealizuje;
> samotná zmena príznaku nevytvorí používateľské rozhranie na potvrdenie.

---

## Čo bolo overené

Overené 10. decembra 2026 pomocou verzií `azd` 1.40.2 a `azure.ai.agents` 1.3.1 v dočasnom
projekte Microsoft Foundry s použitím agenta z lekcie 4.

- **Spustené naživo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` a `delete --force`.
- **Spustené naživo prostredníctvom SDK, nie CLI:** pri vytváraní, vypisovaní a zobrazovaní relácie. Oneskorenie pri prihlasovaní na
  testovacom počítači spôsobovalo, že ekvivalentné volania `azd ai agent sessions create`, `list` a `show` zlyhávali prerušovane, preto
  presné príkazy v časti [Prevádzka nasadeného hostovaného agenta](#operate-a-deployed-hosted-agent) neboli
  naživo overené pre tieto tri podpríkazy (hoci sa v pomocníkovi CLI nachádzajú).
- **Nespustené:** štandardné nastavenie s hostiteľmi capability (v častiach 3 až 5), vlastné úložisko a
  kontrolný zoznam správy. Tieto časti považujte za návrhové odporúčania a pred spustením príkazov vo svojom prostredí si každý z nich overte na prepojenej stránke
  Learn.

---

## Praktické cvičenia

1. **Zaraďte scenár.** Pri každom z nasledujúcich príkladov rozhodnite, či ide o *základné* alebo *štandardné* nastavenie, a svoje rozhodnutie zdôvodnite:
   (a) ukážka z hackathonu, (b) asistent pri nástupe do zdravotníctva, ktorý spracúva osobné údaje, (c) interný
   bot s často kladenými otázkami, (d) bankový agent, ktorý musí uchovávať všetky údaje v rámci jednej oblasti.
2. **Zmapujte úložisko.** Pre agenta z lekcie 4 uveďte, ktorá vlastnosť hostiteľa capability by ukladala jeho
   údaje: (a) históriu chatu, (b) nahraté súbory zamestnancov, (c) vektorové vloženia.
3. **Navrhnite pracovný postup schvaľovania.** Pridajte do agenta hypotetický nástroj MCP „vytvoriť tiket Jira“.
   Čo `approval_mode` by ste použili a prečo?
4. **Kompromis v nákladoch.** Napíšte dve alebo tri vety o nákladoch spojených s prechodom zo základného
   na štandardné nastavenie pri agentovi s vysokou prevádzkou.
5. **Zaraďte scenár: promptový agent, promptový agent + prostredie Copilot alebo hostovaný agent.**
   Vyberte riešenie pre (a) bot s často kladenými otázkami, ktorý používa podporované vyhľadávacie nástroje, (b) experiment dostupný iba vo verzii Preview, ktorý vyhľadáva v
   súboroch pomocou zručností a príkazov shellu, a (c) produkčný pracovný postup na prijímanie zamestnancov s vlastným
   middleware, schvaľovaním a odovzdávaním špecialistom. Vysvetlite, kto riadi orchestráciu a prečo
   prostredie Microsoft Copilot **(vo verzii Preview)** vo Foundry nie je vhodnou produkčnou voľbou.

---

## Zdroje

- [Šablóna Bicep pre štandardné nastavenie a požiadavky](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Hostitelia capability — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Štandardné nastavenie agenta (so zabudovanou pripravenosťou na podnikové nasadenie)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Používanie vlastných prostriedkov](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Nastavenie prostredia agenta (základné alebo štandardné)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Nastavenie súkromnej siete pre Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Pridanie pripojenia k projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Prehľad Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptoví agenti v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie prostredia Microsoft Copilot s promptovými agentmi (vo verzii Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie o prostredí Microsoft Copilot a odolnosť hostovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci prostredie Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným jadrom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Odolnosť hostovaných agentov s dlhým časom behu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Možnosti sietí pre Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostovaný agent vo vlastnom klastri AKS (vo verzii Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — pozri [lekciu 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Prostredia Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Inovácia na prostredie Microsoft Copilot v Copilot Studio (vo verzii Preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Vyčistenie:** Ak ste zriadili vyhradené laboratórne prostredie, skontrolujte jeho prostriedky a po dokončení odstráňte jeho
skupinu prostriedkov. Odstránením samotného agenta sa nezastaví účtovanie za jeho vlastné prostriedky BYO
na vyhľadávanie, databázu, úložisko ani monitorovanie. Neodstraňujte zdieľané prostriedky.

**Predchádzajúca:** [Lekcia 4 — Nasadenie agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Nasledujúca:** [Lekcia 6 — Súprava nástrojov Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->