# Lektion 5: Produktionshostede agenter — lagring, hukommelse og styring

I [Lektion 4](../lesson-4-agentdeployment/README.md) udrullede du Developer Onboarding
Agent som en **Microsoft Foundry-hostet agent** og satte en ChatKit-frontend foran den. Den
lektion besvarede *"hvordan udruller jeg en agent?"*. Denne lektion besvarer de spørgsmål, der følger
i en virksomhed: **Hvor lagres min agents data? Hvem har kontrollen? Hvordan opfylder jeg krav til compliance,
netværk og styring?**

Den vigtigste pointe i denne lektion er forskellen mellem en **hostet agent** og en
**Capability Host** — to begreber, der er lette at forveksle, men som løser helt forskellige
problemer.

## Læringsmål

Når du er færdig med denne lektion, kan du:

- Forklare, hvad en **hostet agent** giver dig (Microsoft-administreret afvikling) og hvad den **ikke**.
- Vælge, hvem der ejer orkestreringen: en promptagent, Microsoft Copilot-harnessen **((forhåndsvisning))** i
  Foundry eller din kode til den hostede agent.
- Forklare, hvad en **Capability Host** er, og præcis hvornår du har brug for en.
- Vælge mellem **grundlæggende agentkonfiguration** (Microsoft-administreret lagring) og **standardagentkonfiguration**
  (dine egne Azure-ressourcer).
- Forstå, hvordan **samtalehistorik, filoverførsler og vektorlagre** gemmes, og hvordan
  du omdirigerer dem til din egen Azure Cosmos DB, Azure Storage og Azure AI Search.
- Anvende styringskontroller: datasuverænitet, privat netværk og **godkendelse af Hosted MCP-værktøjer**.

---

## Forudsætninger

1. Gennemført [Lektion 4](../lesson-4-agentdeployment/README.md) — du har udrullet en hostet agent.
2. Et **Microsoft Foundry** projekt og en Azure-konto med tilladelse til at oprette ressourcer
   (Cosmos DB, Storage, Azure AI Search) og tildele roller i abonnements-/ressourcegruppen.
3. **Azure CLI** godkendt: `az login` (og `az account set --subscription <id>` hvis du har
   mere end ét abonnement).
4. Hvis du følger den valgfrie klargøringsprocedure, **Azure CLI med Bicep** og kvote til
   den valgte model, SKU og region. Det er ikke nødvendigt at installere Python-pakker til denne lektion.

> Denne lektion er for det meste konceptuel og fokuserer på kontrolplanet. Du kan læse den fra start til slut uden
> at klargøre noget og derefter bruge de praktiske øvelser, når du er klar til at konfigurere en
> standardkonfiguration.

---

## 1. Hostede agenter: hvad Foundry administrerer for dig

En **hostet agent** er en agent, hvis *afviklingsmiljø* administreres fuldt ud af Microsoft
Foundry Agent Service. Når du udruller en hostet agent (som du gjorde i Lektion 4), leverer Foundry:

- **Beregningsressourcer** — kørselsmiljøet, der afvikler din agents kode og værktøjer.
- **Størrelse på beregningsressourcer** — Foundry administrerer tildelingen af sandkasser; Lektion 4's `azure.yaml` indstillinger
  for CPU og hukommelse for hver sandkasse.
- **Identitet** — en administreret identitet til agenten, så den godkender sig over for Azure uden hemmeligheder.
- **Observerbarhed** — sporing og telemetri (se afsnittet om observerbarhed i Lektion 3).
- **Sessionsadministration** — platformen administrerer hostede sessioner. Kaldere skal stadig identificere
  samtalen, kæde svar sammen eller sende den historik, der er nødvendig til næste tur.

> **Vigtig pointe:** Du **behøver ikke** at konfigurere en Capability Host blot for at *køre* en hostet
> agent. En hostet agent fungerer direkte på Microsoft-administreret infrastruktur.

> **Hostingmulighed (forhåndsvisning).** Som standard står Foundry også for driften af beregningsressourcerne. Hvis din
> organisation skal køre agentarbejdsbelastninger inden for sin egen Kubernetes-grænse, kan Foundry hoste
> den samme containeragent på en **AKS-klynge, du ejer**. Det betyder, at du overtager driften af klyngen
> og medfører forskelle i funktionalitet. Se [Lektion 8](../lesson-8-hosted-agents-on-aks/README.md).

<a id="operate-a-deployed-hosted-agent"></a>

### Drift af en udrullet hostet agent

Fra **den initialiserede udrulningsmappe** fra Lektion 4 kan du undersøge versionen og dens kaldbare
slutpunkt. `show` rapporterer, om versionen er aktiv; `endpoint show` rapporterer, hvordan klienter kan
nå den. Ingen af kommandoerne sender en modelanmodning.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Brug den `agent_session_id` returnerede af `create` til `SESSION_ID` nedenfor (Bash). Denne session er en
VM-isoleret sandkasse, **ikke** et transkript. Normalt oprettes en ved første kald;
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
sessionen og dens filer permanent. Ingen af delene kan erstatte sletning af en Responses-samtale.
Foundry skalerer **pr. session**, ikke pr. replika: Lektion 4's tildeling af CPU og RAM faktureres
for hver aktiv sandkasse, også i inaktive perioder indtil suspendering. Kontrollér [regional
tilgængelighed og priser for hostede agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
før du vælger udrulningsregion. Denne øvelse kræver ingen forhåndsvisningsfunktioner.
Se [Lektion 10: rutiner](../lesson-10-routines/README.md) (forhåndsvisning).
Se
[Lektion 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

<a id="2-hosted-agent-prompt-agent-or-copilot-harness"></a>

## 2. Hostet agent, promptagent eller Copilot-harness?

I [Lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)valgte du en agenttype
før du valgte udrulningsdetaljerne. En **hostet agent** handler om *hvor din agent kører*, men
valget af type og kørselsmiljø fastlægger også **hvem der ejer orkestreringen**. Foundry-hosting
betyder ikke, at Foundry bestemmer kontrolflowet i din kode.

| Valg i Foundry | Hvem ejer orkestreringen? | Hvad du vedligeholder | Vælg den, når |
|---|---|---|---|
| **Promptagent** | Foundry koordinerer den konfigurerede model og understøttede værktøjer | En versioneret definition: model, instruktioner og værktøjer | Konfigurationen dækker opgaven |
| **Promptagent med Microsoft Copilot-harness (forhåndsvisning)** | Microsoft driver den administrerede løkke, værktøjer, færdigheder, sandkassearbejdsområde og indbygget delegering til underagenter | Promptagentens definition samt gennemgåede værktøjer og færdigheder | Du har brug for arbejde med værktøjer, færdigheder, filer eller kommandoer i flere trin uden at drive kørselsmiljøet |
| **Hostet agent** | Du ejer frameworket og applikationens kontrolflow; Foundry administrerer hostingen | Kode, container, afhængigheder, middleware og gendannelsesadfærd | Du har brug for tilpasset tilstand, forgrening, menneskelige godkendelser, overdragelser eller orkestrering af flere agenter |

Harnessen er et **valg af kørselsmiljø til en promptagent**, ikke en anden agenttype. Promptagenter
med eller uden harnessen kaldes via Responses API. Vælg en hostet agent, hvis
du har brug for at ændre frameworket, afhængighederne eller procesmodellen i stedet for at konfigurere den
administrerede løkke. Modstandsdygtighed ved langvarige kørsler for hostede agenter blev generelt tilgængelig den
**28. oktober 2026**; din applikation har stadig brug for kontrolpunkter og beskyttelse mod dublerede handlinger.
Det aktiveres ikke blot ved at bevare en samtale.

> **Vigtig pointe:** Microsoft Copilot-harnessen i Foundry er en **(forhåndsvisning)**. Vælg den kun, når du
> opretter agenten; det understøttes ikke at skifte en eksisterende agent. Medbring din egen model
> understøttes ikke, og Microsoft anbefaler ikke dette kørselsmiljø i forhåndsvisning til produktionsarbejdsbelastninger.

Hold databeslutningen adskilt. **Capability Hosts** bestemmer stadig, hvor understøttede Agent Service-
data befinder sig, uanset hvilken agenttype du vælger; de vælger ikke orkestreringsmotoren.
Harnesens samtalearbejdsområde erstatter ikke holdbar lagring af output, og en
Capability Host er ikke en kontakt til at omdirigere alle sandkassefiler eller eksterne værktøjers data.
Gennemgå lagrings- og godkendelsesgrænsen for hver tilsluttet tjeneste.

Copilot Studio tilbyder også Microsoft Copilot-harnessen sammen med sin standardharness.
Dens redigering med naturligt sprog **(forhåndsvisning)**, færdigheder, hooks, indbygget Code Interpreter og hukommelse
**(forhåndsvisning)** har deres egne supportvilkår og forbrugsbaserede fakturering med Copilot Credits.
Studios opgradering **(forhåndsvisning)** opretter en ny harness-agent ud fra en standardagent i stedet for at
skifte den eksisterende agent på stedet.
Overfør ikke Foundrys begrænsninger eller faktureringsantagelser for forhåndsvisning til en anden platform.

---

## 3. Hostede agenter sammenlignet med Capability Hosts

**Hostede agenter og Capability Hosts løser forskellige problemer.**

**Hostede agenter** tilbyder det Microsoft-administrerede afviklingsmiljø, herunder beregningsressourcer, skalering,
identitet, observerbarhed og sessionsadministration. Du **behøver ikke** Capability Hosts blot for at køre
en hostet agent.

**Capability Hosts** er kun nødvendige, når du vil have Agent Service til at bruge **kunderessourcer
i stedet for Microsoft-administreret lagring. Hvis du er tilfreds med standardindstillingerne for** Microsoft-administreret lagring, vektorsøgning og lagring af samtaler,
så **er det ikke nødvendigt at konfigurere en Capability Host
konfiguration er ikke nødvendig.**

Hvis din organisation kræver **datasuverænitet, compliancekontroller eller lagring i dine egne
Azure Cosmos DB-, Azure Storage Account- og Azure AI Search-ressourcer**, skal
du konfigurere Capability Hosts, så Agent Service forbindes til disse ressourcer.
Vælg netværk separat: privat netværk understøttes med både grundlæggende og standardkonfiguration,
med forbehold for [netværkskravene](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Kort sagt:

> En **hostet agent** handler om *hvor din agent kører*. En **Capability Host** handler om *hvor din
> agents data lagres*.

| Område | Hostet agent | Capability Host |
|---------|--------------|-----------------|
| Beregningsressourcer / skalering / identitet | ✅ Leveres | — |
| Observerbarhed / sporing | ✅ Leveres | — |
| Samtale- og trådsessionsadministration | ✅ Leveres | Omdirigerer *hvor det lagres* |
| Hvor samtalehistorikken lagres | Microsoft-administreret som standard | Din Azure Cosmos DB |
| Hvor overførte filer lagres | Microsoft-administreret som standard | Din Azure Storage Account |
| Hvor vektorintegrationer lagres | Microsoft-administreret som standard | Din Azure AI Search |
| Påkrævet for at køre en agent? | Kun hvis du vælger agenttypen hostet agent | ❌ Nej — valgfrit |
| Påkrævet for datasuverænitet / Medbring egen lagring? | ❌ Ikke tilstrækkeligt alene | ✅ Ja |

---

## 4. Grundlæggende kontra standard agentkonfiguration

Foundry beskriver de to datakonfigurationer som **grundlæggende** og **standard** agentkonfiguration.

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

### Hvornår du bør vælge grundlæggende konfiguration (ingen Capability Host)

- Udvikling, prototyper og test.
- Interne værktøjer, hvor Microsoft-administreret lagring opfylder din politik for datahåndtering.
- Du ønsker den hurtigste vej til en fungerende agent med mindst mulig infrastruktur.

### Hvornår du har brug for standardkonfiguration (Capability Hosts)

- **Datasuverænitet** — understøttede Agent Service-data skal forblive i dit Azure-abonnement og dets/region.
- **Sikkerhedskontrol** — du skal bruge dine egne lagerkonti, databaser og søgetjenester.
- **Compliance** — du har lovmæssige eller organisatoriske krav til, hvor data lagres.

Privat netværk alene kræver ikke standardkonfiguration. Både grundlæggende og standardkonfiguration understøtter
dine egne virtuelle netværk; standardkonfiguration placerer desuden understøttede agentdata i dine ressourcer.

> **Microsofts anbefaling:** brug *separate* Foundry-konti/og projekter til henholdsvis standard- og
> grundlæggende konfiguration. Eksisterende agentdefinitioner, filer, samtaler og vektorlagre **migreres ikke
> ved** skift af lagring. Eksperimentér ikke med dit fungerende Lektion 4-projekt.

---

## 5. Sådan fungerer Capability Hosts

En **Capability Host** er en underressource, du konfigurerer på **to niveauer**: Foundry- **kontoen**
og Foundry- **projektet**. Den fortæller Agent Service, hvor agentdata skal lagres og behandles:
samtalehistorik, filoverførsler og vektorlagre.

To regler er særligt vigtige:

1. **Konto før projekt.** Du kan ikke oprette en Capability Host på projektniveau, medmindre der allerede findes en
   Capability Host på kontoniveau.
2. **Konfigurationen nedarves ikke.** Det er **projektets** Capability Host, som Agent Service
   rent faktisk læser for at afgøre, hvilke lagerressourcer til samtaler/og/vektorressourcer der skal bruges. Forbindelser på kontoniveau
   bliver *ikke* automatisk brugt af et projekt — projektets Capability Host skal
   referere eksplicit til dem.

### Forbindelser, som en standardkonfiguration kræver

Capability Hosts refererer til **forbindelser** (oprettet i din Foundry-konto/og dit) projekt,
som peger på

| Egenskab for Capability Host | Lagrer | Din Azure-ressource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agentdefinitioner og samtalehistorik | Azure Cosmos DB |
| `storageConnections` | Filoverførsler / bloblagring | Azure Storage Account |
| `vectorStoreConnections` | Vektorintegrationer til hentning/søgning | Azure AI Search |
| `aiServicesConnections` *(valgfrit)* | Dine egne modelinstallationer | Azure OpenAI |

Hver forbindelse skal have `authType`, `category`, `target` (tjenestens **slutpunkts-URL**, ikke
ressource-id'et), og `metadata.ResourceId` (det fulde Azure-ressource-id) udfyldt, ellers kan Agent Service
ikke finde ressourcen ved kørsel.

### Konfiguration af Capability Hosts (kontrolplanet)

Brug Microsofts [Bicep-skabelon til standardkonfiguration](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
til et nyt testmiljø. Den klargør eller forbinder lagertjenesterne, konfigurerer forbindelser og rolletildelinger
og opretter Capability Hosts i den påkrævede rækkefølge. Læs skabelonens parametre **før**
udrulning: Vælg den understøttede `gpt-5.1` modelversion og kapacitet for din region i stedet for
at acceptere en standardmodel, og gennemgå de valgfrie telemetriressourcer. Dette kan medføre omkostninger
selv hvis ingen kalder agenten. Brug [konfigurationen til privat netværk](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
i stedet for skabelonen til offentligt netværk, når det er påkrævet.

Følgende **Azure Resource Manager** anmodninger illustrerer blot de to Capability Host-ressourcer; de
opretter **ikke** de underliggende tjenester, tilladelser eller forbindelser. Opret først
den **konto** Capability Host, og vent på, at klargøringen lykkes:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Opret derefter **projektets** Capability Host, som henviser til dine forbindelser:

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
> - **Én Capability Host pr. omfang.** En anden på samme omfang returnerer `409 Conflict`.
> - **Ingen opdateringer.** Hvis du vil ændre konfigurationen, skal du **slette og oprette igen** Capability Host.
> - **Sletning er destruktiv.** Når du sletter en Capability Host, fjernes agenternes adgang til de filer,
>   samtaler og vektorlager, den pegede på.

### Kontrollér, at det virker

Når konfigurationen er færdig, skal du køre en testsamtale og bekræfte, at:

- Samtaler vises i **din Azure Cosmos DB**.
- Uploadede filer vises på **din Azure Storage-konto**.
- Vektordata vises i **dit Azure AI Search-indeks**.

---

## 6. Håndtering af hukommelse og kontekst

»Sessionshåndtering« (en Hosted Agent-funktion) og »hvor tråde gemmes« (en Capability Host
kombineres for at give din agent) hukommelse **en**:

- En Foundry **samtale** indeholder ordnede chattelementer. Alternativt kan Responses API
  kæde kald sammen via `previous_response_id`, som i Lesson 4's smoke tests. Det er ikke det
  samme som at gemme vilkårlig processtatus eller huske alle tidligere chats.
- I **grundlæggende opsætning**, ligger trådens/samtaletilstand i Microsoft-administreret lager.
- I **standardopsætning**, gemmes den samme tilstand **i din Azure Cosmos DB** via
  `threadStorageConnections` — hvilket giver dig en holdbar og forespørgselsbaseret samtalehistorik, som du selv kontrollerer.

Lesson 4's **ChatKit-tråd** er en separat post i back-endens SQLite-database. Dens
seneste elementer afspilles igen ved næste anmodning. En Capability Host **flytter** ikke denne
database, sporinger, MCP-trafik eller data fra eksterne værktøjer over i Cosmos DB. Tag højde for disse kopier
separat, når du udformer politikker for opbevaring, adgang og sletning.

**Langtidshukommelse (forhåndsvisning).** En samtale husker én chat. Hvis du vil huske oplysninger om en bruger
på tværs af separate samtaler, skal du bruge et Foundry-hukommelseslager, som gennemgås i
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Tjekliste for styring og sikkerhed

Brug denne tjekliste, når du gør en hosted agent klar til produktion fra en prototype:

- [ ] **Dokumentér agenttypen og valget af runtime;** sæt ikke forhåndsvisnings-runtime-miljøer som
      Microsoft Copilot-harness **(forhåndsvisning)** i Foundry i produktion.
- [ ] **Vælg mellem grundlæggende og standardopsætning** med spørgsmålene i §4 — og dokumentér beslutningen.
- [ ] **Datasuverænitet:** konfigurér om nødvendigt Capability Hosts, så samtalehistorikken
      (i Cosmos DB), filer (i Storage)og vektorer (i AI Search) forbliver i dit abonnement/og din region.
- [ ] **Privat netværk:** vælg en understøttet BYO-konfiguration af virtuelt netværk til grundlæggende eller
      standardopsætning, og gennemgå udgående afhængigheder i stedet for at antage, at al trafik fra værktøjer forbliver
      i dit netværk.
- [ ] **RBAC:** tildel mindst mulige privilegier. Oprettelse af Capability Hosts kræver **Contributor** for
      Foundry-kontoen; tildeling af adgang til dine Azure-ressourcer kræver **User Access Administrator**
      eller **Owner**.
- [ ] **Styring af Hosted MCP-værktøjer:** gennemgå alle MCP-servere, som din agent kan kalde, og angiv en
      **godkendelsestilstand** (se §8). Gør aldrig et eksternt værktøj, der ikke er blevet gennemgået, tilgængeligt for en produktionsagent.
- [ ] **Observerbarhed:** bekræft, at sporing/og telemetri er slået til (Lesson 3) så du kan revidere værktøjskald.
- [ ] **Omkostninger:** BYO-ressourcer (Cosmos DB, AI Search, Storage) faktureres til *dit* abonnement —
      dimensionér og overvåg dem. I grundlæggende opsætning er lageret en del af den administrerede tjeneste.

---

## 8. Hosted MCP-værktøjer og godkendelsesarbejdsgange

Developer Onboarding Agent i Lesson 4 bruger allerede et **Hosted MCP-værktøj** —
[Microsoft Learn MCP-serveren](https://learn.microsoft.com/en-us/training/support/mcp) — tilføjet med:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model **Context Protocol (MCP)** er en åben standard, der lader en agent finde og kalde
eksterne værktøjer via en ensartet grænseflade. **Hosted MCP-værktøjer** lader Foundry kalde en MCP-server på
agentens vegne. To styringsgreb er vigtige i produktion:

- **`approval_mode`** — styrer, om en menneskelig/kalder skal godkende hvert værktøjskald.
  - `never_require` er praktisk for en betroet, skrivebeskyttet server som Microsoft Learn.
  - For servere, der kan **skrive** eller få adgang til følsomme systemer, skal du kræve godkendelse, så et kald
    gennemgås, før det udføres. Dette er din **godkendelsesarbejdsgang**.
- **Tilladelsesliste for servere** — opret kun forbindelse til MCP-servere, du har gennemgået og har tillid til. Behandl en MCP
  URL som enhver anden produktionsafhængighed.

> **Designøvelse:** ændr politikken på papiret til `always_require`. Hvor vil du vise
> værktøjets navn og argumenter, godkende den person, der foretager gennemgangen, og sende vedkommendes godkendelse eller afvisning
> tilbage til agenten? Den tekstbaserede ChatKit-adapter i Lesson 4 **implementerer** ikke denne rundtur;
> en ændring af flaget alene opretter ikke en bekræftelsesgrænseflade.

---

## Hvad er valideret

Kontrolleret den 10. december 2026 med `azd` 1.40.2 og `azure.ai.agents` 1.3.1 mod et midlertidigt
Microsoft Foundry-projekt med Lesson 4-agenten.

- **Kørt live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` og `delete --force`.
- **Kørt live via SDK'et, ikke CLI'en:** ved oprettelse, visning af liste over og visning af en session. Forsinkelser ved logon på
  testmaskinen gjorde, at de tilsvarende `azd ai agent sessions create`, `list` og `show` kald af og til mislykkedes, så
  de nøjagtige kommandoer i [Betjening af en udrullet hosted agent](#operate-a-deployed-hosted-agent) er ikke
  live-verificeret for disse tre underkommandoer (de findes dog i CLI-hjælpen).
- **Ikke kørt:** en standardopsætning med Capability Hosts (afsnit 3 til 5), egne lagerressourcer og
  tjeklisten for styring. Betragt disse afsnit som designvejledning, og kontrollér hver kommando på den tilknyttede
  Learn-side, før du kører den i dit miljø.

---

## Praktiske øvelser

1. **Klassificér et scenarie.** Beslut for hvert af følgende, om det er en *grundlæggende* eller *standard* opsætning, og begrund det:
   (a) en hackathon-demo, (b) en sundhedsassistent til onboarding, der håndterer personhenførbare oplysninger, (c) en intern
   FAQ-bot, (d) en bankagent, der skal holde alle data i regionen.
2. **Kortlæg lageret.** Angiv for agenten fra Lesson 4, hvilken egenskab for Capability Host der skal gemme
   dens (a) chathistorik, (b) uploadede medarbejderfiler, (c) vektorindlejringer.
3. **Udform en godkendelsesarbejdsgang.** Føj et hypotetisk MCP-værktøj »opret Jira-sag« til agenten.
   Hvad `approval_mode` ville du bruge, og hvorfor?
4. **Afvejning af omkostninger.** Skriv to eller tre sætninger om omkostningerne ved at gå fra grundlæggende
   til standardopsætning for en agent med høj trafik.
5. **Klassificér et scenarie: prompt-agent, prompt-agent + Copilot-harness eller hosted agent.**
   Vælg til (a) en FAQ, der bruger understøttede søgeværktøjer, (b) et eksperiment, der kun er tilgængeligt i forhåndsvisning, og som undersøger
   filer med skills og shell-kommandoer, og (c) en produktionsarbejdsgang til onboarding med brugerdefineret
   middleware, godkendelser og overdragelse til specialister. Forklar, hvem der ejer orkestreringen, og hvorfor
   Microsoft Copilot-harness **(forhåndsvisning)** i Foundry ikke er et valg til produktion.

---

## Ressourcer

- [Bicep-skabelon til standardopsætning og forudsætninger](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardopsætning af agent (indbygget klargøring til virksomheder)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Brug dine egne ressourcer](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Konfigurér dit agentmiljø (grundlæggende kontra standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Konfigurér privat netværk for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Føj en forbindelse til dit projekt](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harness med prompt-agenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harness og robusthed for hosted agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med brugerdefineret motor til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Robusthed for langvarige hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Netværksmuligheder for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent på din egen AKS-klynge (forhåndsvisning)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — se [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Opgrader til Microsoft Copilot-harness i Copilot Studio (forhåndsvisning)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Oprydning:** Hvis du har klargjort et dedikeret laboratoriemiljø, skal du gennemgå dets ressourcer og fjerne laboratoriets
ressourcegruppe, når du er færdig. Sletning af agenten alene stopper ikke faktureringen for dens BYO-
søge-, database-, lager- eller overvågningsressourcer. Slet ikke delte ressourcer.

**Forrige:** [Lesson 4 — Udrulning af agent](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Næste:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->