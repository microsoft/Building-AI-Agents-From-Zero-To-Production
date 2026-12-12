# Les 1: AI-agentontwerp

In deze les ontwerp je een assistent voor de eerste werkweek van een ontwikkelaar. Je kiest het type agent, bepaalt wie verantwoordelijk is voor de routering tussen specialisten en koppelt elke onboardingtaak aan de benodigde tools en gegevens.

> **Voordat je aan de cursus begint.** Deze eerste les is conceptueel — er is geen code om uit te voeren.
> Vanaf [Les 2](../lesson-2-agent-development/README.md) heb je het volgende nodig: een **Azure
> -abonnement** met toegang tot **Microsoft Foundry**, een geïmplementeerd **`gpt-5.1` model**
> (`gpt-5-codex` voor programmeertaken), **Python 3.12+**, en de **Azure CLI**
> (`az login`). Zie [Wat je nodig hebt](../README.md#what-you-need) in de README van de cursus voor de volledige
> lijst en koppelingen.

## Wat zijn AI-agents?

![Wat zijn AI-agents?](../../../translated_images/nl/what-are-ai-agents.47a544a1d03481ab.webp)

Een agent gebruikt een model en instructies om te bepalen hoe een taak moet worden uitgevoerd. Als een nieuwe medewerker bijvoorbeeld vraagt: ‘Wie beheert mijn team?’, moet de medewerkersagent het antwoord opzoeken en niet gokken.

- **Model en instructies:** Het model interpreteert het verzoek; de instructies leggen uit wat de taak is en wanneer de agent de directory moet raadplegen.
- **Tools:** Met een tool kan de agent iets buiten het model doen, zoals een bestand doorzoeken of een API vragen naar openstaande issues.
- **Gespreksstatus:** De status bewaart context tussen beurten. Iets onthouden tussen afzonderlijke gesprekken vereist een expliciet ontwerp voor opslag en ophalen; dat gebeurt niet automatisch.

## Een type agent kiezen

Bepaal voordat je tools kiest hoeveel van de agent je zelf moet beheren. Microsoft beschrijft agenttypen
binnen elk platform. Een Foundry-promptagent en een declaratieve Microsoft 365-agent
zijn dus geen onderling uitwisselbare benamingen. Begin met deze vraag over productie: **wie is verantwoordelijk voor de orkestratie
en runtime — Microsoft of jij?** Orkestratie is de logica die bepaalt wat de volgende modelaanroep,
tool, specialist of goedkeuringsstap is. Beheerde hosting betekent niet per se dat Microsoft die
logica beheert: een gehoste agent voert jouw code uit op infrastructuur die door Foundry wordt beheerd.

### Begin met het platform en de verantwoordelijkheidsgrens

Gebruik dit overzicht om de mate van controle af te stemmen op je onboardingscenario, in plaats van
standaard de meest flexibele optie te kiezen.

| Platform en optie | Wat jij aanlevert | Wie beheert de orkestratie en uitvoering? | Kies deze optie wanneer |
|---|---|---|---|
| **Foundry Agent Service: promptagent** | Een model, instructies en ondersteunde tools, opgeslagen als een versiegeconfigureerde configuratie | Foundry voert de agent uit en coördineert het model en de tools; jij roept de agent aan via de Responses API | Instructies en ondersteunde tools volstaan voor de taak, zonder aangepaste runtimecode |
| **Foundry Agent Service: spraakgestuurde promptagent** | De configuratie van de spraakagent | Foundry beheert de orkestratie; clients maken verbinding via Voice Live | Je hebt realtime gesproken interactie nodig zonder de spraakorkestratie zelf te hosten |
| **Foundry Agent Service: gehoste agent** | Jouw code en framework, verpakt als container | Jij beheert de applicatielogica; Foundry levert het eindpunt, de identiteit, schaalbaarheid, sessies en waarneembaarheid | Je hebt aangepaste orkestratie, middleware, status, vertakkingen, menselijke goedkeuringen of workflows met meerdere agents nodig |
| **Microsoft 365 Copilot: declaratieve agent** | Instructies, kennis en acties | Copilot levert de orkestrator en modellen; er hoeft geen extra engine te worden gehost | Je wilt Copilot uitbreiden binnen de bestaande orkestratie en Microsoft 365-beheersmaatregelen |
| **Microsoft 365 Copilot: agent met aangepaste engine** | Jouw modellen en orkestratie | Jij beheert de engine en regelt hosting buiten Microsoft 365 | Je hebt complexe of autonome workflows nodig, of samenwerking tussen agents |

In deze cursus gebruiken we **Microsoft Foundry**. Een gehoste agent kan Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK of een ander framework gebruiken; de container vormt de implementatiegrens,
niet de verplichting om een bepaalde orkestratiebibliotheek te gebruiken. Veerkracht voor langlopende gehoste
agents werd algemeen beschikbaar op **28 oktober 2026**. Die beschikbaarheid maakt niet elke
applicatie automatisch veerkrachtig: neem herstel en het afhandelen van dubbele acties mee in je ontwerp.

De **Responses API rechtstreeks aanroepen** is een andere optie wanneer je applicatie zelf de
definitie beheert en geen opgeslagen agentresource nodig heeft. Verwar dit patroon niet met het implementeren van een
versiegeconfigureerde promptagent of een gehoste applicatie. Declaratieve Foundry-workflows in (preview) zijn beëindigd
op **1 december 2026**; gebruik voor nieuwe aangepaste workflows codegebaseerde orkestratie met Microsoft
Agent Framework in een gehoste agent.

### Beschouw de Microsoft Copilot-harness als een runtimekeuze

De **Microsoft Copilot-harness** levert een door Microsoft beheerde agentlus. Deze kiest de stappen terwijl het
werk vordert, roept tools aan, past herbruikbare vaardigheden toe, werkt met bestanden in een sandbox en
delegeert afgebakend werk aan ingebouwde subagents. Dit is geen vierde type Foundry-agent.

In Foundry ging de harness in **openbare preview op 28 oktober 2026**. Selecteer deze voor een
**promptagent** die meerstapswerk met tools, vaardigheden, bestanden of opdrachten nodig heeft, zonder dat je
team de lus hoeft te beheren. De resource blijft een promptagent, aangeroepen via het agentspecifieke
Responses API-eindpunt. De mogelijkheden omvatten tools voor bestandssysteem, shell, web-fetch en subagents,
vaardigheden verpakt in `SKILL.md` mappen en compatibele MCP-tools. Elk gesprek heeft een
afzonderlijke sandboxwerkruimte.

> **Belangrijk punt:** Selecteer in Foundry de Microsoft Copilot-harness **(preview)** alleen bij het
> maken van de agent; een bestaande agent omzetten wordt niet ondersteund. Je eigen model meenemen wordt
> met deze runtime niet ondersteund. Microsoft raadt de preview niet aan voor productiebelastingen.

Vergelijk de twee runtimes in het [lab voor opgeslagen agents](../lesson-2-agent-development/saved-agents/README.md):
vraag eerst een standaardpromptagent om een checklist en vraag de harness daarna om er een op te slaan en die bij de volgende beurt te lezen.

Copilot Studio biedt de Microsoft Copilot-harness ook aan naast de standaardharness.
Opstellen in natuurlijke taal **(preview)** vervangt het expliciet opstellen van onderwerpen; vaardigheden vervangen
prompttools en hooks vervangen onderwerpen voor gedrag gedurende de levenscyclus. Het bevat native Code
Interpreter en geheugen **(preview)**, met gebruiksgebaseerde facturering in **Copilot Credits**.
De upgradefunctie van **(Studio in preview)** kan een nieuwe harness-agent maken op basis van een standaardagent; ga er niet
van uit dat de selectiebeperkingen van Foundry op dezelfde manier voor andere platforms gelden.

### Houd productieafwegingen apart

Kies een door Microsoft beheerde lus wanneer de ondersteunde functionaliteit volstaat. Kies een gehoste agent
wanneer je zelf het framework, de orkestratie, middleware, afhankelijkheden of het procesmodel wilt beheren.
Controleer in beide gevallen vóór de implementatie de identiteiten, toolmachtigingen, goedkeuringsgrenzen, tracering en kosten.
Een beheerde runtime neemt de verantwoordelijkheid voor wat je tools doen niet weg.

Declaratieve agents voor Microsoft 365-gebruikers nemen de beveiligings-, nalevings- en
Responsible AI-beheersmaatregelen van Microsoft 365 over. Met agents met een aangepaste engine heb je zelf de controle, maar blijven de beveiligings-
en nalevingsverantwoordelijkheden voor je engine bij jou. Foundry-agents kunnen ook worden gepubliceerd naar Microsoft
Teams en Microsoft 365 Copilot: de plek waar gebruikers een agent tegenkomen bepaalt niet wie de engine beheert.

> **Belangrijk punt:** Wil je dat Microsoft de beslissingslus uitvoert? Kies dan een declaratieve agent of een Foundry-
> promptagent; overweeg de Copilot-harness **(preview)** in Foundry alleen als je de
> previewvoorwaarden accepteert. Wil je die lus zelf beheren? Kies dan een agent met aangepaste engine of een gehoste Foundry-agent.

### Waarom deze cursus een gehoste agent gebruikt

Je Developer Onboarding Agent omvat de verantwoordelijkheden van **Employee Search**, **Task Recommendation** en
**Code Assistant** . Met Microsoft Agent Framework beheer je zelf de routering,
overdrachten en orkestratie van meerdere agents, in plaats van afhankelijk te zijn van een vaste beheerde lus. **Daarom
implementeert les 4 een gehoste agent.** Die implementatie begint bewust met één agent die tools gebruikt voor het zoeken naar medewerkers, leren en programmeren, niet met de volledige specialistische workflow; in lessen 2–3
leer je overdrachten en in les 7 voeg je netwerkverbonden peers toe. Een gehoste agent biedt ruimte voor die aangepaste
orkestratie, zonder dat je de hostinginfrastructuur zelf hoeft te beheren.
zo blijft dat mogelijk.

## Onze AI-agenttoepassing

![Wat gaan we bouwen?](../../../translated_images/nl/what-are-we-building.1ff3b9a752eb8570.webp)

In deze cursus bouwen we een AI-agenttoepassing die nieuwe ontwikkelaars helpt met hun onboarding bij ons AI-agentontwikkelingsteam.!

Voordat we ontwikkelwerk doen, is de eerste stap naar een geslaagde AI-agenttoepassing het definiëren van duidelijke scenario's voor hoe we verwachten dat gebruikers met onze AI-agents werken.

Voor deze toepassing werken we met de volgende scenario's:

**Scenario 1**:  Een nieuwe medewerker komt bij onze organisatie werken en wil meer weten over het team waarvan die deel uitmaakt en hoe die contact met het team kan opnemen.

**Scenario 2:** Een nieuwe medewerker wil weten wat de beste eerste taak is om aan te beginnen.

**Scenario 3:** Een nieuwe medewerker wil leermateriaal en codevoorbeelden verzamelen om aan de slag te gaan met deze taak.

## De tools en services identificeren

Nu we deze scenario's hebben opgesteld, is de volgende stap om ze te koppelen aan de tools en services die onze AI-agents nodig hebben om deze taken uit te voeren.

Dit valt onder context engineering: we richten ons erop dat onze AI-agents op het juiste moment de juiste context hebben om de taken uit te voeren.

Laten we dit scenario voor scenario bekijken en goed agentontwerp toepassen door de taak, tools en gewenste resultaten van elke agent op een rij te zetten.

![Agentontwerp](../../../translated_images/nl/agent-design.07edb7ae37f47803.webp)

### Scenario 1 - Medewerkerszoekagent

**Taak** -   Beantwoord vragen over medewerkers in de organisatie, zoals datum van indiensttreding, huidig team, locatie en vorige functie.

**Tools** - Datastore met de huidige medewerkerslijst en het organigram

**Resultaten** - Informatie uit de datastore kunnen ophalen om algemene organisatorische vragen en specifieke vragen over medewerkers te beantwoorden.

### Scenario 2 - Taakaanbevelingsagent

**Taak** - Stel op basis van de ontwikkelervaring van de nieuwe medewerker 1-3 issues voor waaraan die kan werken.

**Tools** - GitHub MCP Server om openstaande issues op te halen en een ontwikkelaarsprofiel op te stellen

**Resultaten** - Koppel recente, zichtbare commits van een ontwikkelaar aan openstaande issues in een repository die die opgeeft. Als de beschikbare geschiedenis te kort is om een aanbeveling te doen, leg dan uit wat er ontbreekt.

### Scenario 3 - Code-assistentagent

**Taak** - Onderzoek de openstaande issues die door de agent ‘Taakaanbeveling’ zijn aanbevolen, geef bronnen en genereer codefragmenten om de medewerker te helpen.

**Tools** - Microsoft Learn MCP om bronnen te vinden; een programmeermodel om aangepaste codefragmenten te genereren.

**Resultaten** - Als je om extra programmeerhulp vraagt, gebruikt de workflow Microsoft Learn MCP om
bronnen te vinden en draagt daarna het werk over aan de Code-agent om fragmenten met uitleg te genereren.
Het meegeleverde programmeervoorbeeld genereert code met het model; die code wordt niet uitgevoerd in Code
Interpreter.

## Onze agenttoepassing vormgeven

Nu we elk van onze agents hebben gedefinieerd, maken we een architectuurdiagram dat ons helpt begrijpen hoe de agents afhankelijk van de taak samenwerken of afzonderlijk werken:

![Agentarchitectuur](../../../translated_images/nl/agent-architecture.4fd5efa371e77a3c.webp)

In les 2 wordt de GitHub-taakaanbeveler afzonderlijk uitgevoerd. Kopieer een aanbevolen issue naar de onboardingworkflow als je hulp wilt bij het onderzoeken of programmeren ervan. De workflow zelf routeert tussen de specialisten voor medewerkers, leren en programmeren.

## Volgende stappen

Nu we elke agent en ons agentsysteem hebben ontworpen, gaan we naar de volgende les, waarin we elk van deze agents ontwikkelen.!

## Bronnen

- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [De Microsoft Copilot-harness gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van de Microsoft Copilot-harness en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents in Copilot Studio die worden aangestuurd door de Microsoft Copilot-harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents en agents met een aangepaste engine voor Microsoft 365 Copilot vergelijken](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Beëindiging en migratie van declaratieve Foundry-workflows](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Veerkracht voor langlopende gehoste agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Volgende:** [Les 2 — Agentontwikkeling](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->