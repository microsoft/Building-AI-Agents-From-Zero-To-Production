# Leksjon 5: Produksjonsklare Hosted Agents — lagring, minne og styring

I [leksjon 4](../lesson-4-agentdeployment/README.md) distribuerte du Developer Onboarding
Agent som en **Microsoft Foundry Hosted Agent** og satte en ChatKit-frontend foran den. Den
leksjonen svarte på spørsmålet *"hvordan leverer jeg en agent?"*. Denne leksjonen svarer på spørsmålene som følger
i en virksomhet: **Hvor lagres agentens data? Hvem kontrollerer dem? Hvordan oppfyller jeg krav til samsvar,
nettverk og styring?**

Det viktigste konseptet i denne leksjonen er forskjellen mellom en **Hosted Agent** og en
**Capability Host** — to begreper som er lette å forveksle, men som løser helt forskjellige
problemer.

## Læringsmål

Etter denne leksjonen vil du kunne:

- Forklare hva en **Hosted Agent** gir deg (Microsoft-administrert kjøring) og hva den **ikke gir deg**.
- Velge hvem som eier orkestreringen: en promptagent, Microsoft Copilot-harnesset **(forhåndsversjon)** i
  Foundry eller koden til den hostede agenten din.
- Forklare hva en **Capability Host** er, og nøyaktig når du trenger en.
- Velge mellom **grunnleggende agentoppsett** (Microsoft-administrert lagring) og **standard agentoppsett**
  (bruk av egne Azure-ressurser).
- Forstå hvordan **samtalehistorikk, filopplastinger og vektorlagre** lagres varig, og hvordan
  du kan omdirigere dem til din egen Azure Cosmos DB, Azure Storage og Azure AI Search.
- Ta i bruk styringskontroller for datasuverenitet, private nettverk og **godkjenning av Hosted MCP-verktøy**.

---

## Forutsetninger

1. Fullført [leksjon 4](../lesson-4-agentdeployment/README.md) — du har distribuert en hostet agent.
2. Et **Microsoft Foundry** -prosjekt og en Azure-konto med tillatelse til å opprette ressurser
   (Cosmos DB, Storage, Azure AI Search) og tildele roller i abonnementet/ressursgruppen.
3. **Azure CLI** autentisert: `az login` (og `az account set --subscription <id>` hvis du har
   mer enn ett abonnement).
4. Hvis du følger den valgfrie klargjøringsprosedyren, trenger du **Azure CLI med Bicep** og kvote for
   valgt modell, SKU og region. Det er ikke nødvendig å installere Python-pakker for denne leksjonen.

> Denne leksjonen er hovedsakelig konseptuell og fokusert på kontrollplanet. Du kan lese hele uten å
> klargjøre noe, og deretter bruke de praktiske øvelsene når du er klar til å konfigurere et
> standardoppsett.

---

## 1. Hosted Agents: hva Foundry administrerer for deg

En **Hosted Agent** er en agent der *kjøremiljøet* administreres fullt ut av Microsoft
Foundry Agent Service. Når du distribuerer en hostet agent (slik du gjorde i leksjon 4), leverer Foundry:

- **Databehandlingsressurser** — kjøremiljøet som kjører agentkoden og verktøyene dine.
- **Dimensjonering av databehandlingsressurser** — Foundry administrerer tildelingen av sandkasser; i leksjon 4 ber `azure.yaml` om
  CPU og minne for hver sandkasse.
- **Identitet** — en administrert identitet for agenten, slik at den autentiserer seg mot Azure uten hemmeligheter.
- **Observerbarhet** — sporing og telemetri (se delen om observerbarhet i leksjon 3).
- **Øktadministrasjon** — plattformen administrerer hostede økter. Klienter må fortsatt identifisere
  samtalen, kjede sammen svar eller sende historikken som trengs for neste tur.

> **Viktig poeng:** Du trenger **ikke** å konfigurere en Capability Host bare for å *kjøre* en Hosted
> Agent. En hostet agent fungerer rett ut av boksen på Microsoft-administrert infrastruktur.

> **Hostingsalternativ (forhåndsversjon).** Som standard drifter Foundry også databehandlingsressursene. Hvis
> organisasjonen din må kjøre agentarbeidsbelastninger innenfor sin egen Kubernetes-grense, kan Foundry hoste
> den samme containeragenten på en **AKS-klynge du eier**. Da overføres ansvaret for klyngedrift til deg,
> og funksjonaliteten er noe annerledes. Se [leksjon 8](../lesson-8-hosted-agents-on-aks/README.md).

### Drift en distribuert hostet agent

Fra den **initialiserte distribusjonsmappen** i leksjon 4 kan du undersøke versjonen og
endepunktet den kan kalles gjennom. `show` viser om versjonen er aktiv; `endpoint show` viser hvordan klienter kan
nå den. Ingen av kommandoene sender en modellforespørsel.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Bruk `agent_session_id` som returneres av `create` for `SESSION_ID` nedenfor (Bash). Denne økten er
en VM-isolert sandkasse, **ikke** en samtalelogg. Vanligvis oppretter det første kallet en økt for deg;
opprett en eksplisitt når du må klargjøre en fil før den første forespørselen.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` frigjør aktive databehandlingsressurser og bevarer filene i en vanlig økt; `delete` fjerner
økten og filene permanent. Ingen av delene erstatter sletting av en Responses-samtale.
Foundry skalerer **per økt**, ikke per replika: CPU- og RAM-tildelingen fra leksjon 4 faktureres
for hver aktive sandkasse, inkludert inaktiv tid frem til suspensjon. Kontroller [regional tilgjengelighet
og priser for hostede agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
før du velger distribusjonsregion. Denne øvelsen krever ingen aktivering av forhåndsversjoner.
Hvis du vil kalle agenten automatisk på et tidspunkt eller ved en hendelse, se [leksjon 10: rutiner](../lesson-10-routines/README.md) (forhåndsversjon).
For evalueringsporter for pull requests, røykprøver, trinnvis distribusjon og forfremming, se
[leksjon 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

## 2. Hostet agent, promptagent eller Copilot-harness?

I [leksjon 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)valgte du en agenttype
før du valgte distribusjonsdetaljer. En **Hosted Agent** handler om *hvor agenten din kjører*, men
valget av type og kjøremiljø avgjør også **hvem som eier orkestreringen**. At Foundry hoster
koden din, betyr ikke at Foundry definerer kontrollflyten.

| Valg i Foundry | Hvem eier orkestreringen? | Det du vedlikeholder | Velg dette når |
|---|---|---|---|
| **Promptagent** | Foundry koordinerer den konfigurerte modellen og støttede verktøy | En versjonert definisjon: modell, instruksjoner og verktøy | Konfigurasjon dekker oppgaven |
| **Promptagent med Microsoft Copilot-harness (forhåndsversjon)** | Microsoft drifter den administrerte løkken, verktøyene, ferdighetene, sandkassearbeidsområdet og den innebygde delegeringen til underagenter | Promptagentens definisjon og gjennomgåtte verktøy og ferdigheter | Du trenger arbeid i flere trinn med verktøy, ferdigheter, filer eller kommandoer uten å drifte kjøremiljøet |
| **Hostet agent** | Du eier rammeverket og applikasjonens kontrollflyt; Foundry administrerer hostingen | Kode, container, avhengigheter, mellomvare og gjenopprettingsatferd | Du trenger egendefinert tilstand, forgrening, menneskelige godkjenninger, overleveringer eller orkestrering av flere agenter |

Harnesset er et **valg av kjøremiljø for en promptagent**, ikke en annen agenttype. Promptagenter
med eller uten harnesset kalles via Responses API. Velg en hostet agent hvis
du må endre rammeverket, avhengighetene eller prosessmodellen fremfor å konfigurere den
administrerte løkken. Robusthet for langvarig kjøring av hostede agenter ble allment tilgjengelig
**28. oktober 2026**; applikasjonen din trenger fortsatt sjekkpunkter og beskyttelse mot doble handlinger.
Dette aktiveres ikke bare ved å beholde en samtale.

> **Viktig poeng:** Microsoft Copilot-harnesset i Foundry er en **(forhåndsversjon)**. Velg det bare når
> agenten opprettes; det støttes ikke å bytte for en eksisterende agent. Bruk av egen modell
> støttes ikke, og Microsoft anbefaler ikke dette kjøremiljøet i forhåndsversjon for produksjonsarbeidsbelastninger.

Hold beslutningen om data atskilt. **Capability Hosts** avgjør fortsatt hvor støttede Agent Service-
data lagres, uansett hvilken agenttype du velger; de velger ikke orkestreringsmotoren.
Harnessets samtalearbeidsområde erstatter ikke varig lagring av resultater, og en
Capability Host er ikke en bryter som omdirigerer alle sandkassefiler eller data fra eksterne verktøy.
Undersøk lagrings- og godkjenningsgrensene for hver tilkoblede tjeneste.

Copilot Studio tilbyr også Microsoft Copilot-harnesset ved siden av sitt standard harness.
Oppretting med naturlig språk **(forhåndsversjon)**, ferdigheter, hooks, innebygd Code Interpreter og minne
**(forhåndsversjon)** har egne støttevilkår og bruksbasert fakturering med Copilot Credits.
Studios oppgradering **(forhåndsversjon)** oppretter en ny harness-agent fra en standardagent fremfor å
endre den eksisterende agenten direkte.
Ikke overfør Foundrys begrensninger for forhåndsversjoner eller antakelser om fakturering til en annen plattform.

---

## 3. Hosted Agents kontra Capability Hosts

**Hosted Agents og Capability Hosts løser forskjellige problemer.**

**Hosted Agents** leverer det Microsoft-administrerte kjøremiljøet, inkludert databehandlingsressurser, skalering,
identitet, observerbarhet og øktadministrasjon. Du trenger **ikke** Capability Hosts bare for å kjøre
en Hosted Agent.

**Capability Hosts** kreves bare når du vil at Agent Service skal bruke **kundeeide
ressurser** i stedet for Microsoft-administrert lagring. Hvis du er fornøyd med standardløsningen for
Microsoft-administrert lagring, vektorsøk og varig lagring av samtaler, kreves **ingen Capability Host
-konfigurasjon.**

Hvis organisasjonen din krever **datasuverenitet, samsvarskontroller eller lagring i dine egne
Azure Cosmos DB-, Azure Storage Account- og Azure AI Search-ressurser**, må
du konfigurere Capability Hosts for å koble Agent Service til disse ressursene.
Velg nettverk separat: private nettverk støttes med grunnleggende oppsett eller standardoppsett,
forutsatt at [nettverkskravene oppfylles](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Kort oppsummert:

> En **Hosted Agent** handler om *hvor agenten din kjører*. En **Capability Host** handler om *hvor agentens
> data lagres*.

| Område | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Databehandlingsressurser / skalering / identitet | ✅ Leveres | — |
| Observerbarhet / sporing | ✅ Leveres | — |
| Administrasjon av samtaler og trådøkter | ✅ Leveres | Omdirigerer *hvor det lagres* |
| Hvor samtalehistorikk lagres | Microsoft-administrert som standard | Din Azure Cosmos DB |
| Hvor opplastede filer lagres | Microsoft-administrert som standard | Din Azure Storage Account |
| Hvor vektorinnbygginger lagres | Microsoft-administrert som standard | Din Azure AI Search |
| Nødvendig for å kjøre en agent? | Bare hvis du velger typen hostet agent | ❌ Nei — valgfritt |
| Nødvendig for datasuverenitet / egen lagring? | ❌ Ikke tilstrekkelig alene | ✅ Ja |

---

## 4. Grunnleggende kontra standard agentoppsett

Foundry beskriver de to datakonfigurasjonene som **grunnleggende** og **standard** agentoppsett.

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

### Når du bør beholde grunnleggende oppsett (ingen Capability Host)

- Utvikling, prototyping og testing.
- Interne verktøy der Microsoft-administrert lagring oppfyller retningslinjene dine for databehandling.
- Du vil ha den raskeste veien til en fungerende agent med minst mulig infrastruktur.

### Når du trenger standardoppsett (Capability Hosts)

- **Datasuverenitet** — støttede Agent Service-data må forbli i ditt Azure-abonnement/din region.
- **Sikkerhetskontroll** — du må bruke dine egne lagringskontoer, databaser og søketjenester.
- **Samsvar** — du har regulatoriske eller organisatoriske krav til hvor data lagres.

Private nettverk alene krever ikke standardoppsett. Både grunnleggende oppsett og standardoppsett støtter
egne virtuelle nettverk; standardoppsett plasserer i tillegg støttede agentdata i ressursene dine.

> **Anbefaling fra Microsoft:** bruk *separate* Foundry-kontoer/prosjekter for standardoppsett kontra
> grunnleggende oppsett. Eksisterende agentdefinisjoner, filer, samtaler og vektorlagre **migreres
> ikke** når du bytter lagring. Ikke eksperimenter på det fungerende prosjektet ditt fra leksjon 4.

---

## 5. Slik fungerer Capability Hosts

En **Capability Host** er en underressurs du konfigurerer på **to nivåer**: Foundry- **kontoen**
og Foundry- **prosjektet**. Den forteller Agent Service hvor agentdata skal lagres og behandles:
samtalehistorikk, filopplastinger og vektorlagre.

To regler er viktigst:

1. **Konto før prosjekt.** Du kan ikke opprette en capability host for prosjektet med mindre en
   capability host på kontonivå allerede finnes.
2. **Ingen arv av konfigurasjon.** Det er capability hosten for **prosjektet** som Agent Service
   faktisk leser for å avgjøre hvilke ressurser for lagring/samtaler/vektorer som skal brukes. Tilkoblinger på kontonivå
   brukes *ikke* automatisk av et prosjekt — prosjektets capability host må
   referere til dem eksplisitt.

### Tilkoblinger et standardoppsett trenger

Capability hosts refererer til **tilkoblinger** (opprettet i Foundry-kontoen/prosjektet) som peker til
Azure-ressursene dine:

| Egenskap for capability host | Lagrer | Din Azure-ressurs |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agentdefinisjoner + samtalehistorikk | Azure Cosmos DB |
| `storageConnections` | Filopplastinger / bloblagring | Azure Storage Account |
| `vectorStoreConnections` | Vektorinnbygginger for gjenfinning/søk | Azure AI Search |
| `aiServicesConnections` *(valgfritt)* | Dine egne modelldistribusjoner | Azure OpenAI |

Hver tilkobling må ha `authType`, `category`, `target` (tjenestens **endepunkt-URL**, ikke
ressurs-ID-en), og `metadata.ResourceId` (den fullstendige Azure-ressurs-ID-en) utfylt, ellers kan ikke Agent Service
finne ressursen ved kjøring.

### Konfigurere capability hosts (kontrollplan)

For et nytt testmiljø kan du bruke Microsofts [Bicep-mal for standardoppsett](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Den klargjør eller kobler til lagringstjenestene, konfigurerer tilkoblingene og rolletildelingene
og oppretter capability hosts i nødvendig rekkefølge. Les malens parametere **før**
distribusjon: velg støttet `gpt-5.1` modellversjon og kapasitet for regionen din fremfor å
godta en standardmodell, og gjennomgå de valgfrie telemetriressursene. Dette kan medføre kostnader
selv om ingen kaller agenten. Bruk [oppsettet for private nettverk](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
i stedet for malen for offentlige nettverk når det kreves.

Følgende **Azure Resource Manager** forespørsler viser bare de to capability host-
ressursene; de **oppretter ikke** de underliggende tjenestene, tillatelsene eller tilkoblingene. Først
oppretter du **kontoens** capability host og venter til klargjøringen er fullført:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Opprett deretter **prosjektets** capability host som refererer til tilkoblingene dine:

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

> **Begrensninger å huske på:**
> - **Én capability host per omfang.** En annen på samme omfang gir `409 Conflict`.
> - **Ingen oppdateringer.** For å endre konfigurasjonen må du **slette og opprette på nytt** capability hosten.
> - **Sletting er destruktivt.** Når du sletter en capability host, fjernes agentenes tilgang til filene,
>   samtalene og vektorlagrene den pekte på.

### Kontroller at det fungerer

Etter konfigureringen kjører du en testsamtale og bekrefter at:

- Samtaler vises i **Azure Cosmos DB-kontoen din**.
- Opplastede filer vises i **Azure Storage-kontoen din**.
- Vektordata vises i **Azure AI Search-indeksen din**.

---

## 6. Administrasjon av minne og kontekst

«Øktadministrasjon» (en Hosted Agent-funksjon) og «hvor tråder lagres» (en Capability Host
gir) agenten din **minne**:

- En Foundry- **samtale** inneholder ordnede chattelementer. Alternativt kan Responses API
  kjedekoble kall via `previous_response_id`, slik som i røyketestene i leksjon 4. Dette er ikke det
  samme som å lagre vilkårlig prosesstilstand eller huske alle tidligere samtaler.
- Med **grunnleggende oppsett**, ligger tråd- og/samtaletilstanden i Microsoft-administrert lagring.
- Med **standardoppsett**, lagres den samme tilstanden i **Azure Cosmos DB-kontoen din** via
  `threadStorageConnections` — noe som gir deg varig, søkbar samtalehistorikk innenfor din kontroll.

ChatKit- **tråden fra leksjon 4** er en separat post i backendens SQLite-database. De
nyeste elementene spilles av på nytt ved neste forespørsel. En Capability Host **flytter ikke** den
databasen, sporingsdata, MCP-trafikk eller eksterne verktøydata til Cosmos DB. Ta høyde for disse kopiene
separat når du utformer retningslinjer for oppbevaring, tilgang og sletting.

**Langtidsminne (forhåndsversjon).** En samtale husker én chat. Hvis du vil huske fakta om en bruker
på tvers av separate samtaler, bruker du et Foundry-minnelager, som omtales i
[leksjon 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Sjekkliste for styring og sikkerhet

Bruk denne sjekklisten når du flytter en Hosted Agent fra prototype til produksjon:

- [ ] **Dokumenter agenttypen og valget av kjøretid;** ikke sett forhåndsversjonskjøretider som
      Microsoft Copilot-harness **(forhåndsversjon)** i Foundry i produksjon.
- [ ] **Velg grunnleggende oppsett eller standardoppsett** ved hjelp av spørsmålene i §4 — dokumenter beslutningen.
- [ ] **Datasuverenitet:** konfigurer Capability Hosts slik at samtalehistorikken
      (i Cosmos DB), filene (i Storage)og vektorene (i AI Search) forblir i abonnementet ditt/og i regionen din.
- [ ] **Privat nettverk:** velg en støttet BYO-konfigurasjon for virtuelt nettverk for grunnleggende oppsett eller
      standardoppsett, og gå gjennom utgående avhengigheter i stedet for å anta at all verktøytrafikk forblir
      i nettverket ditt.
- [ ] **RBAC:** gi minst mulige rettigheter. Oppretting av capability hosts krever **Contributor** for
      Foundry-kontoen; tilgangstildeling til Azure-ressursene dine krever **User Access Administrator**
      eller **Owner**.
- [ ] **Styring av Hosted MCP-verktøy:** gå gjennom hver MCP-server agenten kan kalle, og angi en
      **godkjenningsmodus** (se §8). Ikke gjør et eksternt verktøy som ikke er gjennomgått, tilgjengelig for en produksjonsagent.
- [ ] **Observerbarhet:** bekreft at sporing/og telemetri er aktivert (i leksjon 3) slik at du kan revidere verktøykall.
- [ ] **Kostnader:** BYO-ressurser (Cosmos DB, AI Search, Storage) faktureres til *abonnementet* ditt —
      dimensjoner og overvåk dem. Med grunnleggende oppsett inngår lagring i den administrerte tjenesten.

---

## 8. Hosted MCP-verktøy og godkjenningsarbeidsflyter

Developer Onboarding Agent i leksjon 4 bruker allerede et **Hosted MCP-verktøy** —
[Microsoft Learn MCP-serveren](https://learn.microsoft.com/en-us/training/support/mcp) — lagt til med:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(MCP) (MCP)** er en åpen standard som gjør det mulig for en agent å oppdage og kalle
eksterne verktøy via et ensartet grensesnitt. **Hosted MCP-verktøy** lar Foundry kalle en MCP-server på
vegne av agenten. To styringsmekanismer er viktige i produksjon:

- **`approval_mode`** — styrer om en menneskelig/innringer må godkjenne hvert verktøykall.
  - `never_require` er praktisk for en betrodd, skrivebeskyttet server som Microsoft Learn.
  - For servere som kan **skrive** eller nå sensitive systemer, må du kreve godkjenning slik at et kall
    gjennomgås før det utføres. Dette er **godkjenningsarbeidsflyten din**.
- **Tillatelsesliste for servere** — koble bare til MCP-servere du har gjennomgått og stoler på. Behandle en MCP
  URL som enhver annen produksjonsavhengighet.

> **Designøvelse:** endre policyen på papiret til `always_require`. Hvor ville du vist
> verktøynavnet og argumentene, autentisert den som vurderer forespørselen, og sendt godkjenningen eller avslaget tilbake
> til agenten? Den tekstbaserte ChatKit-adapteren i leksjon 4 **implementerer ikke** denne rundreisen;
> å endre flagget alene oppretter ikke et bekreftelsesgrensesnitt.

---

## Hva som er validert

Kontrollert 10. desember 2026 med `azd` 1.40.2 og `azure.ai.agents` 1.3.1 mot et midlertidig
Microsoft Foundry-prosjekt, med agenten fra leksjon 4.

- **Kjørt direkte:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` og `delete --force`.
- **Kjørt direkte via SDK-en, ikke CLI-en:** for å opprette, vise og hente en økt. Forsinkelsen ved pålogging på
  testmaskinen gjorde at tilsvarende `azd ai agent sessions create`, `list` og `show` kall feilet sporadisk, så
  de nøyaktige kommandoene i [Drift av en distribuert Hosted Agent](#operate-a-deployed-hosted-agent) er ikke
  verifisert direkte for disse tre underkommandoene (de finnes imidlertid i CLI-hjelpen).
- **Ikke kjørt:** et standardoppsett med Capability Hosts (avsnitt 3 til 5), bruk av egen lagring og
  sjekklisten for styring. Betrakt disse avsnittene som veiledning for utforming, og kontroller hver kommando mot den tilknyttede
  Learn-siden før du kjører den i miljøet ditt.

---

## Praktiske øvelser

1. **Klassifiser et scenario.** For hvert av disse skal du avgjøre om det er *grunnleggende* eller *standard* oppsett, og begrunne valget:
   (a) en hackathon-demo, (b) en assistent for onboarding i helsevesenet som håndterer personopplysninger, (c) en intern
   FAQ-bot, (d) en bankagent som må oppbevare alle data i regionen.
2. **Kartlegg lagringen.** For agenten fra leksjon 4 skal du liste opp hvilken egenskap i capability host som lagrer
   agentens (a) chattehistorikk, (b) opplastede medarbeiderfiler, (c) vektorinnbygginger.
3. **Utform en godkjenningsarbeidsflyt.** Legg til et hypotetisk MCP-verktøy for «opprett Jira-sak» i agenten.
   Hva `approval_mode` ville du brukt, og hvorfor?
4. **Kostnadsavveining.** Skriv to eller tre setninger om kostnadskonsekvensene av å gå fra grunnleggende
   til standardoppsett for en agent med høy trafikk.
5. **Klassifiser et scenario: prompt-agent, prompt-agent + Copilot-harness eller Hosted Agent.**
   Velg for (a) en FAQ som bruker støttede søkeverktøy, (b) et eksperiment med bare forhåndsversjonsfunksjoner som undersøker
   filer med skills og shell-kommandoer, og (c) en arbeidsflyt for onboarding i produksjon med egen
   mellomvare, godkjenninger og overleveringer til spesialister. Forklar hvem som eier orkestreringen, og hvorfor
   Microsoft Copilot-harness **(forhåndsversjonen)** i Foundry ikke er et produksjonsalternativ.

---

## Ressurser

- [Bicep-mal for standardoppsett og forutsetninger](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standard agentoppsett (innebygd beredskap for bedrifter)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Bruk dine egne ressurser](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Konfigurer agentmiljøet ditt (grunnleggende oppsett kontra standardoppsett)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Konfigurer privat nettverk for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Legg til en tilkobling i prosjektet ditt](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harness med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring om Microsoft Copilot-harness og robusthet for Hosted Agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med egendefinert motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Robusthet for Hosted Agents med lang kjøretid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Nettverksalternativer for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted Agent på din egen AKS-klynge (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — se [leksjon 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness-er i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Oppgrader til Microsoft Copilot-harness i Copilot Studio (forhåndsversjon)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Opprydding:** Hvis du klargjorde et eget labmiljø, går du gjennom ressursene og fjerner labens
ressursgruppe når du er ferdig. Hvis du bare sletter agenten, stopper ikke faktureringen for BYO-ressursene for
søk, database, lagring eller overvåking. Ikke slett delte ressurser.

**Forrige:** [Leksjon 4 — Agentdistribusjon](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Neste:** [Leksjon 6 — Microsoft-verktøykasse](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->