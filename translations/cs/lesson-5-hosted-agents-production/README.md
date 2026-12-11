# Lekce 5: Hostovaní agenti v produkci — úložiště, paměť a governance

V [lekci 4](../lesson-4-agentdeployment/README.md) jste nasadili agenta Developer Onboarding
jako **hostovaného agenta Microsoft Foundry** a před něj umístili frontend ChatKit. Tato
lekce odpověděla na otázku *"jak nasadím agenta?"*. Tato lekce odpovídá na následující otázky
v podnikovém prostředí: **Kde se ukládají data mého agenta? Kdo je spravuje? Jak splním požadavky na dodržování předpisů,
sítě a governance?**

Nejdůležitější myšlenkou této lekce je rozdíl mezi **hostovaným agentem** a
**Capability Host** — dvěma pojmy, které lze snadno zaměnit, ale řeší zcela odlišné
problémy.

## Cíle výuky

Na konci této lekce budete umět:

- Vysvětlit, co vám poskytuje **hostovaný agent** ( (prostředí spravované Microsoftem) ) a co **ne**.
- Rozhodnout, kdo řídí orchestraci: prompt agent, náhledový **(režim)** v
  Foundry nebo váš kód hostovaného agenta.
- Vysvětlit, co je **Capability Host** a kdy přesně ho potřebujete.
- Vybrat mezi **základním nastavením agenta** ((úložiště spravované Microsoftem)) a **standardním nastavením agenta**
  ((vlastní prostředky Azure).).
- Porozumět tomu, jak se ukládají **historie konverzací, nahrané soubory a vektorová úložiště** a jak je přesměrovat do vlastních služeb Azure Cosmos DB, Azure Storage a Azure AI Search.
  a jak je přesměrovat do vlastních služeb Azure Cosmos DB, Azure Storage a Azure AI Search.
- Uplatnit kontroly governance: suverenita dat, privátní síťování a **schvalování nástrojů Hosted MCP**.

---

## Předpoklady

1. Dokončili jste [lekci 4](../lesson-4-agentdeployment/README.md) — máte nasazeného hostovaného agenta.
2. Projekt **Microsoft Foundry** a účet Azure s oprávněním vytvářet prostředky
   (Cosmos DB, Storage, Azure AI Search) a přiřazovat role v předplatném/a skupině prostředků.
3. **Azure CLI** s ověřením: `az login` (a `az account set --subscription <id>` pokud máte
   více než jedno předplatné).
4. Pokud budete postupovat podle volitelného postupu zřizování, **Azure CLI s Bicep** a kvótu pro
   zvolený model, SKU a oblast. Pro tuto lekci není nutné instalovat žádný balíček Pythonu.

> Tato lekce se zaměřuje hlavně na koncepty a rovinu řízení. Můžete si ji přečíst celou, aniž byste
> cokoli zřizovali, a praktická cvičení provést, až budete připraveni nakonfigurovat
> standardní nastavení.

---

## 1. Hostovaní agenti: co za vás spravuje Foundry

„ **Hostovaný agent** “ je agent, jehož *prostředí spuštění* spravuje Microsoft zcela
prostřednictvím Foundry Agent Service. Když nasadíte hostovaného agenta (stejně jako v lekci 4), Foundry poskytuje:

- **Výpočetní prostředky** — běhové prostředí, ve kterém se spouští kód a nástroje vašeho agenta.
- **Velikost výpočetních prostředků** — Foundry spravuje přidělování sandboxů; požadavek z lekce 4 `azure.yaml` požaduje
  procesor a paměť pro každý sandbox.
- **Identita** — spravovanou identitu agenta, díky níž se ověřuje vůči Azure bez tajných údajů.
- **Pozorovatelnost** — trasování a telemetrii (viz část o pozorovatelnosti v lekci 3).
- **Správa relací** — platforma spravuje relace hostovaného agenta. Volající musí i nadále identifikovat
  konverzaci, řetězit odpovědi nebo odesílat historii potřebnou pro další tah.

> **Klíčový bod:** K **ne** potřebujete konfigurovat Capability Host jen proto, abyste *spustili* hostovaného
> agenta. Hostovaný agent funguje ihned na infrastruktuře spravované Microsoftem.

> **Možnost hostování (náhled).** Ve výchozím nastavení spravuje výpočetní prostředky také Foundry. Pokud vaše
> organizace musí spouštět úlohy agentů ve vlastních hranicích Kubernetes, Foundry může hostovat
> stejného kontejnerového agenta v **clustru AKS, který vlastníte.**. Správa clusteru pak přechází na vás
> a některé funkce se liší. Viz [lekce 8](../lesson-8-hosted-agents-on-aks/README.md).

### Provoz nasazeného hostovaného agenta

V **adresáři nasazení po inicializaci** z lekce 4 zkontrolujte verzi a její volatelný
koncový bod. `show` informuje, zda je verze aktivní; `endpoint show` informuje o tom, jak k ní mohou klienti
přistupovat. Ani jeden příkaz neodesílá požadavek modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Níže použijte `agent_session_id` vrácené příkazem `create` pro `SESSION_ID` níže (Bash). Tato relace je
sandbox izolovaný od virtuálního počítače, **nikoli** přepis. Běžně se vytvoří při prvním vyvolání;
vytvořte ji explicitně, pokud potřebujete připravit soubor před prvním požadavkem.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` uvolní běžící výpočetní prostředky a zachová soubory běžné relace; `delete` trvale
odstraní relaci a její soubory. Ani jeden příkaz nenahrazuje odstranění konverzace Responses.
Foundry škáluje **podle relace,**, nikoli podle repliky: přidělený procesor a paměť z lekce 4 se účtují
za každý aktivní sandbox, včetně nečinnosti až do pozastavení. Před výběrem oblasti nasazení ověřte [regionální dostupnost hostovaných agentů
a ceny](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
K tomuto cvičení nejsou potřeba žádné přepínače náhledu.
Chcete-li agenta automaticky vyvolat podle časovače nebo události, viz [lekci 10: rutiny](../lesson-10-routines/README.md) (náhled).
Brány pro vyhodnocování žádostí o začlenění, testy smoke, postupné nasazování a povyšování verzí popisuje
[lekce 13: CI/a CD pro agenty](../lesson-13-agent-cicd/README.md).

---

## 2. Hostovaný agent, prompt agent, nebo harness Copilotu?

V [lekci 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)jste zvolili typ agenta
ještě před volbou podrobností nasazení. „ **Hostovaný agent** “ určuje *kde váš agent běží,*, ale
volba typu a běhového prostředí také určuje, **kdo řídí orchestraci**. To, že Foundry agenta hostuje,
neznamená, že Foundry určuje jeho řídicí tok.

| Volba ve Foundry | Kdo řídí orchestraci? | Co spravujete | Zvolte, když |
|---|---|---|---|
| **Prompt agent** | Foundry koordinuje nakonfigurovaný model a podporované nástroje | Verzovaná definice: model, pokyny a nástroje | Konfigurace postačuje pro daný úkol |
| **Prompt agent s harness Microsoft Copilot (náhled)** | Microsoft provozuje spravovaný cyklus, nástroje, dovednosti, pracovní prostor sandboxu a vestavěné delegování dílčím agentům | Definici prompt agenta a prověřené nástroje a dovednosti | Potřebujete vícestupňovou práci s nástroji, dovednostmi, soubory nebo příkazy, aniž byste provozovali běhové prostředí |
| **Hostovaný agent** | Řídicí tok frameworku a aplikace spravujete vy; hostování spravuje Foundry | Kód, kontejner, závislosti, middleware a chování při obnově | Potřebujete vlastní stav, větvení, schvalování lidmi, předávání nebo orchestraci více agentů |

Harness je **volbou běhového prostředí pro prompt agenta,**, nikoli dalším typem agenta. Prompt agenti
s harness i bez něj se vyvolávají prostřednictvím Responses API. Hostovaného agenta zvolte, pokud
potřebujete změnit framework, závislosti nebo procesní model, nikoli pouze nakonfigurovat
spravovaný cyklus. Odolnost hostovaných agentů při dlouhém běhu se stala všeobecně dostupnou dne
**28. října 2026**; Vaše aplikace stále potřebuje kontrolní body a ochranu před duplicitními akcemi.
Pouhé zachování konverzace tuto funkci nezapne.

> **Klíčový bod:** Harness Microsoft Copilot ve Foundry je ve **(verzi Preview)**. Vyberte jej pouze při
> vytváření agenta; přepnutí existujícího agenta není podporováno. Použití vlastního modelu není
> podporováno a Microsoft tento běhový režim Preview nedoporučuje pro produkční úlohy.

Rozhodnutí o datech oddělujte. **Capability Hosts** stále určují, kde se ukládají podporovaná data Agent Service,
bez ohledu na zvolený typ agenta; neurčují modul orchestrace.
Pracovní prostor konverzace v harnessu nenahrazuje trvalé ukládání výstupů a
Capability Host není přepínač pro přesměrování každého souboru sandboxu nebo dat externích nástrojů.
Zkontrolujte úložiště a hranice schvalování každé připojené služby.

Copilot Studio nabízí harness Microsoft Copilot vedle svého standardního harnessu.
Jeho vytváření v přirozeném jazyce, **(náhledové)**, dovednosti, hooky, nativní Code Interpreter a paměť
**(náhledové)** mají vlastní podmínky podpory a účtování podle využití v kreditech Copilot.
Upgrade ve Studiu ve **(verzi Preview)** vytvoří nového agenta harnessu ze standardního agenta, místo aby
stávajícího agenta přepnul na místě.
Nepřenášejte omezení náhledu ani předpoklady o účtování ve Foundry na jinou platformu.

---

## 3. Hostovaní agenti versus Capability Hosts

**Hostovaní agenti a Capability Hosts řeší různé problémy..**

**Hostovaní agenti** poskytují prostředí spuštění spravované Microsoftem, včetně výpočetních prostředků, škálování,
identity, pozorovatelnosti a správy relací. Ke spuštění hostovaného agenta **ne** potřebujete Capability Hosts.
hostovaného agenta.

**Capability Hosts** jsou potřeba pouze tehdy, když chcete, aby Agent Service používala **vlastníkem zákazník
spravované** prostředky namísto úložiště spravovaného Microsoftem. Pokud vám vyhovuje výchozí
úložiště spravované Microsoftem, vektorové vyhledávání a uchovávání konverzací, **není potřeba žádná konfigurace
Capability Host.**

Pokud vaše organizace vyžaduje **suverenitu dat, kontroly dodržování předpisů nebo ukládání ve vlastních prostředcích
Azure Cosmos DB, Azure Storage Account a Azure AI Search,**, pak
nakonfigurujete Capability Hosts pro připojení Agent Service k těmto prostředkům.
Síťování zvolte samostatně: privátní síťování je podporováno se základním i standardním nastavením,
za předpokladu splnění [požadavků na síťování](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Jednou větou:

> „ **Hostovaný agent** “ určuje, *kde váš agent běží.*. „ **Capability Host** “ určuje, *kde se nacházejí data
> vašeho agenta.*.

| Oblast | Hostovaný agent | Capability Host |
|---------|--------------|-----------------|
| Výpočetní prostředky, / škálování, / identita | ✅ Poskytuje | — |
| Pozorovatelnost, / trasování | ✅ Poskytuje | — |
| Správa relací konverzací a vláken | ✅ Poskytuje | Přesměrování *místa uložení* |
| Kde se ukládá historie konverzací | Ve výchozím nastavení spravuje Microsoft | Váš Azure Cosmos DB |
| Kde se ukládají nahrané soubory | Ve výchozím nastavení spravuje Microsoft | Váš Azure Storage Account |
| Kde se ukládají vektorová vložení | Ve výchozím nastavení spravuje Microsoft | Váš Azure AI Search |
| Je vyžadován ke spuštění agenta? | Pouze pokud zvolíte typ hostovaného agenta | ❌ Ne — volitelný |
| Je vyžadován pro suverenitu dat / Vlastní úložiště? | ❌ Samo o sobě nestačí | ✅ Ano |

---

## 4. Základní versus standardní nastavení agenta

Foundry označuje tyto dvě konfigurace dat jako **základní** a **standardní** nastavení agenta.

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

### Kdy zůstat u základního nastavení (bez Capability Host)

- Vývoj, prototypování a testování.
- Interní nástroje, u kterých úložiště spravované Microsoftem splňuje vaše zásady nakládání s daty.
- Chcete nejrychlejší cestu k funkčnímu agentovi s co nejmenší potřebnou infrastrukturou.

### Kdy potřebujete standardní nastavení (Capability Hosts)

- **Suverenita dat** — podporovaná data Agent Service musí zůstat ve vašem předplatném Azure a v jeho/oblasti.
- **Bezpečnostní kontrola** — musíte používat vlastní účty úložiště, databáze a vyhledávací služby.
- **Dodržování předpisů** — máte regulační nebo organizační požadavky na umístění dat.

Samotné privátní síťování nevyžaduje standardní nastavení. Základní i standardní nastavení podporují
vlastní virtuální sítě; standardní nastavení navíc ukládá podporovaná data agenta do vašich prostředků.

> **Doporučení od Microsoftu:** používejte *samostatné* účty Foundry a/projekty pro standardní a
> základní nastavení. Stávající definice agentů, soubory, konverzace a vektorová úložiště **se
> nepřenesou** při přepnutí úložiště. Neprovádějte experimenty na svém funkčním projektu z lekce 4.

---

## 5. Jak fungují Capability Hosts

„ **Capability Host** “ je podprostředek, který konfigurujete ve **dvou úrovních:**: v účtu **Foundry**
a v projektu **Foundry.**. Říká Agent Service, kam ukládat a kde zpracovávat data agenta:
historii konverzací, nahrané soubory a vektorová úložiště.

Nejdůležitější jsou dvě pravidla:

1. **Účet před projektem.** Capability Host na úrovni projektu nelze vytvořit, dokud neexistuje
   Capability Host na úrovni účtu.
2. **Konfigurace se nedědí.** Agent Service skutečně čte **Capability Host** projektu, aby určila, které úložiště
   konverzací a/konverzací/vektorové prostředky má použít. Připojení na úrovni účtu
   jsou *ne* použita projektem automaticky — Capability Host projektu na ně musí
   výslovně odkazovat.

### Připojení potřebná pro standardní nastavení

Capability Hosts odkazují na **připojení** (vytvořená v účtu Foundry nebo v/projektu) která ukazují na
vaše prostředky Azure:

| Vlastnost Capability Host | Ukládá | Váš prostředek Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definice agentů a historie konverzací | Azure Cosmos DB |
| `storageConnections` | Nahrané soubory / úložiště blobů | Azure Storage Account |
| `vectorStoreConnections` | Vektorová vložení pro načítání/vyhledávání | Azure AI Search |
| `aiServicesConnections` *(volitelné)* | Vaše vlastní nasazení modelů | Azure OpenAI |

U každého připojení musí být vyplněna `authType`, `category`, `target` (adresa URL koncového bodu **služby,**, nikoli
ID prostředku,)a `metadata.ResourceId` (úplné ID prostředku Azure) , jinak Agent Service
nedokáže prostředek za běhu najít.

### Konfigurace Capability Hosts (v rovině řízení)

Pro nové testovací prostředí použijte šablonu Bicep od Microsoftu pro [standardní nastavení](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Zřídí nebo připojí služby úložiště, nakonfiguruje připojení a přiřazení rolí
a vytvoří Capability Hosts v požadovaném pořadí. Před **nasazením**
si přečtěte parametry šablony: vyberte podporovanou `gpt-5.1` verzi modelu a kapacitu pro svou oblast, namísto přijetí výchozího modelu, a zkontrolujte volitelné prostředky telemetrie.
Mohou vzniknout poplatky, i když agenta nikdo nevyvolá. Použijte
nastavení privátní sítě [místo šablony pro veřejnou síť, pokud je to vyžadováno.](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
místo šablony pro veřejnou síť, pokud je to vyžadováno.

Následující **Azure Resource Manager** požadavky znázorňují pouze dva prostředky Capability Host
prostředky; samy o sobě **nevytvářejí** podkladové služby, oprávnění ani připojení. Nejprve
vytvořte **účet** Capability Host a počkejte na úspěšné zřízení:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Poté vytvořte **projektový** Capability Host, který odkazuje na vaše připojení:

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

> **Nezapomeňte na tato omezení:**
> - **Jeden Capability Host na rozsah.** Druhý ve stejném rozsahu vrátí `409 Conflict`.
> - **Žádné aktualizace.** Chcete-li změnit konfiguraci, musíte **Capability Host odstranit a znovu vytvořit** .
> - **Odstranění je destruktivní.** Odstraněním Capability Host odeberete agentům přístup k souborům,
>   konverzacím a vektorovým úložištím, na která odkazoval.

### Ověřte, že vše funguje

Po konfiguraci spusťte testovací konverzaci a ověřte, že:

- Konverzace se zobrazují v **Azure Cosmos DB**.
- Nahrané soubory se zobrazují v **vašem účtu Azure Storage**.
- Vektorová data se zobrazují ve vašem **indexu Azure AI Search**.

---

## 6. Správa paměti a kontextu

„Správa relací“ (je funkce Hosted Agent) a „kde jsou uložena vlákna“ (Capability Host
společně) zajišťují agentovi **paměť**:

- Konverzace ve Foundry **conversation** uchovává uspořádané položky chatu. Případně lze pomocí rozhraní Responses API
  řetězit volání přes `previous_response_id`, jak ukazují testy smoke z Lekce 4. To není
  totéž jako ukládání libovolného stavu procesu nebo zapamatování všech minulých chatů.
- V **základním nastavení**, vlákna/se stav konverzace ukládá do úložiště spravovaného Microsoftem.
- Ve **standardním nastavení**, se tentýž stav ukládá do **vaší Azure Cosmos DB** pomocí
  `threadStorageConnections` — získáte tak trvalou, dotazovatelnou a suverénní historii konverzací.

Vlákno ChatKit z **Lekce 4** je samostatný záznam v databázi SQLite backendu. Jeho
nedávné položky se při dalším požadavku přehrají. Capability Host **ne** přesouvá tuto
databázi, trasování, provoz MCP ani data externích nástrojů do Cosmos DB. Při návrhu zásad uchovávání, přístupu a odstraňování počítejte s těmito kopiemi
samostatně.

**Dlouhodobá paměť (ve verzi Preview).** Konverzace si pamatuje jeden chat. Chcete-li si pamatovat fakta o uživateli
napříč samostatnými konverzacemi, použijte úložiště paměti Foundry, kterému se věnuje
[Lekce 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Kontrolní seznam správy a zabezpečení

Tento kontrolní seznam použijte při převodu hostovaného agenta z prototypu do produkce:

- [ ] **Zdokumentujte typ agenta a volbu běhového prostředí;** do produkce nezařazujte prostředí Preview, například
      Microsoft Copilot harness **(ve verzi Preview)** ve Foundry.
- [ ] **Rozhodněte se mezi základním a standardním nastavením** podle otázek v §4 — rozhodnutí zdokumentujte.
- [ ] **Suverenita dat:** je-li vyžadována, nakonfigurujte Capability Hosts tak, aby se historie konverzací
      (Cosmos DB), soubory (Storage)a vektory (AI Search) nacházely ve vašem předplatném/a oblasti.
- [ ] **Privátní sítě:** zvolte podporovanou konfiguraci virtuální sítě BYO pro základní nebo
      standardní nastavení a zkontrolujte odchozí závislosti, místo abyste předpokládali, že veškerý provoz nástrojů zůstává
      uvnitř vaší sítě.
- [ ] **RBAC:** udělujte pouze nezbytná oprávnění. K vytvoření Capability Hosts je potřeba role **Contributor** v
      účtu Foundry; k přiřazení přístupu k prostředkům Azure potřebujete roli **User Access Administrator**
      nebo **Owner**.
- [ ] **Správa hostovaných nástrojů MCP:** zkontrolujte každý server MCP, který může váš agent volat, a nastavte
      **režim schvalování** (viz §8). Nikdy nevystavujte produkčního agenta externímu nástroji, který nebyl zkontrolován.
- [ ] **Pozorovatelnost:** ověřte, že trasování/a telemetrie jsou zapnuté (v Lekci 3) abyste mohli auditovat volání nástrojů.
- [ ] **Náklady:** Prostředky BYO (Cosmos DB, AI Search, Storage) se účtují do *vašeho* předplatného —
      zvolte jejich velikost a sledujte je. Základní nastavení zahrnuje úložiště do spravované služby.

---

## 8. Hostované nástroje MCP a pracovní postupy schvalování

Agent pro zaškolování vývojářů z Lekce 4 už používá **hostovaný nástroj MCP** —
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
agenta. V produkci jsou důležité dva mechanismy správy:

- **`approval_mode`** — určuje, zda musí lidský/volající schválit každé vyvolání nástroje.
  - `never_require` je praktické pro důvěryhodný server pouze pro čtení, jako je Microsoft Learn.
  - U serverů, které mohou **zapisovat** nebo přistupovat k citlivým systémům, vyžadujte schválení, aby bylo volání
    před provedením zkontrolováno. To je váš **pracovní postup schvalování**.
- **Povolení serverů na seznamu** — připojujte pouze servery MCP, které jste zkontrolovali a kterým důvěřujete. S adresou URL MCP zacházejte
  jako s jakoukoli jinou závislostí v produkci.

> **Návrhové cvičení:** na papíře změňte zásadu na `always_require`. Kde byste zobrazili
> název nástroje a argumenty, ověřili totožnost schvalující osoby a odeslali její schválení nebo zamítnutí
> zpět agentovi? Textový adaptér ChatKit z Lekce 4 tento obousměrný proces **ne** implementuje;
> samotná změna příznaku nevytvoří potvrzovací uživatelské rozhraní.

---

## Co bylo ověřeno

Ověřeno 10. prosince 2026 pomocí `azd` 1.40.2 a `azure.ai.agents` 1.3.1 vůči jednorázovému
projektu Microsoft Foundry s agentem z Lekce 4.

- **Spuštěno živě:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` a `delete --force`.
- **Živě spuštěno přes SDK, nikoli přes CLI:** při vytváření, vypisování a zobrazování relace. Zpoždění přihlášení na
  testovacím počítači způsobovalo, že ekvivalentní volání `azd ai agent sessions create`, `list` a `show` selhávala občas, proto
  přesné příkazy v části [Provoz nasazeného hostovaného agenta](#operate-a-deployed-hosted-agent) nejsou
  pro tyto tři podpříkazy ověřené živě (v nápovědě CLI však existují).
- **Nebylo spuštěno:** standardní nastavení s Capability Hosts (v oddílech 3 až 5), vlastním úložištěm a
  kontrolním seznamem správy. Tyto oddíly považujte za návrhové pokyny a před spuštěním příkazu ve svém prostředí si jej ověřte na odkazované stránce
  Learn.

---

## Praktická cvičení

1. **Klasifikujte scénář.** U každého z následujících případů rozhodněte, zda jde o *základní* nebo *standardní* nastavení, a své rozhodnutí zdůvodněte:
   (a) hackathonová ukázka, (b) asistent pro zaškolování ve zdravotnictví, který zpracovává osobní údaje, (c) interní
   bot s často kladenými dotazy, (d) agent banky, který musí uchovávat všechna data v dané oblasti.
2. **Zmapujte úložiště.** U agenta z Lekce 4 uveďte, která vlastnost Capability Host by uchovávala
   jeho (a) historii chatu, (b) nahrané soubory zaměstnanců, (c) vektorová vložení.
3. **Navrhněte pracovní postup schvalování.** Přidejte do agenta hypotetický nástroj MCP „vytvořit lístek Jira“.
   Co `approval_mode` byste použili a proč?
4. **Kompromis v nákladech.** Napište dvě nebo tři věty o dopadech přechodu ze základního
   na standardní nastavení u agenta s vysokým provozem.
5. **Klasifikujte scénář: prompt agent, prompt agent + Copilot harness nebo hosted agent.**
   Zvolte pro (a) FAQ využívající podporované vyhledávací nástroje, (b) experiment dostupný pouze ve verzi Preview, který prohledává
   soubory pomocí dovedností a příkazů shellu, a (c) produkční pracovní postup zaškolování s vlastním
   middlewarem, schvalováním a předáváním specialistům. Vysvětlete, kdo zajišťuje orchestraci a proč
   Microsoft Copilot harness **(ve verzi Preview)** ve Foundry není vhodnou volbou pro produkci.

---

## Zdroje

- [Šablona Bicep pro standardní nastavení a předpoklady](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardní nastavení agenta (vestavěná připravenost pro podnikové použití)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Použijte vlastní prostředky](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Nastavení prostředí agenta (základní vs. standardní)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Nastavení privátní sítě pro Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Přidání připojení k projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Přehled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s prompt agents (ve verzi Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním modulem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Odolnost hostovaných agentů s dlouhotrvajícím během](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Možnosti sítí pro Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostovaný agent ve vlastním clusteru AKS (ve verzi Preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — viz [Lekce 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Upgrade na Microsoft Copilot harness v Copilot Studio (ve verzi Preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Vyčištění:** Pokud jste zřídili vyhrazené laboratorní prostředí, zkontrolujte jeho prostředky a po dokončení odstraňte
skupinu prostředků laboratoře. Odstraněním samotného agenta se nezastaví účtování za jeho prostředky BYO pro
vyhledávání, databázi, úložiště ani monitorování. Nesmažte sdílené prostředky.

**Předchozí:** [Lekce 4 — Nasazení agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Další:** [Lekce 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->