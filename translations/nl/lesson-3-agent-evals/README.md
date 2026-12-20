# Les 3: Agent-evaluaties met Microsoft Foundry

Welkom bij de derde les van de **"AI-agents bouwen, van nul tot productie"** cursus!

In [Les 2](../lesson-2-agent-development/README.md) heb je agents gebouwd. In deze les
leer je hoe je een veel moeilijkere vraag beantwoordt: **zijn ze eigenlijk wel goed?** Een agent
die werkt in productie zetten is eenvoudig; weten of deze correct doorverwijst, op je gegevens gebaseerd blijft en zijn
hulpmiddelen goed gebruikt, is wat een demo onderscheidt van een productiesysteem.

In deze les behandelen we:

- Waarom agent-evaluatie belangrijk is en hoe die verschilt van traditioneel testen
- Het verschil tussen **observeerbaarheid**, **smoketests**, en **evaluaties**
- De workflow met meerdere agents die we gaan meten
- De ingebouwde **evaluators van Microsoft Foundry** (relevantie, feitelijke onderbouwing, nauwkeurigheid van toolaanroepen, gebruik van tooluitvoer)
- Een stapsgewijze uitleg van de evaluatiepipeline in [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Hoe je die uitvoert en de resultaten leest

---

## Waarom agents evalueren?

Een traditionele unittests controleert of `add(2, 2) == 4`. Agents werken niet zo: dezelfde
prompt kan elke keer andere bewoordingen opleveren, tools kunnen in een andere volgorde worden aangeroepen, en
‘correct’ is vaak een kwestie van gradatie in plaats van een booleaanse waarde. Je kunt niet op exacte tekenreeksen controleren.

In plaats daarvan evalueer je agents op basis van **kwaliteitsdimensies** met behulp van modelgebaseerde *evaluators* (ook wel
‘LLM-as-a-judge’ genoemd) plus deterministische controles op het gebruik van tools. Zo kom je bijvoorbeeld te weten:

- Heeft het antwoord de vraag daadwerkelijk beantwoord? (**relevantie**)
- Wordt het antwoord ondersteund door de opgehaalde gegevens, of heeft de agent iets verzonnen? (**feitelijke onderbouwing**)
- Heeft de agent de juiste tool met de juiste argumenten aangeroepen? (**nauwkeurigheid van toolaanroepen**)
- Heeft de agent daadwerkelijk gebruikgemaakt van wat de tool heeft geretourneerd? (**gebruik van tooluitvoer**)

### Drie complementaire kwaliteitslagen

Dit zijn geen concurrerende technieken — een productieagent gebruikt ze alle drie:

| Laag | Welke vraag beantwoordt dit? | Kosten | Wanneer wordt dit uitgevoerd? | Behandeld in |
|-------|--------------------|------|--------------|------------|
| **Observeerbaarheid / (tracering)** | *Wat heeft de agent stap voor stap gedaan??* | Het opnemen en bewaren van telemetrie kan kosten met zich meebrengen | Continu in productie, na configuratie | Deze les |
| **Smoketests** | *Is de agent bereikbaar en volgt deze de basisinstructies??* | Een of meer live modelaanroepen | In deze cursus handmatig na implementatie | [Les 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluaties** | *Hoe **goed** zijn de antwoorden??* | Trager; kosten volgens modelgebruik | Op aanvraag / 's nachts / vóór release | Deze les |

Smoketests beantwoorden de vraag ‘is er iets stuk?’; evaluaties beantwoorden de vraag ‘is het goed?’. Je hebt ze allebei nodig.

---

## Vereisten

1. Voltooi [Les 2](../lesson-2-agent-development/README.md) (agents + vectoropslag).
2. Een **Microsoft Foundry-** project met de rol **Foundry User** en een chatimplementatie voor de beoordelaar. Controleer de [vereisten voor cloudevaluatie](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** aangemeld: `az login`.
4. **Python 3.12+** en de virtuele omgeving van Les 2 geactiveerd. Voer vanuit de hoofdmap van de repository uit:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Gebruik de variabelen in de hoofdmap van je repository opnieuw `.env`:

   | Variabele | Doel |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Het endpoint van je Foundry-project (`https://<account>.services.ai.azure.com/api/projects/<project>`). Wordt gelezen door de `FoundryChatClient` **en door de** evaluatiehelper. |
   | `FOUNDRY_MODEL` | Modelimplementatie waarop de **agents** worden uitgevoerd (bijvoorbeeld `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementatie voor programmeerverzoeken (heeft als standaardwaarde `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | De vectoropslag met de werknemersdirectory die in Les 2 is gemaakt |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Modelimplementatie die wordt gebruikt **door de evaluators** (heeft als standaardwaarde `FOUNDRY_MODEL`, daarna `gpt-5.1`) |

> De evaluators worden zelf ook aangestuurd door een model, dus `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> bepaalt welke implementatie de beoordeling uitvoert — dit hoeft niet hetzelfde model te zijn als datgene dat je
> agents gebruiken.

---

## De workflow die we evalueren

Om iets te evalueren, moet je het eerst uitvoeren. In deze les wordt de **Developer Onboarding-**
workflow met meerdere agents opnieuw gebruikt: een **triage-** coördinator draagt taken over aan drie specialisten.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

De workflow is gebouwd met de **handoff-** orkestratie van het Microsoft Agent Framework. Het belangrijkste
idee voor de evaluatie is dat **elke beurt van een agent aan de serverzijde wordt opgeslagen** en wordt aangeduid met een
`response_id`. Deze ID's geven we door aan de evaluatieservice.

---

## De evaluatiepipeline, stap voor stap

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementeert een pipeline met zes stappen. Hier volgt wat elke stap doet
en waarom.

### Stap 1 — Voer de workflow uit en houd respons-ID's bij

Het voorbeeld geeft `store=True` mee aan de standaardopties van elke agent en voert `workflow.run(query, stream=True)`uit. Voor elke agent wordt elke unieke `AgentResponseUpdate.response_id`vastgelegd. Een respons-ID verwijst naar één opgeslagen modelrespons, niet naar een heel gesprek. De opgeslagen responsen vormen het ruwe
materiaal voor de evaluatie — je beoordeelt *echte* responsen met een vorm die op productie lijkt, geen opnieuw gegenereerde
responsen.

### Stap 2 — Vat vastgelegde gegevens samen

Een korte samenvatting toont hoeveel responsen elke agent heeft geproduceerd, zodat je kunt controleren of de workflow
daadwerkelijk de agents heeft gebruikt die je wilt beoordelen.

### Stap 3 — Haal de laatste responsen op

Voor elke agent wordt de laatste `response_id` opgehaald via de OpenAI-compatibele
client van het project (`project_client.get_openai_client().responses.retrieve(...)`) zodat je een voorbeeld kunt bekijken van de
tekst die beoordeeld zal worden.

### Stap 4 — Maak de evaluatie aan

Een evaluatie wordt aangemaakt met vier **ingebouwde Foundry-evaluators**:

| Evaluator | `evaluator_name` | Wat wordt gemeten? |
|-----------|------------------|------------------|
| Relevantie | `builtin.relevance` | Beantwoordt de respons het verzoek van de gebruiker? |
| Feitelijke onderbouwing | `builtin.groundedness` | Wordt de respons ondersteund door de opgehaalde/toolgegevens (en is deze niet verzonnen?)? |
| Nauwkeurigheid van toolaanroepen | `builtin.tool_call_accuracy` | Zijn de juiste tools met de juiste argumenten aangeroepen? |
| Gebruik van tooluitvoer | `builtin.tool_output_utilization` | Heeft de agent de toolresultaten daadwerkelijk in zijn antwoord gebruikt? |

Elke evaluator wordt geïnitialiseerd met de implementatie die is opgegeven door `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Waarom deze vier??** Relevantie en feitelijke onderbouwing meten de *kwaliteit van het antwoord*; de twee tool-
> evaluators meten *agentisch gedrag* — het aspect dat traditionele NLP-metrieken volledig missen. Voor een
> systeem met toolgebruik en meerdere agents zijn toolmetriek vaak de plek waar echte regressies aan het licht komen.

### Stap 5 — Voer de evaluatie uit

De vastgelegde `response_id`s worden doorgegeven aan `evals.runs.create(...)` als gegevensbron. De
service speelt elke opgeslagen respons opnieuw af via elke evaluator.

### Stap 6 — Houd de voortgang bij en lees de resultaten

Na voltooiing drukt het voorbeeld het aantal resultaten en een
**`report_url`** af — een directe link naar de Foundry-portal, waar je scores per metriek,
geslaagde/en mislukte aantallen en afzonderlijk beoordeelde responsen kunt bekijken. Een mislukte of geannuleerde uitvoering veroorzaakt een fout. Het voorbeeld stopt na 15 minuten met pollen; dit **annuleert** de cloudevaluatie niet. Gebruik de afgedrukte ID om de uitvoering in de portal te controleren.

---

## Voer het uit

```bash
python lesson-3-agent-evals/agent-evals.py
```

Standaard evalueert het de eerste voorbeeldquery
(`"I'm new here! Has anyone worked at Microsoft here?"`). Er zijn nog twee voorbeeldqueries voor leren en programmeren
opgenomen in `run_evaluation_workflow()` — vervang de `query` variabele om scenario's voor doorverwijzing uit te proberen
waarbij meer agents in één uitvoering aan bod komen.

Verwachte uitvoer in de console:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Observeerbaarheid en tracering

Evaluaties vertellen je *hoe goed* de responsen waren; **observeerbaarheid** vertelt je *wat er is gebeurd*
om ze te produceren. Het evaluatiescript gebruikt opgeslagen respons-ID's en schakelt tracering niet in; een Application Insights-resource is niet nodig. Als je dit wilt inschakelen, koppel je Application Insights aan het project, installeer je de optionele exporter in je virtuele omgeving en schakel je deze eenmaal in `create_agents`, direct na het aanmaken van `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Gebruik tracering om een lage score te onderzoeken: heeft de agent voor werknemers bijvoorbeeld überhaupt bestandzoeken aangeroepen? Laat het vastleggen van gevoelige inhoud uitgeschakeld wanneer je met echte werknemersgegevens werkt. Het opnemen en bewaren van telemetrie kan kosten met zich meebrengen.

---

## Van ‘uitvoeren’ naar ‘goed’: hoe je dit in de praktijk gebruikt

- **Controle vóór release.** Voer evaluaties uit met een vaste verzameling representatieve queries voordat je
  een nieuwe prompt of een nieuw model promoveert. Vergelijk de scores met de vorige versie — beschouw een daling als een
  regressie.
- **Nachtelijke kwaliteitssignaal.** Plan de evaluatie in om afwijkingen op te sporen die worden veroorzaakt door wijzigingen in gegevens of
  afhankelijkheden.
- **Combineer met smoketests.** Voer de [smoketest van Les 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  uit op een geïmplementeerd endpoint. Gebruik evaluaties volgens een schema of vóór een release voor een grondigere kwaliteitscontrole; in deze cursus wordt geen van beide live controles automatisch bij elke samenvoeging uitgevoerd.

---

## Opmerking over SDK-compatibiliteit

Het voorbeeld gebruikt de OpenAI-client die aan het project is gekoppeld en het [evaluatiecontract voor opgeslagen responsen](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Gebruik de vastgezette afhankelijkheden van de cursus wanneer je de uitleg volgt. Als een toolspecifieke metriek geen score heeft, controleer dan of die respons daadwerkelijk een toolaanroep of de uitvoer daarvan bevatte; een antwoord dat alleen taken overdraagt, is geen volledig antwoord.

De OpenAI-clientbibliotheek kan een waarschuwing over veroudering van de Evals API van OpenAI weergeven. Dit voorbeeld gebruikt **het endpoint van je Foundry-project**, en niet `api.openai.com`; gebruik de bovenstaande Microsoft Foundry-handleiding voor het servicecontract van Azure.

---

## Wat nu?

Evaluatie stopt niet na de lancering. [Les 12](../lesson-12-production-monitoring/README.md) scoort live verkeer met continue evaluatie, [Les 9](../lesson-9-agent-optimizer/README.md) gebruikt een evaluatiedataset om een agent automatisch te verbeteren (preview), en [Les 13](../lesson-13-agent-cicd/README.md) maakt van evaluaties en smoketests controlepunten voor pull-aanvragen.

---

## Bronnen

- [Generatieve AI-modellen en -toepassingen evalueren (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Ingebouwde evaluators voor generatieve AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observeerbaarheid in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestratie van agentoverdracht](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [De Microsoft Copilot-harness gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van de Microsoft Copilot-harness en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents aangestuurd door de Microsoft Copilot-harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents vergelijken met agents met een aangepaste engine voor Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Overzicht van agenttracering en kostenoverwegingen](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->