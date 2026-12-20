# Lektion 5: Produktionsklara värdbaserade agenter — lagring, minne och styrning

I [Lektion 4](../lesson-4-agentdeployment/README.md) distribuerade du Developer Onboarding
Agent som en **värdbaserad agent i Microsoft Foundry** och placerade ett ChatKit-gränssnitt framför den. Den
lektionen besvarade frågan *"hur distribuerar jag en agent?"*. Den här lektionen besvarar de frågor som kommer härnäst
i ett företag: **Var lagras min agents data? Vem kontrollerar den? Hur uppfyller jag krav på regelefterlevnad,
nätverk och styrning?**

Den enskilt viktigaste idén i den här lektionen är skillnaden mellan en **värdbaserad agent** och en
**kapabilitetsvärd** — två begrepp som är lätta att blanda ihop men löser helt olika
problem.

## Lärandemål

När lektionen är slut ska du kunna:

- Förklara vad en **värdbaserad agent** ger dig (Microsoft-hanterad körning) och vad den **inte**.
- Välja vem som ansvarar för orkestreringen: en promptagent, Microsoft Copilot-harnessen **(förhandsversion)** i
  Foundry eller din kod för den värdbaserade agenten.
- Förklara vad en **kapabilitetsvärd** är och exakt när du behöver en.
- Välja mellan **grundläggande agentkonfiguration** (Microsoft-hanterad lagring) och **standardkonfiguration för agent**
  (egna Azure-resurser).
- Förstå hur **konversationshistorik, filuppladdningar och vektorlager** sparas och hur
  du omdirigerar dem till din egen Azure Cosmos DB, Azure Storage och Azure AI Search.
- Tillämpa styrningskontroller: datasuveränitet, privat nätverk och **godkännande av Hosted MCP-verktyg**.

---

## Förkunskaper

1. Genomförd [Lektion 4](../lesson-4-agentdeployment/README.md) — du har distribuerat en värdbaserad agent.
2. Ett **Microsoft Foundry-projekt** och ett Azure-konto med behörighet att skapa resurser
   (Cosmos DB, Storage, Azure AI Search) och tilldela roller i prenumerationens/resursgrupp.
3. **Azure CLI** autentiserad: `az login` (och `az account set --subscription <id>` om du har
   fler än en prenumeration).
4. Om du följer den valfria etableringsproceduren behöver du **Azure CLI med Bicep** och kvot för
   den valda modellen, SKU:n och regionen. Ingen Python-paketinstallation krävs för den här lektionen.

> Den här lektionen är främst konceptuell och fokuserar på kontrollplanet. Du kan läsa den från början till slut utan att
> etablera något och sedan göra de praktiska övningarna när du är redo att konfigurera en
> standardkonfiguration.

---

## 1. Värdbaserade agenter: vad Foundry hanterar åt dig

En **värdbaserad agent** är en agent vars *körningsmiljö* hanteras helt av Microsoft
Foundry Agent Service. När du distribuerar en värdbaserad agent (som du gjorde i Lektion 4), tillhandahåller Foundry:

- **Beräkning** — körmiljön som kör agentkoden och verktygen.
- **Beräkningsstorlek** — Foundry hanterar tilldelningen av sandlådor; i Lektion 4 `azure.yaml` begärs
  CPU och minne för varje sandlåda.
- **Identitet** — en hanterad identitet för agenten, så att den autentiserar mot Azure utan hemligheter.
- **Observerbarhet** — spårning och telemetri (se avsnittet om observerbarhet i Lektion 3).
- **Sessionshantering** — plattformen hanterar värdbaserade sessioner. Anropare måste fortfarande identifiera
  konversationen, kedja ihop svar eller skicka den historik som behövs för nästa tur.

> **Viktig poäng:** Du **behöver inte** konfigurera en kapabilitetsvärd bara för att *köra* en värdbaserad
> agent. En värdbaserad agent fungerar direkt med Microsoft-hanterad infrastruktur.

> **Värdalternativ (förhandsversion).** Som standard hanterar Foundry även beräkningen. Om din
> organisation måste köra agentarbetsbelastningar inom sin egen Kubernetes-gräns kan Foundry vara värd för
> samma containerbaserade agent i ett **AKS-kluster som du äger**. Då ansvarar du för klusterdriften
> och vissa funktioner skiljer sig. Se [Lektion 8](../lesson-8-hosted-agents-on-aks/README.md).

### Drift av en distribuerad värdbaserad agent

Från **den initierade distributionskatalogen** i Lektion 4 granskar du versionen och dess anropsbara
slutpunkt. `show` anger om versionen är aktiv; `endpoint show` anger hur klienter kan
nå den. Inget av kommandona skickar en modellbegäran.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Använd den `agent_session_id` som returneras av `create` för `SESSION_ID` nedan (Bash). Den här sessionen är en
sandlåda isolerad från den virtuella datorn, **inte** en transkription. Normalt skapar det första anropet en åt dig;
skapa en uttryckligen när du behöver förbereda en fil före den första begäran.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` frigör körningsresurser och behåller filerna i en vanlig session; `delete` tar
bort sessionen och filerna permanent. Inget av dem ersätter borttagning av en Responses-konversation.
Foundry skalar **per session**, inte per replik: CPU- och RAM-tilldelningen från Lektion 4 faktureras
för varje aktiv sandlåda, även under inaktiv tid fram till pausning. Kontrollera [regional tillgänglighet för värdbaserade
agenter och prissättning](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
innan du väljer distributionsregion. Inga förhandsversionsväxlar behövs för den här övningen.
Om du vill anropa agenten automatiskt enligt ett schema eller en händelse kan du läsa [Lektion 10: rutiner](../lesson-10-routines/README.md) (förhandsversion).
För utvärderingsgrindar för pull-begäranden, rökningstester, stegvis distribution och befordran kan du läsa
[Lektion 13: CI/CD för agenter](../lesson-13-agent-cicd/README.md).

---

## 2. Värdbaserad agent, promptagent eller Copilot-harness?

I [Lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)valde du en agenttyp
innan du valde distributionsdetaljer. En **värdbaserad agent** handlar om *var agenten körs*, men
typ- och körningsmiljövalet avgör också **vem som ansvarar för orkestreringen**. Foundry-värdskap
innebär inte att Foundry definierar kontrollflödet i din kod.

| Val i Foundry | Vem ansvarar för orkestreringen? | Vad du underhåller | Välj detta när |
|---|---|---|---|
| **Promptagent** | Foundry samordnar den konfigurerade modellen och de verktyg som stöds | En versionshanterad definition: modell, instruktioner och verktyg | Konfigurationen täcker uppgiften |
| **Promptagent med Microsoft Copilot-harness (förhandsversion)** | Microsoft driver den hanterade loopen, verktygen, färdigheterna, sandlådearbetsytan och den inbyggda delegeringen till underagenter | Promptagentens definition samt granskade verktyg och färdigheter | Du behöver arbete i flera steg med verktyg, färdigheter, filer eller kommandon utan att driva körningsmiljön |
| **Värdbaserad agent** | Du ansvarar för ramverkets och programmets kontrollflöde; Foundry hanterar värdskapet | Kod, container, beroenden, mellanprogramvara och återställningsbeteende | Du behöver anpassat tillstånd, förgreningar, mänskliga godkännanden, överlämningar eller orkestrering av flera agenter |

Harnessen är ett **körningsmiljöval för en promptagent**, inte en annan agenttyp. Promptagenter
med eller utan harnessen anropas via Responses API. Välj en värdbaserad agent om
du behöver ändra ramverket, beroendena eller processmodellen i stället för att konfigurera den
hanterade loopen. Stöd för långvarig återhämtning för värdbaserade agenter blev allmänt tillgängligt den
**28 oktober 2026**; programmet behöver fortfarande kontrollpunkter och skydd mot dubbla åtgärder.
Det aktiveras inte bara genom att behålla en konversation.

> **Viktig poäng:** Microsoft Copilot-harnessen i Foundry är en **(förhandsversion)**. Välj den endast när du
> skapar agenten; det går inte att byta en befintlig agent. Ta med egen modell stöds inte, och Microsoft rekommenderar inte den här förhandsversionens körningsmiljö för produktionsarbetsbelastningar.
> Den stöds inte, och Microsoft rekommenderar inte den här förhandsversionens körningsmiljö för produktionsarbetsbelastningar.

Håll databeslutet separat. **Kapabilitetsvärdar** avgör fortfarande var data från Agent Service som stöds
lagras, oavsett vilken agenttyp du väljer; de väljer inte orkestreringsmotor.
Harnessens konversationsarbetsyta ersätter inte hållbar lagring av utdata, och en
kapabilitetsvärd är inte en växel för att omdirigera data från varje sandlådefil eller externt verktyg.
Granska lagrings- och godkännandegränserna för varje ansluten tjänst.

Copilot Studio erbjuder också Microsoft Copilot-harnessen utöver sin standardharness.
Dess redigering på naturligt språk **(förhandsversion)**, färdigheter, hooks, inbyggd Code Interpreter och minne
**(förhandsversion)** har egna supportvillkor och Copilot Credits-fakturering baserad på användning.
Studios uppgradering **(förhandsversion)** skapar en ny harness-agent från en standardagent i stället för att
byta ut den befintliga agenten på plats.
Överför inte Foundrys begränsningar för förhandsversioner eller faktureringsantaganden till en annan plattform.

---

## 3. Värdbaserade agenter jämfört med kapabilitetsvärdar

**Värdbaserade agenter och kapabilitetsvärdar löser olika problem.**

**Värdbaserade agenter** tillhandahåller den Microsoft-hanterade körningsmiljön, inklusive beräkning, skalning,
identitet, observerbarhet och sessionshantering. Du **behöver inte** kapabilitetsvärdar bara för att köra
en värdbaserad agent.

**Kapabilitetsvärdar** krävs bara när du vill att Agent Service ska använda **kundägda
resurser** i stället för Microsoft-hanterad lagring. Om du är nöjd med standardlagringen som hanteras av
Microsoft, vektorsökningen och den beständiga konversationslagringen **behövs ingen konfiguration av
kapabilitetsvärd.**

Om din organisation kräver **datasuveränitet, efterlevnadskontroller eller lagring i dina egna
Azure Cosmos DB-, Azure Storage Account- och Azure AI Search-resurser**, ska
du konfigurera kapabilitetsvärdar för att ansluta Agent Service till dessa resurser.
Välj nätverk separat: privat nätverk stöds med grundläggande konfiguration och standardkonfiguration,
med förbehåll för [nätverkskraven](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Med en mening:

> En **värdbaserad agent** handlar om *var agenten körs*. En **kapabilitetsvärd** handlar om *var din agents
> data lagras*.

| Aspekt | Värdbaserad agent | Kapabilitetsvärd |
|---------|--------------|-----------------|
| Beräkning / skalning / identitet | ✅ Tillhandahålls | — |
| Observerbarhet / spårning | ✅ Tillhandahålls | — |
| Konversations- och trådsessionshantering | ✅ Tillhandahålls | Omdirigerar *var den lagras* |
| Var konversationshistoriken lagras | Microsoft-hanterad som standard | Din Azure Cosmos DB |
| Var uppladdade filer lagras | Microsoft-hanterad som standard | Ditt Azure Storage Account |
| Var vektorinbäddningar lagras | Microsoft-hanterad som standard | Din Azure AI Search |
| Krävs för att köra en agent? | Endast om du väljer agenttypen värdbaserad agent | ❌ Nej — valfritt |
| Krävs för datasuveränitet / Egen lagring? | ❌ Inte tillräckligt på egen hand | ✅ Ja |

---

## 4. Grundläggande agentkonfiguration jämfört med standardkonfiguration

Foundry beskriver de två datakonfigurationerna som **grundläggande** och **standard** agentkonfiguration.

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

### När du bör behålla den grundläggande konfigurationen (ingen kapabilitetsvärd)

- Utveckling, prototypframtagning och testning.
- Interna verktyg där Microsoft-hanterad lagring uppfyller din policy för datahantering.
- Du vill snabbast möjligt få en fungerande agent med så lite infrastruktur som möjligt.

### När du behöver standardkonfiguration (kapabilitetsvärdar)

- **Datasuveränitet** — data från Agent Service som stöds måste stanna i din Azure-prenumerations/region.
- **Säkerhetskontroll** — du måste använda dina egna lagringskonton, databaser och söktjänster.
- **Efterlevnad** — du har regelmässiga eller organisatoriska krav på var data lagras.

Privat nätverk kräver inte i sig standardkonfiguration. Både grundläggande konfiguration och standardkonfiguration stöder
egna virtuella nätverk; standardkonfiguration placerar dessutom data från Agent Service som stöds i dina resurser.

> **Microsofts rekommendation:** använd *separata* Foundry-konton/och projekt för standardkonfiguration respektive
> grundläggande konfiguration. Befintliga agentdefinitioner, filer, konversationer och vektorlager **migreras inte
> när du byter** lagring. Experimentera inte i ditt fungerande projekt från Lektion 4.

---

## 5. Så fungerar kapabilitetsvärdar

En **kapabilitetsvärd** är en underresurs som du konfigurerar på **två omfångsnivåer**: Foundry- **kontot**
och Foundry- **projektet**. Den anger för Agent Service var agentdata ska lagras och bearbetas:
konversationshistorik, filuppladdningar och vektorlager.

Två regler är särskilt viktiga:

1. **Kontot före projektet.** Du kan inte skapa en projektkapabilitetsvärd om det inte redan finns en
   kapabilitetsvärd på kontonivå.
2. **Konfigurationen ärvs inte.** Det är **projektets** kapabilitetsvärd som Agent Service
   faktiskt läser för att avgöra vilka lagrings-,/konversations- och/vektorresurser som ska användas. Anslutningar på kontonivå
   används *inte* automatiskt av ett projekt — projektets kapabilitetsvärd måste
   referera till dem uttryckligen.

### Anslutningar som krävs för standardkonfiguration

Kapabilitetsvärdar refererar till **anslutningar** (som har skapats i ditt Foundry-konto/eller projekt) och som pekar på
dina Azure-resurser:

| Egenskap för kapabilitetsvärd | Lagrar | Din Azure-resurs |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agentdefinitioner + konversationshistorik | Azure Cosmos DB |
| `storageConnections` | Filuppladdningar / bloblagring | Azure Storage Account |
| `vectorStoreConnections` | Vektorinbäddningar för hämtning/sökning | Azure AI Search |
| `aiServicesConnections` *(valfritt)* | Dina egna modelldistributioner | Azure OpenAI |

Varje anslutning måste ha `authType`, `category`, `target` (tjänstens **slutpunkts-URL**, inte
resurs-ID:t), och `metadata.ResourceId` (det fullständiga Azure-resurs-ID:t) ifyllt, annars kan Agent Service
inte hitta resursen vid körning.

### Konfigurera kapabilitetsvärdarna (kontrollplanet)

För en ny testmiljö kan du använda Microsofts [Bicep-mall för standardkonfiguration](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Den etablerar eller ansluter lagringstjänsterna, konfigurerar anslutningarna och rolltilldelningarna
och skapar kapabilitetsvärdarna i rätt ordning. Läs mallens parametrar **innan**
distribution: välj den modellversion och kapacitet som stöds för din region i stället för att `gpt-5.1` acceptera en standardmodell, och granska de valfria telemetriresurserna. Detta kan medföra kostnader
även om ingen anropar agenten. Använd
konfigurationen för privat nätverk [i stället för mallen för offentligt nätverk när det krävs.](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
i stället för mallen för offentligt nätverk när det krävs.

Följande **Azure Resource Manager** -begäranden illustrerar bara de två capability host-
resurserna; de **skapar inte** de bakomliggande tjänsterna, behörigheterna eller anslutningarna. Skapa först
konto- **capability hosten** och vänta tills etableringen har slutförts utan fel:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Skapa sedan **projektets** capability host som refererar till dina anslutningar:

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

> **Begränsningar att komma ihåg:**
> - **En capability host per omfång.** En till på samma omfång returnerar `409 Conflict`.
> - **Inga uppdateringar.** Om du vill ändra konfigurationen måste du **ta bort och återskapa** capability hosten.
> - **Borttagningen är destruktiv.** Om du tar bort en capability host förlorar agenter åtkomsten till filerna,
>   konversationerna och vektorlager som den pekade på.

### Verifiera att det fungerar

När konfigurationen är klar kör du en testkonversation och kontrollerar att:

- konversationer visas i **din Azure Cosmos DB**.
- uppladdade filer visas i **ditt Azure Storage-konto**.
- vektordata visas i **ditt Azure AI Search-index**.

---

## 6. Minnes- och kontexthantering

”Sessionshantering” (är en Hosted Agent-funktion) och ”var trådar lagras” (är en
fråga för Capability Host) som tillsammans ger agenten **minne**:

- En Foundry **konversation** innehåller ordnade chattobjekt. Alternativt kan Responses API
  kedja anrop via `previous_response_id`, som i röktesterna i lektion 4. Det är inte
  samma sak som att lagra godtyckligt processtillstånd eller komma ihåg alla tidigare chattar.
- Med **grundläggande konfiguration**, lagras trådarnas/konversationstillstånd i Microsoft-hanterad lagring.
- Med **standardkonfiguration**, sparas samma tillstånd i **din Azure Cosmos DB** via
  `threadStorageConnections` — vilket ger dig en beständig, sökbar konversationshistorik under din kontroll.

Lektion 4:s **ChatKit-tråd** är en separat post i backendens SQLite-databas. Dess
senaste objekt spelas upp igen vid nästa begäran. En Capability Host **flyttar inte** den
databasen, spårningsdata, MCP-trafik eller data från externa verktyg till Cosmos DB. Ta hänsyn till dessa kopior
separat när du utformar regler för lagringstid, åtkomst och borttagning.

**Långtidsminne (förhandsversion).** En konversation kommer ihåg en chatt. Om du vill komma ihåg fakta om en användare
mellan separata konversationer använder du ett Foundry-minneslager, som behandlas i
[lektion 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Checklista för styrning och säkerhet

Använd den här checklistan när du går från en prototyp av en värdbaserad agent till produktion:

- [ ] **Dokumentera agenttypen och valet av körmiljö;** placera inte förhandsversioner av körmiljöer, till exempel
      Microsoft Copilot-harnessen **(förhandsversion)** i Foundry, i produktion.
- [ ] **Bestäm om du ska använda grundläggande konfiguration eller standardkonfiguration** med hjälp av frågorna i §4 – dokumentera beslutet.
- [ ] **Datasuveränitet:** om det krävs konfigurerar du Capability Hosts så att konversationshistorik
      (i Cosmos DB), filer (i Storage)och vektorer (i AI Search) stannar i din prenumerations/region.
- [ ] **Privat nätverk:** välj en BYO-konfiguration för virtuella nätverk som stöds för grundläggande konfiguration eller
      standardkonfiguration, och granska utgående beroenden i stället för att anta att all verktygstrafik stannar
      i ditt nätverk.
- [ ] **RBAC:** ge minsta möjliga behörighet. För att skapa capability hosts krävs **Contributor** för
      Foundry-kontot; för att tilldela åtkomst till dina Azure-resurser krävs **User Access Administrator**
      eller **Owner**.
- [ ] **Styrning av Hosted MCP-verktyg:** granska varje MCP-server som agenten kan anropa och ange ett
      **godkännandeläge** (se §8). Exponera aldrig ett ogranskat externt verktyg för en produktionsagent.
- [ ] **Observerbarhet:** bekräfta att spårning/och telemetri är aktiverade (i lektion 3) så att du kan granska verktygsanrop.
- [ ] **Kostnad:** BYO-resurser (Cosmos DB, AI Search, Storage) faktureras till *din* prenumeration –
      dimensionera och övervaka dem. Med grundläggande konfiguration ingår lagringen i den hanterade tjänsten.

---

## 8. Hosted MCP-verktyg och godkännandearbetsflöden

Developer Onboarding Agent i lektion 4 använder redan ett **Hosted MCP-verktyg** —
[Microsoft Learn MCP-servern](https://learn.microsoft.com/en-us/training/support/mcp) — som lagts till med:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(Model Context Protocol) (MCP)** är en öppen standard som gör det möjligt för en agent att identifiera och anropa
externa verktyg via ett enhetligt gränssnitt. **Med Hosted MCP-verktyg** kan Foundry anropa en MCP-server å
agentens vägnar. Två styrningsmekanismer är viktiga i produktion:

- **`approval_mode`** — avgör om den mänskliga/anroparen måste godkänna varje verktygsanrop.
  - `never_require` är praktiskt för en betrodd, skrivskyddad server som Microsoft Learn.
  - För servrar som kan **skriva** eller nå känsliga system bör godkännande krävas så att ett anrop
    granskas innan det körs. Det här är ditt **godkännandearbetsflöde**.
- **Tillåtelselista för servrar** — anslut bara MCP-servrar som du har granskat och litar på. Behandla en MCP
  URL som alla andra produktionsberoenden.

> **Designövning:** ändra policyn på papper till `always_require`. Var skulle du visa
> verktygsnamnet och argumenten, autentisera granskaren och skicka dennes godkännande eller avslag
> tillbaka till agenten? Den textbaserade ChatKit-adaptern i lektion 4 **implementerar inte** denna rundgång;
> det räcker inte att ändra flaggan för att skapa ett bekräftelsegränssnitt.

---

## Vad som har validerats

Kontrollerat den 10 december 2026 med `azd` 1.40.2 och `azure.ai.agents` 1.3.1 mot ett tillfälligt
Microsoft Foundry-projekt med agenten från lektion 4.

- **Kört live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` genom `delete --force`.
- **SDK:t, inte CLI:t:** genom att skapa, lista och visa en session. Inloggningsfördröjningen på
  testdatorn gjorde att motsvarande `azd ai agent sessions create`, `list` och `show` anrop misslyckades sporadiskt, så
  de exakta kommandona i [Drift av en distribuerad värdbaserad agent](#operate-a-deployed-hosted-agent) har inte
  verifierats live för dessa tre underkommandon (även om de finns i CLI-hjälpen).
- **Kördes inte:** en standardkonfiguration med Capability Hosts (avsnitt 3 till 5), egen lagring och
  checklistan för styrning. Betrakta dessa avsnitt som vägledning för utformning och kontrollera varje kommando på den länkade
  Learn-sidan innan du kör det i din miljö.

---

## Praktiska övningar

1. **Klassificera ett scenario.** Avgör för vart och ett av följande om du skulle välja *grundläggande* eller *standard* konfiguration och motivera valet:
   (a) en hackathondemonstration, (b) en introduktionsassistent inom hälso- och sjukvården som hanterar personligt identifierbar information, (c) en intern
   FAQ-bot, (d) en bankagent som måste hålla alla data inom regionen.
2. **Kartlägg lagringen.** Ange för agenten från lektion 4 vilken egenskap hos capability hosten som skulle lagra
   dess (a) chatthistorik, (b) uppladdade medarbetarfiler, (c) vektorinbäddningar.
3. **Utforma ett godkännandearbetsflöde.** Lägg till ett hypotetiskt MCP-verktyg för att ”skapa Jira-ärende” i agenten.
   Vad `approval_mode` skulle du använda och varför?
4. **Kostnadsavvägning.** Skriv två eller tre meningar om kostnadskonsekvenserna av att gå från grundläggande
   till standardkonfiguration för en agent med hög trafik.
5. **Klassificera ett scenario: promptagent, promptagent + Copilot-harness eller värdbaserad agent.**
   Välj lösning för (a) en FAQ som använder sökverktyg som stöds, (b) ett experiment som endast finns i förhandsversion och som undersöker
   filer med färdigheter och skalkommandon, och (c) ett introduktionsarbetsflöde i produktion med anpassad
   mellanprogramvara, godkännanden och överlämning till specialister. Förklara vem som ansvarar för orkestreringen och varför
   Microsoft Copilot-harnessen **(i förhandsversion)** i Foundry inte är ett val för produktion.

---

## Resurser

- [Bicep-mall för standardkonfiguration och förutsättningar](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts – Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardkonfiguration av agent (inbyggd beredskap för företag)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Använd egna resurser](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Konfigurera agentmiljön (grundläggande kontra standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Konfigurera privat nätverk för Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Lägg till en anslutning till projektet](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harnessen med promptagenter (förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tillkännagivande om Microsoft Copilot-harnessen och återhämtningsförmåga för värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter med agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Återhämtningsförmåga för långvariga värdbaserade agenter](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Nätverksalternativ för Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Värdbaserad agent i ditt eget AKS-kluster (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — se [lektion 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Uppgradera till Microsoft Copilot-harnessen i Copilot Studio (förhandsversion)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Rensa upp:** Om du har etablerat en särskild labbmiljö granskar du dess resurser och tar bort labbens
resursgrupp när du är klar. Om du bara tar bort agenten stoppas inte faktureringen för dess BYO-
sök-, databas-, lagrings- eller övervakningsresurser. Ta inte bort delade resurser.

**Föregående:** [Lektion 4 — Agentdistribution](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Nästa:** [Lektion 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->