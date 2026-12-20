# Leksjon 5: Produksjonsklare, driftede agenter – lagring, minne og styring

I [Leksjon 4](../lesson-4-agentdeployment/README.md) distribuerte du Developer Onboarding
Agent som en **Microsoft Foundry Hosted Agent** og satte et ChatKit-grensesnitt foran den. Den
leksjonen svarte på *"hvordan distribuerer jeg en agent?"*. Denne leksjonen svarer på spørsmålene som følger
i en virksomhet: **Hvor lagres dataene til agenten min? Hvem kontrollerer dem? Hvordan oppfyller jeg krav til samsvar,
nettverk og styring?**

Den viktigste ideen i denne leksjonen er forskjellen mellom en **Hosted Agent** og en
**Capability Host** – to begreper som er enkle å forveksle, men som løser helt forskjellige
problemer.

## Læringsmål

Når du er ferdig med denne leksjonen, skal du kunne:

- Forklare hva en **Hosted Agent** gir deg (Microsoft-administrert kjøring) og hva den **ikke**.
- Velge hvem som eier orkestreringen: en promptagent, Microsoft Copilot-harnessen **(forhåndsversjon)** i
  Foundry eller koden til den driftede agenten din.
- Forklare hva en **Capability Host** er, og nøyaktig når du trenger en.
- Velge mellom **grunnleggende agentoppsett** (Microsoft-administrert lagring) og **standard agentoppsett**
  (egne Azure-ressurser).
- Forstå hvordan **samtalehistorikk, filopplastinger og vektorlagre** lagres, og hvordan du kan
  omdirigere dem til din egen Azure Cosmos DB, Azure Storage og Azure AI Search.
- Bruke styringskontroller: datasuverenitet, privat nettverk og **godkjenning av Hosted MCP-verktøy**.

---

## Forutsetninger

1. Fullført [Leksjon 4](../lesson-4-agentdeployment/README.md) – du har distribuert en driftet agent.
2. Et **Microsoft Foundry** prosjekt og en Azure-konto med tillatelse til å opprette ressurser
   (Cosmos DB, Storage, Azure AI Search) og tildele roller i abonnementet/og ressursgruppen.
3. **Azure CLI** autentisert: `az login` (og `az account set --subscription <id>` hvis du har
   mer enn ett abonnement).
4. Hvis du følger den valgfrie klargjøringsprosedyren, trenger du **Azure CLI med Bicep** og kvote for
   den valgte modellen, SKU-en og regionen. Det er ikke nødvendig å installere Python-pakker for denne leksjonen.

> Denne leksjonen handler hovedsakelig om konsepter og kontrollplanet. Du kan lese den fra start til slutt uten å
> klargjøre noe, og deretter bruke de praktiske øvelsene når du er klar til å konfigurere et
> standardoppsett.

---

## 1. Driftede agenter: hva Foundry administrerer for deg

En **Hosted Agent** er en agent hvis *kjøremiljø* administreres fullt ut av Microsoft
Foundry Agent Service. Når du distribuerer en driftet agent (slik du gjorde i leksjon 4), tilbyr Foundry:

- **Beregningsressurser** – kjøremiljøet som kjører agentkoden og verktøyene dine.
- **Størrelse på beregningsressurser** – Foundry administrerer tildelingen av sandkasser; leksjon 4s `azure.yaml` forespørsler
  CPU og minne for hver sandkasse.
- **Identitet** – en administrert identitet for agenten, slik at den autentiserer seg mot Azure uten hemmeligheter.
- **Observerbarhet** – sporing og telemetri (se delen om observerbarhet i leksjon 3).
- **Øktadministrasjon** – plattformen administrerer driftede økter. Kallere må fortsatt identifisere
  samtalen, lenke sammen svar eller sende historikken som trengs for neste tur.

> **Viktig poeng:** Du **trenger ikke** å konfigurere en Capability Host bare for å *kjøre* en Hosted
> Agent. En driftet agent fungerer rett ut av boksen på Microsoft-administrert infrastruktur.

> **Vertsbasert alternativ (forhåndsversjon).** Som standard administrerer Foundry også beregningsressursene. Hvis
> organisasjonen din må kjøre agentarbeidsbelastninger innenfor sin egen Kubernetes-grense, kan Foundry være vert for
> den samme containerbaserte agenten på en **AKS-klynge du eier**. Da blir klyngeadministrasjonen ditt ansvar
> og funksjonene er annerledes. Se [Leksjon 8](../lesson-8-hosted-agents-on-aks/README.md).

<a id="operate-a-deployed-hosted-agent"></a>

### Drift av en distribuert, driftet agent

Fra **distribusjonskatalogen som er initialisert** i leksjon 4 undersøker du versjonen og det kallbare
endepunktet. `show` rapporterer om versjonen er aktiv; `endpoint show` rapporterer hvordan klienter kan
nå den. Ingen av kommandoene sender en modellforespørsel.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Bruk den `agent_session_id` som returneres av `create` for `SESSION_ID` nedenfor (Bash). Denne økten er
en VM-isolert sandkasse, **ikke** et transkript. Vanligvis opprettes en økt automatisk ved første kall;
opprett en eksplisitt når du må klargjøre en fil før den første forespørselen.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` frigjør kjørende beregningsressurser og bevarer filene i en vanlig økt; `delete` fjerner
økt og filene permanent. Ingen av dem er en erstatning for å slette en Responses-samtale.
Foundry skalerer **per økt**, ikke per replika: CPU- og RAM-tildelingen fra leksjon 4 faktureres
for hver aktive sandkasse, inkludert inaktiv tid fram til den settes på pause. Sjekk [regional
tilgjengelighet og priser for Hosted Agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
før du velger distribusjonsregion. Ingen forhåndsvisningsbrytere trengs for denne øvelsen.
Se [Leksjon 10: rutiner](../lesson-10-routines/README.md) (forhåndsversjon).
Hvis du vil bruke evalueringsporter for pull-forespørsler, røykprøver, trinnvis distribusjon og promotering, kan du se
[Leksjon 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

<a id="2-hosted-agent-prompt-agent-or-copilot-harness"></a>

## 2. Driftet agent, promptagent eller Copilot-harnes?

I [Leksjon 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)valgte du en agenttype
før du valgte distribusjonsdetaljene. En **Hosted Agent** handler om *hvor agenten kjører*, men
valg av type og kjøremiljø fastslår også **hvem som eier orkestreringen**. At Foundry står for vertstjenesten,
betyr ikke at Foundry definerer kontrollflyten i koden din.

| Valg i Foundry | Hvem eier orkestreringen? | Det du vedlikeholder | Velg dette når |
|---|---|---|---|
| **Promptagent** | Foundry koordinerer den konfigurerte modellen og støttede verktøy | En versjonert definisjon: modell, instruksjoner og verktøy | Konfigurasjonen dekker oppgaven |
| **Promptagent med Microsoft Copilot-harnes (forhåndsversjon)** | Microsoft drifter den administrerte løkken, verktøy, ferdigheter, sandkassearbeidsområde og innebygd delegering til underagenter | Promptagentdefinisjonen og de gjennomgåtte verktøyene og ferdighetene | Du trenger arbeid med flere trinn, verktøy, ferdigheter, filer eller kommandoer uten å drifte kjøremiljøet |
| **Hosted Agent** | Du eier rammeverket og applikasjonens kontrollflyt; Foundry administrerer vertstjenesten | Kode, container, avhengigheter, mellomvare og gjenopprettingsatferd | Du trenger egendefinert tilstand, forgrening, menneskelige godkjenninger, overleveringer eller orkestrering av flere agenter |

Harnessen er et **valg av kjøremiljø for en promptagent**, ikke en annen agenttype. Promptagenter
med eller uten harnessen kalles via Responses API. Velg en driftet agent hvis
du må endre rammeverket, avhengighetene eller prosessmodellen i stedet for å konfigurere den
administrerte løkken. Robusthet ved langvarig kjøring for driftede agenter ble allment tilgjengelig
**28. oktober 2026**; applikasjonen din trenger fortsatt kontrollpunkter og beskyttelse mot dupliserte handlinger.
Det aktiveres ikke bare ved å beholde en samtale.

> **Viktig poeng:** Microsoft Copilot-harnessen i Foundry er en **(forhåndsversjon)**. Velg den bare når du
> oppretter agenten; det støttes ikke å bytte en eksisterende agent. Bruk av egen modell støttes ikke, og Microsoft anbefaler ikke dette forhåndsvisningskjøremiljøet for produksjonsarbeidsbelastninger.
> «

Hold datavalgene adskilt. **Capability Hosts** avgjør fortsatt hvor støttede data fra Agent Service
lagres, uansett hvilken agenttype du velger; de velger ikke orkestreringsmotoren.
Samtalearbeidsområdet til harnessen erstatter ikke varig lagring av utdata, og en
Capability Host er ikke en bryter for å omdirigere filer fra alle sandkasser eller data fra eksterne verktøy.
Gå gjennom lagrings- og godkjenningsgrensene for hver tilkoblede tjeneste.

Copilot Studio tilbyr også Microsoft Copilot-harnessen ved siden av standardharnessen.
Den naturlige språklige redigeringen **(forhåndsversjon)**, ferdigheter, hooks, innebygd Code Interpreter og minne
**(forhåndsversjon)** har egne støttevilkår og forbruksbasert fakturering med Copilot-kreditter.
Oppgraderingen i Studio **(forhåndsversjon)** oppretter en ny harnesagent fra en standardagent, i stedet for å
bytte ut den eksisterende agenten på stedet.
Ikke overfør begrensningene eller faktureringsforutsetningene for Foundrys forhåndsversjon til en annen plattform.

---

## 3. Driftede agenter kontra Capability Hosts

**Driftede agenter og Capability Hosts løser forskjellige problemer.**

**Driftede agenter** tilbyr et Microsoft-administrert kjøremiljø, inkludert beregningsressurser, skalering,
identitet, observerbarhet og øktadministrasjon. Du **trenger ikke** Capability Hosts bare for å kjøre
en Hosted Agent.

**Capability Hosts** kreves bare når du vil at Agent Service skal bruke **kundeeide
ressurser** i stedet for Microsoft-administrert lagring. Hvis standard
Microsoft-administrert lagring, vektorsøk og samtalelagring **er tilstrekkelig, kreves ingen konfigurasjon av
Capability Host.**

Hvis organisasjonen din krever **datasuverenitet, samsvarskontroller eller lagring i dine egne
Azure Cosmos DB-, Azure Storage Account- og Azure AI Search-ressurser**, må
du konfigurere Capability Hosts slik at Agent Service kobles til disse ressursene.
Velg nettverk separat: privat nettverk støttes med både grunnleggende og standard oppsett,
med forbehold om [nettverkskravene](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Kort sagt:

> En **Hosted Agent** handler om *hvor agenten kjører*. En **Capability Host** handler om *hvor dataene til
> agenten lagres*.

| Hensyn | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Beregningsressurser / skalering / identitet | ✅ Tilbys | — |
| Observerbarhet / sporing | ✅ Tilbys | — |
| Administrasjon av samtaler, tråder og økter | ✅ Tilbys | Omdirigerer *hvor det lagres* |
| Hvor samtalehistorikk lagres | Microsoft-administrert som standard | Din Azure Cosmos DB |
| Hvor opplastede filer lagres | Microsoft-administrert som standard | Din Azure Storage Account |
| Hvor vektorinndelinger lagres | Microsoft-administrert som standard | Din Azure AI Search |
| Kreves for å kjøre en agent? | Bare hvis du velger agenttypen Hosted Agent | ❌ Nei – valgfritt |
| Kreves for datasuverenitet / Egen lagring? | ❌ Ikke tilstrekkelig alene | ✅ Ja |

---

## 4. Grunnleggende kontra standard agentoppsett

Foundry omtaler de to datakonfigurasjonene som **grunnleggende** og **standard** agentoppsett.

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
- Interne verktøy der Microsoft-administrert lagring oppfyller retningslinjene for datahåndtering.
- Du ønsker den raskeste veien til en fungerende agent med minst mulig infrastruktur.

### Når du trenger standardoppsett (Capability Hosts)

- **Datasuverenitet** – støttede data fra Agent Service må forbli i Azure-abonnementet ditt/og regionen din.
- **Sikkerhetskontroll** – du må bruke dine egne lagringskontoer, databaser og søketjenester.
- **Samsvar** – du har regulatoriske eller organisatoriske krav til hvor data lagres.

Privat nettverk krever ikke i seg selv standardoppsett. Både grunnleggende og standard oppsett støtter
egne virtuelle nettverk; standardoppsett plasserer dessuten støttede agentdata i ressursene dine.

> **Microsofts anbefaling:** bruk *separate* Foundry-kontoer/og prosjekter for henholdsvis standard- og
> grunnleggende oppsett. Eksisterende agentdefinisjoner, filer, samtaler og vektorlagre **overføres ikke
> migrert** når du bytter lagring. Ikke eksperimenter på det fungerende prosjektet fra leksjon 4.

---

## 5. Slik fungerer Capability Hosts

En **Capability Host** er en underressurs du konfigurerer på **to nivåer**: Foundry- **kontoen**
og Foundry- **prosjektet**. Den forteller Agent Service hvor agentdata skal lagres og behandles:
samtalehistorikk, filopplastinger og vektorlagre.

To regler er særlig viktige:

1. **Konto før prosjekt.** Du kan ikke opprette en Capability Host på prosjektnivå før det finnes en
   Capability Host på kontonivå.
2. **Konfigurasjonen arves ikke.** Det er **prosjektets** Capability Host Agent Service
   faktisk leser for å avgjøre hvilke lagrings-,/samtale- og/vektorressurser den skal bruke. Tilkoblinger på kontonivå
   er *ikke* automatisk i bruk i et prosjekt – prosjektets Capability Host må
   referere eksplisitt til dem.

### Tilkoblinger som trengs for standardoppsett

Capability Hosts refererer til **tilkoblinger** (som er opprettet i Foundry-kontoen eller/-prosjektet) og peker på
Azure-ressursene dine:

| Egenskap for Capability Host | Lagrer | Azure-ressursen din |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agentdefinisjoner og samtalehistorikk | Azure Cosmos DB |
| `storageConnections` | Filopplastinger / bloblagring | Azure Storage Account |
| `vectorStoreConnections` | Vektorinndelinger for henting/søk | Azure AI Search |
| `aiServicesConnections` *(valgfritt)* | Dine egne modelldistribusjoner | Azure OpenAI |

Hver tilkobling må ha `authType`, `category`, `target` (tjenestens **endepunkt-URL**, ikke
ressurs-ID-en), og `metadata.ResourceId` (den fullstendige Azure-ressurs-ID-en) angitt, ellers kan ikke Agent Service
finne ressursen ved kjøring.

### Konfigurere Capability Hosts (i kontrollplanet)

For et nytt testmiljø kan du bruke Microsofts [Bicep-mal for standardoppsett](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Den klargjør eller kobler til lagringstjenestene, konfigurerer tilkoblingene og rolletildelingene,
og oppretter Capability Hosts i nødvendig rekkefølge. Les malens parametere **før**
distribusjon: velg den støttede `gpt-5.1` modellversjonen og kapasiteten for regionen din i stedet for
å godta en standardmodell, og gå gjennom de valgfrie telemetriressursene. Dette kan medføre kostnader
selv om ingen kaller agenten. Bruk oppsettet for [privat nettverk](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
i stedet for malen for offentlig nettverk når det er nødvendig.

Følgende **Azure Resource Manager** -forespørsler illustrerer bare de to capability host-
ressursene; de **ikke** oppretter de underliggende tjenestene, tillatelsene eller tilkoblingene. Opprett først
opprett **account** capability host og vent til klargjøringen er fullført:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Opprett deretter **project** capability host som refererer til tilkoblingene dine:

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

> **Begrensninger du bør huske på:**
> - **Én capability host per omfang.** En nummer to på samme omfang returnerer `409 Conflict`.
> - **Ingen oppdateringer.** Hvis du vil endre konfigurasjonen, må du **slette og opprette på nytt** capability host.
> - **Sletting er destruktiv.** Når du sletter en capability host, mister agentene tilgangen til filene,
>   samtalene og vektorlagrene den pekte på.

### Kontroller at det fungerer

Når konfigurasjonen er fullført, kjører du en testsamtale og bekrefter at:

- samtalene vises i **Azure Cosmos DB-en din**.
- opplastede filer vises i **Azure Storage-kontoen din**.
- vektordata vises i **Azure AI Search-indeksen din**.

---

## 6. Minne- og kontekstbehandling

«Øktbehandling» (en Hosted Agent-funksjon) og «hvor tråder lagres» (en Capability Host
bekymringer) kombineres for å gi agenten din **minne**:

- En Foundry **samtale** inneholder ordnede chattelementer. Alternativt kan Responses API
  kjede sammen kall via `previous_response_id`, som i røyketestene i leksjon 4. Dette er ikke det
  samme som å lagre vilkårlig prosesstilstand eller huske alle tidligere chatter.
- Med **grunnleggende oppsett**, tråd-/samtaletilstanden lagres i Microsoft-administrert lagring.
- Med **standardoppsett**, lagres den samme tilstanden i **Azure Cosmos DB-en din** via
  `threadStorageConnections` — noe som gir deg en varig, søkbar samtalehistorikk under din kontroll.

ChatKit-tråden i **leksjon 4** er en separat post i backendens SQLite-database. De
nyeste elementene spilles av på nytt ved neste forespørsel. En Capability Host **flytter ikke** denne
databasen, sporingsdata, MCP-trafikk eller eksterne verktøydata til Cosmos DB. Ta høyde for disse kopiene
separat når du utformer retningslinjer for oppbevaring, tilgang og sletting.

**Langtidsminne (forhåndsversjon).** En samtale husker én chat. Hvis du vil huske opplysninger om en bruker
på tvers av separate samtaler, bruker du et Foundry-minnelager, som omtales i
[leksjon 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Sjekkliste for styring og sikkerhet

Bruk denne sjekklisten når du tar en hostet agent fra prototype til produksjon:

- [ ] **Dokumenter agenttypen og valget av kjøretid;** ikke sett forhåndsversjoner av kjøretider, som
      Microsoft Copilot-harnessen **(forhåndsversjon)** i Foundry, i produksjon.
- [ ] **Velg grunnleggende eller standard oppsett** ved hjelp av spørsmålene i §4 – dokumenter beslutningen.
- [ ] **Datasuverenitet:** konfigurer Capability Hosts slik at samtalehistorikk
      (Cosmos DB), filer (Storage)og vektorer (AI Search) forblir i abonnementets/region, hvis dette er påkrevd.
- [ ] **Privat nettverk:** velg en støttet BYO-konfigurasjon for virtuelt nettverk for grunnleggende eller
      standard oppsett, og gjennomgå utgående avhengigheter i stedet for å anta at all verktøytrafikk forblir
      innenfor nettverket ditt.
- [ ] **RBAC:** gi minst mulige privilegier. Oppretting av capability hosts krever **Contributor** på
      Foundry-kontoen; tildeling av tilgang til Azure-ressursene dine krever **User Access Administrator**
      eller **Owner**.
- [ ] **Styring av Hosted MCP-verktøy:** gjennomgå hver MCP-server agenten kan kalle, og angi en
      **godkjenningsmodus** (se §8). Ikke gjør et eksternt verktøy som ikke er gjennomgått, tilgjengelig for en produksjonsagent.
- [ ] **Observerbarhet:** bekreft at sporing/telemetri er aktivert (leksjon 3) slik at du kan kontrollere verktøykall.
- [ ] **Kostnader:** BYO-ressurser (Cosmos DB, AI Search, Storage) faktureres til *abonnementet* ditt –
      dimensjoner og overvåk dem. Grunnleggende oppsett inkluderer lagring i den administrerte tjenesten.

---

## 8. Hostede MCP-verktøy og godkjenningsarbeidsflyter

Developer Onboarding Agent i leksjon 4 bruker allerede et **Hosted MCP-verktøy** –
[Microsoft Learn MCP-serveren](https://learn.microsoft.com/en-us/training/support/mcp) – lagt til med:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(MCP) (er)** en åpen standard som lar en agent oppdage og kalle
eksterne verktøy via et enhetlig grensesnitt. **Hostede MCP-verktøy** lar Foundry kalle en MCP-server på
agentens vegne. To styringsmekanismer er viktige i produksjon:

- **`approval_mode`** – styrer om en menneskelig/innringer må godkjenne hvert verktøykall.
  - `never_require` er praktisk for en pålitelig server med skrivebeskyttet tilgang, som Microsoft Learn.
  - For servere som kan **skrive** eller få tilgang til sensitive systemer, bør du kreve godkjenning slik at et kall
    gjennomgås før det kjøres. Dette er **godkjenningsarbeidsflyten**.
- **Tillatelsesliste for servere** – koble bare til MCP-servere du har gjennomgått og stoler på. Behandle en MCP-
  URL som enhver annen produksjonsavhengighet.

> **Designøvelse:** endre policyen på papiret til `always_require`. Hvor ville du vist
> verktøynavnet og argumentene, autentisert den som vurderer forespørselen, og sendt godkjenningen eller avslaget tilbake
> til agenten? Den tekstbaserte ChatKit-adapteren i leksjon 4 **implementerer ikke** denne rundreisen;
> det å endre flagget alene oppretter ikke et bekreftelsesgrensesnitt.

---

## Hva som er validert

Kontrollert 10. desember 2026 med `azd` 1.40.2 og `azure.ai.agents` 1.3.1 mot et midlertidig
Microsoft Foundry-prosjekt ved hjelp av agenten fra leksjon 4.

- **Kjørt live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` og `delete --force`.
- **Kjørt live via SDK-en, ikke CLI-en:** ved oppretting, opplisting og visning av en økt. Påloggingstiden på
  testmaskinen førte til at tilsvarende `azd ai agent sessions create`, `list` og `show` kall feilet sporadisk, så
  de nøyaktige kommandoene i [Drift av en distribuert hostet agent](#operate-a-deployed-hosted-agent) er ikke
  verifisert live for disse tre underkommandoene (de finnes imidlertid i CLI-hjelpen).
- **Ikke kjørt:** et standardoppsett med Capability Hosts (avsnitt 3 til 5), egen lagring og
  sjekklisten for styring. Betrakt disse avsnittene som designveiledning, og kontroller hver kommando mot den tilknyttede
  Learn-siden før du kjører den i miljøet ditt.

---

## Praktiske øvelser

1. **Klassifiser et scenario.** For hvert av disse scenarioene skal du velge *grunnleggende* eller *standard* oppsett og begrunne valget:
   (a) en hackathon-demo, (b) en helsetjenesteassistent for onboarding som håndterer PII, (c) en intern
   FAQ-robot, (d) en bankagent som må holde alle data innenfor regionen.
2. **Kartlegg lagringen.** For agenten fra leksjon 4 skal du angi hvilken egenskap for capability host som lagrer
   agentens (a) chattehistorikk, (b) opplastede medarbeiderfiler, (c) vektorembeddinger.
3. **Utform en godkjenningsarbeidsflyt.** Legg til et hypotetisk MCP-verktøy for «opprett Jira-sak» i agenten.
   Hva `approval_mode` ville du brukt, og hvorfor?
4. **Kostnadsavveining.** Skriv to eller tre setninger om kostnadskonsekvensene av å gå fra grunnleggende
   til standard oppsett for en agent med mye trafikk.
5. **Klassifiser et scenario: prompt-agent, prompt-agent + Copilot-harness eller hostet agent.**
   Velg løsning for (a) en FAQ som bruker støttede søkeverktøy, (b) et eksperiment som bare finnes i forhåndsversjon, og som undersøker
   filer med ferdigheter og skallkommandoer, og (c) en produksjonsarbeidsflyt for onboarding med tilpasset
   mellomvare, godkjenninger og spesialiserte overleveringer. Forklar hvem som har ansvar for orkestreringen, og hvorfor
   Microsoft Copilot-harnessen **(forhåndsversjon)** i Foundry ikke er et produksjonsalternativ.

---

## Ressurser

- [Bicep-mal for standardoppsett og forutsetninger](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts – Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standard agentoppsett (innebygd klargjøring for bedrifter)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Bruk dine egne ressurser](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Konfigurer agentmiljøet (grunnleggende kontra standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Konfigurer privat nettverk for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Legg til en tilkobling i prosjektet ditt](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring om Microsoft Copilot-harnessen og robusthet for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med tilpasset motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasjon mellom Microsoft Agent Framework og Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Robusthet for langvarige hostede agenter](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Nettverksalternativer for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostet agent i din egen AKS-klynge (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) – se [leksjon 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Oppgrader til Microsoft Copilot-harnessen i Copilot Studio (forhåndsversjon)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Opprydding:** Hvis du klargjorde et eget labmiljø, bør du gjennomgå ressursene og fjerne labens
ressursgruppe når du er ferdig. Hvis du bare sletter agenten, stopper ikke faktureringen for dens egne
søke-, database-, lagrings- eller overvåkingsressurser. Ikke slett delte ressurser.

**Forrige:** [Leksjon 4 – Agentdistribusjon](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Neste:** [Leksjon 6 – Microsoft-verktøykassen](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->