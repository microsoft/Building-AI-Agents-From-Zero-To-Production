# Les 3: Agent-evaluaties met Microsoft Foundry

Welkom bij de derde les van de **"AI-agents bouwen van nul tot productie"** cursus!

In [Les 2](../lesson-2-agent-development/README.md) heb je agents gebouwd. In deze les
leer je hoe je een veel moeilijkere vraag beantwoordt: **zijn ze eigenlijk goed?** Een agent
die werkt naar productie brengen is eenvoudig; weten of deze correct routeert, gegrond blijft in je gegevens en zijn
hulpmiddelen goed gebruikt, is wat een demo onderscheidt van een productiesysteem.

In deze les behandelen we:

- Waarom evaluatie van agents belangrijk is en hoe deze verschilt van traditioneel testen
- Het verschil tussen **observability**, **smoketests**, en **evaluaties**
- De multi-agentworkflow die we gaan meten
- De ingebouwde **evaluators van Microsoft Foundry** (relevantie, gegrondheid, nauwkeurigheid van toolaanroepen, gebruik van tooluitvoer)
- Een stapsgewijze uitleg van de evaluatiepipeline in [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Hoe je deze uitvoert en de resultaten leest

---

## Waarom agents evalueren?

Een traditionele unittests controleert of `add(2, 2) == 4`. Agents werken niet zo: dezelfde
prompt kan elke keer andere bewoordingen opleveren, tools kunnen in een andere volgorde worden aangeroepen en
'correct' is vaak een kwestie van gradatie in plaats van een booleaanse waarde. Je kunt niet controleren op exacte tekenreeksen.

In plaats daarvan evalueer je agents op basis van **kwaliteitsdimensies** met behulp van modelgebaseerde *evaluators* (ook
'LLM-as-a-judge' genoemd) plus deterministische controles van het toolgebruik. Zo krijg je antwoord op vragen als:

- Beantwoordde het antwoord daadwerkelijk de vraag? (**relevantie**)
- Wordt het antwoord ondersteund door de opgehaalde gegevens, of heeft de agent gehallucineerd? (**gegrondheid**)
- Heeft de agent de juiste tool met de juiste argumenten aangeroepen? (**nauwkeurigheid van toolaanroepen**)
- Heeft de agent daadwerkelijk gebruikgemaakt van wat de tool heeft teruggegeven? (**gebruik van tooluitvoer**)

### Drie complementaire kwaliteitslagen

Dit zijn geen concurrerende technieken: een productieagent gebruikt ze alle drie:

| Laag | Welke vraag beantwoordt deze? | Kosten | Wanneer deze wordt uitgevoerd | Behandeld in |
|-------|--------------------|------|--------------|------------|
| **Observability / tracering** | *Wat heeft de agent stap voor stap gedaan?* | Voor het opnemen en bewaren van telemetrie kunnen kosten in rekening worden gebracht | Continu in productie, na configuratie | Deze les |
| **Smoketests** | *Is de agent bereikbaar en volgt deze de basisprompt?* | Een of meer live modelaanroepen | Handmatig na implementatie in deze cursus | [Les 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluaties** | *Hoe **goed** zijn de antwoorden?* | Trager, modelgebruik wordt in rekening gebracht | Op aanvraag / 's nachts / vóór de release | Deze les |

Smoketests beantwoorden de vraag 'is er iets kapot?'; evaluaties beantwoorden de vraag 'is het goed?'. Je hebt beide nodig.

---

## Vereisten

1. Voltooi [Les 2](../lesson-2-agent-development/README.md) (agents + vectorstore).
2. Een **Microsoft Foundry** project met de rol **Foundry User** en een chatiimplementatie voor de beoordelaar. Controleer de [vereisten voor cloudevaluatie](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** geauthenticeerd: `az login`.
4. **Python 3.12+** en de virtuele omgeving van Les 2 geactiveerd. Voer vanuit de hoofdmap van de repository het volgende uit:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Gebruik de bestaande omgevingsvariabelen in de hoofdmap van je repository `.env`:

   | Variabele | Doel |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Het eindpunt van je Foundry-project (`https://<account>.services.ai.azure.com/api/projects/<project>`). Wordt gelezen door de agents' `FoundryChatClient` **en** de evaluatiehelper. |
   | `FOUNDRY_MODEL` | Modelimplementatie waarop de **agents** draaien (bijv. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementatie voor codeerverzoeken (heeft standaard de waarde `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | De vectorstore voor de werknemersdirectory die in Les 2 is gemaakt |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Modelimplementatie die wordt gebruikt **door de evaluators** (heeft standaard de waarde `FOUNDRY_MODEL`, daarna `gpt-5.1`) |

> De evaluators worden zelf ook aangedreven door een model, dus `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> bepaalt welke implementatie de beoordeling uitvoert — dit hoeft niet hetzelfde model te zijn dat je
> agents gebruiken.

---

## De workflow die we evalueren

Om iets te evalueren, moet je het eerst uitvoeren. In deze les wordt de **Developer Onboarding**
multi-agentworkflow hergebruikt: een **triage** coördinator draagt het werk over aan drie specialisten.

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

De workflow is gebouwd met de **handoff** orchestratie van Microsoft Agent Framework. Het belangrijkste
idee voor evaluatie is dat **elke beurt van een agent server-side wordt opgeslagen** en wordt geïdentificeerd met een
`response_id`. Deze ID's geven we door aan de evaluatieservice.

---

## De evaluatiepipeline, stap voor stap

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) voert een pipeline met zes stappen uit. Dit doet elke stap
en daarom.

### Stap 1 — Voer de workflow uit en houd respons-ID's bij

Het voorbeeld geeft `store=True` mee in de standaardopties van elke agent en voert `workflow.run(query, stream=True)`uit. Voor elke agent worden alle unieke `AgentResponseUpdate.response_id`bijgehouden. Een respons-ID identificeert één opgeslagen modelrespons, niet een volledig gesprek. Opgeslagen responses zijn het onbewerkte
materiaal voor evaluatie — je beoordeelt *echte* responses die de productie weerspiegelen, geen opnieuw gegenereerde
responses.

### Stap 2 — Vat vastgelegde gegevens samen

Er wordt een kort overzicht afgedrukt van het aantal responses dat elke agent heeft geproduceerd, zodat je kunt controleren of de workflow
daadwerkelijk de agents heeft gebruikt die je wilt beoordelen.

### Stap 3 — Haal de laatste responses op

Voor elke agent wordt de laatste `response_id` opgehaald via de OpenAI-compatibele
client van het project (`project_client.get_openai_client().responses.retrieve(...)`) zodat je een voorbeeld kunt bekijken van de
tekst die wordt beoordeeld.

### Stap 4 — Maak de evaluatie

Er wordt een evaluatie gemaakt met vier **ingebouwde evaluators van Foundry**:

| Evaluator | `evaluator_name` | Wat deze meet |
|-----------|------------------|------------------|
| Relevantie | `builtin.relevance` | Beantwoordt de respons het verzoek van de gebruiker? |
| Gegrondheid | `builtin.groundedness` | Wordt de respons ondersteund door opgehaalde/toolgegevens (en is deze niet gehallucineerd)? |
| Nauwkeurigheid van toolaanroepen | `builtin.tool_call_accuracy` | Zijn de juiste tools met de juiste argumenten aangeroepen? |
| Gebruik van tooluitvoer | `builtin.tool_output_utilization` | Heeft de agent de toolresultaten daadwerkelijk in zijn antwoord gebruikt? |

Elke evaluator wordt geïnitialiseerd met de implementatie die is opgegeven door `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Waarom deze vier?** Relevantie en gegrondheid meten de *kwaliteit van het antwoord*; de twee evaluators voor tools meten
> agentisch gedrag *— het aspect dat traditionele NLP-statistieken volledig missen. Bij een* systeem met tools en meerdere agents zijn toolstatistieken vaak de plek waar echte regressies verborgen zitten.
> Voor een systeem met tools en meerdere agents zijn toolstatistieken vaak de plek waar echte regressies verborgen zitten.

### Stap 5 — Voer de evaluatie uit

De vastgelegde `response_id`s worden doorgegeven aan `evals.runs.create(...)` als gegevensbron. De
service speelt elke opgeslagen respons opnieuw af via elke evaluator.

### Stap 6 — Houd de voortgang bij en lees de resultaten

Na voltooiing drukt het voorbeeld het aantal resultaten af en een
**`report_url`** — een directe link naar de Foundry-portal waar je scores per metriek,
geslaagde/en mislukte aantallen en afzonderlijk beoordeelde responses kunt bekijken. Een mislukte of geannuleerde uitvoering veroorzaakt een fout. Het voorbeeld stopt na 15 minuten met het controleren van de voortgang; hiermee wordt de clouduitvoering **niet** geannuleerd. Gebruik de afgedrukte ID om de portal te controleren.

---

## Voer het uit

```bash
python lesson-3-agent-evals/agent-evals.py
```

Standaard worden de eerste voorbeeldquery
(`"I'm new here! Has anyone worked at Microsoft here?"`)geëvalueerd. Er zijn nog twee voorbeeldquery's voor leren en coderen
opgenomen in `run_evaluation_workflow()` — vervang de `query` variabele om routeringsscenario's uit te proberen
waarbij meerdere agents in één uitvoering worden gebruikt.

Verwachte console-uitvoer:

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

## Observability en tracering

Evaluaties vertellen je *hoe goed* de responses waren; **observability** vertelt je *wat er is gebeurd*
om ze te produceren. Het evaluatiescript gebruikt opgeslagen respons-ID's, schakelt tracering niet in en vereist geen Application Insights-resource. Als je dit wilt inschakelen, verbind je Application Insights met het project, installeer je de optionele exporter in je virtuele omgeving en schakel je deze eenmalig in `create_agents`, direct na het aanmaken van `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Gebruik tracering om een slechte score te onderzoeken: heeft de werknemersagent bijvoorbeeld überhaupt bestandzoeken aangeroepen? Schakel het vastleggen van gevoelige inhoud uit als je met echte werknemersgegevens werkt. Voor het opnemen en bewaren van telemetrie kunnen kosten in rekening worden gebracht.

---

## Van 'uitvoeren' naar 'goed': hoe je dit in de praktijk gebruikt

- **Poort vóór release.** Voer evaluaties uit op een vaste set representatieve query's voordat je
  een nieuwe prompt of een nieuw model promoveert. Vergelijk de scores met de vorige versie — beschouw een daling als een
  regressie.
- **Kwaliteitssignaal voor nachtelijke runs.** Plan de evaluatie in om afwijkingen door wijzigingen in gegevens of afhankelijkheden
  op te sporen.
- **Combineer met smoketests.** Voer de [smoketest uit Les 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  tegen een geïmplementeerd eindpunt. Gebruik evaluaties volgens een schema of vóór een release voor een grondigere kwaliteitscontrole; in deze cursus wordt geen van beide live controles automatisch bij elke merge uitgevoerd.

---

## Opmerking over SDK-compatibiliteit

Het voorbeeld gebruikt de OpenAI-client die aan het project is gekoppeld en het [evaluatiecontract voor opgeslagen responses](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Gebruik de vastgezette afhankelijkheden van de cursus wanneer je de uitleg volgt. Als een metriek voor een specifieke tool geen score heeft, controleer dan of die respons daadwerkelijk een toolaanroep of de uitvoer ervan bevatte; een antwoord dat alleen uit een overdracht bestaat, is geen volledig antwoord.

De OpenAI-clientbibliotheek kan een waarschuwing over veroudering van de Evals API van OpenAI weergeven. Dit voorbeeld roept **het eindpunt van je Foundry-project aan**, en niet `api.openai.com`; gebruik de Microsoft Foundry-handleiding hierboven voor het servicecontract van Azure.

---

## Waar nu naartoe

Evaluatie stopt niet na de lancering. [Les 12](../lesson-12-production-monitoring/README.md) evalueert live verkeer continu, [Les 9](../lesson-9-agent-optimizer/README.md) gebruikt een evaluatiedataset om een agent automatisch te verbeteren (preview), en [Les 13](../lesson-13-agent-cicd/README.md) maakt van evaluaties en smoketests poorten voor pull-aanvragen.

---

## Bronnen

- [Generatieve AI-modellen en -toepassingen evalueren (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Ingebouwde evaluators voor generatieve AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observability in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Agent-handofforchestratie](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [De Microsoft Copilot-harnas gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van het Microsoft Copilot-harnas en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents aangedreven door het Microsoft Copilot-harnas in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents en agents met een aangepaste engine vergelijken voor Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Overzicht van agenttracering en kostenoverwegingen](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->