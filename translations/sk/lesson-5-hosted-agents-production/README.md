# Lekcia 5: Produkční hostovaní agenti — úložisko, pamäť a správa

V [lekcii 4](../lesson-4-agentdeployment/README.md) ste nasadili agenta pre zaškoľovanie vývojárov
ako **hostovaného agenta Microsoft Foundry** a pred neho umiestnili frontend ChatKit. Táto
lekcia odpovedala na otázku *„ako nasadím agenta?“*. Táto lekcia odpovedá na otázky, ktoré nasledujú
vo veľkej organizácii: **Kde sa ukladajú údaje môjho agenta? Kto ich spravuje? Ako splním požiadavky na súlad,
sieťové pripojenie a správu?**

Najdôležitejšou myšlienkou tejto lekcie je rozdiel medzi **hostovaným agentom** a
**hostiteľom schopností** — dvoma pojmami, ktoré sa dajú ľahko zameniť, ale riešia úplne odlišné
problémy.

## Ciele vzdelávania

Na konci tejto lekcie budete vedieť:

- Vysvetliť, čo vám poskytuje **hostovaný agent** (vykonávanie spravované spoločnosťou Microsoft) a čo **neposkytuje**.
- Vysvetliť, čo je **hostiteľ schopností** a kedy ho presne potrebujete.
- Vybrať si medzi **základným nastavením agenta** (úložisko spravované spoločnosťou Microsoft) a **štandardným nastavením agenta**
  (vlastné prostriedky Azure).
- Pochopiť, ako sa ukladajú **história konverzácií, nahrané súbory a vektorové úložiská** a ako
  ich presmerovať do vlastných služieb Azure Cosmos DB, Azure Storage a Azure AI Search.
- Uplatňovať pravidlá správy: suverenitu údajov, súkromné sieťové pripojenie a **schvaľovanie nástrojov hostovaného MCP**.

---

## Požiadavky

1. Dokončená [lekcia 4](../lesson-4-agentdeployment/README.md) — máte nasadeného hostovaného agenta.
2. Projekt **Microsoft Foundry** a účet Azure s povoleniami na vytváranie prostriedkov
   (Cosmos DB, Storage, Azure AI Search) a priraďovanie rolí v predplatnom/skupine prostriedkov.
3. Overené **Azure CLI**: `az login` (a `az account set --subscription <id>`, ak máte
   viac než jedno predplatné).
4. Nainštalované **Azure Developer CLI** (`azd`) — používa sa v procese zriaďovania štandardného nastavenia.
5. **Python 3.12+** s nainštalovanými závislosťami kurzu (`pip install -r ../requirements.txt`).
6. Aktuálne, nezrušené nasadenie modelu (napríklad `gpt-5.1`). Nepoužívajte zrušené modely GPT-4o / GPT-4.1.

> Táto lekcia je prevažne koncepčná a zameraná na riadiacu rovinu. Môžete si ju prečítať celú bez
> zriaďovania čohokoľvek a potom, keď budete pripravení nakonfigurovať
> štandardné nastavenie, vykonať praktické cvičenia.

---

## 1. Hostovaní agenti: čo za vás spravuje Foundry

**Hostovaný agent** je agent, ktorého *prostredie vykonávania* plne spravuje služba Microsoft
Foundry Agent Service. Keď nasadíte hostovaného agenta (ako v lekcii 4), Foundry poskytuje:

- **Výpočtové prostriedky** — prostredie, v ktorom sa vykonáva kód a nástroje vášho agenta.
- **Škálovanie** — počet replík sa prispôsobuje záťaži (pozrite si `agent.yaml` `scale` v lekcii 4).
- **Identitu** — spravovanú identitu agenta, vďaka ktorej sa autentifikuje v Azure bez tajných kľúčov.
- **Pozorovateľnosť** — sledovanie a telemetriu (pozrite si časť o pozorovateľnosti v lekcii 3).
- **Správu relácií** — vlákna/konverzácie, vďaka ktorým si viacťahové chaty „pamätajú“ predchádzajúce ťahy.

> **Kľúčový bod:** Na samotné *spustenie* hostovaného agenta **nemusíte** konfigurovať hostiteľa
> schopností. Hostovaný agent funguje okamžite v infraštruktúre spravovanej spoločnosťou Microsoft.

---

## 2. Hostovaní agenti a hostitelia schopností

**Hostovaní agenti a hostitelia schopností riešia odlišné problémy.**

**Hostovaní agenti** poskytujú prostredie vykonávania spravované spoločnosťou Microsoft vrátane výpočtových prostriedkov, škálovania,
identity, pozorovateľnosti a správy relácií. Na samotné spustenie
hostovaného agenta **nepotrebujete** hostiteľov schopností.

**Hostitelia schopností** sú potrební iba vtedy, keď chcete, aby Agent Service používala **prostriedky
vlastnené zákazníkom** namiesto úložiska spravovaného spoločnosťou Microsoft. Ak vám vyhovuje predvolené
úložisko spravované spoločnosťou Microsoft, vektorové vyhľadávanie a ukladanie konverzácií, **konfigurácia hostiteľa
schopností nie je potrebná.**

Ak vaša organizácia vyžaduje **suverenitu údajov, súkromné sieťové pripojenie, kontroly súladu alebo
ukladanie vo vlastných prostriedkoch Azure Cosmos DB, Azure Storage Account a Azure AI Search**, nakonfigurujete
hostiteľov schopností, aby sa Agent Service pripojila k týmto prostriedkom.

Jednou vetou:

> **Hostovaný agent** sa týka toho, *kde sa váš agent spúšťa*. **Hostiteľ schopností** sa týka toho, *kde sa nachádzajú
> údaje vášho agenta*.

| Oblasť | Hostovaný agent | Hostiteľ schopností |
|---------|--------------|-----------------|
| Výpočtové prostriedky / škálovanie / identita | ✅ Poskytované | — |
| Pozorovateľnosť / sledovanie | ✅ Poskytované | — |
| Správa relácií konverzácií a vlákien | ✅ Poskytovaná | Presmeruje *miesto uloženia* |
| Miesto uloženia histórie konverzácií | Predvolene spravované spoločnosťou Microsoft | Vaše Azure Cosmos DB |
| Miesto uloženia nahraných súborov | Predvolene spravované spoločnosťou Microsoft | Váš Azure Storage Account |
| Miesto uloženia vektorových vložení | Predvolene spravované spoločnosťou Microsoft | Vaše Azure AI Search |
| Potrebný na spustenie agenta? | ✅ Áno (je to *hostiteľ agenta*) | ❌ Nie — voliteľný |
| Potrebný na suverenitu údajov / vlastné úložisko? | ❌ Samostatne nestačí | ✅ Áno |

---

## 3. Základné a štandardné nastavenie agenta

Foundry označuje tieto dve konfigurácie údajov ako **základné** a **štandardné** nastavenie agenta.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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

### Kedy zostať pri základnom nastavení (bez hostiteľa schopností)

- Vývoj, prototypovanie a testovanie.
- Interné nástroje, pri ktorých úložisko spravované spoločnosťou Microsoft spĺňa vaše zásady spracovania údajov.
- Chcete najrýchlejšie vytvoriť funkčného agenta s minimálnou infraštruktúrou.

### Kedy potrebujete štandardné nastavenie (hostiteľov schopností)

- **Suverenita údajov** — všetky údaje agenta musia zostať vo vašom predplatnom/oblasti Azure.
- **Kontrola zabezpečenia** — musíte používať vlastné účty úložiska, databázy a vyhľadávacie služby.
- **Súlad** — máte regulačné alebo organizačné požiadavky týkajúce sa umiestnenia údajov.
- **Súkromné sieťové pripojenie** — prenos musí zostať vo vašej virtuálnej sieti (vlastná virtuálna sieť).

> **Odporúčanie spoločnosti Microsoft:** používajte *samostatné* účty/projekty Foundry pre štandardné a
> základné nastavenie. Nemiešajte typy nastavenia v rámci toho istého účtu Foundry.

---

## 4. Ako fungujú hostitelia schopností

**Hostiteľ schopností** je podzdroj, ktorý nakonfigurujete na **dvoch úrovniach**: v **účte**
Foundry a v **projekte** Foundry. Oznamuje službe Agent Service, kam ukladať a kde spracovávať údaje agenta:
históriu konverzácií, nahrané súbory a vektorové úložiská.

Najdôležitejšie sú dve pravidlá:

1. **Najprv účet, potom projekt.** Hostiteľa schopností na úrovni projektu nemožno vytvoriť, pokiaľ už neexistuje
   hostiteľ schopností na úrovni účtu.
2. **Konfigurácia sa nededí.** Hostiteľ schopností na úrovni **projektu** je to, čo Agent Service
   skutočne číta pri rozhodovaní o tom, ktoré prostriedky úložiska/konverzácií/vektorov použiť. Pripojenia na úrovni účtu
   sa **nepoužívajú** v projekte automaticky — hostiteľ schopností projektu na ne musí
   výslovne odkazovať.

### Pripojenia potrebné pre štandardné nastavenie

Hostitelia schopností odkazujú na **pripojenia** (vytvorené vo vašom účte/projekte Foundry), ktoré ukazujú na
vaše prostriedky Azure:

| Vlastnosť hostiteľa schopností | Ukladá | Váš prostriedok Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definície agentov + história konverzácií | Azure Cosmos DB |
| `storageConnections` | Nahrané súbory / úložisko objektov blob | Azure Storage Account |
| `vectorStoreConnections` | Vektorové vloženia na vyhľadávanie/vyhľadanie informácií | Azure AI Search |
| `aiServicesConnections` *(voliteľné)* | Vaše vlastné nasadenia modelov | Azure OpenAI |

Každé pripojenie musí mať vyplnené položky `authType`, `category`, `target` (služby **URL koncového bodu**, nie
ID prostriedku) a `metadata.ResourceId` (úplné ID prostriedku Azure), inak Agent Service
nedokáže prostriedok za behu rozpoznať.

### Konfigurácia hostiteľov schopností (riadiaca rovina)

Hostitelia schopností sa v súčasnosti spravujú prostredníctvom **REST API Azure Resource Manager** (zatiaľ neexistuje
súprava SDK na správu hostiteľov schopností). Najprv vytvorte hostiteľa schopností na úrovni **účtu**:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Potom vytvorte hostiteľa schopností na úrovni **projektu**, ktorý odkazuje na vaše pripojenia:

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
> - **Jeden hostiteľ schopností na úroveň.** Druhý hostiteľ na tej istej úrovni vráti `409 Conflict`.
> - **Bez aktualizácií.** Ak chcete zmeniť konfiguráciu, hostiteľa schopností musíte **odstrániť a znova vytvoriť**.
> - **Odstránenie je deštruktívne.** Odstránením hostiteľa schopností sa agentom odoberie prístup k súborom,
>   konverzáciám a vektorovým úložiskám, na ktoré odkazoval.

### Overenie funkčnosti

Po konfigurácii spustite testovaciu konverzáciu a potvrďte, že:

- Konverzácie sa zobrazujú vo vašom **Azure Cosmos DB**.
- Nahrané súbory sa zobrazujú vo vašom **Azure Storage Account**.
- Vektorové údaje sa zobrazujú vo vašom **indexe Azure AI Search**.

---

## 5. Správa pamäte a kontextu

„Správa relácií“ (funkcia hostovaného agenta) a „miesto uloženia vlákien“ (oblasť, ktorú rieši hostiteľ schopností)
spoločne poskytujú agentovi **pamäť**:

- **Vlákno** (konverzácia) obsahuje zoradené ťahy chatu. Volania rozhrania Responses API sa spájajú do vlákna
  prostredníctvom `previous_response_id` (videli ste to pri testoch funkčnosti v lekcii 4).
- Pri **základnom nastavení** sa stav vlákien/konverzácií uchováva v úložisku spravovanom spoločnosťou Microsoft.
- Pri **štandardnom nastavení** sa rovnaký stav ukladá do **vášho Azure Cosmos DB** prostredníctvom
  `threadStorageConnections` — získate tak trvalú, dotazovateľnú a suverénnu históriu konverzácií.

Toto je rozdiel medzi agentom, ktorý si „pamätá v rámci relácie“, a podnikovým
systémom, v ktorom sa každá konverzácia uchováva v rámci vašich vlastných hraníc súladu.

---

## 6. Kontrolný zoznam správy a zabezpečenia

Tento kontrolný zoznam použite pri prechode hostovaného agenta od prototypu do produkcie:

- [ ] **Rozhodnite sa medzi základným a štandardným nastavením** podľa otázok v §3 — rozhodnutie zdokumentujte.
- [ ] **Suverenita údajov:** ak je potrebná, nakonfigurujte hostiteľov schopností tak, aby história konverzácií
      (Cosmos DB), súbory (Storage) a vektorové údaje (AI Search) zostali vo vašom predplatnom/oblasti.
- [ ] **Súkromné sieťové pripojenie:** pri štandardnom nastavení obmedzte prenos pomocou vlastnej virtuálnej
      siete, aby údaje nemohli opustiť vašu sieť (pomáha to predchádzať exfiltrácii údajov).
- [ ] **RBAC:** udeľujte minimálne potrebné oprávnenia. Vytváranie hostiteľov schopností vyžaduje rolu **Contributor** v
      účte Foundry; priraďovanie prístupu k vašim prostriedkom Azure vyžaduje rolu **User Access Administrator**
      alebo **Owner**.
- [ ] **Správa nástrojov hostovaného MCP:** skontrolujte každý server MCP, ktorý môže váš agent volať, a nastavte
      **režim schvaľovania** (pozrite si §7). Nikdy nesprístupňujte produkčnému agentovi neskontrolovaný externý nástroj.
- [ ] **Pozorovateľnosť:** overte, že je zapnuté sledovanie/telemetria (lekcia 3), aby ste mohli kontrolovať volania nástrojov.
- [ ] **Náklady:** vlastné prostriedky (Cosmos DB, AI Search, Storage) sa účtujú vo *vašom* predplatnom —
      nastavte ich kapacitu a monitorujte ich. Pri základnom nastavení je úložisko súčasťou spravovanej služby.

---

## 7. Nástroje hostovaného MCP a pracovné postupy schvaľovania

Agent pre zaškoľovanie vývojárov z lekcie 4 už používa **nástroj hostovaného MCP** —
[server MCP Microsoft Learn](https://learn.microsoft.com/api/mcp) — pridaný pomocou:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

**Model Context Protocol (MCP)** je otvorený štandard, ktorý agentovi umožňuje objavovať externé nástroje a volať ich
prostredníctvom jednotného rozhrania. **Nástroje hostovaného MCP** umožňujú službe Foundry volať server MCP v mene
agenta. V produkcii sú dôležité dve páky správy:

- **`approval_mode`** — určuje, či musí človek/volajúci schváliť každé vyvolanie nástroja.
  - `never_require` je praktické pre dôveryhodný server iba na čítanie, ako je Microsoft Learn.
  - Pri serveroch, ktoré môžu **zapisovať** alebo pristupovať k citlivým systémom, vyžadujte schválenie, aby sa volanie
    pred vykonaním skontrolovalo. Toto je váš **pracovný postup schvaľovania**.
- **Zoznam povolených serverov** — pripájajte iba servery MCP, ktoré ste skontrolovali a ktorým dôverujete. S adresou URL MCP
  zaobchádzajte ako s každou inou produkčnou závislosťou.

> **Vyskúšajte:** zmeňte hodnotu `approval_mode` agenta z lekcie 4 tak, aby vyžadovala schválenie, znova ho nasaďte a
> sledujte, ako sa volania nástrojov pred spustením pozastavia a počkajú na potvrdenie.

---

## Praktické cvičenia

1. **Zaraďte scenár.** Pri každom z nasledujúcich prípadov sa rozhodnite pre *základné* alebo *štandardné* nastavenie a zdôvodnite to:
   (a) ukážka na hackathone, (b) asistent na zaškoľovanie v zdravotníctve spracúvajúci osobné údaje, (c) interný
   bot s často kladenými otázkami, (d) agent banky, ktorý musí uchovávať všetky údaje v rámci oblasti.
2. **Zmapujte úložisko.** Pri agentovi z lekcie 4 uveďte, ktorá vlastnosť hostiteľa schopností by ukladala jeho (a) históriu chatu,
   (b) nahrané súbory zamestnancov, (c) vektorové vloženia.
3. **Navrhnite pracovný postup schvaľovania.** Pridajte k agentovi hypotetický nástroj MCP „vytvoriť tiket Jira“.
   Akú hodnotu `approval_mode` by ste použili a prečo?
4. **Kompromis z hľadiska nákladov.** Napíšte dve alebo tri vety o dôsledkoch pre náklady pri prechode od základného
   k štandardnému nastaveniu pre agenta s vysokou prevádzkou.

---

## Zdroje

- [Hostitelia schopností — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Štandardné nastavenie agenta (integrovaná pripravenosť na podnikové použitie)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Použitie vlastných prostriedkov](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Nastaviť prostredie agenta (základné vs. štandardné)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Nastaviť súkromné sieťové pripojenie pre Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Pridať pripojenie k projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Protokol kontextu modelu](https://modelcontextprotocol.io/)

---

**Predchádzajúca:** [Lekcia 4 — Nasadenie agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Nasledujúca:** [Lekcia 6 — Súprava nástrojov Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->