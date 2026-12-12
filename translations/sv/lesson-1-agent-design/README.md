# Lektion 1: AI-agentdesign

I den här lektionen utformar du en assistent för en utvecklares första arbetsvecka. Du väljer agenttyp, bestämmer vem som ansvarar för routningen mellan specialister och matchar varje introduktionsuppgift med de verktyg och data som behövs.

> **Innan du börjar kursen.** Den här första lektionen är konceptuell – det finns ingen kod att köra.
> Från [Lektion 2](../lesson-2-agent-development/README.md) och framåt behöver du: en **Azure
> -prenumeration** med åtkomst till **Microsoft Foundry**, en distribuerad **`gpt-5.1` modell**
> (`gpt-5-codex` för kodningsuppgifter), **Python 3.12+**, och **Azure CLI**
> (`az login`). Se [Vad du behöver](../README.md#what-you-need) i kursens README för hela
> listan och länkarna.

## Vad är AI-agenter?

![Vad är AI-agenter?](../../../translated_images/sv/what-are-ai-agents.47a544a1d03481ab.webp)

En agent använder en modell och instruktioner för att avgöra hur en uppgift ska utföras. Om en nyanställd till exempel frågar ”Vem leder mitt team?” bör medarbetaragenten slå upp svaret i stället för att gissa.

- **Modell och instruktioner:** Modellen tolkar förfrågan; instruktionerna förklarar dess uppgift och när den ska konsultera katalogen.
- **Verktyg:** Ett verktyg låter agenten göra något utanför modellen, till exempel söka i en fil eller fråga ett API efter öppna ärenden.
- **Konversationstillstånd:** Tillståndet för vidare kontext mellan turer. Att komma ihåg något mellan separata konversationer kräver en uttrycklig utformning för lagring och hämtning; det sker inte automatiskt.

## Välja en agenttyp

Innan du väljer verktyg bör du bestämma hur mycket av agenten du själv behöver ansvara för. Microsoft beskriver agent
typer inom varje plattform, så en promptagent i Foundry och en deklarativ Microsoft 365-agent
är inte utbytbara benämningar. Börja med den här produktionsfrågan: **vem ansvarar för orkestreringen
och körmiljön – Microsoft eller du?** Orkestrering är logiken som väljer nästa modellanrop,
verktyg, specialist eller godkännandesteg. Att en lösning hanteras betyder inte nödvändigtvis att Microsoft äger den
logiken: en värdbaserad agent kör din kod på infrastruktur som hanteras av Foundry.

### Börja med plattformen och ansvarsgränsen

Använd den här översikten för att anpassa graden av kontroll till ditt introduktionsscenario i stället för att
som standard välja det mest flexibla alternativet.

| Plattform och alternativ | Vad du tillhandahåller | Vem ansvarar för orkestrering och körning? | Välj det när |
|---|---|---|---|
| **Foundry Agent Service: promptagent** | En modell, instruktioner och verktyg som stöds, sparade som en versionshanterad konfiguration | Foundry kör agenten och samordnar dess modell och verktyg; du anropar den via Responses API | Instruktionerna och verktygen som stöds räcker för uppgiften, utan anpassad körningskod |
| **Foundry Agent Service: röstbaserad promptagent** | Röstagentens konfiguration | Foundry hanterar orkestreringen; klienter ansluter via Voice Live | Du behöver talinteraktion i realtid utan att vara värd för röstorkestreringen |
| **Foundry Agent Service: värdbaserad agent** | Din kod och ditt ramverk, paketerade som en container | Du äger programlogiken; Foundry tillhandahåller slutpunkten, identiteten, skalningen, sessionerna och observerbarheten | Du behöver anpassad orkestrering, mellanprogramvara, tillstånd, förgreningar, mänskliga godkännanden eller arbetsflöden med flera agenter |
| **Microsoft 365 Copilot: deklarativ agent** | Instruktioner, kunskap och åtgärder | Copilot tillhandahåller sin orkestrerare och sina modeller, utan extra värdhantering för en motor | Du vill utöka Copilot inom dess befintliga orkestrering och Microsoft 365-kontroller |
| **Microsoft 365 Copilot: agent med anpassad motor** | Dina modeller och din orkestrering | Du äger motorn och ordnar värdtjänsten utanför Microsoft 365 | Du behöver komplexa eller autonoma arbetsflöden, eller samarbete mellan agenter |

Den här kursen använder **Microsoft Foundry**. En värdbaserad agent kan använda Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK eller ett annat ramverk; containern är distributionsgränsen,
inte ett krav på att använda ett visst orkestreringsbibliotek. Långvarig återhämtningsförmåga för värdbaserade
agenter blev allmänt tillgänglig den **28 oktober 2026**. Den tillgängligheten gör inte varje
program automatiskt motståndskraftigt: inkludera återställning och hantering av dubbla åtgärder i din utformning.

Att anropa **Responses API direkt** är ett annat alternativ när ditt program äger
definitionen och inte behöver en sparad agentresurs. Förväxla inte det mönstret med att distribuera en
versionshanterad promptagent eller ett värdbaserat program. Deklarativa arbetsflöden i Foundry (i förhandsversion) upphörde
den **1 december 2026**; För nya anpassade arbetsflöden använder du kodbaserad orkestrering med Microsoft
Agent Framework i en värdbaserad agent.

### Se Microsoft Copilot-harnessen som ett val av körmiljö

Microsoft **Copilot-harness** tillhandahåller en agentloop som hanteras av Microsoft. Den väljer steg medan
arbetet fortskrider, anropar verktyg, använder återanvändbara färdigheter, arbetar med filer i en sandlåda och
delegerar avgränsade uppgifter till inbyggda underagenter. Det är inte en fjärde agenttyp i Foundry.

I Foundry gick harnessen in i **offentlig förhandsversion den 28 oktober 2026**. Välj den för en
**promptagent** som behöver arbete i flera steg med verktyg, färdigheter, filer eller kommandon, utan att ditt
team behöver driva loopen. Resursen är fortfarande en promptagent, som anropas via sin agentspecifika
slutpunkt för Responses API. Funktionerna omfattar verktyg för filsystem, skal, webbhämtning och underagenter,
färdigheter paketerade i `SKILL.md` mappar och kompatibla MCP-verktyg. Varje konversation har en
separat arbetsyta i en sandlåda.

> **Viktigt:** I Foundry väljer du Microsoft Copilot-harnessen **(i förhandsversion)** endast när du
> skapar agenten; det går inte att byta en befintlig agent. Det går inte att använda egen modell
> med den här körmiljön. Microsoft rekommenderar inte förhandsversionen för produktionsarbetsbelastningar.

Jämför de två körmiljöerna i [labben med sparade agenter](../lesson-2-agent-development/saved-agents/README.md):
be först en standardpromptagent om en checklista, och be sedan harnessen att spara en och läsa den vid nästa tur.

Copilot Studio erbjuder också Microsoft Copilot-harnessen tillsammans med sin standardharness.
Redigering på naturligt språk **(i förhandsversion)** ersätter uttrycklig ämnesredigering; färdigheter ersätter
promptverktyg, och krokar ersätter ämnen för livscykelbeteenden. Den innehåller inbyggd kod
tolkning och minne **(i förhandsversion)**, med användningsbaserad fakturering i **Copilot Credits**.
Uppgraderingen i **(Studio i förhandsversion)** kan skapa en ny harness-agent från en standardagent; utgå inte
från att Foundrys begränsningar för val gäller på samma sätt på alla plattformar.

### Håll produktionsbeslut åtskilda

Välj en loop som hanteras av Microsoft när de funktioner som stöds räcker. Välj en värdbaserad agent
när du behöver ansvara för ramverket, orkestreringen, mellanprogramvaran, beroendena eller processmodellen.
Oavsett vilket bör du granska identiteter, verktygsbehörigheter, gränser för godkännanden, spårning och kostnader före
distributionen. En hanterad körmiljö tar inte bort ansvaret för vad dina verktyg gör.

För Microsoft 365-användare ärver deklarativa agenter Microsoft 365:s säkerhets-, efterlevnads- och
ansvarsfulla AI-kontroller. Agenter med anpassad motor ger dig kontroll, men ansvaret för motorns säkerhet
och efterlevnad ligger hos dig. Foundry-agenter kan också publiceras till Microsoft
Teams och Microsoft 365 Copilot: var användarna möter en agent avgör inte vem som äger dess motor.

> **Viktigt:** Vill du att Microsoft ska köra beslutsloopen? Välj en deklarativ agent eller en Foundry
> promptagent; överväg Copilot-harnessen **(i förhandsversion)** i Foundry först efter att du godkänt villkoren för
> förhandsversionen. Behöver du själv ansvara för loopen? Välj en agent med anpassad motor eller en värdbaserad Foundry-agent.

### Varför kursen använder en värdbaserad agent

Din utvecklarintroduktionsagent omfattar ansvarsområdena **medarbetarsökning**, **uppgiftsrekommendation** och
**kodassistent** . Microsoft Agent Framework låter dig själv styra deras routning,
överlämningar och orkestrering mellan flera agenter i stället för att förlita dig på en fast hanterad loop. **Det är
därför lektion 4 distribuerar en värdbaserad agent.** . Distributionen börjar medvetet med en enda agent som använder verktyg och hanterar medarbetarsökning, lärande och kodning, inte hela specialistarbetsflödet; lektionerna 2–3
lär ut överlämningar och lektion 7 lägger till nätverksanslutna motparter. En värdbaserad agent bevarar den vägen till anpassad
orkestrering utan att du själv behöver hantera värdinfrastrukturen.
Den vägen kräver inte att du själv hanterar värdinfrastrukturen.

## Vårt användningsfall för AI-agenter

![Vad bygger vi?](../../../translated_images/sv/what-are-we-building.1ff3b9a752eb8570.webp)

I den här kursen ska vi bygga ett AI-agentprogram som hjälper nya utvecklare att komma in i vårt team för utveckling av AI-agenter!

Innan vi börjar utvecklingsarbetet är det första steget för att skapa ett framgångsrikt AI-agentprogram att definiera tydliga scenarier för hur vi förväntar oss att användarna ska arbeta med våra AI-agenter.

För det här programmet arbetar vi med följande scenarier:

**Scenario 1**:  En ny medarbetare börjar hos oss och vill veta mer om teamet hen har börjat i och hur hen kan få kontakt med teamet.

**Scenario 2:** En ny medarbetare vill veta vilken uppgift som vore bäst att börja arbeta med.

**Scenario 3:** En ny medarbetare vill samla in lärresurser och kodexempel som hjälper hen att komma igång med uppgiften.

## Identifiera verktygen och tjänsterna

Nu när vi har skapat scenarierna är nästa steg att koppla dem till de verktyg och tjänster som våra AI-agenter behöver för att utföra uppgifterna.

Den här processen ingår i kontextteknik, eftersom vi ska fokusera på att se till att våra AI-agenter har rätt kontext vid rätt tidpunkt för att utföra uppgifterna.

Vi går igenom scenarierna ett i taget och utformar bra agentlösningar genom att lista varje agents uppgift, verktyg och önskade resultat.

![Agentdesign](../../../translated_images/sv/agent-design.07edb7ae37f47803.webp)

### Scenario 1 – medarbetarsökningsagent

**Uppgift** -   Besvara frågor om medarbetare i organisationen, till exempel startdatum, nuvarande team, plats och senaste befattning.

**Verktyg** - Datalager med aktuell medarbetarlista och organisationsschema

**Resultat** - Kan hämta information från datalagret för att besvara allmänna frågor om organisationen och specifika frågor om medarbetare.

### Scenario 2 – agent för uppgiftsrekommendationer

**Uppgift** - Utifrån den nyanställdas erfarenhet som utvecklare föreslå 1–3 ärenden som den nyanställda kan arbeta med.

**Verktyg** - GitHub MCP Server för att hämta öppna ärenden och skapa en utvecklarprofil

**Resultat** - Matcha en utvecklares senaste synliga incheckningar med öppna ärenden i ett angivet arkiv. Om den tillgängliga historiken är för kort för att ge en rekommendation ska det förklaras vad som saknas.

### Scenario 3 – kodassistentagent

**Uppgift** - Utifrån de öppna ärenden som agenten för ”Uppgiftsrekommendationer” har rekommenderat, undersöka och tillhandahålla resurser samt generera kodfragment som hjälper medarbetaren.

**Verktyg** - Microsoft Learn MCP för att hitta resurser; en kodningsmodell för att generera anpassade kodfragment.

**Resultat** - Om du ber om ytterligare kodningshjälp använder arbetsflödet Microsoft Learn MCP för att
hitta resurser och lämnar sedan över till kodningsagenten, som genererar kodfragment med förklaringar.
Det levererade kodningsexemplet genererar kod med modellen; det kör inte den koden i Code
Interpreter.

## Utforma agentprogrammet

Nu när vi har definierat våra agenter skapar vi ett arkitekturdiagram som hjälper oss förstå hur varje agent arbetar tillsammans med de andra och separat, beroende på uppgiften:

![Agentarkitektur](../../../translated_images/sv/agent-architecture.4fd5efa371e77a3c.webp)

I lektion 2 körs GitHub-uppgiftsrekommendationen separat. Kopiera ett rekommenderat ärende till introduktionsarbetsflödet om du vill ha hjälp med att undersöka eller koda det. Själva arbetsflödet routar mellan specialisterna på medarbetarfrågor, lärande och kodning.

## Nästa steg

Nu när vi har utformat varje agent och agentsystemet går vi vidare till nästa lektion, där vi utvecklar var och en av dessa agenter!

## Resurser

- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harnessen med promptagenter (i förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelande om Microsoft Copilot-harnessen och motståndskraft hos värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter och agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Avveckling av deklarativa arbetsflöden i Foundry och migrering](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Motståndskraft för långvariga värdbaserade agenter](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Nästa:** [Lektion 2 — Agentutveckling](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->