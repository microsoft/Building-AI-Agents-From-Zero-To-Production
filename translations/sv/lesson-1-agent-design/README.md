# Lektion 1: Design av AI-agenter

I den här lektionen utformar du en assistent för en utvecklares första arbetsvecka. Du väljer agenttyp, bestämmer vem som ansvarar för routningen mellan specialister och matchar varje introduktionsuppgift med de verktyg och data som behövs.

> **Innan du börjar kursen.** Den här första lektionen är konceptuell – det finns ingen kod att köra.
> Från [Lektion 2](../lesson-2-agent-development/README.md) och framåt behöver du: en **Azure
> prenumeration** med åtkomst till **Microsoft Foundry**, en distribuerad **`gpt-5.1` modell**
> (`gpt-5-codex` för kodningsuppgifter), **Python 3.12+**, och **Azure CLI**
> (`az login`). Se [Vad du behöver](../README.md#what-you-need) i kursens README för den fullständiga
> listan och länkarna.

## Vad är AI-agenter?

![Vad är AI-agenter?](../../../translated_images/sv/what-are-ai-agents.47a544a1d03481ab.webp)

En agent använder en modell och instruktioner för att avgöra hur en uppgift ska utföras. Om en nyanställd till exempel frågar ”Vem leder mitt team?” ska medarbetaragenten slå upp svaret, inte gissa.

- **Modell och instruktioner:** Modellen tolkar frågan; instruktionerna beskriver dess uppgift och när den ska rådfråga katalogen.
- **Verktyg:** Ett verktyg gör att agenten kan utföra något utanför modellen, till exempel söka i en fil eller fråga ett API efter öppna ärenden.
- **Konversationstillstånd:** Tillståndet bevarar sammanhang mellan turer. Att komma ihåg något mellan separata konversationer kräver en uttrycklig lösning för lagring och hämtning; det sker inte automatiskt.

## Välja en agenttyp

Innan du väljer verktyg bör du bestämma hur mycket av agenten du själv behöver ansvara för. Microsoft beskriver agent
typer inom respektive plattform, så en Foundry-promptagent och en deklarativ Microsoft 365-agent
är inte utbytbara benämningar. Börja med den här produktionsfrågan: **vem ansvarar för orkestreringen
och körmiljön – Microsoft eller du?** Orkestrering är logiken som väljer nästa modellanrop,
verktyg, specialist eller godkännandesteg. Hanterad värdtjänst innebär inte nödvändigtvis att Microsoft äger den
logiken: en värdbaserad agent kör din kod på infrastruktur som hanteras av Foundry.

### Börja med plattformen och ansvarsgränsen

Använd den här översikten för att matcha graden av kontroll med ditt introduktionsscenario, i stället för att
som standard välja det mest flexibla alternativet.

| Plattform och alternativ | Det du tillhandahåller | Vem ansvarar för orkestrering och körning? | Välj det när |
|---|---|---|---|
| **Foundry Agent Service: promptagent** | En modell, instruktioner och verktyg som stöds, sparade som en versionshanterad konfiguration | Foundry kör agenten och samordnar dess modell och verktyg; du anropar den via Responses API | Instruktionerna och verktygen som stöds räcker för uppgiften, utan anpassad körningskod |
| **Foundry Agent Service: röstbaserad promptagent** | Röstagentens konfiguration | Foundry hanterar orkestreringen; klienter ansluter via Voice Live | Du behöver talinteraktion i realtid utan att själv vara värd för röstorkestreringen |
| **Foundry Agent Service: värdbaserad agent** | Din kod och ditt ramverk, paketerade som en container | Du äger applikationslogiken; Foundry tillhandahåller slutpunkten, identiteten, skalningen, sessionerna och observerbarheten | Du behöver anpassad orkestrering, mellanprogramvara, tillstånd, förgreningar, mänskliga godkännanden eller arbetsflöden med flera agenter |
| **Microsoft 365 Copilot: deklarativ agent** | Instruktioner, kunskap och åtgärder | Copilot tillhandahåller sin orkestrerare och sina modeller utan extra värdtjänst för en motor | Du vill utöka Copilot inom dess befintliga orkestrering och Microsoft 365-kontroller |
| **Microsoft 365 Copilot: agent med anpassad motor** | Dina modeller och din orkestrering | Du äger motorn och ordnar värdtjänst utanför Microsoft 365 | Du behöver komplexa eller autonoma arbetsflöden eller samarbete mellan agenter |

Den här kursen använder **Microsoft Foundry**. En värdbaserad agent kan använda Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK eller ett annat ramverk; containern utgör distributionsgränsen,
inte ett krav på att använda ett visst orkestreringsbibliotek. Motståndskraft för långvariga värdbaserade
agenter blev allmänt tillgänglig den **28 oktober 2026**. Den tillgängligheten gör inte automatiskt alla
applikationer motståndskraftiga: ta med återställning och hantering av dubbla åtgärder i din utformning.

Att anropa **Responses API direkt** är ett annat alternativ när din applikation äger
definitionen och inte behöver en sparad agentresurs. Blanda inte ihop det mönstret med att distribuera en
versionshanterad promptagent eller en värdbaserad applikation. Deklarativa Foundry-arbetsflöden (i förhandsversion) avvecklades
den **1 december 2026**; för nya anpassade arbetsflöden; använd kodbaserad orkestrering med Microsoft
Agent Framework i en värdbaserad agent.

### Se Microsoft Copilot-harnessen som ett val av körmiljö

Microsoft **Copilot-harnessen** tillhandahåller en agentloop som hanteras av Microsoft. Den väljer steg medan
arbetet fortskrider, anropar verktyg, använder återanvändbara färdigheter, arbetar med filer i en sandlåda och
delegerar avgränsat arbete till inbyggda underagenter. Den är inte en fjärde Foundry-agenttyp.

I Foundry gick harnessen in i **offentlig förhandsversion den 28 oktober 2026**. Välj den för en
**promptagent** som behöver flerstegsarbete med verktyg, färdigheter, filer eller kommandon utan att ditt
team behöver driva loopen. Resursen förblir en promptagent som anropas via dess agentspecifika
Responses API-slutpunkt. Funktionerna omfattar verktyg för filsystem, skal, webbhämtning och underagenter,
färdigheter paketerade i `SKILL.md` mappar samt kompatibla MCP-verktyg. Varje konversation har en
separat arbetsyta i en sandlåda.

> **Viktig punkt:** I Foundry väljer du Microsoft Copilot-harnessen **(i förhandsversion)** endast när du
> skapar agenten; det går inte att byta en befintlig agent. Ta med egen modell stöds inte
> med den här körmiljön. Microsoft rekommenderar inte förhandsversionen för produktionsarbetsbelastningar.

Jämför de två körmiljöerna i [labben med sparade agenter](../lesson-2-agent-development/saved-agents/README.md):
be först en standardpromptagent om en checklista och be sedan harnessen spara en och läsa den vid nästa tur.

Copilot Studio erbjuder också Microsoft Copilot-harnessen bredvid sin standardharness.
Skapande med naturligt språk **(i förhandsversion)** ersätter uttryckligt skapande av ämnen; färdigheter ersätter
promptverktyg och hooks ersätter ämnen för livscykelbeteende. Den omfattar inbyggd kod
tolkare och minne **(i förhandsversion)**, med användningsbaserad fakturering i **Copilot Credits**.
Studios uppgradering **(i förhandsversion)** kan skapa en ny harness-agent från en standardagent; utgå inte
från att Foundrys urvalsbegränsningar gäller likadant på alla plattformar.

### Håll produktionsbeslut åtskilda

Välj en loop som hanteras av Microsoft när de funktioner som stöds räcker. Välj en värdbaserad agent
när du behöver äga ramverket, orkestreringen, mellanprogramvaran, beroendena eller processmodellen.
Granska i båda fallen identiteter, verktygsbehörigheter, godkännandegränser, spårning och kostnader före
distribution. En hanterad körmiljö befriar dig inte från ansvar för vad dina verktyg gör.

Deklarativa agenter ärver Microsoft 365-säkerhets-, efterlevnads- och
ansvarsfulla AI-kontroller för Microsoft 365-användare. Anpassade motoragenter ger dig kontroll, men ansvaret för motorns säkerhet
och efterlevnad ligger hos dig. Foundry-agenter kan också publiceras till Microsoft
Teams och Microsoft 365 Copilot: var användarna möter en agent avgör inte vem som äger dess motor.

> **Viktig punkt:** Vill du att Microsoft ska köra beslutsloopen? Välj en deklarativ agent eller en Foundry
> promptagent; överväg Copilot-harnessen **(i förhandsversion)** i Foundry först när du har godkänt dess
> villkor för förhandsversionen. Behöver du äga loopen? Välj en agent med anpassad motor eller en värdbaserad Foundry-agent.

### Varför kursen använder en värdbaserad agent

Din utvecklarintroduktionsagent omfattar ansvarsområdena **Medarbetarsökning**, **Uppgiftsrekommendation** och
**Kodassistent** Microsoft Agent Framework låter dig äga deras routning,
överlämningar och orkestrering av flera agenter, i stället för att vara beroende av en fast hanterad loop. **Det är
därför lektion 4 distribuerar en värdbaserad agent.** Distributionen börjar medvetet med en enda agent som använder verktyg och täcker medarbetarsökning, lärande och kodning, inte hela specialistarbetsflödet; lektion 2–3
lär ut överlämningar och lektion 7 lägger till sammankopplade jämlika agenter. En värdbaserad agent bevarar den vägen till anpassad
orkestrering utan att du själv behöver hantera värdinfrastrukturen.
Användningsfallet för vår AI-agent

## Vad bygger vi?

![Vad bygger vi?](../../../translated_images/sv/what-are-we-building.1ff3b9a752eb8570.webp)

I den här kursen ska vi bygga en AI-agentapplikation som hjälper nya utvecklare att komma in i vårt AI-agentutvecklingsteam!

Innan vi börjar utveckla är det första steget för att skapa en framgångsrik AI-agentapplikation att definiera tydliga scenarier för hur vi förväntar oss att användarna ska arbeta med våra AI-agenter.

För den här applikationen arbetar vi med följande scenarier:

**Scenario 1**:  En ny medarbetare börjar hos oss och vill veta mer om teamet hen har anslutit sig till och hur hen kan få kontakt med dem.

**Scenario 2:** En ny medarbetare vill veta vilken som vore den bästa första uppgiften att börja arbeta med.

**Scenario 3:** En ny medarbetare vill hitta lärresurser och kodexempel som hjälper hen att komma igång med uppgiften.

## Identifiera verktygen och tjänsterna

Nu när vi har skapat de här scenarierna är nästa steg att koppla dem till de verktyg och tjänster som våra AI-agenter behöver för att slutföra uppgifterna.

Den här processen hör till kategorin kontextteknik, eftersom vi kommer att fokusera på att se till att våra AI-agenter har rätt sammanhang vid rätt tidpunkt för att slutföra uppgifterna.

Vi går igenom scenarierna ett i taget och utformar agenterna på ett genomtänkt sätt genom att lista varje agents uppgift, verktyg och önskade resultat.

![Agentdesign](../../../translated_images/sv/agent-design.07edb7ae37f47803.webp)

### Scenario 1 – Medarbetarsökningsagent

**Uppgift** -   Besvara frågor om medarbetare i organisationen, till exempel anställningsdatum, nuvarande team, plats och senaste befattning.

**Verktyg** - Databas med aktuell medarbetarlista och organisationsschema

**Resultat** - Kunna hämta information från databasen för att besvara allmänna frågor om organisationen och specifika frågor om medarbetare.

### Scenario 2 – Uppgiftsrekommendationsagent

**Uppgift** - Utifrån den nyanställdas erfarenhet som utvecklare föreslå 1–3 ärenden som den nyanställda kan arbeta med.

**Verktyg** - GitHub MCP Server för att hämta öppna ärenden och skapa en utvecklarprofil

**Resultat** - Matcha en utvecklares nyligen gjorda och synliga incheckningar med öppna ärenden i ett angivet kodförråd. Om den tillgängliga historiken är för kort för att ge en rekommendation ska du förklara vad som saknas.

### Scenario 3 – Kodassistentagent

**Uppgift** - Utifrån de öppna ärenden som rekommenderats av ”Uppgiftsrekommendationsagenten”, undersöka och tillhandahålla resurser samt skapa kodsnuttar som hjälper medarbetaren.

**Verktyg** - Microsoft Learn MCP för att hitta resurser; en kodningsmodell för att skapa anpassade kodsnuttar.

**Resultat** - Om du ber om ytterligare kodningshjälp använder arbetsflödet Microsoft Learn MCP för att
hitta resurser och lämnar sedan över till kodningsagenten för att skapa kodsnuttar med förklaringar.
Det medföljande kodexemplet genererar kod med modellen; det kör inte den koden i Code
Interpreter.

## Utforma vår agentapplikation

Nu när vi har definierat var och en av våra agenter kan vi skapa ett arkitekturdiagram som hjälper oss förstå hur agenterna samarbetar och arbetar separat beroende på uppgiften:

![Agentarkitektur](../../../translated_images/sv/agent-architecture.4fd5efa371e77a3c.webp)

I lektion 2 körs GitHub-uppgiftsrekommendationen separat. Kopiera ett rekommenderat ärende till introduktionsarbetsflödet om du vill ha hjälp med att undersöka eller koda det. Själva arbetsflödet routar mellan specialisterna för medarbetare, lärande och kodning.

## Nästa steg

Nu när vi har utformat varje agent och vårt agentsystem går vi vidare till nästa lektion, där vi utvecklar var och en av agenterna.!

## Resurser

- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harnessen med promptagenter (i förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelande om Microsoft Copilot-harnessen och motståndskraft för värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter och agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration mellan Microsoft Agent Framework och Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Avveckling och migrering av deklarativa Foundry-arbetsflöden](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Motståndskraft för långvariga värdbaserade agenter](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Nästa:** [Lektion 2 — Agentutveckling](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->