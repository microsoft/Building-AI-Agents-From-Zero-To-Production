# Lektion 5: Produktionshostede agenter — lager, hukommelse og styring

I [Lektion 4](../lesson-4-agentdeployment/README.md) udrullede du Developer Onboarding
Agent som en **Microsoft Foundry Hosted Agent** og satte en ChatKit-frontend foran den. Den
lektion besvarede *"hvordan sender jeg en agent i drift?"*. Denne lektion besvarer de næste spørgsmål
i en virksomhed: **Hvor gemmes min agents data? Hvem kontrollerer dem? Hvordan opfylder jeg krav til overholdelse af regler,
netværk og styring?**

Den vigtigste pointe i denne lektion er forskellen mellem en **Hosted Agent** og en
**Capability Host** — to begreber, der er nemme at forveksle, men løser helt forskellige
problemer.

## Læringsmål

Når du er færdig med denne lektion, kan du:

- Forklare, hvad en **Hosted Agent** giver dig (Microsoft-administreret eksekvering) og hvad den **ikke**.
- Vælge, hvem der ejer orkestreringen: en promptagent, Microsoft Copilot-harnessen **(forhåndsversion)** i
  Foundry eller din kode til den hostede agent.
- Forklare, hvad en **Capability Host** er, og præcis hvornår du har brug for en.
- Vælge mellem **grundlæggende agentopsætning** (Microsoft-administreret lagring) og **standardagentopsætning**
  (med dine egne Azure-ressourcer).
- Forstå, hvordan **samtalehistorik, filoverførsler og vektorlager** lagres, og hvordan du
  omdirigerer dem til din egen Azure Cosmos DB, Azure Storage og Azure AI Search.
- Anvende styringskontroller: datasuverænitet, privat netværk og **godkendelse af Hosted MCP-værktøjer**.

---

## Forudsætninger

1. Gennemført [Lektion 4](../lesson-4-agentdeployment/README.md) — du har udrullet en hostet agent.
2. Et **Microsoft Foundry** -projekt og en Azure-konto med tilladelse til at oprette ressourcer
   (Cosmos DB, Storage, Azure AI Search) og tildele roller i abonnementets/ressourcegruppe.
3. **Azure CLI** godkendt: `az login` (og `az account set --subscription <id>` hvis du har
   mere end ét abonnement).
4. Hvis du følger den valgfrie klargøringsprocedure, **Azure CLI med Bicep** og kvote for
   den valgte model, SKU og region. Det er ikke nødvendigt at installere Python-pakker til denne lektion.

> Denne lektion er hovedsageligt konceptuel og fokuserer på kontrolplanet. Du kan læse den fra ende til anden uden
> at klargøre noget og derefter bruge de praktiske øvelser, når du er klar til at konfigurere en
> standardopsætning.

---

## 1. Hostede agenter: hvad Foundry administrerer for dig

En **Hosted Agent** er en agent, hvis *eksekveringsmiljø* administreres fuldt ud af Microsoft
Foundry Agent Service. Når du udruller en hostet agent (som du gjorde i lektion 4), leverer Foundry:

- **Beregningsressourcer** — kørselsmiljøet, der afvikler din agentkode og dine værktøjer.
- **Dimensionering af beregningsressourcer** — Foundry administrerer tildelingen af sandkasser; anmodningerne fra lektion 4 `azure.yaml` anmoder om
  CPU og hukommelse til hver sandkasse.
- **Identitet** — en administreret identitet til agenten, så den kan godkende sig til Azure uden hemmeligheder.
- **Observerbarhed** — sporing og telemetri (se afsnittet om observerbarhed i lektion 3).
- **Sessionsadministration** — platformen administrerer hostede sessioner. Kaldere skal stadig identificere
  samtalen, kæde svar sammen eller sende den historik, der er nødvendig til næste tur.

> **Vigtigt:** Du **behøver ikke** at konfigurere en Capability Host blot for at *køre* en Hosted
> Agent. En hostet agent fungerer direkte på Microsoft-administreret infrastruktur.

> **Hostingmulighed (forhåndsversion).** Som standard driver Foundry også beregningsressourcerne. Hvis din
> organisation skal køre agentarbejdsbelastninger inden for sin egen Kubernetes-grænse, kan Foundry hoste
> den samme containeragent på en **AKS-klynge, du ejer**. Det betyder, at du overtager driften af klyngen
> og medfører forskelle i funktionalitet. Se [Lektion 8](../lesson-8-hosted-agents-on-aks/README.md).

### Drift af en udrullet hostet agent

Fra den **initialiserede udrulningsmappe** i lektion 4 kan du undersøge versionen og dens kaldbare
slutpunkt. `show` viser, om versionen er aktiv; `endpoint show` viser, hvordan klienter kan
oprette forbindelse til den. Ingen af kommandoerne sender en modelanmodning.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Brug den `agent_session_id` returneret af `create` til `SESSION_ID` nedenfor (Bash). Denne session er en
VM-isoleret sandkasse, **ikke** en transskription. Normalt opretter den første kørsel en for dig;
opret en eksplicit, når du skal klargøre en fil før den første anmodning.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` frigiver kørende beregningsressourcer og bevarer en almindelig sessions filer; `delete` fjerner
sessionen og dens filer permanent. Ingen af dem kan erstatte sletning af en Responses-samtale.
Foundry skalerer **pr. session**, ikke pr. replika: CPU- og RAM-tildelingen fra lektion 4 faktureres
for hver aktiv sandkasse, også i inaktiv tid indtil suspension. Tjek [den regionale tilgængelighed for hostede agenter
og priser](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
før du vælger en udrulningsregion. Denne øvelse kræver ingen forhåndsversionsindstillinger.
Se [Lektion 10: rutiner](../lesson-10-routines/README.md) (forhåndsversion).
Se
[Lektion 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted Agent, promptagent eller Copilot-harness?

I [Lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)valgte du en agenttype
før du valgte udrulningsdetaljer. En **Hosted Agent** handler om *hvor din agent kører*, men
valget af type og kørselsmiljø fastlægger også **hvem der ejer orkestreringen**. Foundry-hosting
betyder ikke, at Foundry definerer kontrolflowet i din kode.

| Valg i Foundry | Hvem ejer orkestreringen? | Det, du vedligeholder | Vælg dette, når |
|---|---|---|---|
| **Promptagent** | Foundry koordinerer den konfigurerede model og de understøttede værktøjer | En versionsstyret definition: model, instruktioner og værktøjer | Konfigurationen dækker opgaven |
| **Promptagent med Microsoft Copilot-harness (forhåndsversion)** | Microsoft driver den administrerede løkke, værktøjer, færdigheder, sandkassearbejdsområde og indbyggede delegering til underagenter | Promptagentens definition og de gennemgåede værktøjer og færdigheder | Du har brug for arbejde med værktøjer, færdigheder, filer eller kommandoer i flere trin uden at drive kørselsmiljøet |
| **Hosted Agent** | Du ejer frameworket og applikationens kontrolflow; Foundry administrerer hostingen | Kode, container, afhængigheder, middleware og håndtering af genoprettelse | Du har brug for brugerdefineret tilstand, forgrening, menneskelige godkendelser, overdragelser eller orkestrering af flere agenter |

Harnessen er et **valg af kørselsmiljø til en promptagent**, ikke en anden agenttype. Promptagenter
med eller uden harnessen kaldes via Responses API. Vælg en hostet agent, hvis
du har brug for at ændre frameworket, afhængighederne eller procesmodellen i stedet for at konfigurere den
administrerede løkke. Robusthed ved langvarig kørsel for hostede agenter blev generelt tilgængelig den
**28. oktober 2026**; din applikation har stadig brug for kontrolpunkter og beskyttelse mod dublerede handlinger.
Den aktiveres ikke blot ved at bevare en samtale.

> **Vigtigt:** Microsoft Copilot-harnessen i Foundry er en **(forhåndsversion)**. Vælg den kun ved
> oprettelse af agenten; det understøttes ikke at skifte en eksisterende agent. Brug af egen model er ikke
> understøttet, og Microsoft anbefaler ikke dette kørselsmiljø i forhåndsversion til produktionsarbejdsbelastninger.

Hold databeslutningen adskilt. **Capability Hosts** bestemmer stadig, hvor understøttede Agent Service-data
placeres, uanset hvilken agenttype du vælger; de vælger ikke orkestreringsmotoren.
Harnesens samtalearbejdsområde erstatter ikke holdbar lagring af output, og en
Capability Host er ikke en kontakt til at omdirigere alle sandkassefiler eller data fra eksterne værktøjer.
Gennemgå hver tilsluttet tjenestes lager- og godkendelsesgrænse.

Copilot Studio tilbyder også Microsoft Copilot-harnessen sammen med sin standardharness.
Dens redigering på naturligt sprog **(forhåndsversion)**, færdigheder, hooks, indbygget Code Interpreter og hukommelse
**(forhåndsversion)** har deres egne supportvilkår og forbrugsbaserede fakturering i Copilot Credits.
Studios opgradering **(forhåndsversion)** opretter en ny harness-agent fra en standardagent i stedet for
at skifte den eksisterende agent på stedet.
Overfør ikke Foundrys begrænsninger for forhåndsversioner eller faktureringsantagelser til en anden platform.

---

## 3. Hostede agenter kontra Capability Hosts

**Hostede agenter og Capability Hosts løser forskellige problemer.**

**Hostede agenter** leverer det Microsoft-administrerede eksekveringsmiljø, herunder beregningsressourcer, skalering,
identitet, observerbarhed og sessionsadministration. Du **behøver ikke** Capability Hosts blot for at køre
en Hosted Agent.

**Capability Hosts** er kun nødvendige, når du vil have Agent Service til at bruge **kundeejede
ressourcer** i stedet for Microsoft-administreret lagring. Hvis du er tilfreds med standardindstillingerne for
Microsoft-administreret lagring, vektorsøgning og samtalelagring, **kræves der ingen konfiguration af
Capability Host.**

Hvis din organisation kræver **datasuverænitet, overholdelse af regler eller lagring i dine egne
Azure Cosmos DB-, Azure Storage Account- og Azure AI Search-ressourcer**, skal
du konfigurere Capability Hosts, så Agent Service opretter forbindelse til disse ressourcer.
Vælg netværk separat: privat netværk understøttes med både grundlæggende og standardopsætning,
med forbehold for [netværkskravene](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Kort sagt:

> En **Hosted Agent** handler om *hvor din agent kører*. En **Capability Host** handler om *hvor din
> agents data gemmes*.

| Område | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Beregningsressourcer / skalering / identitet | ✅ Leveres | — |
| Observerbarhed / sporing | ✅ Leveres | — |
| Samtale- og trådsessionsadministration | ✅ Leveres | Omdirigerer *hvor det gemmes* |
| Hvor samtalehistorik gemmes | Microsoft-administreret som standard | Din Azure Cosmos DB |
| Hvor overførte filer gemmes | Microsoft-administreret som standard | Din Azure Storage Account |
| Hvor vektorembeddings gemmes | Microsoft-administreret som standard | Din Azure AI Search |
| Nødvendig for at køre en agent? | Kun hvis du vælger agenttypen Hosted Agent | ❌ Nej — valgfrit |
| Nødvendig for datasuverænitet / Egen lagring? | ❌ Ikke tilstrækkeligt alene | ✅ Ja |

---

## 4. Grundlæggende kontra standard agentopsætning

Foundry beskriver de to datakonfigurationer som **grundlæggende** og **standard** agentopsætning.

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

### Hvornår du bør holde dig til grundlæggende opsætning (ingen Capability Host)

- Udvikling, prototyper og test.
- Interne værktøjer, hvor Microsoft-administreret lagring opfylder din politik for datahåndtering.
- Du ønsker den hurtigste vej til en fungerende agent med mindst mulig infrastruktur.

### Hvornår du har brug for standardopsætning (Capability Hosts)

- **Datasuverænitet** — understøttede Agent Service-data skal forblive i dit Azure-abonnement og din/region.
- **Sikkerhedskontrol** — du skal bruge dine egne lagerkonti, databaser og søgetjenester.
- **Overholdelse af regler** — du har lovmæssige eller organisatoriske krav til, hvor data gemmes.

Privat netværk kræver ikke i sig selv standardopsætning. Både grundlæggende og standardopsætning understøtter
dine egne virtuelle netværk; standardopsætning placerer desuden understøttede agentdata i dine ressourcer.

> **Microsofts anbefaling:** brug *separate* Foundry-konti/og projekter til henholdsvis standard- og
> grundlæggende opsætning. Eksisterende agentdefinitioner, filer, samtaler og vektorlager **bliver ikke
> overført** når du skifter lager. Eksperimentér ikke i dit fungerende projekt fra lektion 4.

---

## 5. Sådan fungerer Capability Hosts

En **Capability Host** er en underressource, du konfigurerer på **to niveauer**: Foundry- **kontoen**
og Foundry- **projektet**. Den fortæller Agent Service, hvor agentdata skal lagres og behandles:
samtalehistorik, filoverførsler og vektorlager.

To regler er særligt vigtige:

1. **Konto før projekt.** Du kan ikke oprette en Capability Host på projektniveau, medmindre der allerede findes en
   Capability Host på kontoniveau.
2. **Konfiguration nedarves ikke.** Det er **projektets** Capability Host, som Agent Service
   rent faktisk læser for at afgøre, hvilke lager-,/samtale- og/vektorressourcer der skal bruges. Forbindelser på kontoniveau
   bliver *ikke* automatisk brugt af et projekt — projektets Capability Host skal
   referere eksplicit til dem.

### Forbindelser, der kræves til standardopsætning

Capability Hosts refererer til **forbindelser** (oprettet i dit Foundry-konto-/projekt) som peger på
dine Azure-ressourcer:

| Egenskab for Capability Host | Gemmer | Din Azure-ressource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agentdefinitioner og samtalehistorik | Azure Cosmos DB |
| `storageConnections` | Filoverførsler / bloblager | Azure Storage Account |
| `vectorStoreConnections` | Vektorembeddings til hentning/søgning | Azure AI Search |
| `aiServicesConnections` *(valgfrit)* | Dine egne modelinstallationer | Azure OpenAI |

Hver forbindelse skal have `authType`, `category`, `target` (tjenestens **slutpunkts-URL**, ikke
ressource-id'et), og `metadata.ResourceId` (det fulde Azure-ressource-id) udfyldt, ellers kan Agent Service
ikke finde ressourcen under kørsel.

### Konfiguration af Capability Hosts (kontrolplan)

Brug Microsofts [Bicep-skabelon til standardopsætning](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
til et nyt testmiljø. Den klargør eller forbinder lagertjenesterne, konfigurerer forbindelserne og rolletildelingerne
og opretter Capability Hosts i den krævede rækkefølge. Læs skabelonens parametre **før**
udrulning: vælg den understøttede `gpt-5.1` modelversion og kapacitet til din region i stedet for
at acceptere en standardmodel, og gennemgå de valgfrie telemetriressourcer. Det kan medføre omkostninger,
selv hvis ingen kalder agenten. Brug [opsætningen til private netværk](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
i stedet for skabelonen til offentlige netværk, når det er nødvendigt.

Følgende **Azure Resource Manager** anmodninger illustrerer blot de to capability host
ressourcer; de **ikke** opretter de underliggende tjenester, tilladelser eller forbindelser. Opret først
opret **kontoens** capability host, og vent på, at klargøringen lykkes:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Opret derefter **projektets** capability host, der refererer til dine forbindelser:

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

> **Begrænsninger, du skal huske:**
> - **Én capability host pr. scope.** En anden på samme scope returnerer `409 Conflict`.
> - **Ingen opdateringer.** Hvis du vil ændre konfigurationen, skal du **slette og oprette igen** capability hosten.
> - **Sletning er destruktiv.** Hvis du sletter en capability host, mister agenter adgang til de filer,
>   samtaler og vektorlager, den pegede på.

### Kontrollér, at det virker

Når konfigurationen er fuldført, skal du køre en testsamtale og bekræfte, at:

- Samtaler vises i **din Azure Cosmos DB**.
- Overførte filer vises i **din Azure Storage-konto**.
- Vektordata vises i **dit Azure AI Search-indeks**.

---

## 6. Hukommelse og konteksthåndtering

"Sessionshåndtering" (en Hosted Agent-funktion) og "hvor tråde gemmes" (en Capability Host
kombineres og giver din agent) en **hukommelse**:

- En Foundry **samtale** indeholder ordnede chatelementer. Alternativt kan Responses API
  kæde kald sammen via `previous_response_id`, som i smoke-testene i lektion 4. Dette er ikke det
  samme som at gemme vilkårlig processtatus eller huske alle tidligere chats.
- Med **grundlæggende konfiguration**, ligger trådens/samtalestatus i Microsoft-administreret lager.
- Med **standardkonfiguration**, gemmes den samme status **i din Azure Cosmos DB** via
  `threadStorageConnections` — hvilket giver dig en holdbar, søgbar samtalehistorik under din egen kontrol.

Lektion 4's **ChatKit-tråd** er en separat post i backendens SQLite-database. Dens
seneste elementer afspilles igen ved næste anmodning. En Capability Host **flytter** ikke
den database, sporingsdata, MCP-trafik eller data fra eksterne værktøjer til Cosmos DB. Tag højde for disse kopier
separat, når du udformer politikker for opbevaring, adgang og sletning.

**Langtidshukommelse (forhåndsvisning).** En samtale husker én chat. Hvis du vil huske brugeroplysninger
på tværs af separate samtaler, skal du bruge et Foundry-hukommelseslager, som gennemgås i
[Lektion 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Tjekliste for styring og sikkerhed

Brug denne tjekliste, når du gør en hosted agent klar til produktion efter prototypestadiet:

- [ ] **Dokumentér agenttypen og valget af runtime;** sæt ikke preview-runtimes som
      Microsoft Copilot-harnessen **(preview)** i Foundry i produktion.
- [ ] **Vælg grundlæggende eller standardkonfiguration** ved hjælp af spørgsmålene i §4 — og dokumentér beslutningen.
- [ ] **Datasuverænitet:** hvis det er påkrævet, skal du konfigurere Capability Hosts, så samtalehistorik
      (i Cosmos DB), filer (i Storage)og vektorer (i AI Search) forbliver i dit abonnement/og din region.
- [ ] **Privat netværk:** vælg en understøttet BYO-konfiguration af virtuelt netværk til grundlæggende eller
      standardkonfiguration, og gennemgå udgående afhængigheder i stedet for at antage, at al værktøjstrafik forbliver
      på dit netværk.
- [ ] **RBAC:** tildel mindst mulige rettigheder. Oprettelse af capability hosts kræver **Contributor** på
      Foundry-kontoen; tildeling af adgang til dine Azure-ressourcer kræver **User Access Administrator**
      eller **Owner**.
- [ ] **Styring af Hosted MCP-værktøjer:** gennemgå alle MCP-servere, som din agent kan kalde, og indstil en
      **godkendelsestilstand** (se §8). Eksponér aldrig et eksternt værktøj, der ikke er gennemgået, for en agent i produktion.
- [ ] **Observerbarhed:** bekræft, at sporing/og telemetri er aktiveret (Lektion 3) så du kan kontrollere værktøjskald.
- [ ] **Omkostninger:** BYO-ressourcer (Cosmos DB, AI Search, Storage) faktureres på *dit* abonnement —
      dimensionér og overvåg dem. Med grundlæggende konfiguration indgår lageret i den administrerede tjeneste.

---

## 8. Hosted MCP-værktøjer og godkendelsesarbejdsgange

Developer Onboarding Agent i lektion 4 bruger allerede et **Hosted MCP-værktøj** —
[Microsoft Learn MCP-serveren](https://learn.microsoft.com/en-us/training/support/mcp) — tilføjet med:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model **Context Protocol (MCP)** er en åben standard, der gør det muligt for en agent at finde og kalde
eksterne værktøjer via en ensartet grænseflade. **Hosted MCP-værktøjer** lader Foundry kalde en MCP-server på
agentens vegne. To styringsgreb er vigtige i produktion:

- **`approval_mode`** — bestemmer, om en menneskelig/kalder skal godkende hvert værktøjskald.
  - `never_require` er praktisk for en betroet, skrivebeskyttet server som Microsoft Learn.
  - For servere, der kan **skrive** eller få adgang til følsomme systemer, skal der kræves godkendelse, så et kald
    gennemgås, før det udføres. Dette er din **godkendelsesarbejdsgang**.
- **Tilladelsesliste for servere** — opret kun forbindelse til MCP-servere, du har gennemgået og har tillid til. Behandl en MCP
  URL som enhver anden produktionsafhængighed.

> **Designøvelse:** ændr politikken på papiret til `always_require`. Hvor ville du vise
> værktøjets navn og argumenter, godkende den person, der gennemgår anmodningen, og sende vedkommendes godkendelse eller afvisning
> tilbage til agenten? Den tekstbaserede ChatKit-adapter i lektion 4 **implementerer** ikke denne tur-retur-proces;
> en ændring af flaget alene opretter ikke en bekræftelsesgrænseflade.

---

## Hvad er valideret

Kontrolleret den 10. december 2026 med `azd` 1.40.2 og `azure.ai.agents` 1.3.1 mod et midlertidigt
Microsoft Foundry-projekt med agenten fra lektion 4.

- **Kørsel mod live-miljø:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` og `delete --force`.
- **Kør mod live-miljø via SDK'et, ikke CLI'en:** for at oprette, opliste og vise en session. Forsinkelser ved login på
  testmaskinen medførte, at de tilsvarende `azd ai agent sessions create`, `list` og `show` kald fejlede med mellemrum, så
  de præcise kommandoer i [Drift af en implementeret hosted agent](#operate-a-deployed-hosted-agent) er ikke
  verificeret mod live-miljø for disse tre underkommandoer (de findes dog i CLI-hjælpen).
- **Ikke kørt:** en standardkonfiguration med Capability Hosts (afsnit 3 til 5), brug af egen lagerinfrastruktur og
  tjeklisten for styring. Betragt disse afsnit som designvejledning, og kontrollér hver kommando på den tilknyttede
  Learn-side, før du kører den i dit miljø.

---

## Praktiske øvelser

1. **Klassificér et scenarie.** Afgør for hvert af følgende, om det er en *grundlæggende* eller *standard* konfiguration, og begrund dit valg:
   (a) en hackathondemo, (b) en sundhedsassistent til onboarding, der håndterer personhenførbare oplysninger, (c) en intern
   FAQ-bot, (d) en bankagent, der skal holde alle data i regionen.
2. **Kortlæg lageret.** Angiv for agenten fra lektion 4, hvilken egenskab for capability hosten der skal gemme
   dens (a) chathistorik, (b) overførte medarbejderfiler, (c) vektorindlejringer.
3. **Udform en godkendelsesarbejdsgang.** Føj et hypotetisk MCP-værktøj til agenten, der kan "oprette Jira-sager".
   Hvad `approval_mode` ville du bruge, og hvorfor?
4. **Afvejning af omkostninger.** Skriv to eller tre sætninger om omkostningskonsekvenserne ved at gå fra grundlæggende
   til standardkonfiguration for en agent med meget trafik.
5. **Klassificér et scenarie: prompt-agent, prompt-agent + Copilot-harness eller hosted agent.**
   Vælg til (a) en FAQ, der bruger understøttede søgeværktøjer, (b) et eksperiment, der kun er tilgængeligt som preview, og som undersøger
   filer med skills og shell-kommandoer, og (c) et workflow til onboarding i produktion med brugerdefineret
   middleware, godkendelser og overdragelser til specialister. Forklar, hvem der står for orkestreringen, og hvorfor
   Microsoft Copilot-harnessen **(preview)** i Foundry ikke er et valg til produktion.

---

## Ressourcer

- [Bicep-skabelon til standardkonfiguration og forudsætninger](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardkonfiguration af agent (indbygget klargøring til virksomheder)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Brug dine egne ressourcer](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Konfigurer dit agentmiljø (grundlæggende kontra standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Konfigurer privat netværk for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Føj en forbindelse til dit projekt](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harnessen med prompt-agenter (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harnessen og robusthed for hosted agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med brugerdefineret engine til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Robusthed for hosted agents, der kører i lang tid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Netværksmuligheder for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent i din egen AKS-klynge (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — se [Lektion 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Opgrader til Microsoft Copilot-harnessen i Copilot Studio (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Oprydning:** Hvis du har klargjort et dedikeret labmiljø, skal du gennemgå dets ressourcer og fjerne labmiljøets
ressourcegruppe, når du er færdig. Sletning af kun agenten standser ikke faktureringen af dens BYO
søge-, database-, lager- eller overvågningsressourcer. Slet ikke delte ressourcer.

**Forrige:** [Lektion 4 — Implementering af agent](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Næste:** [Lektion 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->