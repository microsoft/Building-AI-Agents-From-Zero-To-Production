# Leksjon 1: Design av KI-agenter

I denne leksjonen skal du designe en assistent for en utviklers første uke på jobb. Du skal velge agenttype, avgjøre hvem som har ansvaret for rutingen mellom spesialister, og koble hver onboardingoppgave til verktøyene og dataene den trenger.

> **Før du starter kurset.** Denne første leksjonen er konseptuell – det er ingen kode som skal kjøres.
> Fra og med [leksjon 2](../lesson-2-agent-development/README.md) trenger du: et **Azure
> abonnement** med tilgang til **Microsoft Foundry**, en distribuert **`gpt-5.1` modell**
> (`gpt-5-codex` for kodeoppgaver), **Python 3.12+**, og **Azure CLI**
> (`az login`). Se [Hva du trenger](../README.md#what-you-need) i kursets README for den fullstendige
> listen og lenker.

## Hva er KI-agenter?

![Hva er KI-agenter?](../../../translated_images/no/what-are-ai-agents.47a544a1d03481ab.webp)

En agent bruker en modell og instruksjoner til å bestemme hvordan en oppgave skal utføres. Når en nyansatt for eksempel spør «Hvem leder teamet mitt?», skal ansattagenten slå opp svaret, ikke gjette.

- **Modell og instruksjoner:** Modellen tolker forespørselen. Instruksjonene forklarer hva den skal gjøre, og når den skal slå opp i katalogen.
- **Verktøy:** Et verktøy lar agenten gjøre noe utenfor modellen, for eksempel søke i en fil eller be et API om åpne saker.
- **Samtaletilstand:** Tilstanden tar vare på kontekst mellom samtaleturer. Å huske noe på tvers av separate samtaler krever en eksplisitt utforming for lagring og gjenfinning; det skjer ikke automatisk.

<a id="choosing-an-agent-type"></a>

## Velg en agenttype

Før du velger verktøy, må du avgjøre hvor mye av agenten du selv skal ha ansvaret for. Microsoft beskriver agenttyper
innenfor hver plattform, så en promptagent i Foundry og en deklarativ agent i Microsoft 365
er ikke ombyttbare betegnelser. Start med dette produksjonsspørsmålet: **Hvem har ansvaret for orkestreringen
og kjøremiljøet – Microsoft eller du?** Orkestrering er logikken som velger neste modellkall,
verktøy, spesialist eller godkjenningstrinn. Administrert hosting betyr ikke nødvendigvis at Microsoft har ansvaret for denne
logikken: En driftet agent kjører koden din på infrastruktur som administreres av Foundry.

### Start med plattformen og ansvarsgrensen

Bruk denne oversikten til å tilpasse graden av kontroll til onboardingscenarioet ditt, i stedet for
å velge det mest fleksible alternativet som standard.

| Plattform og alternativ | Det du leverer | Hvem har ansvaret for orkestrering og kjøring? | Velg dette når |
|---|---|---|---|
| **Foundry Agent Service: promptagent** | En modell, instruksjoner og støttede verktøy, lagret som en versjonert konfigurasjon | Foundry kjører agenten og koordinerer modellen og verktøyene; du kaller den via Responses API | Instruksjoner og støttede verktøy dekker oppgaven, uten egendefinert kjøremiljøkode |
| **Foundry Agent Service: stemmebasert promptagent** | Stemmeagentens konfigurasjon | Foundry administrerer orkestreringen; klienter kobler til via Voice Live | Du trenger talebasert samhandling i sanntid uten å drifte stemmeorkestreringen |
| **Foundry Agent Service: driftet agent** | Koden og rammeverket ditt, pakket som en container | Du har ansvaret for applikasjonslogikken; Foundry leverer endepunkt, identitet, skalering, økter og observerbarhet | Du trenger egendefinert orkestrering, mellomvare, tilstand, forgreninger, menneskelige godkjenninger eller fleragentflyter |
| **Microsoft 365 Copilot: deklarativ agent** | Instruksjoner, kunnskap og handlinger | Copilot leverer orkestratoren og modellene, uten behov for separat drift av en motor | Du vil utvide Copilot innenfor den eksisterende orkestreringen og kontrollene i Microsoft 365 |
| **Microsoft 365 Copilot: agent med egendefinert motor** | Modellene og orkestreringen din | Du har ansvaret for motoren og sørger for hosting utenfor Microsoft 365 | Du trenger komplekse eller autonome arbeidsflyter, eller samarbeid mellom agenter |

Dette kurset bruker **Microsoft Foundry**. En driftet agent kan bruke Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK eller et annet rammeverk; containeren er distribusjonsenheten,
ikke et krav om å bruke et bestemt orkestreringsbibliotek. Robusthet for langvarige, driftede
agenter ble generelt tilgjengelig **28. oktober 2026**. Denne tilgjengeligheten gjør ikke alle
applikasjoner robuste automatisk: Ta høyde for gjenoppretting og håndtering av dupliserte handlinger i designet.

Å kalle **Responses API direkte** er et annet alternativ når applikasjonen din har ansvaret for
definisjonen og ikke trenger en lagret agentressurs. Ikke forveksle dette mønsteret med distribusjon av en
versjonert promptagent eller en driftet applikasjon. Deklarative arbeidsflyter i Foundry (forhåndsversjon) ble avviklet
den **1. desember 2026**; for nye egendefinerte arbeidsflyter bør du bruke kodebasert orkestrering med Microsoft
Agent Framework i en driftet agent.

### Se på Microsoft Copilot harness som et valg av kjøremiljø

Med **Microsoft Copilot harness** får du en agentløkke som administreres av Microsoft. Den velger trinn etter hvert som
arbeidet skrider frem, kaller verktøy, bruker gjenbrukbare ferdigheter, arbeider med filer i en sandkasse og
delegerer avgrensede oppgaver til innebygde underagenter. Det er ikke en fjerde agenttype i Foundry.

I Foundry ble harness tilgjengelig i **offentlig forhåndsversjon 28. oktober 2026**. Velg det for en
**promptagent** som trenger arbeid med verktøy, ferdigheter, filer eller kommandoer over flere trinn, uten at
teamet ditt må drifte løkken. Ressursen forblir en promptagent som kalles via sitt agentspesifikke
Responses API-endepunkt. Funksjonene omfatter verktøy for filsystem, skall, webhenting og underagenter,
ferdigheter pakket i `SKILL.md` mapper og kompatible MCP-verktøy. Hver samtale har et
separat arbeidsområde i en sandkasse.

> **Viktig:** I Foundry kan du bare velge Microsoft Copilot harness **(forhåndsversjon)** når
> du oppretter agenten; det støttes ikke å bytte for en eksisterende agent. Bruk av egen modell
> støttes ikke i dette kjøremiljøet. Microsoft anbefaler ikke forhåndsversjonen for produksjonsarbeidslaster.

Sammenlign de to kjøremiljøene i [øvelsen med lagrede agenter](../lesson-2-agent-development/saved-agents/README.md):
Be først en standard promptagent om en sjekkliste, og be deretter harness om å lagre en og lese den i neste samtaletur.

Copilot Studio tilbyr også Microsoft Copilot harness ved siden av sitt standard harness.
Oppretting med naturlig språk **(forhåndsversjon)** erstatter eksplisitt oppretting av emner; ferdigheter erstatter
promptverktøy, og hooks erstatter emner for livssyklusatferd. Det omfatter innebygd Code
Interpreter og minne **(forhåndsversjon)**, med bruksbasert fakturering i **Copilot Credits**.
Oppgraderingen i Studio **(forhåndsversjon)** kan opprette en ny harness-agent fra en standardagent; ikke
anta at begrensningene for valg i Foundry gjelder på samme måte på tvers av plattformer.

### Hold produksjonsbeslutninger atskilt

Velg en Microsoft-administrert løkke når den støttede atferden er tilstrekkelig. Velg en driftet agent
når du selv må ha ansvaret for rammeverket, orkestreringen, mellomvaren, avhengighetene eller prosessmodellen.
I begge tilfeller bør du gjennomgå identiteter, verktøytillatelser, godkjenningsgrenser, sporing og kostnader før
distribusjon. Et administrert kjøremiljø fjerner ikke ansvaret for det verktøyene dine gjør.

For Microsoft 365-brukere arver deklarative agenter kontrollene for sikkerhet, samsvar og
ansvarlig KI i Microsoft 365. Agenter med egendefinert motor gir deg kontroll, men lar deg beholde ansvaret for motorens sikkerhet
og samsvar. Foundry-agenter kan også publiseres til Microsoft
Teams og Microsoft 365 Copilot: Hvor brukerne møter en agent, avgjør ikke hvem som har ansvaret for motoren.

> **Viktig:** Vil du at Microsoft skal kjøre beslutningsløkken? Velg en deklarativ agent eller en
> promptagent i Foundry; vurder Copilot harness **(forhåndsversjon)** i Foundry først etter at du har godtatt
> vilkårene for forhåndsversjonen. Må du selv ha ansvaret for løkken? Velg en agent med egendefinert motor eller en driftet Foundry-agent.

### Hvorfor dette kurset bruker en driftet agent

Developer Onboarding Agent dekker ansvarsområdene **Employee Search**, **Task Recommendation** og
**Code Assistant** . Microsoft Agent Framework lar deg selv ha ansvaret for ruting,
overleveringer og fleragentorkestrering i stedet for å være avhengig av en fast administrert løkke. **Det er
derfor leksjon 4 distribuerer en driftet agent.** Denne distribusjonen starter bevisst med én agent som bruker verktøy
og dekker ansattsøk, læring og koding, ikke hele spesialistarbeidsflyten. Leksjon 2–3
lærer bort overleveringer, og leksjon 7 legger til nettverkstilkoblede agenter. En driftet agent bevarer muligheten for egendefinert
orkestrering uten at du trenger å administrere hostinginfrastrukturen selv.

## Bruksområdet for KI-agenten vår

![Hva skal vi bygge?](../../../translated_images/no/what-are-we-building.1ff3b9a752eb8570.webp)

I dette kurset skal vi bygge en KI-agentapplikasjon som hjelper nye utviklere med onboarding i utviklingsteamet vårt for KI-agenter!

Før vi begynner utviklingsarbeidet, er det første trinnet for å lage en vellykket KI-agentapplikasjon å definere tydelige scenarioer for hvordan vi forventer at brukerne skal arbeide med KI-agentene våre.

For denne applikasjonen skal vi arbeide med disse scenarioene:

**Scenario 1**:  En nyansatt begynner i organisasjonen vår og ønsker å vite mer om teamet vedkommende har blitt med i, og hvordan man kommer i kontakt med teammedlemmene.

**Scenario 2:** En nyansatt ønsker å vite hvilken oppgave det er best å begynne med.

**Scenario 3:** En nyansatt ønsker å samle læringsressurser og kodeeksempler for å komme i gang med å fullføre denne oppgaven.

## Finn verktøyene og tjenestene

Nå som vi har laget disse scenarioene, er neste trinn å koble dem til verktøyene og tjenestene KI-agentene våre trenger for å utføre oppgavene.

Denne prosessen faller inn under kontekstutvikling, siden vi skal fokusere på å sørge for at KI-agentene våre har riktig kontekst til riktig tid for å utføre oppgavene.

La oss gå gjennom ett scenario om gangen og lage et godt agentdesign ved å liste opp hver agents oppgave, verktøy og ønskede resultater.

![Agentdesign](../../../translated_images/no/agent-design.07edb7ae37f47803.webp)

### Scenario 1 – agent for ansattsøk

**Oppgave** -   Svare på spørsmål om ansatte i organisasjonen, som ansettelsesdato, nåværende team, arbeidssted og forrige stilling.

**Verktøy** - Datalager med gjeldende ansattliste og organisasjonskart

**Resultater** - Kan hente informasjon fra datalageret for å svare på generelle spørsmål om organisasjonen og spesifikke spørsmål om ansatte.

### Scenario 2 – agent for oppgaveanbefaling

**Oppgave** - Foreslå 1–3 saker som den nyansatte kan arbeide med, basert på vedkommendes utviklererfaring.

**Verktøy** - GitHub MCP Server for å hente åpne saker og bygge en utviklerprofil

**Resultater** - Koble en utviklers nylige synlige commits til åpne saker i et repositorium vedkommende oppgir. Hvis den tilgjengelige historikken er for kort til å gi en anbefaling, forklarer agenten hva som mangler.

### Scenario 3 – kodeassistentagent

**Oppgave** - Undersøke og finne ressurser og generere kodebiter som hjelper den ansatte, basert på de åpne sakene som ble anbefalt av Task Recommendation-agenten.

**Verktøy** - Microsoft Learn MCP for å finne ressurser; en kodemodell for å generere tilpassede kodebiter.

**Resultater** - Hvis du ber om ytterligere kodehjelp, bruker arbeidsflyten Microsoft Learn MCP til å
finne ressurser og overleverer deretter til Coding Agent for å generere kodebiter med forklaringer.
Det medfølgende kodeeksemplet genererer kode med modellen; det kjører ikke koden i Code
Interpreter.

## Arkitekturen til agentapplikasjonen vår

Nå som vi har definert hver av agentene våre, kan vi lage et arkitekturdiagram som hjelper oss å forstå hvordan agentene arbeider sammen og hver for seg, avhengig av oppgaven:

![Agentarkitektur](../../../translated_images/no/agent-architecture.4fd5efa371e77a3c.webp)

I leksjon 2 kjøres GitHub-oppgaveanbefaleren separat. Kopier en anbefalt sak inn i onboardingarbeidsflyten hvis du vil ha hjelp til å undersøke eller kode den. Selve arbeidsflyten ruter mellom spesialistene for ansatte, læring og koding.

## Neste trinn

Nå som vi har designet hver agent og agentsystemet vårt, kan vi gå videre til neste leksjon, der vi skal utvikle hver av disse agentene!

## Ressurser

- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot harness med promptagenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot harness og robusthet for driftede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med egendefinert motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Avvikling og migrering av deklarative arbeidsflyter i Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Robusthet for langvarige driftede agenter](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Neste:** [Leksjon 2 – agentutvikling](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->