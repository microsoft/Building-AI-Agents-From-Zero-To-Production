# Lektion 1: Design af AI-agenter

I denne lektion designer du en assistent til en udviklers første uge på arbejdet. Du vælger agenttypen, beslutter, hvem der står for routingen mellem specialisterne, og matcher hver onboardingopgave med de værktøjer og data, den har brug for.

> **Før du starter kurset.** Denne første lektion er konceptuel — der er ingen kode, der skal køres.
> Fra [Lektion 2](../lesson-2-agent-development/README.md) og frem skal du bruge: et **Azure
> abonnement** med adgang til **Microsoft Foundry**, en implementeret **`gpt-5.1` model**
> (`gpt-5-codex` til kodningsopgaver), **Python 3.12+**, og **Azure CLI**
> (`az login`). Se [Det skal du bruge](../README.md#what-you-need) i kursets README for den fulde
> liste og links.

## Hvad er AI-agenter?

![Hvad er AI-agenter?](../../../translated_images/da/what-are-ai-agents.47a544a1d03481ab.webp)

En agent bruger en model og instruktioner til at beslutte, hvordan en opgave skal udføres. Når en ny medarbejder for eksempel spørger »Hvem er leder for mit team?«, bør medarbejderagenten slå svaret op i stedet for at gætte.

- **Model og instruktioner:** Modellen fortolker anmodningen; instruktionerne forklarer dens opgave, og hvornår den skal slå noget op i medarbejderoversigten.
- **Værktøjer:** Et værktøj gør det muligt for agenten at gøre noget uden for modellen, f.eks. søge i en fil eller spørge et API efter åbne issues.
- **Samtaletilstand:** Tilstanden viderefører konteksten mellem beskeder. Det kræver et eksplicit design til lagring og hentning at huske noget på tværs af separate samtaler; det sker ikke automatisk.

<a id="choosing-an-agent-type"></a>

## Valg af agenttype

Før du vælger værktøjer, skal du beslutte, hvor meget af agenten du selv skal stå for. Microsoft beskriver agent
typer inden for hver platform, så en Foundry-promptagent og en deklarativ Microsoft 365-agent
er ikke betegnelser, der kan bruges i flæng. Start med dette spørgsmål om produktion: **hvem står for orkestreringen
og runtime-miljøet — Microsoft eller dig?** Orkestrering er logikken, der vælger det næste modelkald,
værktøj, specialist eller godkendelsestrin. Administreret hosting betyder ikke nødvendigvis, at Microsoft ejer den
logik: En hostet agent kører din kode på infrastruktur, der administreres af Foundry.

### Start med platformen og ansvarsgrænsen

Brug denne oversigt til at matche graden af kontrol med dit onboarding-scenarie i stedet for
som udgangspunkt at vælge den mest fleksible mulighed.

| Platform og mulighed | Det, du leverer | Hvem står for orkestrering og udførelse? | Vælg denne, når |
|---|---|---|---|
| **Foundry Agent Service: promptagent** | En model, instruktioner og understøttede værktøjer, gemt som en versionsstyret konfiguration | Foundry kører agenten og koordinerer dens model og værktøjer; du kalder den via Responses API | Instruktioner og understøttede værktøjer dækker opgaven uden brugerdefineret runtime-kode |
| **Foundry Agent Service: stemmebaseret promptagent** | Stemmeagentens konfiguration | Foundry administrerer orkestreringen; klienter opretter forbindelse via Voice Live | Du har brug for taleinteraktion i realtid uden selv at hoste stemmeorkestreringen |
| **Foundry Agent Service: hostet agent** | Din kode og dit framework, pakket som en container | Du ejer applikationslogikken; Foundry leverer endpoint, identitet, skalering, sessioner og observerbarhed | Du har brug for brugerdefineret orkestrering, middleware, tilstand, forgreninger, menneskelige godkendelser eller arbejdsgange med flere agenter |
| **Microsoft 365 Copilot: deklarativ agent** | Instruktioner, viden og handlinger | Copilot leverer sin orkestrator og sine modeller uden yderligere hosting af en motor | Du vil udvide Copilot inden for dets eksisterende orkestrering og Microsoft 365-kontroller |
| **Microsoft 365 Copilot: brugerdefineret motoragent** | Dine modeller og din orkestrering | Du ejer motoren og sørger for hosting uden for Microsoft 365 | Du har brug for komplekse eller autonome arbejdsgange eller samarbejde mellem agenter |

Dette kursus bruger **Microsoft Foundry**. En hostet agent kan bruge Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK eller et andet framework; containeren er grænsen for implementeringen,
ikke et krav om at bruge et bestemt orkestreringsbibliotek. Robusthed ved langvarige kørsler for hostede
agenter blev generelt tilgængelig den **28. oktober 2026**. Denne tilgængelighed gør ikke alle
applikationer robuste automatisk: Sørg for at medtage håndtering af gendannelse og dublerede handlinger i dit design.

Et andet alternativ er at kalde **Responses API direkte** når din applikation selv ejer
definitionen og ikke har brug for en gemt agentressource. Forveksl ikke dette mønster med implementering af en
versionsstyret promptagent eller en hostet applikation. Deklarative Foundry-arbejdsgange (forhåndsvisning) udgår
den **1. december 2026**; Brug kodebaseret orkestrering med Microsoft til nye brugerdefinerede arbejdsgange
Agent Framework i en hostet agent.

### Betragt Microsoft Copilot-harness som et valg af runtime-miljø

Det **Microsoft Copilot-harness** leverer en agentløkke, der administreres af Microsoft. Den vælger trin, efterhånden som
arbejdet skrider frem, kalder værktøjer, anvender genanvendelige færdigheder, arbejder med filer i en sandkasse og
uddelegerer afgrænsede opgaver til indbyggede underagenter. Det er ikke en fjerde type Foundry-agent.

I Foundry kom harness i **offentlig forhåndsvisning den 28. oktober 2026**. Vælg den til en
**promptagent** der har brug for arbejde i flere trin med værktøjer, færdigheder, filer eller kommandoer, uden at dit
team skal drive løkken. Ressourcetypen er stadig en promptagent, som kaldes via sit agentspecifikke
Responses API-endpoint. Funktionerne omfatter værktøjer til filsystem, shell, webhentning og underagenter,
færdigheder pakket i `SKILL.md` mapper samt kompatible MCP-værktøjer. Hver samtale har et
separat sandkassebaseret arbejdsområde.

> **Vigtigt:** I Foundry skal du kun vælge Microsoft Copilot-harness **(forhåndsvisning)** når du
> opretter agenten; det understøttes ikke at skifte en eksisterende agent. Brug af egen model understøttes ikke
> med dette runtime-miljø. Microsoft anbefaler ikke forhåndsvisningen til produktionsbelastninger.

Sammenlign de to runtime-miljøer i [labøvelsen med gemte agenter](../lesson-2-agent-development/saved-agents/README.md):
Bed først en standard-promptagent om en tjekliste, og bed derefter harness om at gemme en og læse den på næste tur.

Copilot Studio tilbyder også Microsoft Copilot-harness sammen med sit standard-harness.
Oprettelse med naturligt sprog **(forhåndsvisning)** erstatter eksplicit oprettelse af emner; færdigheder erstatter
promptværktøjer, og hooks erstatter emner for livscyklusadfærd. Den omfatter indbygget Code
Interpreter og hukommelse **(forhåndsvisning)**, med forbrugsbaseret fakturering i **Copilot Credits**.
Studios opgradering **(forhåndsvisning)** kan oprette en ny harness-agent ud fra en standardagent; gå ikke
ud fra, at begrænsningerne for valg i Foundry gælder på samme måde på alle platforme.

### Hold produktionsbeslutninger adskilt

Vælg en Microsoft-administreret løkke, når den understøttede funktionalitet er tilstrækkelig. Vælg en hostet agent,
når du selv skal stå for frameworket, orkestreringen, middleware, afhængighederne eller procesmodellen.
Gennemgå i begge tilfælde identiteter, værktøjstilladelser, godkendelsesgrænser, sporing og omkostninger før
implementering. Et administreret runtime-miljø fritager dig ikke for ansvaret for, hvad dine værktøjer gør.

For Microsoft 365-brugere arver deklarative agenter Microsoft 365's sikkerheds-, compliance- og
Responsible AI-kontroller. Brugerdefinerede motoragenter giver dig kontrol, men ansvaret for motorens sikkerhed
og compliance ligger hos dig. Foundry-agenter kan også publiceres til Microsoft
Teams og Microsoft 365 Copilot: Hvor brugerne møder en agent, afgør ikke, hvem der ejer dens motor.

> **Vigtigt:** Vil du have Microsoft til at køre beslutningsløkken? Vælg en deklarativ agent eller en Foundry-
> promptagent; overvej Copilot-harness **(forhåndsvisning)** i Foundry, men kun hvis du accepterer dens
> vilkår for forhåndsvisningen. Skal du selv eje løkken? Vælg en brugerdefineret motoragent eller en hostet Foundry-agent.

### Hvorfor dette kursus bruger en hostet agent

Din Developer Onboarding Agent dækker ansvarsområderne **Employee Search**, **Task Recommendation** og
**Code Assistant** Microsoft Agent Framework lader dig selv stå for deres routing,
overdragelser og orkestrering med flere agenter i stedet for at være afhængig af en fast administreret løkke. **Derfor
implementerer lektion 4 en hostet agent.** Implementeringen starter bevidst med én agent, der bruger værktøjer, og som dækker medarbejdersøgning, læring og kodning, ikke hele arbejdsgangen med specialister; lektion 2–3
lærer dig om overdragelser, og lektion 7 tilføjer forbundne agenter. En hostet agent giver mulighed for senere brugerdefineret
orkestrering uden at kræve, at du selv administrerer hostinginfrastrukturen.
En hostet agent giver mulighed for senere brugerdefineret orkestrering uden at kræve, at du selv administrerer hostinginfrastrukturen.

## Vores anvendelsesscenarie for AI-agenter

![Hvad bygger vi?](../../../translated_images/da/what-are-we-building.1ff3b9a752eb8570.webp)

I dette kursus bygger vi en AI-agentapplikation, der hjælper nye udviklere med at blive onboardet i vores AI Agent Development Team!

Før vi går i gang med udviklingsarbejdet, er det første skridt til at skabe en vellykket AI-agentapplikation at definere tydelige scenarier for, hvordan vi forventer, at brugerne arbejder med vores AI-agenter.

I denne applikation arbejder vi med følgende scenarier:

**Scenarie 1**:  En ny medarbejder starter i organisationen og vil gerne vide mere om det team, vedkommende er blevet en del af, og hvordan man kommer i kontakt med teamet.

**Scenarie 2:** En ny medarbejder vil gerne vide, hvilken opgave der vil være bedst at starte med.

**Scenarie 3:** En ny medarbejder vil gerne finde læringsressourcer og kodeeksempler, der kan hjælpe med at komme i gang med opgaven.

## Identifikation af værktøjer og tjenester

Nu hvor vi har oprettet disse scenarier, er næste skridt at knytte dem til de værktøjer og tjenester, som vores AI-agenter skal bruge for at løse opgaverne.

Denne proces hører under kontekstteknik, da vi vil fokusere på at sikre, at vores AI-agenter har den rette kontekst på det rette tidspunkt til at løse opgaverne.

Lad os gennemgå scenarierne et ad gangen og anvende et godt agentdesign ved at beskrive hver agents opgave, værktøjer og ønskede resultater.

![Agentdesign](../../../translated_images/da/agent-design.07edb7ae37f47803.webp)

### Scenarie 1 – medarbejdersøgningsagent

**Opgave** - Besvare spørgsmål om organisationens medarbejdere, f.eks. startdato, nuværende team, placering og seneste stilling.

**Værktøjer** - Datastore med den aktuelle medarbejderliste og organisationsdiagrammet

**Resultater** - Kunne hente oplysninger fra datastoren for at besvare generelle spørgsmål om organisationen og specifikke spørgsmål om medarbejdere.

### Scenarie 2 – opgaveanbefalingsagent

**Opgave** - Foreslå 1-3 issues, som den nye medarbejder kan arbejde på, baseret på vedkommendes erfaring som udvikler.

**Værktøjer** - GitHub MCP Server til at hente åbne issues og opbygge en udviklerprofil

**Resultater** - Matche en udviklers seneste synlige commits med åbne issues i et repository, som vedkommende angiver. Hvis den tilgængelige historik er for kort til at kunne give en anbefaling, skal det forklares, hvad der mangler.

### Scenarie 3 – kodeassistentagent

**Opgave** - Undersøge de åbne issues, som agenten »Task Recommendation« har anbefalet, og levere ressourcer og generere kodestykker, der kan hjælpe medarbejderen.

**Værktøjer** - Microsoft Learn MCP til at finde ressourcer; en kodningsmodel til at generere tilpassede kodestykker.

**Resultater** - Hvis du beder om yderligere hjælp til kodning, bruger arbejdsgangen Microsoft Learn MCP til at
finde ressourcer og overdrager derefter opgaven til kodningsagenten, som genererer kodestykker med forklaringer.
Det medfølgende kodningseksempel genererer kode med modellen; det kører ikke koden i Code
Interpreter.

## Arkitektur for vores agentapplikation

Nu hvor vi har defineret hver af vores agenter, lad os oprette et arkitekturdiagram, der hjælper os med at forstå, hvordan hver agent arbejder sammen med de andre eller separat, afhængigt af opgaven:

![Agentarkitektur](../../../translated_images/da/agent-architecture.4fd5efa371e77a3c.webp)

I lektion 2 kører GitHub-opgaveanbefaleren separat. Kopiér et anbefalet issue ind i onboardingarbejdsgangen, hvis du vil have hjælp til at undersøge eller kode det. Selve arbejdsgangen ruter mellem specialisterne inden for medarbejdersøgning, læring og kodning.

## Næste trin

Nu hvor vi har designet hver agent og vores agentsystem, går vi videre til næste lektion, hvor vi udvikler hver af disse agenter!

## Ressourcer

- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harness med promptagenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harness og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og brugerdefinerede motoragenter til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Udfasning og migrering af deklarative Foundry-arbejdsgange](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Robusthed for hostede agenter med langvarige kørsler](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Næste:** [Lektion 2 — Agentudvikling](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->