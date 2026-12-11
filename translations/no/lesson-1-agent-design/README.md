# Leksjon 1: Utforming av AI-agenter

I denne leksjonen skal du utforme en assistent for en utviklers første arbeidsuke. Du skal velge agenttypen, avgjøre hvem som har ansvaret for rutingen mellom spesialistene, og knytte hver onboardingoppgave til verktøyene og dataene den trenger.

> **Før du starter kurset.** Denne første leksjonen er konseptuell – det er ingen kode du skal kjøre.
> Fra og med [leksjon 2](../lesson-2-agent-development/README.md) trenger du et **Azure
> abonnement** med tilgang til **Microsoft Foundry**, en distribuert **`gpt-5.1` modell**
> (`gpt-5-codex` til kodingsoppgaver), **Python 3.12+**, og **Azure CLI**
> (`az login`). Se [What You Need](../README.md#what-you-need) i kursets README for den fullstendige
> listen og lenkene.

## Hva er AI-agenter?

![Hva er AI-agenter?](../../../translated_images/no/what-are-ai-agents.47a544a1d03481ab.webp)

En agent bruker en modell og instruksjoner til å avgjøre hvordan en oppgave skal utføres. Når en nyansatt for eksempel spør «Hvem leder teamet mitt?», bør medarbeideragenten slå opp svaret, ikke gjette.

- **Modell og instruksjoner:** Modellen tolker forespørselen, mens instruksjonene forklarer hva den skal gjøre, og når den skal slå opp i katalogen.
- **Verktøy:** Et verktøy lar agenten gjøre noe utenfor modellen, for eksempel søke i en fil eller spørre et API om åpne saker.
- **Samtaletilstand:** Tilstanden viderefører kontekst mellom samtalerunder. Å huske noe på tvers av separate samtaler krever en eksplisitt utforming av lagring og gjenfinning; det skjer ikke automatisk.

## Velge en agenttype

Før du velger verktøy, må du avgjøre hvor mye av agenten du selv må ha ansvar for. Microsoft beskriver agent
typer på hver plattform, så en Foundry-promptagent og en deklarativ Microsoft 365-agent
er ikke utskiftbare betegnelser. Begynn med dette spørsmålet om produksjonsmiljøet: **hvem har ansvaret for orkestreringen
og kjøremiljøet – Microsoft eller du?** Orkestrering er logikken som velger neste modellkall,
verktøy, spesialist eller godkjenningstrinn. Administrert drift betyr ikke nødvendigvis at Microsoft eier denne
logikken: En driftet agent kjører koden din på infrastruktur som administreres av Foundry.

### Begynn med plattformen og ansvarsgrensen

Bruk denne oversikten til å finne riktig kontrollnivå for onboarding-scenarioet ditt, i stedet for å
velge det mest fleksible alternativet som standard.

| Plattform og alternativ | Det du leverer | Hvem har ansvaret for orkestrering og kjøring? | Velg dette når |
|---|---|---|---|
| **Foundry Agent Service: promptagent** | En modell, instruksjoner og støttede verktøy, lagret som en versjonert konfigurasjon | Foundry kjører agenten og koordinerer modellen og verktøyene; du kaller den via Responses API | Instruksjoner og støttede verktøy dekker oppgaven, uten egendefinert kjøretidskode |
| **Foundry Agent Service: stemmebasert promptagent** | Konfigurasjonen til stemmeagenten | Foundry administrerer orkestreringen; klienter kobler til via Voice Live | Du trenger taleinteraksjon i sanntid uten å drifte stemmeorkestreringen selv |
| **Foundry Agent Service: driftet agent** | Koden og rammeverket ditt, pakket som en container | Du eier applikasjonslogikken; Foundry leverer endepunktet, identiteten, skaleringen, øktene og observerbarheten | Du trenger egendefinert orkestrering, mellomvare, tilstand, forgrening, menneskelige godkjenninger eller arbeidsflyter med flere agenter |
| **Microsoft 365 Copilot: deklarativ agent** | Instruksjoner, kunnskap og handlinger | Copilot leverer orkestratoren og modellene, uten behov for drift av en ekstra motor | Du vil utvide Copilot innenfor den eksisterende orkestreringen og Microsoft 365-kontrollene |
| **Microsoft 365 Copilot: agent med egendefinert motor** | Modellene og orkestreringen din | Du eier motoren og ordner drift utenfor Microsoft 365 | Du trenger komplekse eller autonome arbeidsflyter, eller samarbeid mellom agenter |

Dette kurset bruker **Microsoft Foundry**. En driftet agent kan bruke Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK eller et annet rammeverk; containeren er distribusjonsgrensen,
ikke et krav om å bruke et bestemt orkestreringsbibliotek. Robusthet for langvarig kjøring av driftede
agenter ble allment tilgjengelig **28. oktober 2026**. Denne tilgjengeligheten gjør ikke alle
applikasjoner robuste automatisk: Ta høyde for gjenoppretting og håndtering av dupliserte handlinger i utformingen.

Å kalle **Responses API direkte** er et annet alternativ når applikasjonen din eier
definisjonen og ikke trenger en lagret agentressurs. Ikke forveksle dette mønsteret med å distribuere en
versjonert promptagent eller en driftet applikasjon. Deklarative Foundry-arbeidsflyter i (forhåndsversjon) ble avviklet
den **1. desember 2026**; for nye egendefinerte arbeidsflyter. Bruk kodebasert orkestrering med Microsoft
Agent Framework i en driftet agent.

### Se på Microsoft Copilot-harness som et valg av kjøremiljø

Microsoft **Copilot-harness** leverer en agentløkke som administreres av Microsoft. Den velger trinn etter hvert som
arbeidet skrider frem, kaller verktøy, bruker gjenbrukbare ferdigheter, arbeider med filer i en sandkasse og
delegerer avgrensede oppgaver til innebygde underagenter. Dette er ikke en fjerde Foundry-agenttype.

I Foundry ble harness-funksjonen **offentlig tilgjengelig i forhåndsversjon 28. oktober 2026**. Velg den for en
**promptagent** som trenger arbeid med flere trinn, verktøy, ferdigheter, filer eller kommandoer, uten at
teamet ditt må drifte løkken. Ressursen er fortsatt en promptagent, som kalles via sitt agentspesifikke
Responses API-endepunkt. Funksjonene omfatter filsystem-, shell-, web-fetch- og underagentverktøy,
ferdigheter pakket i `SKILL.md` mapper og kompatible MCP-verktøy. Hver samtale har et
separat arbeidsområde i en sandkasse.

> **Viktig poeng:** I Foundry velger du Microsoft Copilot-harness **(i forhåndsversjon)** bare når du
> oppretter agenten; det støttes ikke å bytte for en eksisterende agent. Bruk av egne modeller
> støttes ikke med dette kjøremiljøet. Microsoft anbefaler ikke forhåndsversjonen for produksjonsarbeidsbelastninger.

Sammenlign de to kjøremiljøene i [den lagrede agentøvelsen](../lesson-2-agent-development/saved-agents/README.md):
Be først en standard promptagent om en sjekkliste. Be deretter harness-agenten om å lagre en sjekkliste og lese den opp ved neste tur.

Copilot Studio tilbyr også Microsoft Copilot-harness sammen med sin standard-harness.
Forfatting på naturlig språk **(i forhåndsversjon)** erstatter eksplisitt emneforfatting; ferdigheter erstatter
promptverktøy, og hooks erstatter emner for livssyklusatferd. Den inkluderer innebygd Code
Interpreter og minne **(i forhåndsversjon)**, med bruksbasert fakturering i **Copilot Credits**.
Studios oppgraderingsfunksjon **(i forhåndsversjon)** kan opprette en ny harness-agent fra en standardagent; ikke
anta at begrensningene for valg i Foundry gjelder på samme måte på tvers av plattformene.

### Hold produksjonsbeslutninger adskilt

Velg en Microsoft-administrert løkke når den støttede atferden er tilstrekkelig. Velg en driftet agent
når du må eie rammeverket, orkestreringen, mellomvaren, avhengighetene eller prosessmodellen.
I begge tilfeller bør du gå gjennom identiteter, verktøytillatelser, godkjenningsgrenser, sporing og kostnader før
distribuering. Et administrert kjøremiljø fritar deg ikke for ansvar for hva verktøyene dine gjør.

For Microsoft 365-brukere arver deklarative agenter Microsoft 365-sikkerhets-, samsvars- og
ansvarlig AI-kontroller. Agenter med egendefinert motor gir deg kontroll, men du har fortsatt ansvar for motorens sikkerhet
og samsvar. Foundry-agenter kan også publiseres til Microsoft
Teams og Microsoft 365 Copilot: Hvor brukerne møter en agent, avgjør ikke hvem som eier motoren.

> **Viktig poeng:** Vil du at Microsoft skal kjøre beslutningsløkken? Velg en deklarativ agent eller en Foundry-
> promptagent; vurder Copilot-harness **(i forhåndsversjon)** i Foundry først etter at du har godtatt vilkårene for
> forhåndsversjonen. Trenger du å eie løkken? Velg en agent med egendefinert motor eller en driftet Foundry-agent.

### Hvorfor dette kurset bruker en driftet agent

Onboarding-agenten for utviklere omfatter ansvarsområdene **medarbeidersøk**, **oppgaveanbefaling** og
**kodeassistent** . Microsoft Agent Framework lar deg eie rutingen deres,
overleveringene og orkestreringen av flere agenter, i stedet for å være avhengig av en fast, administrert løkke. **Det er
derfor leksjon 4 distribuerer en driftet agent.** Denne distribusjonen begynner med hensikt med én agent som bruker verktøy
og dekker medarbeidersøk, læring og koding, ikke hele arbeidsflyten med spesialister. Leksjon 2–3
lærer bort overleveringer, og leksjon 7 legger til tilkoblede agenter. En driftet agent gir rom for denne veien til egendefinert
orkestrering uten at du selv må administrere driftsinfrastrukturen.

## Bruksområdet vårt for AI-agenter

![Hva bygger vi?](../../../translated_images/no/what-are-we-building.1ff3b9a752eb8570.webp)

I dette kurset skal vi bygge en AI-agentapplikasjon som hjelper nye utviklere med å bli en del av AI-agentutviklingsteamet vårt!

Før vi begynner med utviklingsarbeidet, er det første steget for å lage en vellykket AI-agentapplikasjon å definere tydelige scenarioer for hvordan vi forventer at brukerne våre skal arbeide med AI-agentene våre.

For denne applikasjonen skal vi ta for oss disse scenarioene:

**Scenario 1**:  En nyansatt begynner i organisasjonen vår og vil vite mer om teamet de har blitt en del av, og hvordan de kan komme i kontakt med det.

**Scenario 2:** En nyansatt vil vite hva som er den beste første oppgaven å begynne å arbeide med.

**Scenario 3:** En nyansatt vil finne læringsressurser og kodeeksempler som kan hjelpe dem med å komme i gang med oppgaven.

## Identifisere verktøyene og tjenestene

Nå som vi har definert disse scenarioene, er neste steg å knytte dem til verktøyene og tjenestene AI-agentene våre trenger for å utføre oppgavene.

Denne prosessen hører inn under kontekstutforming, siden vi skal sørge for at AI-agentene våre har riktig kontekst til riktig tid for å utføre oppgavene.

La oss gå gjennom scenarioene ett for ett og utforme agentene på en god måte ved å liste opp hver agents oppgave, verktøy og ønskede resultater.

![Agentutforming](../../../translated_images/no/agent-design.07edb7ae37f47803.webp)

### Scenario 1 – medarbeidersøkeagent

**Oppgave** -   Svare på spørsmål om ansatte i organisasjonen, for eksempel ansettelsesdato, nåværende team, arbeidssted og siste stilling.

**Verktøy** - Datastore med gjeldende medarbeiderliste og organisasjonskart

**Resultater** - Hente informasjon fra datalageret for å svare på generelle spørsmål om organisasjonen og spesifikke spørsmål om ansatte.

### Scenario 2 – oppgaveanbefalingsagent

**Oppgave** - Basert på den nyansattes utviklererfaring foreslå 1–3 saker som den nyansatte kan arbeide med.

**Verktøy** - GitHub MCP Server for å hente åpne saker og lage en utviklerprofil

**Resultater** - Koble en utviklers nylige, synlige commits til åpne saker i et repositorium de angir. Hvis den tilgjengelige historikken er for kort til å lage en anbefaling, forklare hva som mangler.

### Scenario 3 – kodeassistentagent

**Oppgave** - Basert på de åpne sakene som ble anbefalt av «Oppgaveanbefalingsagenten», undersøke og finne ressurser samt generere kodebiter som kan hjelpe den ansatte.

**Verktøy** - Microsoft Learn MCP for å finne ressurser; en kodingsmodell for å generere tilpassede kodebiter.

**Resultater** - Hvis du ber om mer hjelp med koding, bruker arbeidsflyten Microsoft Learn MCP til å
finne ressurser og overleverer deretter oppgaven til kodingsagenten, som genererer kodebiter med forklaringer.
Det medfølgende kodeeksempelet genererer kode med modellen; det kjører ikke koden i Code
Interpreter.

## Utforme arkitekturen for agentapplikasjonen vår

Nå som vi har definert hver av agentene våre, la oss lage et arkitekturdiagram som hjelper oss med å forstå hvordan agentene samarbeider og fungerer hver for seg, avhengig av oppgaven:

![Agentarkitektur](../../../translated_images/no/agent-architecture.4fd5efa371e77a3c.webp)

I leksjon 2 kjører GitHub-oppgaveanbefaleren separat. Kopier en anbefalt sak inn i onboarding-arbeidsflyten hvis du vil ha hjelp med å undersøke eller kode den. Selve arbeidsflyten ruter mellom spesialistene for ansatte, læring og koding.

## Neste steg

Nå som vi har utformet hver agent og agentsystemet vårt, går vi videre til neste leksjon, der vi skal utvikle hver av disse agentene!

## Ressurser

- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harness med promptagenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring om Microsoft Copilot-harness og robusthet for driftede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med egendefinert motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasjon mellom Microsoft Agent Framework og Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Avvikling av deklarative Foundry-arbeidsflyter og overføring](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Robusthet for driftede agenter med lang kjøretid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Neste:** [Leksjon 2 — Agentutvikling](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->