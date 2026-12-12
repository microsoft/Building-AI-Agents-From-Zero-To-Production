# Lektion 1: Design af AI-agenter

I denne lektion designer du en assistent til en udviklers første uge på arbejdet. Du vælger agenttypen, beslutter, hvem der styrer routingen mellem specialister, og knytter hver onboardingopgave til de værktøjer og data, den kræver.

> **Før du starter kurset.** Denne første lektion er konceptuel – der er ingen kode, der skal køres.
> Fra [Lektion 2](../lesson-2-agent-development/README.md) og frem skal du bruge: et **Azure
> abonnement** med adgang til **Microsoft Foundry**, en udrullet **`gpt-5.1` model**
> (`gpt-5-codex` til kodningsopgaver), **Python 3.12+**, og **Azure CLI**
> (`az login`). Se [Det skal du bruge](../README.md#what-you-need) i kursets README for den fulde
> liste og links.

## Hvad er AI-agenter?

![Hvad er AI-agenter?](../../../translated_images/da/what-are-ai-agents.47a544a1d03481ab.webp)

En agent bruger en model og instruktioner til at beslutte, hvordan en opgave skal udføres. Når en ny medarbejder for eksempel spørger »Hvem leder mit team?«, skal medarbejderagenten slå svaret op i stedet for at gætte.

- **Model og instruktioner:** Modellen fortolker anmodningen, og instruktionerne forklarer dens opgave, og hvornår den skal slå noget op i medarbejderkataloget.
- **Værktøjer:** Et værktøj lader agenten gøre noget uden for modellen, f.eks. søge i en fil eller bede et API om åbne problemer.
- **Samtaletilstand:** Tilstanden viderefører konteksten mellem samtaleturene. Det kræver et eksplicit design af lagring og hentning at huske noget på tværs af separate samtaler; det sker ikke automatisk.

## Valg af agenttype

Før du vælger værktøjer, skal du beslutte, hvor meget af agenten du selv skal eje. Microsoft beskriver agent
typer inden for hver platform, så en promptagent i Foundry og en deklarativ agent i Microsoft 365
er ikke udskiftelige betegnelser. Start med dette spørgsmål om produktion: **hvem ejer orkestreringen
og kørselsmiljøet – Microsoft eller dig?** Orkestrering er den logik, der vælger det næste modelkald,
værktøj, specialist eller godkendelsestrin. Administreret hosting betyder ikke nødvendigvis, at Microsoft ejer den
logik: En hostet agent kører din kode på infrastruktur, der administreres af Foundry.

### Start med platformen og ejerskabsgrænsen

Brug denne oversigt til at matche graden af kontrol med dit onboarding-scenarie i stedet for
som standard at vælge den mest fleksible mulighed.

| Platform og mulighed | Det, du leverer | Hvem ejer orkestreringen og udførelsen? | Vælg den, når |
|---|---|---|---|
| **Foundry Agent Service: promptagent** | En model, instruktioner og understøttede værktøjer gemt som en versionsstyret konfiguration | Foundry kører agenten og koordinerer dens model og værktøjer; du kalder den via Responses API | Instruktionerne og de understøttede værktøjer dækker opgaven, og der kræves ingen tilpasset kørselskode |
| **Foundry Agent Service: stemmebaseret promptagent** | Stemmeagentens konfiguration | Foundry administrerer orkestreringen; klienter opretter forbindelse via Voice Live | Du har brug for taleinteraktion i realtid uden selv at hoste stemmeorkestreringen |
| **Foundry Agent Service: hostet agent** | Din kode og dit framework pakket som en container | Du ejer applikationslogikken; Foundry leverer endpoint, identitet, skalering, sessioner og observerbarhed | Du har brug for tilpasset orkestrering, middleware, tilstand, forgrening, menneskelige godkendelser eller arbejdsgange med flere agenter |
| **Microsoft 365 Copilot: deklarativ agent** | Instruktioner, viden og handlinger | Copilot leverer sin orkestrator og sine modeller uden behov for hosting af en ekstra motor | Du vil udvide Copilot inden for dets eksisterende orkestrering og Microsoft 365-kontroller |
| **Microsoft 365 Copilot: agent med tilpasset motor** | Dine modeller og din orkestrering | Du ejer motoren og sørger for hosting uden for Microsoft 365 | Du har brug for komplekse eller autonome arbejdsgange eller samarbejde mellem agenter |

Dette kursus bruger **Microsoft Foundry**. En hostet agent kan bruge Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK eller et andet framework; containeren er grænsen for udrulning,
ikke et krav om at bruge et bestemt orkestreringsbibliotek. Modstandsdygtighed ved langvarige kørsler for hostede
agenter blev generelt tilgængelig den **28. oktober 2026**. Denne tilgængelighed gør ikke automatisk alle
applikationer modstandsdygtige: Sørg for at indarbejde håndtering af genoprettelse og dublerede handlinger i dit design.

At kalde **Responses API direkte** er en anden mulighed, når din applikation ejer
definitionen og ikke har brug for en gemt agentressource. Forveksl ikke dette mønster med at udrulle en
versionsstyret promptagent eller en hostet applikation. Deklarative arbejdsgange i Foundry (forhåndsvisning) udgår
den **1. december 2026**; Til nye tilpassede arbejdsgange skal du bruge kodebaseret orkestrering med Microsoft
Agent Framework i en hostet agent.

### Betragt Microsoft Copilot-harnessen som et valg af kørselsmiljø

Den **Microsoft Copilot-harness** leverer en agentløkke, der administreres af Microsoft. Den vælger trin, efterhånden som
arbejdet skrider frem, kalder værktøjer, anvender genanvendelige færdigheder, arbejder med filer i en sandkasse og
overdrager afgrænsede opgaver til indbyggede underagenter. Det er ikke en fjerde agenttype i Foundry.

I Foundry gik harnessen ind i **offentlig forhåndsvisning den 28. oktober 2026**. Vælg den til en
**promptagent** med behov for arbejde i flere trin med værktøjer, færdigheder, filer eller kommandoer, uden at dit
team selv skal drive løkken. Ressourcen forbliver en promptagent, der kaldes via sit agentspecifikke
Responses API-endpoint. Dens funktioner omfatter filsystem-, shell-, webhentnings- og underagentværktøjer,
færdigheder pakket i `SKILL.md` mapper samt kompatible MCP-værktøjer. Hver samtale har et
separat arbejdsområde i en sandkasse.

> **Vigtigt:** I Foundry skal du kun vælge Microsoft Copilot-harnessen **(til forhåndsvisning)** når du
> opretter agenten; det understøttes ikke at skifte en eksisterende agent. Brug af egen model understøttes ikke
> med dette kørselsmiljø. Microsoft anbefaler ikke forhåndsvisningen til produktionsbelastninger.

Sammenlign de to kørselsmiljøer i det [gemte agentlaboratorium](../lesson-2-agent-development/saved-agents/README.md):
bed først en standardpromptagent om en tjekliste, og bed derefter harnessen om at gemme en og læse den på næste tur.

Copilot Studio tilbyder også Microsoft Copilot-harnessen sammen med sin standardharness.
Forfatning med naturligt sprog **(forhåndsvisning)** erstatter eksplicit oprettelse af emner; færdigheder erstatter
promptværktøjer, og hooks erstatter emner til livscyklusadfærd. Den omfatter indbygget Code
Interpreter og hukommelse **(forhåndsvisning)**, med forbrugsbaseret fakturering i **Copilot Credits**.
Studios opgradering **(forhåndsvisning)** kan oprette en ny harness-agent ud fra en standardagent; gå ikke
ud fra, at begrænsningerne for valg i Foundry gælder på samme måde på tværs af platforme.

### Hold produktionsbeslutninger adskilt

Vælg en Microsoft-administreret løkke, når den understøttede adfærd er tilstrækkelig. Vælg en hostet agent,
når du selv skal eje framework, orkestrering, middleware, afhængigheder eller procesmodel.
Gennemgå i begge tilfælde identiteter, værktøjstilladelser, godkendelsesgrænser, sporing og omkostninger før
udrulning. Et administreret kørselsmiljø fritager dig ikke for ansvaret for, hvad dine værktøjer gør.

Deklarative agenter til Microsoft 365-brugere arver Microsoft 365's kontroller for sikkerhed, overholdelse og
ansvarlig AI. Agenter med tilpasset motor giver dig kontrol, men ansvaret for motorens sikkerhed
og overholdelse ligger hos dig. Foundry-agenter kan også publiceres til Microsoft
Teams og Microsoft 365 Copilot: Hvor brugerne møder en agent, afgør ikke, hvem der ejer dens motor.

> **Vigtigt:** Vil du have Microsoft til at køre beslutningsløkken? Vælg en deklarativ agent eller en Foundry-
> promptagent; overvej Copilot-harnessens **(forhåndsvisning)** i Foundry, men kun hvis du accepterer dens
> vilkår for forhåndsvisning. Skal du selv eje løkken? Vælg en agent med tilpasset motor eller en hostet agent i Foundry.

### Hvorfor dette kursus bruger en hostet agent

Din udvikler-onboardingagent spænder over ansvarsområderne **medarbejdersøgning**, **opgaveanbefaling** og
**kodeassistent.** Microsoft Agent Framework lader dig selv styre deres routing,
overdragelser og orkestrering af flere agenter i stedet for at være afhængig af en fast administreret løkke. **Det er
grunden til, at lektion 4 udruller en hostet agent.** Udrulningen starter bevidst med én agent, der bruger værktøjer, og som dækker medarbejdersøgning, læring og kodning – ikke hele specialistarbejdsgangen. Lektion 2–3
lærer dig om overdragelser, og lektion 7 tilføjer netværksforbundne agenter. En hostet agent bevarer vejen til tilpasset
orkestrering uden at kræve, at du selv administrerer hostinginfrastrukturen.
samtidig med at du slipper for selv at administrere hostinginfrastrukturen.

## Vores anvendelsesscenarie for AI-agenter

![Hvad bygger vi?](../../../translated_images/da/what-are-we-building.1ff3b9a752eb8570.webp)

I dette kursus bygger vi en AI-agentapplikation, der hjælper nye udviklere med at blive onboardet til vores AI-agentudviklingsteam!

Før vi går i gang med udviklingen, er det første skridt til at skabe en vellykket AI-agentapplikation at definere klare scenarier for, hvordan vi forventer, at brugerne arbejder med vores AI-agenter.

I denne applikation arbejder vi med følgende scenarier:

**Scenarie 1**:  En ny medarbejder starter i vores organisation og vil gerne vide mere om det team, vedkommende er blevet en del af, og hvordan man kommer i kontakt med teamet.

**Scenarie 2:** En ny medarbejder vil gerne vide, hvilken opgave det vil være bedst at starte med.

**Scenarie 3:** En ny medarbejder vil finde læringsressourcer og kodeeksempler, der kan hjælpe vedkommende med at komme i gang med opgaven.

## Identifikation af værktøjer og tjenester

Nu, hvor vi har oprettet disse scenarier, er næste skridt at knytte dem til de værktøjer og tjenester, som vores AI-agenter skal bruge for at løse opgaverne.

Denne proces hører under kategorien kontekstteknik, da vi vil fokusere på at sikre, at vores AI-agenter har den rette kontekst på det rette tidspunkt til at løse opgaverne.

Lad os gennemgå scenarierne et ad gangen og udforme agenterne godt ved at angive hver agents opgave, værktøjer og ønskede resultater.

![Agentdesign](../../../translated_images/da/agent-design.07edb7ae37f47803.webp)

### Scenarie 1 – medarbejdersøgningsagent

**Opgave** - Besvar spørgsmål om organisationens medarbejdere, f.eks. ansættelsesdato, nuværende team, placering og seneste stilling.

**Værktøjer** - Datalager med den aktuelle medarbejderliste og organisationsdiagram

**Resultater** - Kan hente oplysninger fra datalageret for at besvare generelle spørgsmål om organisationen og specifikke spørgsmål om medarbejdere.

### Scenarie 2 – opgaveanbefalingsagent

**Opgave** - Foreslå 1-3 problemer, som den nye medarbejder kan arbejde på, baseret på vedkommendes erfaring som udvikler.

**Værktøjer** - GitHub MCP Server til at hente åbne problemer og opbygge en udviklerprofil

**Resultater** - Knyt en udviklers seneste synlige commits til åbne problemer i et repository, som vedkommende angiver. Hvis den tilgængelige historik er for kort til at komme med en anbefaling, skal agenten forklare, hvad der mangler.

### Scenarie 3 – kodeassistentagent

**Opgave** - Undersøg og lever ressourcer, og generér kodestykker for at hjælpe medarbejderen på baggrund af de åbne problemer, som »Opgaveanbefalingsagenten« har anbefalet.

**Værktøjer** - Microsoft Learn MCP til at finde ressourcer; en kodningsmodel til at generere tilpassede kodestykker.

**Resultater** - Hvis du beder om yderligere hjælp til kodning, bruger arbejdsgangen Microsoft Learn MCP til at
finde ressourcer og overdrager derefter opgaven til kodningsagenten, som genererer kodestykker med forklaringer.
Det medfølgende kodningseksempel genererer kode med modellen; det kører ikke koden i Code
Interpreter.

## Arkitektur for vores agentapplikation

Nu, hvor vi har defineret hver af vores agenter, kan vi oprette et arkitekturdiagram, der hjælper os med at forstå, hvordan agenterne arbejder sammen og hver for sig afhængigt af opgaven:

![Agentarkitektur](../../../translated_images/da/agent-architecture.4fd5efa371e77a3c.webp)

I lektion 2 kører GitHub-opgaveanbefaleren separat. Kopiér et anbefalet problem ind i onboardingarbejdsgangen, hvis du vil have hjælp til at undersøge eller kode det. Selve arbejdsgangen ruter mellem medarbejder-, lærings- og kodningsspecialisterne.

## Næste skridt

Nu, hvor vi har designet hver agent og vores agentsystem, går vi videre til næste lektion, hvor vi udvikler hver af disse agenter!

## Ressourcer

- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harnessen med promptagenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harness og modstandsdygtighed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter i Copilot Studio, der drives af Microsoft Copilot-harnessen](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med tilpasset motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Udfasning og migrering af deklarative arbejdsgange i Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Modstandsdygtighed for hostede agenter med langvarige kørsler](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Næste:** [Lektion 2 – Agentudvikling](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->