# Lekce 5: Hostovaní agenti v produkci — úložiště, paměť a zásady řízení

V [Lekci 4](../lesson-4-agentdeployment/README.md) jste nasadili
agenta **Microsoft Foundry Hosted Agent** a před něj umístili frontend ChatKit. Tato
lekce odpověděla na otázku *"jak nasadím agenta?"*. Tato lekce odpovídá na otázky, které následují
v podnikovém prostředí: **Kde se ukládají data mého agenta? Kdo je spravuje? Jak splním požadavky na dodržování předpisů,
sítě a zásady řízení??**

Nejdůležitějším poznatkem této lekce je rozdíl mezi **hostovaným agentem** a
**hostitelem schopností** — dvěma pojmy, které lze snadno zaměnit, ale řeší zcela odlišné
problémy.

## Cíle výuky

Na konci této lekce budete umět:

- Vysvětlit, co vám poskytuje **hostovaný agent** a co (spravuje Microsoft) a co **neposkytuje**.
- Zvolit, kdo bude spravovat orchestraci: promptový agent, prostředí Microsoft Copilot **((verze Preview))** v
  Foundry nebo váš kód hostovaného agenta.
- Vysvětlit, co je **hostitel schopností** a kdy přesně ho potřebujete.
- Zvolit mezi **základním nastavením agenta** (úložištěm spravovaným Microsoftem) a **standardním nastavením agenta**
  (s vlastními prostředky Azure).
- Porozumět tomu, jak se ukládají **historie konverzací, nahrané soubory a vektorová úložiště** a jak je
  přesměrovat do vlastních služeb Azure Cosmos DB, Azure Storage a Azure AI Search.
- Používat zásady řízení: suverenitu dat, privátní sítě a **schvalování nástrojů MCP hostovaného agenta**.

---

## Požadavky

1. Dokončená [Lekce 4](../lesson-4-agentdeployment/README.md) — máte nasazeného hostovaného agenta.
2. Projekt **Microsoft Foundry** a účet Azure s oprávněním vytvářet prostředky
   (Cosmos DB, Storage, Azure AI Search) a přiřazovat role v předplatném/a skupině prostředků.
3. **Azure CLI** s ověřením: `az login` (a `az account set --subscription <id>` pokud máte
   více než jedno předplatné).
4. Pokud budete postupovat podle volitelného postupu zřizování prostředků, **Azure CLI s Bicep** a kvótu pro
   zvolený model, SKU a oblast. Pro tuto lekci není třeba instalovat žádné balíčky Pythonu.

> Tato lekce se zaměřuje především na koncepty a rovinu řízení. Můžete si ji přečíst celou, aniž byste
> cokoli zřizovali, a až budete připraveni, použít praktická cvičení k nastavení
> standardního prostředí.

---

## 1. Hostovaní agenti: co za vás spravuje Foundry

Agent **Hosted Agent** je agent, jehož *běhové prostředí* spravuje Microsoft v plném rozsahu
Foundry Agent Service. Když nasadíte hostovaného agenta (stejně jako v Lekci 4), Foundry poskytuje:

- **Výpočetní prostředky** — běhové prostředí, které spouští kód agenta a jeho nástroje.
- **Velikost výpočetních prostředků** — Foundry spravuje přidělování sandboxů; požadavky z Lekce 4 `azure.yaml` na
  CPU a paměť pro každý sandbox.
- **Identitu** — spravovanou identitu agenta, díky níž se ověřuje vůči Azure bez tajných údajů.
- **Pozorovatelnost** — trasování a telemetrii (viz část o pozorovatelnosti v Lekci 3).
- **Správu relací** — platforma spravuje relace hostovaného agenta. Volající ale stále musí určit
  konverzaci, řetězit odpovědi nebo odeslat historii potřebnou pro další kolo.

> **Klíčový bod:** Nemusíte **konfigurovat** hostitele schopností jen proto, abyste *spustili* hostovaného
> agenta. Hostovaný agent funguje ihned na infrastruktuře spravované Microsoftem.

> **Možnost hostování ((verze Preview)).** Ve výchozím nastavení spravuje výpočetní prostředky také Foundry. Pokud vaše
> organizace musí provozovat zátěže agentů ve vlastním prostředí Kubernetes, může Foundry hostovat
> stejného kontejnerového agenta v **clusteru AKS, který vlastníte**. Správu clusteru tím přebíráte vy
> a funkce se mohou lišit. Viz [Lekci 8](../lesson-8-hosted-agents-on-aks/README.md).

### Provoz nasazeného hostovaného agenta

V **adresáři inicializovaného nasazení** z Lekce 4 zkontrolujte verzi a její volatelný
koncový bod. `show` zobrazí, zda je verze aktivní; `endpoint show` ukáže, jak k ní mohou klienti
přistupovat. Žádný z těchto příkazů neodesílá požadavek modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Použijte `agent_session_id` vrácenou hodnotou příkazu `create` v příkazu `SESSION_ID` níže (Bash). Tato relace je
sandbox izolovaný od virtuálního počítače, **nikoli** přepis konverzace. Obvykle se vytvoří při prvním vyvolání;
vytvořte ji výslovně, pokud potřebujete připravit soubor před prvním požadavkem.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` uvolní spuštěné výpočetní prostředky a zachová soubory běžné relace; `delete` trvale
odstraní relaci i její soubory. Ani jeden příkaz nenahrazuje odstranění konverzace Responses.
Foundry škáluje **podle relace,**, nikoli podle repliky: přidělené prostředky CPU a RAM z Lekce 4 se účtují
za každý aktivní sandbox, včetně nečinné doby až do pozastavení. Před výběrem oblasti nasazení ověřte [regionální dostupnost
hostovaného agenta a ceny](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
. Pro toto cvičení nejsou potřeba žádné přepínače Preview.
Pokud chcete agenta automaticky vyvolávat podle časovače nebo události, přečtěte si [Lekci 10: rutiny](../lesson-10-routines/README.md) ((verze Preview)).
Pokyny k vyhodnocování žádostí o začlenění, testům funkčnosti, postupnému nasazování a přechodu do další fáze najdete v
[Lekci 13: CI/a CD pro agenty](../lesson-13-agent-cicd/README.md).

---

## 2. Hostovaný agent, promptový agent, nebo prostředí Copilot?

V [Lekci 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)jste zvolili typ agenta
ještě před volbou podrobností nasazení. Hostovaný **agent** určuje *kde váš agent běží,*, ale
typ agenta a volba běhového prostředí také určují, **kdo spravuje orchestraci**. To, že hosting zajišťuje Foundry,
neznamená, že Foundry určuje jeho řídicí tok.

| Volba ve Foundry | Kdo spravuje orchestraci? | Co udržujete | Zvolte ji, když |
|---|---|---|---|
| **Promptový agent** | Foundry koordinuje nakonfigurovaný model a podporované nástroje | Verzovaná definice: model, pokyny a nástroje | Úloha se dá vyřešit konfigurací |
| **Promptový agent s prostředím Microsoft Copilot ((verze Preview))** | Microsoft provozuje spravovaný cyklus, nástroje, dovednosti, pracovní prostor sandboxu a integrované delegování dílčím agentům | Definici promptového agenta a prověřené nástroje a dovednosti | Potřebujete vícekrokovou práci s nástroji, dovednostmi, soubory nebo příkazy, aniž byste provozovali běhové prostředí |
| **Hostovaný agent** | Vy spravujete framework a řídicí tok aplikace; Foundry zajišťuje hosting | Kód, kontejner, závislosti, middleware a chování při obnově | Potřebujete vlastní stav, větvení, schvalování člověkem, předávání nebo orchestraci více agentů |

Prostředí je **volbou běhového prostředí pro promptového agenta,**, nikoli jiným typem agenta. Promptoví agenti
s prostředím i bez něj se vyvolávají prostřednictvím rozhraní Responses API. Zvolte hostovaného agenta, pokud
potřebujete změnit framework, závislosti nebo model procesu, místo abyste konfigurovali
spravovaný cyklus. Odolnost proti dlouhotrvajícím výpadkům pro hostované agenty se stala obecně dostupnou dne
**28. října 2026**; Vaše aplikace přesto potřebuje kontrolní body a ochranu před duplicitními akcemi.
Neaktivuje se pouhým zachováním konverzace.

> **Klíčový bod:** Prostředí Microsoft Copilot ve Foundry je ve verzi **(Preview)**. Vyberte ho pouze při
> vytváření agenta; přepnutí existujícího agenta není podporováno. Použití vlastního modelu není
> podporováno a Microsoft toto běhové prostředí ve verzi Preview nedoporučuje pro produkční úlohy.

Rozhodnutí o datech posuzujte samostatně. **Hostitelé schopností** stále určují, kde jsou uložena podporovaná data Agent Service,
bez ohledu na zvolený typ agenta; neurčují běhové prostředí pro orchestraci.
Pracovní prostor konverzací tohoto prostředí nenahrazuje trvalé úložiště výstupů a
hostitel schopností není přepínačem pro přesměrování všech souborů sandboxu ani dat externích nástrojů.
Prověřte úložiště a hranice schvalování každé připojené služby.

Copilot Studio nabízí prostředí Microsoft Copilot také vedle svého standardního prostředí.
Jeho tvorba v přirozeném jazyce, **(ve verzi Preview,)**, dovednosti, háčky, nativní Code Interpreter a paměť
**(ve verzi Preview)** mají vlastní podmínky podpory a fakturaci podle využití v rámci Copilot Credits.
Upgrade ve Studiu **(ve verzi Preview)** vytvoří nového agenta s prostředím na základě standardního agenta, místo aby
přepnul stávajícího agenta na místě.
Nepřenášejte omezení verze Preview ani předpoklady o fakturaci ve Foundry na jinou platformu.

---

## 3. Hostovaní agenti a hostitelé schopností

**Hostovaní agenti a hostitelé schopností řeší odlišné problémy.**

**Hostovaní agenti** poskytují výpočetní prostředí spravované Microsoftem, včetně výpočetních prostředků, škálování,
identity, pozorovatelnosti a správy relací. Hostitele schopností **ne** potřebujete jen kvůli spuštění
hostovaného agenta.

**Hostitelé schopností** jsou potřeba pouze tehdy, když chcete, aby Agent Service používala **vámi vlastněné
prostředky** místo úložiště spravovaného Microsoftem. Pokud vám vyhovuje výchozí
úložiště spravované Microsoftem, vektorové vyhledávání a uchovávání konverzací, **není nutná žádná konfigurace
hostitele schopností..**

Pokud vaše organizace vyžaduje **suverenitu dat, kontrolní mechanismy pro dodržování předpisů nebo ukládání do vlastních prostředků
Azure Cosmos DB, Azure Storage Account a Azure AI Search,**, pak
nakonfigurujte hostitele schopností, aby se Agent Service připojila k těmto prostředkům.
Síťové nastavení zvolte samostatně: privátní sítě jsou podporovány se základním i standardním nastavením,
v závislosti na [požadavcích na síť](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Jednou větou:

> Hostovaný **agent** určuje, *kde váš agent běží.*. Hostitel **schopností** určuje, *kde se nacházejí
> data vašeho agenta.*.

| Oblast | Hostovaný agent | Hostitel schopností |
|---------|--------------|-----------------|
| Výpočetní prostředky, / škálování, / identita | ✅ Poskytuje | — |
| Pozorovatelnost, / trasování | ✅ Poskytuje | — |
| Správa relací konverzací a vláken | ✅ Poskytuje | Přesměrovává *místo uložení* |
| Kde se ukládá historie konverzací | Ve výchozím nastavení spravuje Microsoft | Vlastní Azure Cosmos DB |
| Kde se ukládají nahrané soubory | Ve výchozím nastavení spravuje Microsoft | Vlastní Azure Storage Account |
| Kde se ukládají vektorová vložení | Ve výchozím nastavení spravuje Microsoft | Vlastní Azure AI Search |
| Je vyžadován ke spuštění agenta? | Pouze pokud zvolíte typ hostovaného agenta | ❌ Ne — volitelné |
| Je vyžadován pro suverenitu dat / Vlastní úložiště? | ❌ Samo o sobě nestačí | ✅ Ano |

---

## 4. Základní a standardní nastavení agenta

Foundry označuje dvě konfigurace dat jako **základní** a **standardní** nastavení agenta.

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

### Kdy zůstat u základního nastavení (bez hostitele schopností)

- Vývoj, prototypování a testování.
- Interní nástroje, u kterých úložiště spravované Microsoftem splňuje vaše zásady nakládání s daty.
- Chcete nejrychlejší cestu k funkčnímu agentovi s minimem infrastruktury.

### Kdy potřebujete standardní nastavení (hostitele schopností)

- **Suverenita dat** — podporovaná data Agent Service musí zůstat ve vašem předplatném Azure a/oblasti.
- **Bezpečnostní kontrola** — musíte používat vlastní účty úložiště, databáze a vyhledávací služby.
- **Dodržování předpisů** — máte regulační nebo organizační požadavky na umístění dat.

Samotná privátní síť nevyžaduje standardní nastavení. Základní i standardní nastavení podporuje
vlastní virtuální sítě; standardní nastavení navíc ukládá podporovaná data agentů do vašich prostředků.

> **Doporučení Microsoftu:** používat *samostatné* účty/a projekty Foundry pro standardní a
> základní nastavení. Stávající definice agentů, soubory, konverzace a vektorová úložiště **se
> nepřenášejí** při změně úložiště. Neexperimentujte v projektu z Lekce 4, který používáte.

---

## 5. Jak fungují hostitelé schopností

Hostitel **schopností** je dílčí prostředek, který nakonfigurujete ve **dvou úrovních:**: na úrovni účtu **Foundry**
a na úrovni projektu **Foundry.**. Říká Agent Service, kam ukládat a kde zpracovávat data agenta:
historii konverzací, nahrané soubory a vektorová úložiště.

Nejdůležitější jsou dvě pravidla:

1. **Nejprve účet, potom projekt.** Hostitele schopností na úrovni projektu nemůžete vytvořit, pokud už neexistuje
   hostitel schopností na úrovni účtu.
2. **Konfigurace se nedědí.** Agent Service skutečně čte **hostitele schopností** na úrovni projektu, aby určila, které úložiště,
   konverzační/a vektorové prostředky má používat. Připojení na úrovni účtu/jsou
   připojení *automaticky* nepoužívají projekty — hostitel schopností projektu na ně musí
   výslovně odkazovat.

### Připojení potřebná pro standardní nastavení

Hostitelé schopností odkazují na **připojení** (vytvořená v účtu/nebo projektu) Foundry, která odkazují na
vaše prostředky Azure:

| Vlastnost hostitele schopností | Ukládá | Váš prostředek Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definice agentů a historie konverzací | Azure Cosmos DB |
| `storageConnections` | Nahrané soubory / úložiště objektů blob | Azure Storage Account |
| `vectorStoreConnections` | Vektorová vložení pro načítání/vyhledávání | Azure AI Search |
| `aiServicesConnections` *(volitelné)* | Vaše vlastní nasazení modelů | Azure OpenAI |

U každého připojení musí být vyplněna `authType`, `category`, `target` (adresa služby **adresa URL koncového bodu,**, nikoli
ID prostředku,)a také `metadata.ResourceId` (úplné ID prostředku Azure,) jinak Agent Service
nedokáže za běhu prostředek najít.

### Konfigurace hostitelů schopností v (řídicí rovině)

Pro nové testovací prostředí použijte šablonu Bicep společnosti Microsoft pro [standardní nastavení](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
. Zřizuje nebo připojuje služby úložiště, konfiguruje připojení a přiřazení rolí
a vytváří hostitele schopností v požadovaném pořadí. Před nasazením si přečtěte parametry šablony **a**
vyberte podporovanou `gpt-5.1` verzi modelu a kapacitu pro svou oblast, místo abyste
přijali výchozí model; zkontrolujte také volitelné prostředky telemetrie. Mohou vzniknout poplatky,
i když agenta nikdo nevyvolá. V případě potřeby použijte [nastavení privátní sítě](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
místo šablony pro veřejnou síť.

Následující **Azure Resource Manager** požadavky ukazují pouze dva capability hosty
prostředky; nevytvářejí **ne** podpůrné služby, oprávnění ani připojení. Nejprve
vytvořte **account** capability host a počkejte na úspěšné zřízení:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Poté vytvořte **project** capability host odkazující na vaše připojení:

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

> **Omezení, na která je třeba pamatovat:**
> - **Jeden capability host na obor.** Druhý ve stejném oboru vrátí `409 Conflict`.
> - **Žádné aktualizace.** Chcete-li změnit konfiguraci, musíte **odstranit a znovu vytvořit** capability host.
> - **Odstranění je nevratné.** Odstraněním capability hostu se agentům odebere přístup k souborům,
>   konverzacím a vektorovým úložištím, na která odkazoval.

### Ověření funkčnosti

Po konfiguraci spusťte testovací konverzaci a ověřte, že:

- Konverzace se zobrazují v **vaší službě Azure Cosmos DB**.
- Nahrané soubory se zobrazují ve **vašem účtu Azure Storage**.
- Vektorová data se zobrazují ve vašem **indexu Azure AI Search**.

---

## 6. Správa paměti a kontextu

„Správa relací“ (funkce Hosted Agent) a „kde jsou uložena vlákna“ (se týká funkce
Capability Host) a společně agentovi poskytují **paměť**:

- Konverzace v prostředí Foundry **conversation** obsahuje uspořádané položky chatu. Případně může rozhraní Responses API
  řetězit volání pomocí `previous_response_id`, jako v testech Lesson 4. Není to
  totéž jako ukládání libovolného stavu procesu nebo zapamatování všech minulých chatů.
- V **základním nastavení**, vlákna/je stav konverzace uložen v úložišti spravovaném Microsoftem.
- Ve **standardním nastavení**, se tentýž stav ukládá do **vaší služby Azure Cosmos DB** prostřednictvím
  `threadStorageConnections` — získáte tak trvalou, prohledávatelnou historii konverzací pod vlastní správou.

Vlákno ChatKit v Lesson 4 **ChatKit thread** je samostatný záznam v databázi SQLite na straně backendu. Jeho
nedávné položky se při dalším požadavku znovu přehrají. Capability Host **ne** přesouvá tuto
databázi, trasování, provoz MCP ani data externích nástrojů do Cosmos DB. Při návrhu zásad uchovávání, přístupu a odstraňování počítejte s těmito kopiemi
samostatně.

**Dlouhodobá paměť (preview).** Konverzace si pamatuje jeden chat. Chcete-li si pamatovat informace o uživateli
napříč samostatnými konverzacemi, použijte úložiště paměti Foundry, kterému se věnuje
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Kontrolní seznam správy a zabezpečení

Tento kontrolní seznam použijte při přechodu hostovaného agenta z prototypu do produkce:

- [ ] **Zdokumentujte typ agenta a volbu běhového prostředí;** nepřevádějte do produkce preview běhová prostředí, jako je
      Microsoft Copilot harness **(preview)** ve Foundry.
- [ ] **Rozhodněte se mezi základním a standardním nastavením** pomocí otázek v §4 — rozhodnutí zdokumentujte.
- [ ] **Suverenita dat:** je-li vyžadována, nakonfigurujte Capability Hosts tak, aby se historie konverzací
      (Cosmos DB), soubory (Storage)a vektory (AI Search) uchovávaly ve vašem předplatném/a oblasti.
- [ ] **Soukromé síťové připojení:** zvolte podporovanou konfiguraci vlastní virtuální sítě pro základní nebo
      standardní nastavení a zkontrolujte odchozí závislosti, místo abyste předpokládali, že veškerý provoz nástrojů zůstává
      uvnitř vaší sítě.
- [ ] **RBAC:** udělujte jen nezbytná oprávnění. Vytváření capability hostů vyžaduje roli **Contributor** pro
      účet Foundry; přiřazení přístupu k vašim prostředkům Azure vyžaduje roli **User Access Administrator**
      nebo **Owner**.
- [ ] **Správa hostovaných nástrojů MCP:** zkontrolujte každý server MCP, který může agent volat, a nastavte
      **režim schvalování** (viz §8). Nikdy nezpřístupňujte produkčnímu agentovi nezkontrolovaný externí nástroj.
- [ ] **Pozorovatelnost:** ověřte, že je zapnuté trasování/a telemetrie (Lesson 3) abyste mohli auditovat volání nástrojů.
- [ ] **Náklady:** Vlastní prostředky (Cosmos DB, AI Search, Storage) se účtují do *vašeho* předplatného —
      nastavte jejich kapacitu a sledujte je. V základním nastavení je úložiště součástí spravované služby.

---

## 8. Hostované nástroje MCP a schvalovací postupy

Agent pro zaškolování vývojářů v Lesson 4 již používá **hostovaný nástroj MCP** —
[server Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — přidaný pomocí:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol **Model Context Protocol (MCP)** je otevřený standard, který agentovi umožňuje vyhledávat a volat
externí nástroje prostřednictvím jednotného rozhraní. **Hostované nástroje MCP** umožňují Foundry volat server MCP jménem
agenta. V produkčním prostředí jsou důležité dvě možnosti správy:

- **`approval_mode`** — určuje, zda musí lidský/volající schválit každé vyvolání nástroje.
  - `never_require` je vhodný pro důvěryhodný server pouze pro čtení, jako je Microsoft Learn.
  - U serverů, které mohou **zapisovat** nebo přistupovat k citlivým systémům, vyžadujte schválení, aby bylo volání
    před provedením zkontrolováno. Toto je váš **schvalovací postup**.
- **Povolený seznam serverů** — připojujte pouze servery MCP, které jste zkontrolovali a kterým důvěřujete. S adresou URL MCP zacházejte
  jako s jakoukoli jinou produkční závislostí.

> **Návrhové cvičení:** změňte zásadu nanečisto na `always_require`. Kde byste zobrazili
> název nástroje a argumenty, ověřili totožnost schvalující osoby a odeslali její schválení či zamítnutí
> zpět agentovi? Textový adaptér ChatKit z Lesson 4 tento obousměrný proces **ne** implementuje;
> samotná změna příznaku nevytvoří potvrzovací uživatelské rozhraní.

---

## Co bylo ověřeno

Ověřeno 10. prosince 2026 pomocí `azd` 1.40.2 a `azure.ai.agents` 1.3.1 na dočasném projektu
Microsoft Foundry s agentem z Lesson 4.

- **Spuštěno živě:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` a `delete --force`.
- **Spuštěno živě prostřednictvím SDK, nikoli CLI:** při vytváření, výpisu a zobrazení relace. Zpoždění přihlášení na
  testovacím počítači způsobovalo, že ekvivalentní volání `azd ai agent sessions create`, `list` a `show` občas selhávala, proto
  přesné příkazy v části [Provoz nasazeného hostovaného agenta](#operate-a-deployed-hosted-agent) nejsou
  pro tyto tři podřízené příkazy ověřeny v živém prostředí (v nápovědě CLI však existují).
- **Neprovedeno:** standardní nastavení s Capability Hosts (v částech 3 až 5), vlastním úložištěm a
  kontrolním seznamem správy. Tyto části berte jako návrhové pokyny a před spuštěním ověřte každý příkaz na odkazované stránce
  Learn ve svém prostředí.

---

## Praktická cvičení

1. **Určete typ scénáře.** U každého z následujících scénářů rozhodněte, zda zvolíte *základní* nebo *standardní* nastavení, a své rozhodnutí zdůvodněte:
   (a) ukázka na hackathonu, (b) asistent pro zaškolování ve zdravotnictví, který zpracovává osobní údaje, (c) interní
   bot s často kladenými dotazy, (d) agent banky, který musí uchovávat všechna data v dané oblasti.
2. **Zmapujte úložiště.** U agenta z Lesson 4 vypište, která vlastnost capability hostu by ukládala
   jeho (a) historii chatu, (b) nahrané soubory zaměstnanců, (c) vektorové reprezentace.
3. **Navrhněte schvalovací postup.** Přidejte agentovi hypotetický nástroj MCP „vytvořit tiket Jira“.
   Co `approval_mode` byste použili a proč?
4. **Kompromis v nákladech.** Napište dvě nebo tři věty o nákladových důsledcích přechodu ze základního
   na standardní nastavení u agenta s vysokým provozem.
5. **Určete typ scénáře: prompt agent, prompt agent + Copilot harness, nebo hostovaný agent.**
   Zvolte řešení pro (a) často kladené dotazy s využitím podporovaných vyhledávacích nástrojů, (b) experiment dostupný pouze ve verzi preview, který prohledává
   soubory pomocí dovedností a příkazů shellu, a (c) produkční proces zaškolování s vlastním
   middlewarem, schvalováním a předáváním specialistům. Vysvětlete, kdo zajišťuje orchestrace a proč
   Microsoft Copilot harness **(preview)** ve Foundry není vhodnou volbou pro produkční prostředí.

---

## Zdroje

- [Šablona Bicep pro standardní nastavení a požadavky](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardní nastavení agenta (vestavěná připravenost pro podnikové prostředí)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Použití vlastních prostředků](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Nastavení prostředí agenta (základní vs. standardní)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Nastavení privátní sítě pro Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Přidání připojení k projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Přehled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním modulem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Odolnost dlouhotrvajících hostovaných agentů](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Možnosti síťového připojení pro Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostovaný agent ve vlastním clusteru AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — viz [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Upgrade na Microsoft Copilot harness v Copilot Studio (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Úklid:** Pokud jste zřídili vyhrazené laboratorní prostředí, zkontrolujte jeho prostředky a po dokončení odstraňte
skupinu prostředků laboratoře. Odstraněním samotného agenta se nezastaví účtování za jeho vlastní
prostředky Search, databáze, úložiště ani monitorování. Nesmažte sdílené prostředky.

**Předchozí:** [Lesson 4 — Nasazení agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Další:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->