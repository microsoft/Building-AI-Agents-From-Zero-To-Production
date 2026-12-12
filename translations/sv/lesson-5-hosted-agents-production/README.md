# Lektion 5: Värdbaserade agenter i produktion – lagring, minne och styrning

I [lektion 4](../lesson-4-agentdeployment/README.md) distribuerade du Developer Onboarding
Agent som en **Microsoft Foundry Hosted Agent** och placerade ett ChatKit-gränssnitt framför den. Den
lektionen besvarade frågan *"hur levererar jag en agent?"*. Den här lektionen besvarar frågorna som följer
i en företagsmiljö: **Var lagras min agents data? Vem kontrollerar dem? Hur uppfyller jag kraven på efterlevnad,
nätverk och styrning?**

Den viktigaste idén i den här lektionen är skillnaden mellan en **Hosted Agent** och en
**Capability Host** – två begrepp som är lätta att förväxla men som löser helt olika
problem.

## Lärandemål

Efter den här lektionen kommer du att kunna:

- Förklara vad en **Hosted Agent** ger dig (körning hanterad av Microsoft) och vad den **inte ger**.
- Välja vem som ansvarar för orkestreringen: en promptagent, Microsoft Copilot harness **(förhandsversion)** i
  Foundry eller din kod för den värdbaserade agenten.
- Förklara vad en **Capability Host** är och exakt när du behöver en.
- Välja mellan **grundläggande agentkonfiguration** (lagring hanterad av Microsoft) och **standardkonfiguration för agenter**
  (egna Azure-resurser).
- Förstå hur **konversationshistorik, filuppladdningar och vektorlager** lagras beständigt och hur
  du styr om dem till din egen Azure Cosmos DB, Azure Storage och Azure AI Search.
- Tillämpa styrningskontroller: datasuveränitet, privata nätverk och **godkännande av Hosted MCP-verktyg**.

---

## Förkunskaper

1. Du har slutfört [lektion 4](../lesson-4-agentdeployment/README.md) – du har distribuerat en värdbaserad agent.
2. Ett **Microsoft Foundry** -projekt och ett Azure-konto med behörighet att skapa resurser
   (Cosmos DB, Storage, Azure AI Search) och tilldela roller i prenumerationen/resursgruppen.
3. **Azure CLI** är autentiserat: `az login` (och `az account set --subscription <id>` om du har
   fler än en prenumeration).
4. Om du följer den valfria etableringsproceduren behöver du **Azure CLI med Bicep** och kvot för
   den valda modellen, SKU:n och regionen. Ingen installation av Python-paket krävs för den här lektionen.

> Den här lektionen är huvudsakligen konceptuell och fokuserar på kontrollplanet. Du kan läsa den från början till slut utan att
> etablera något och sedan använda de praktiska övningarna när du är redo att konfigurera en
> standardkonfiguration.

---

## 1. Hosted Agents: vad Foundry hanterar åt dig

En **Hosted Agent** är en agent vars *körningsmiljö* hanteras helt av Microsoft
Foundry Agent Service. När du distribuerar en värdbaserad agent (som du gjorde i lektion 4), tillhandahåller Foundry:

- **Beräkningsresurser** – körningsmiljön som kör din agentkod och dina verktyg.
- **Dimensionering av beräkningsresurser** – Foundry hanterar tilldelningen av sandlådor; `azure.yaml` från lektion 4 begär
  CPU och minne för varje sandlåda.
- **Identitet** – en hanterad identitet för agenten, så att den kan autentisera sig mot Azure utan hemligheter.
- **Observerbarhet** – spårning och telemetri (se avsnittet om observerbarhet i lektion 3).
- **Sessionshantering** – plattformen hanterar värdbaserade sessioner. Anropare måste fortfarande identifiera
  konversationen, kedja ihop svar eller skicka den historik som behövs för nästa tur.

> **Viktig poäng:** Du behöver **inte** konfigurera en Capability Host bara för att *köra* en Hosted
> Agent. En värdbaserad agent fungerar direkt på infrastruktur som hanteras av Microsoft.

> **Värdalternativ (förhandsversion).** Som standard driver Foundry även beräkningsresurserna. Om din
> organisation måste köra agentarbetslaster inom sin egen Kubernetes-miljö kan Foundry vara värd för
> samma containeragent i ett **AKS-kluster som du äger**. Då ansvarar du själv för klusterdriften och vissa funktioner skiljer sig åt.
> Se [lektion 8](../lesson-8-hosted-agents-on-aks/README.md).

### Hantera en distribuerad värdbaserad agent

Från den **initierade distributionskatalogen** i lektion 4 kan du inspektera versionen och dess anropsbara
slutpunkt. `show` visar om versionen är aktiv; `endpoint show` visar hur klienter kan
nå den. Inget av kommandona skickar en modellbegäran.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Använd det `agent_session_id` som returneras av `create` för `SESSION_ID` nedan (Bash). Den här sessionen är
en VM-isolerad sandlåda, **inte** en konversationslogg. Normalt skapas en åt dig vid det första anropet;
skapa en uttryckligen när du behöver förbereda en fil före den första begäran.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` frigör aktiva beräkningsresurser och bevarar filerna i en vanlig session; `delete` tar permanent
bort sessionen och dess filer. Inget av detta ersätter borttagning av en Responses-konversation.
Foundry skalar **per session**, inte per replik: CPU och RAM som tilldelats i lektion 4 debiteras
för varje aktiv sandlåda, inklusive inaktiv tid fram till viloläge. Kontrollera [värdbaserade agenters regionala
tillgänglighet och priser](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
innan du väljer distributionsregion. Inga förhandsversionsinställningar behövs för den här övningen.
Om du vill anropa agenten automatiskt enligt ett schema eller vid en händelse, se [lektion 10: rutiner](../lesson-10-routines/README.md) (förhandsversion).
För utvärderingsspärrar för pull requests, röktester, stegvis distribution och uppflyttning, se
[lektion 13: CI/CD för agenter](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted Agent, promptagent eller Copilot harness?

I [lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)valde du en agenttyp
innan du valde distributionsdetaljer. En **Hosted Agent** handlar om *var din agent körs*, men
valet av typ och körningsmiljö avgör också **vem som ansvarar för orkestreringen**. Att Foundry är värd för
din kod betyder inte att Foundry definierar dess kontrollflöde.

| Val i Foundry | Vem ansvarar för orkestreringen? | Vad du underhåller | Välj detta när |
|---|---|---|---|
| **Promptagent** | Foundry samordnar den konfigurerade modellen och verktyg som stöds | En versionshanterad definition: modell, instruktioner och verktyg | Konfigurationen räcker för uppgiften |
| **Promptagent med Microsoft Copilot harness (förhandsversion)** | Microsoft driver den hanterade loopen, verktyg, färdigheter, arbetsytan i sandlådan och inbyggd delegering till underagenter | Promptagentens definition samt granskade verktyg och färdigheter | Du behöver arbeta med verktyg, färdigheter, filer eller kommandon i flera steg utan att driva körningsmiljön |
| **Värdbaserad agent** | Du ansvarar för ramverket och programmets kontrollflöde; Foundry hanterar värdmiljön | Kod, container, beroenden, mellanprogramvara och återställningsbeteende | Du behöver anpassat tillstånd, förgreningar, mänskliga godkännanden, överlämningar eller orkestrering av flera agenter |

Harness är ett **val av körningsmiljö för en promptagent**, inte en annan agenttyp. Promptagenter
med eller utan harness anropas via Responses API. Välj en värdbaserad agent om
du behöver ändra ramverket, beroendena eller processmodellen i stället för att konfigurera den
hanterade loopen. Resiliens vid långvarig körning för värdbaserade agenter blev allmänt tillgänglig den
**28 oktober 2026**; ditt program behöver fortfarande kontrollpunkter och skydd mot dubbla åtgärder.
Funktionen aktiveras inte bara genom att en konversation sparas.

> **Viktig poäng:** Microsoft Copilot harness i Foundry är en **(förhandsversion)**. Välj den endast när
> agenten skapas; det går inte att byta på en befintlig agent. Egna modeller
> stöds inte och Microsoft rekommenderar inte denna körningsmiljö i förhandsversion för produktionsarbetslaster.

Håll beslutet om data separat. **Capability Hosts** avgör fortfarande var Agent Service-data som stöds
lagras, oavsett vilken agenttyp du väljer; de väljer inte orkestreringsmotor.
Harnessens konversationsarbetsyta ersätter inte beständig lagring av utdata, och en
Capability Host är inte en inställning som styr om varje sandlådefil eller externt verktygs data.
Granska lagrings- och godkännandegränserna för varje ansluten tjänst.

Copilot Studio erbjuder också Microsoft Copilot harness vid sidan av sin standardharness.
Dess funktion för att skapa med naturligt språk **(förhandsversion)**, färdigheter, hooks, inbyggd Code Interpreter och minne
**(förhandsversion)** har egna supportvillkor och debitering baserad på användning av Copilot Credits.
Studios uppgradering **(förhandsversion)** skapar en ny harness-agent från en standardagent i stället för att
ändra den befintliga agenten direkt.
Överför inte Foundrys begränsningar för förhandsversioner eller antaganden om debitering till en annan plattform.

---

## 3. Hosted Agents kontra Capability Hosts

**Hosted Agents och Capability Hosts löser olika problem.**

**Hosted Agents** tillhandahåller körningsmiljön som hanteras av Microsoft, inklusive beräkningsresurser, skalning,
identitet, observerbarhet och sessionshantering. Du behöver **inte** Capability Hosts enbart för att köra
en Hosted Agent.

**Capability Hosts** krävs bara när du vill att Agent Service ska använda **kundägda
resurser** i stället för lagring som hanteras av Microsoft. Om du är nöjd med standardalternativen
lagring, vektorsökning och beständig konversationslagring som hanteras av Microsoft krävs **ingen konfiguration
av Capability Host.**

Om din organisation kräver **datasuveränitet, efterlevnadskontroller eller lagring i dina egna
Azure Cosmos DB-, Azure Storage Account- och Azure AI Search-resurser**, konfigurerar
du Capability Hosts för att ansluta Agent Service till dessa resurser.
Välj nätverkslösning separat: privata nätverk stöds med både grundläggande konfiguration och standardkonfiguration,
under förutsättning att [nätverkskraven uppfylls](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Sammanfattat i en mening:

> En **Hosted Agent** handlar om *var din agent körs*. En **Capability Host** handlar om *var din
> agents data lagras*.

| Område | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Beräkningsresurser / skalning / identitet | ✅ Tillhandahålls | — |
| Observerbarhet / spårning | ✅ Tillhandahålls | — |
| Hantering av konversations- och trådsessioner | ✅ Tillhandahålls | Styr om *var de lagras* |
| Var konversationshistorik lagras | Hanteras av Microsoft som standard | Din Azure Cosmos DB |
| Var uppladdade filer lagras | Hanteras av Microsoft som standard | Ditt Azure Storage Account |
| Var vektorinbäddningar lagras | Hanteras av Microsoft som standard | Din Azure AI Search |
| Krävs för att köra en agent? | Endast om du väljer agenttypen Hosted Agent | ❌ Nej – valfritt |
| Krävs för datasuveränitet / egen lagring? | ❌ Räcker inte i sig | ✅ Ja |

---

## 4. Grundläggande agentkonfiguration kontra standardkonfiguration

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

### När du kan behålla grundläggande konfiguration (ingen Capability Host)

- Utveckling, prototypframtagning och testning.
- Interna verktyg där lagring som hanteras av Microsoft uppfyller din policy för datahantering.
- Du vill ha den snabbaste vägen till en fungerande agent med så lite infrastruktur som möjligt.

### När du behöver standardkonfiguration (Capability Hosts)

- **Datasuveränitet** – Agent Service-data som stöds måste stanna inom din Azure-prenumeration/region.
- **Säkerhetskontroll** – du måste använda egna lagringskonton, databaser och söktjänster.
- **Efterlevnad** – du har lagstadgade eller organisatoriska krav på var data lagras.

Privata nätverk kräver inte i sig standardkonfiguration. Både grundläggande konfiguration och standardkonfiguration stöder
egna virtuella nätverk; standardkonfiguration lagrar dessutom agentdata som stöds i dina resurser.

> **Rekommendation från Microsoft:** använd *separata* Foundry-konton/projekt för standardkonfiguration respektive
> grundläggande konfiguration. Befintliga agentdefinitioner, filer, konversationer och vektorlager **migreras
> inte** när du byter lagring. Experimentera inte på ditt fungerande projekt från lektion 4.

---

## 5. Så fungerar Capability Hosts

En **Capability Host** är en underresurs som du konfigurerar på **två nivåer**: Foundry- **kontot**
och Foundry- **projektet**. Den anger för Agent Service var agentdata ska lagras och bearbetas:
konversationshistorik, filuppladdningar och vektorlager.

Två regler är viktigast:

1. **Konto före projekt.** Du kan inte skapa en capability host för ett projekt om det inte
   redan finns en capability host på kontonivå.
2. **Ingen konfiguration ärvs.** Det är **projektets** capability host som Agent Service
   faktiskt läser för att avgöra vilka resurser för lagring/konversation/vektorer som ska användas. Anslutningar på kontonivå
   används *inte* automatiskt av ett projekt – projektets capability host måste
   referera till dem uttryckligen.

### Anslutningar som en standardkonfiguration behöver

Capability hosts refererar till **anslutningar** (skapade i ditt Foundry-konto/projekt) som pekar på
dina Azure-resurser:

| Egenskap för capability host | Lagrar | Din Azure-resurs |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agentdefinitioner och konversationshistorik | Azure Cosmos DB |
| `storageConnections` | Filuppladdningar / bloblagring | Azure Storage Account |
| `vectorStoreConnections` | Vektorinbäddningar för hämtning/sökning | Azure AI Search |
| `aiServicesConnections` *(valfritt)* | Dina egna modelldistributioner | Azure OpenAI |

Varje anslutning måste ha `authType`, `category`, `target` (tjänstens **slutpunkts-URL**, inte
resurs-ID:t), och `metadata.ResourceId` (det fullständiga Azure-resurs-ID:t) ifyllda, annars kan Agent Service
inte identifiera resursen vid körning.

### Konfigurera capability hosts (kontrollplanet)

För en ny testmiljö kan du använda Microsofts [Bicep-mall för standardkonfiguration](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Den etablerar eller ansluter lagringstjänsterna, konfigurerar anslutningarna och rolltilldelningarna
och skapar capability hosts i rätt ordning. Läs mallens parametrar **före**
distributionen: välj `gpt-5.1` modellversion och kapacitet som stöds i din region i stället för att
acceptera en standardmodell, och granska de valfria telemetriresurserna. Detta kan medföra kostnader
även om ingen anropar agenten. Använd [konfigurationen för privata nätverk](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
i stället för mallen för offentliga nätverk när det krävs.

Följande **Azure Resource Manager** begäranden illustrerar endast de två resurserna för kapabilitetsvärdar
de **inte** skapar de bakomliggande tjänsterna, behörigheterna eller anslutningarna. Börja med att
skapa **konto-** kapabilitetsvärden och invänta en lyckad provisionering:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Skapa sedan **projektets** kapabilitetsvärd som refererar till dina anslutningar:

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
> - **En kapabilitetsvärd per omfång.** En andra värd på samma omfång ger `409 Conflict`.
> - **Inga uppdateringar.** Om du vill ändra konfigurationen måste du **ta bort och återskapa** kapabilitetsvärden.
> - **Borttagning är destruktiv.** Om du tar bort en kapabilitetsvärd förlorar agenter åtkomsten till filerna,
>   konversationerna och vektorlagren som den pekade på.

### Kontrollera att det fungerar

När konfigurationen är klar kör du en testkonversation och bekräftar att:

- Konversationer visas i **din Azure Cosmos DB**.
- Överförda filer visas i **ditt Azure Storage-konto**.
- Vektordata visas i **ditt Azure AI Search-index**.

---

## 6. Minnes- och kontexthantering

”Sessionshantering” (en Hosted Agent-funktion) och ”var trådar lagras” (en Capability Host
omfattar) ger tillsammans din agent **minne**:

- En Foundry **konversation** innehåller ordnade chattobjekt. Alternativt kan Responses API
  kedja anrop via `previous_response_id`, som i rökningstesterna i lektion 4. Detta är inte
  detsamma som att lagra godtyckligt processtillstånd eller komma ihåg alla tidigare chattar.
- Med **grundläggande konfiguration**, ligger trådens/konversationstillstånd i Microsoft-hanterad lagring.
- Med **standardkonfiguration**, sparas samma tillstånd i **din Azure Cosmos DB** via
  `threadStorageConnections` — vilket ger dig beständig, sökbar och suverän konversationshistorik.

ChatKit-tråden i **lektion 4** är en separat post i backendens SQLite-databas. Dess
senaste objekt spelas upp igen vid nästa begäran. En Capability Host **flyttar** inte den
databasen, spårningarna, MCP-trafiken eller data från externa verktyg till Cosmos DB. Ta hänsyn till dessa kopior
separat när du utformar policyer för lagringstid, åtkomst och borttagning.

**Långtidsminne (förhandsversion).** En konversation kommer ihåg en chatt. Om du vill komma ihåg fakta om en användare
mellan separata konversationer använder du ett Foundry-minneslager, som behandlas i
[lektion 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Checklista för styrning och säkerhet

Använd den här checklistan när du tar en värdbaserad agent från prototyp till produktion:

- [ ] **Dokumentera agenttypen och valet av körmiljö;** lägg inte förhandsversioner av körmiljöer, till exempel
      Microsoft Copilot-harnessen **(förhandsversion)** i Foundry, i produktion.
- [ ] **Välj grundläggande eller standardkonfiguration** utifrån frågorna i §4 och dokumentera beslutet.
- [ ] **Datasuveränitet:** om det krävs konfigurerar du Capability Hosts så att konversationshistoriken
      (i Cosmos DB), filerna i (Storage)och vektorerna i (AI Search) stannar i din prenumerations/region.
- [ ] **Privat nätverk:** välj en konfiguration med eget virtuellt nätverk som stöds för grundläggande eller
      standardkonfiguration, och granska utgående beroenden i stället för att anta att all verktygstrafik stannar
      i ditt nätverk.
- [ ] **RBAC:** bevilja minsta möjliga behörighet. För att skapa kapabilitetsvärdar krävs **Contributor** för
      Foundry-kontot; för att tilldela åtkomst till dina Azure-resurser krävs **User Access Administrator**
      eller **Owner**.
- [ ] **Styrning av Hosted MCP-verktyg:** granska alla MCP-servrar som agenten kan anropa och ange ett
      **godkännandeläge** (se §8). Exponera aldrig ett ogranskat externt verktyg för en produktionsagent.
- [ ] **Observerbarhet:** bekräfta att spårning/och telemetri är aktiverade (i lektion 3) så att du kan granska verktygsanrop.
- [ ] **Kostnad:** BYO-resurser (Cosmos DB, AI Search, Storage) faktureras till *din* prenumeration —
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

Model Context Protocol **är en öppen standard (MCP)** som gör det möjligt för en agent att identifiera och anropa
externa verktyg via ett enhetligt gränssnitt. **Hosted MCP-verktyg** gör det möjligt för Foundry att anropa en MCP-server å
agentens vägnar. Två styrningsmekanismer är viktiga i produktion:

- **`approval_mode`** — styr om en mänsklig/användare måste godkänna varje verktygsanrop.
  - `never_require` är praktiskt för en betrodd skrivskyddad server som Microsoft Learn.
  - För servrar som kan **skriva** eller nå känsliga system bör du kräva godkännande så att ett anrop
    granskas innan det körs. Detta är ditt **godkännandearbetsflöde**.
- **Tillåtelselista för servrar** — anslut endast MCP-servrar som du har granskat och litar på. Behandla en MCP-
  URL som alla andra produktionsberoenden.

> **Designövning:** ändra principen på papper `always_require`. Var skulle du visa
> verktygets namn och argument, autentisera granskaren och skicka godkännandet eller avslaget
> tillbaka till agenten? Den textbaserade ChatKit-adaptern i lektion 4 **implementerar** inte den rundgången;
> att bara ändra flaggan skapar inte ett bekräftelsegränssnitt.

---

## Vad som har validerats

Kontrollerat den 10 december 2026 med `azd` 1.40.2 och `azure.ai.agents` 1.3.1 mot ett tillfälligt
Microsoft Foundry-projekt med agenten från lektion 4.

- **Kördes live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` och `delete --force`.
- **Kördes live via SDK:t, inte CLI:t:** för att skapa, lista och visa en session. Fördröjningar vid inloggning på
  testdatorn gjorde att motsvarande `azd ai agent sessions create`, `list` och `show` anrop misslyckades sporadiskt, så
  de exakta kommandona i [Drift av en distribuerad värdbaserad agent](#operate-a-deployed-hosted-agent) har inte
  verifierats live för dessa tre underkommandon (de finns dock i CLI-hjälpen).
- **Kördes inte:** en standardkonfiguration med Capability Hosts (avsnitt 3–5), egen lagring och
  checklistan för styrning. Se dessa avsnitt som vägledning för utformningen och kontrollera varje kommando mot den länkade
  Learn-sidan innan du kör det i din miljö.

---

## Praktiska övningar

1. **Klassificera ett scenario.** Avgör för vart och ett av följande om det passar med *grundläggande* eller *standard* konfiguration och motivera valet:
   (a) en hackathon-demo, (b) en introduktionsassistent för hälso- och sjukvården som hanterar personligt identifierbar information, (c) en intern
   FAQ-bot, (d) en bankagent som måste hålla alla data inom regionen.
2. **Kartlägg lagringen.** Lista för agenten från lektion 4 vilken egenskap hos kapabilitetsvärden som skulle lagra
   dess (a) chatthistorik, (b) överförda personalfiler, (c) vektorembeddingar.
3. **Utforma ett godkännandearbetsflöde.** Lägg till ett hypotetiskt MCP-verktyg för att ”skapa Jira-ärende” i agenten.
   Vad `approval_mode` skulle du använda och varför?
4. **Kostnadsavvägning.** Skriv två eller tre meningar om kostnadskonsekvenserna av att gå från grundläggande
   till standardkonfiguration för en agent med hög trafik.
5. **Klassificera ett scenario: promptagent, promptagent + Copilot-harness eller värdbaserad agent.**
   Välj för (a) en FAQ som använder sökverktyg som stöds, (b) ett experiment som endast finns i förhandsversion och som undersöker
   filer med färdigheter och skalkommandon, och (c) ett produktionsarbetsflöde för introduktion med anpassad
   mellanprogramvara, godkännanden och överlämningar till specialister. Förklara vem som ansvarar för orkestreringen och varför
   Microsoft Copilot-harnessen **(i förhandsversion)** i Foundry inte är ett produktionsalternativ.

---

## Resurser

- [Bicep-mall och förutsättningar för standardkonfiguration](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardkonfiguration av agent (inbyggd beredskap för företag)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Använd egna resurser](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Konfigurera agentmiljön (grundläggande eller standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Konfigurera privat nätverk för Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Lägg till en anslutning till projektet](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harnessen med promptagenter (förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tillkännagivande om Microsoft Copilot-harnessen och motståndskraft hos värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter och agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Motståndskraft för långvariga värdbaserade agenter](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Nätverksalternativ för Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Värdbaserad agent i ett eget AKS-kluster (förhandsversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — se [lektion 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesser i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Uppgradera till Microsoft Copilot-harnessen i Copilot Studio (förhandsversion)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Rensa upp:** Om du har etablerat ett särskilt labb granskar du dess resurser och tar bort labbets
resursgrupp när du är klar. Om du bara tar bort agenten stoppas inte faktureringen för dess BYO-
sök-, databas-, lagrings- eller övervakningsresurser. Ta inte bort delade resurser.

**Föregående:** [Lektion 4 — Agentdistribution](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Nästa:** [Lektion 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->