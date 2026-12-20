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

Een agent gebruikt een model en instructies om te bepalen hoe een taak wordt uitgevoerd. Als een nieuwe medewerker bijvoorbeeld vraagt: 'Wie beheert mijn team?', moet de medewerkersagent het antwoord opzoeken en niet raden.

- **Model en instructies:** Het model interpreteert het verzoek; de instructies leggen uit wat de taak is en wanneer de directory moet worden geraadpleegd.
- **Tools:** Met een tool kan de agent iets doen buiten het model om, zoals een bestand doorzoeken of een API vragen naar openstaande issues.
- **Gespreksstatus:** De status bewaart context tussen beurten. Iets onthouden tussen afzonderlijke gesprekken vereist een expliciet ontwerp voor opslag en ophalen; dit gebeurt niet automatisch.

## Een type agent kiezen

Bepaal voordat je tools kiest hoeveel van de agent je zelf wilt beheren. Microsoft beschrijft agenttypen binnen elk platform, dus een promptagent van Foundry en een declaratieve agent van Microsoft 365
zijn geen uitwisselbare benamingen. Begin met deze vraag over productie:
wie beheert de orkestratie **en de runtime — Microsoft of jij
Orkestratie is de logica die bepaalt wat de volgende modelaanroep,?** tool, specialist of goedkeuringsstap is. Beheerde hosting betekent niet per se dat Microsoft die
logica beheert: een gehoste agent voert jouw code uit op door Foundry beheerde infrastructuur.
Begin met het platform en de grens van de verantwoordelijkheid

### Gebruik dit overzicht om de mate van controle af te stemmen op je onboardingscenario, in plaats van

standaard de meest flexibele optie te kiezen.
Platform en optie

| Wat je aanlevert | Wie beheert de orkestratie en uitvoering? | Kies deze optie wanneer | Foundry Agent Service: promptagent |
|---|---|---|---|
| **Een model, instructies en ondersteunde tools, opgeslagen als een versiebeheerconfiguratie** | Foundry voert de agent uit en coördineert het model en de tools; jij roept de agent aan via de Responses API | De instructies en ondersteunde tools volstaan voor de taak, zonder aangepaste runtimecode | Foundry Agent Service: spraakgestuurde promptagent |
| **De configuratie van de spraakagent** | Foundry beheert de orkestratie; clients maken verbinding via Voice Live | Je hebt realtime gesproken interactie nodig zonder zelf de spraakorkestratie te hosten | Foundry Agent Service: gehoste agent |
| **Jouw code en framework, verpakt als container** | Jij beheert de toepassingslogica; Foundry levert het eindpunt, de identiteit, schaalbaarheid, sessies en waarneembaarheid | Je hebt aangepaste orkestratie, middleware, status, vertakkingen, menselijke goedkeuringen of workflows met meerdere agents nodig | Microsoft 365 Copilot: declaratieve agent |
| **Instructies, kennis en acties** | Copilot levert de orkestrator en modellen; er is geen aanvullende hosting van de engine nodig | Je wilt Copilot uitbreiden binnen de bestaande orkestratie en Microsoft 365-beheersmaatregelen | Microsoft 365 Copilot: agent met aangepaste engine |
| **Jouw modellen en orkestratie** | Jij beheert de engine en regelt de hosting buiten Microsoft 365 | Je hebt complexe of autonome workflows nodig, of samenwerking tussen agents | Deze cursus gebruikt |

Microsoft Foundry **Een gehoste agent kan Microsoft Agent Framework,**. LangGraph, OpenAI Agents SDK of een ander framework gebruiken; de container is de implementatiegrens,
geen vereiste om een bepaalde orkestratiebibliotheek te gebruiken. Langdurige veerkracht voor gehoste
agents werd algemeen beschikbaar op
28 oktober 2026 **Die beschikbaarheid maakt niet automatisch elke**. toepassing veerkrachtig: neem herstel en de afhandeling van dubbele acties op in je ontwerp.
Een andere optie is om de

Responses API rechtstreeks aan te roepen **als je toepassing de** definitie beheert en geen opgeslagen agentresource nodig heeft. Verwar dit patroon niet met het implementeren van een
versiebeheerde promptagent of een gehoste toepassing. Declaratieve workflows van Foundry
in preview (zijn beëindigd) op
1 december 2026 **gebruik voor nieuwe aangepaste workflows orkestratie op basis van code met Microsoft**; Agent Framework in een gehoste agent.
Beschouw de Microsoft Copilot-harness als een runtimekeuze

### De

Microsoft Copilot-harness **biedt een door Microsoft beheerde agentlus. Deze bepaalt de stappen naarmate** het werk vordert, roept tools aan, past herbruikbare vaardigheden toe, werkt met bestanden in een sandbox en
delegeert afgebakend werk aan ingebouwde subagents. Het is geen vierde type Foundry-agent.
In Foundry ging de harness op

28 oktober 2026 in openbare preview **Kies deze optie voor een**. promptagent
**die werk met meerdere stappen, tools, vaardigheden, bestanden of opdrachten nodig heeft, zonder dat je team** de lus hoeft te beheren. De resource blijft een promptagent, die wordt aangeroepen via het agentspecifieke
Responses API-eindpunt. De mogelijkheden omvatten tools voor het bestandssysteem, de shell, webophalen en subagents,
vaardigheden verpakt in
mappen en compatibele MCP-tools. Elk gesprek heeft een `SKILL.md` afzonderlijke, afgeschermde werkruimte.
Belangrijk punt

> **Selecteer in Foundry de Microsoft Copilot-harness:** previewversie **(alleen bij het)** maken van de agent; een bestaande agent omschakelen wordt niet ondersteund. Een eigen model meenemen wordt
> niet ondersteund met deze runtime. Microsoft raadt de preview niet aan voor productieworkloads.
> Vergelijk de twee runtimes in het

lab met opgeslagen agents [vraag eerst een standaardpromptagent om een checklist en vraag daarna de harness om er een op te slaan en die bij de volgende beurt te lezen.](../lesson-2-agent-development/saved-agents/README.md):
Copilot Studio biedt de Microsoft Copilot-harness ook naast de standaardharness.

Natuurlijke-taalauteursomgeving
preview **(vervangt het expliciet opstellen van topics; vaardigheden vervangen)** prompttools en hooks vervangen topics voor gedrag gedurende de levenscyclus. Dit omvat de ingebouwde Code
Interpreter en geheugen
preview **(met gebruiksgebaseerde facturering in)**, Copilot Credits **Met de upgrade**.
preview **(van Studio kun je een nieuwe harness-agent maken vanuit een standaardagent; ga er niet)** van uit dat de selectielimieten van Foundry identiek gelden op alle platforms.
Houd productieoverwegingen gescheiden

### Kies een door Microsoft beheerde lus wanneer de ondersteunde functionaliteit volstaat. Kies een gehoste agent

wanneer je het framework, de orkestratie, middleware, afhankelijkheden of het procesmodel zelf wilt beheren.
Controleer in beide gevallen identiteiten, toolmachtigingen, goedkeuringsgrenzen, tracering en kosten voordat je
de agent implementeert. Een beheerde runtime neemt niet de verantwoordelijkheid weg voor wat je tools doen.
Voor Microsoft 365-gebruikers erven declaratieve agents de beveiligings-, nalevings- en

verantwoorde-AI-beheersmaatregelen van Microsoft 365. Met aangepaste engine-agents heb je de controle, maar blijven de beveiligings-
en nalevingsverantwoordelijkheden voor je engine bij jou. Foundry-agents kunnen ook worden gepubliceerd naar Microsoft
Teams en Microsoft 365 Copilot: waar gebruikers een agent tegenkomen, bepaalt niet wie de engine beheert.
Belangrijk punt

> **Wil je dat Microsoft de beslissingslus uitvoert? Kies een declaratieve agent of Foundry-:** promptagent; overweeg de Copilot-harness
> previewversie **(in Foundry alleen als je de)** previewvoorwaarden accepteert. Wil je die lus zelf beheren? Kies een agent met aangepaste engine of een gehoste Foundry-agent.
> Waarom deze cursus een gehoste agent gebruikt

### Je Developer Onboarding Agent omvat de verantwoordelijkheden van

Employee Search **Task Recommendation**, **en** Code Assistant
**. Met Microsoft Agent Framework kun je de routering,** overdracht en orkestratie van meerdere agents zelf beheren, in plaats van afhankelijk te zijn van een vaste, beheerde lus.
Daarom **wordt in les 4 een gehoste agent geïmplementeerd
. Die implementatie begint bewust met één agent die tools gebruikt voor zoeken naar medewerkers, leren en programmeren, niet met de volledige workflow met specialisten; in les 2–3.** leer je overdrachten en in les 7 voeg je peers via het netwerk toe. Een gehoste agent biedt die route naar aangepaste
orkestratie zonder dat je zelf de hostinginfrastructuur hoeft te beheren.
Onze gebruikssituatie voor AI-agents
Wat gaan we bouwen?

## In deze cursus gaan we een AI-agenttoepassing bouwen die nieuwe ontwikkelaars helpt bij hun onboarding bij ons AI-agentontwikkelingsteam

![Voordat we aan de ontwikkeling beginnen, is de eerste stap bij het maken van een succesvolle AI-agenttoepassing het definiëren van duidelijke scenario's voor de manier waarop we verwachten dat gebruikers met onze AI-agents werken.](../../../translated_images/nl/what-are-we-building.1ff3b9a752eb8570.webp)

Voor deze toepassing werken we met de volgende scenario's:!

Scenario 1

Een nieuwe medewerker komt bij onze organisatie werken en wil meer weten over het team waar die bij hoort en hoe die contact met het team kan leggen.

**Scenario 2**:  Een nieuwe medewerker wil weten wat de beste eerste taak is om aan te beginnen.

**Scenario 3:** Een nieuwe medewerker wil leermiddelen en codevoorbeelden verzamelen om aan de slag te gaan met deze taak.

**De benodigde tools en services bepalen:** Nu we deze scenario's hebben opgesteld, is de volgende stap ze te koppelen aan de tools en services die onze AI-agents nodig hebben om deze taken uit te voeren.

## Dit valt onder de categorie Context Engineering, omdat we ervoor gaan zorgen dat onze AI-agents op het juiste moment over de juiste context beschikken om de taken uit te voeren.

Laten we dit scenario voor scenario doen en de agenten goed ontwerpen door de taak, tools en gewenste resultaten van elke agent op te sommen.

Agentontwerp

Scenario 1 - Employee Search Agent

![Taak](../../../translated_images/nl/agent-design.07edb7ae37f47803.webp)

### -   Beantwoord vragen over medewerkers in de organisatie, zoals de datum van indiensttreding, het huidige team, de locatie en de laatste functie.

**Tools** - Gegevensopslag met de huidige medewerkerslijst en het organigram

**Resultaten** - Kan informatie uit de gegevensopslag ophalen om algemene vragen over de organisatie en specifieke vragen over medewerkers te beantwoorden.

**Scenario 2 - Task Recommendation Agent** Taak

### - Stel op basis van de ontwikkelervaring van de nieuwe medewerker 1 tot 3 issues voor waaraan die kan werken.

**Tools** - GitHub MCP Server om openstaande issues op te halen en een ontwikkelaarsprofiel op te stellen

**Resultaten** - Koppel de recente zichtbare commits van een ontwikkelaar aan openstaande issues in een opgegeven repository. Als de beschikbare geschiedenis te kort is om een aanbeveling te doen, leg dan uit wat ontbreekt.

**Scenario 3 - Code Assistant Agent** Taak

### - Onderzoek de door de agent "Task Recommendation" aanbevolen openstaande issues, geef bronnen en genereer codefragmenten om de medewerker te helpen.

**Tools** - Microsoft Learn MCP om bronnen te vinden; een programmeermodel om aangepaste codefragmenten te genereren.

**Resultaten** - Als je om aanvullende programmeerhulp vraagt, gebruikt de workflow Microsoft Learn MCP om

**bronnen te vinden en draagt het werk daarna over aan de Coding Agent om codefragmenten met uitleg te genereren.** Het meegeleverde programmeervoorbeeld genereert code met het model; het voert die code niet uit in Code
Interpreter.
De architectuur van onze agenttoepassing ontwerpen
Nu we elke agent hebben gedefinieerd, kunnen we een architectuurdiagram maken dat ons helpt te begrijpen hoe elke agent afhankelijk van de taak samenwerkt of afzonderlijk werkt:

## Agentarchitectuur

In les 2 wordt de GitHub-taskaanbeveler afzonderlijk uitgevoerd. Kopieer een aanbevolen issue naar de onboardingworkflow als je hulp wilt bij het onderzoeken of programmeren ervan. De workflow zelf routeert tussen de specialisten voor medewerkers, leren en programmeren.

![Volgende stappen](../../../translated_images/nl/agent-architecture.4fd5efa371e77a3c.webp)

Nu we elke agent en ons agentsysteem hebben ontworpen, gaan we door naar de volgende les, waarin we elk van deze agents ontwikkelen.

## Bronnen

Overzicht van Foundry Agent Service!

## Promptagents in Foundry Agent Service

- [De Microsoft Copilot-harness gebruiken met promptagents](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [preview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Aankondiging van Microsoft Copilot-harness en veerkracht van gehoste agents (Agents in Copilot Studio op basis van de Microsoft Copilot-harness)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Declaratieve agents en agents met aangepaste engines voor Microsoft 365 Copilot vergelijken](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Beëindiging en migratie van declaratieve workflows in Foundry](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Veerkracht voor langdurig actieve gehoste agents](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Volgende](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Les 2 — Agentontwikkeling](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Volgende:** [Les 2 — Agentontwikkeling](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->