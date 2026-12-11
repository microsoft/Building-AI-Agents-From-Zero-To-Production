# Lektion 3: Agent-evalueringer med Microsoft Foundry

Velkommen til tredje lektion i **"At bygge AI-agenter fra bunden til produktion"** kurset!

I [lektion 2](../lesson-2-agent-development/README.md) byggede du agenter. I denne lektion
lærer du at besvare et langt sværere spørgsmål: **er de gode?** Det er nemt at sende en agent i produktion, som
kører; at vide, om den dirigerer korrekt, holder sig til dine data og bruger sine
værktøjer rigtigt, er det, der adskiller en demo fra et produktionssystem.

I denne lektion gennemgår vi:

- Hvorfor agent-evaluering er vigtig, og hvordan den adskiller sig fra traditionel test
- Forskellen mellem **observerbarhed**, **smoketests**, og **evalueringer**
- Multiagent-workflowet, vi skal måle
- De indbyggede **Microsoft Foundry-evaluatorer** (relevans, forankring, nøjagtighed af værktøjskald, udnyttelse af værktøjsoutput)
- En trinvis gennemgang af evalueringspipelinen i [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Sådan køres den, og sådan læses resultaterne

---

## Hvorfor evaluere agenter?

En traditionel enhedstest kontrollerer, at `add(2, 2) == 4`. Agenter fungerer ikke sådan — den samme
prompt kan give forskellige formuleringer ved hver kørsel, værktøjer kan kaldes i forskellig rækkefølge, og
"korrekt" er ofte et spørgsmål om grad snarere end et ja eller nej. Du kan ikke kontrollere nøjagtige strenge.

I stedet evaluerer du agenter ud fra **kvalitetsdimensioner** ved hjælp af modelbaserede *evalueringer* (også
kaldet "LLM-as-a-judge") samt deterministiske kontroller af værktøjsbrug. Det fortæller dig blandt andet:

- Besvarede svaret faktisk spørgsmålet? (**relevans**)
- Er svaret understøttet af de hentede data, eller hallucinerede agenten? (**forankring**)
- Kaldte agenten det rigtige værktøj med de rigtige argumenter? (**nøjagtighed af værktøjskald**)
- Brugte agenten faktisk det, værktøjet returnerede? (**udnyttelse af værktøjsoutput**)

### Tre supplerende kvalitetslag

Disse teknikker konkurrerer ikke med hinanden — en produktionsagent bruger alle tre:

| Lag | Spørgsmål, det besvarer | Omkostning | Hvornår det køres | Gennemgås i |
|-------|--------------------|------|--------------|------------|
| **Observerbarhed / sporing** | *Hvad gjorde agenten, trin for trin?* | Indlæsning og opbevaring af telemetri kan medføre omkostninger | Kontinuerligt i produktion efter konfiguration | Denne lektion |
| **Smoketests** | *Kan agenten nås og følger den sin grundlæggende prompt?* | Et eller flere live-modelkald | Manuelt efter udrulning i dette kursus | [Lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evalueringer** | *Hvor **gode** er svarene?* | Langsommere, modelafregnet | Efter behov / natligt / før udgivelse | Denne lektion |

Smoketests besvarer "gik det i stykker?"; evalueringer besvarer "er det godt?". Du har brug for begge dele.

---

## Forudsætninger

1. Gennemført [lektion 2](../lesson-2-agent-development/README.md) (agenter + vektorbutik).
2. Et **Microsoft Foundry** projekt med rollen **Foundry User** og en chatinstallation til dommeren. Se [forudsætningerne for skybaseret evaluering](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** godkendt: `az login`.
4. **Python 3.12+** og det virtuelle miljø fra lektion 2 aktiveret. Fra rodmappen i repositoriet:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Genbrug disse variabler fra rodmappen i repositoriet `.env`:

   | Variabel | Formål |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Dit Foundry-projekts slutpunkt (`https://<account>.services.ai.azure.com/api/projects/<project>`). Læses af agenternes `FoundryChatClient` **og** evalueringshjælperen. |
   | `FOUNDRY_MODEL` | Modelinstallation, som **agenterne** kører på (f.eks. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Installation til kodningsanmodninger (standardværdien er `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Medarbejderkatalogets vektorbutik, oprettet i lektion 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Modelinstallation, der bruges **af evaluatorerne** (standardværdien er `FOUNDRY_MODEL`, derefter `gpt-5.1`) |

> Evaluatorerne drives selv af en model, så `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> styrer, hvilken installation der udfører bedømmelsen — den behøver ikke være den samme model, som dine
> agenter bruger.

---

## Workflowet, vi evaluerer

For at evaluere noget skal du først køre det. Denne lektion genbruger **Developer Onboarding-**
multiagent-workflowet: en **triage** koordinator overdrager opgaver til tre specialister.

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

Workflowet er bygget med Microsoft Agent Frameworks **overdragelses-** orkestrering. Den vigtige
idé med evaluering er, at **hver agenttur gemmes på serversiden** og identificeres med et
`response_id`. Disse ID'er giver vi videre til evalueringstjenesten.

---

## Evalueringspipelinen trin for trin

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementerer en pipeline med seks trin. Her er, hvad hvert trin gør
og hvorfor.

### Trin 1 — Kør workflowet, og spor svar-id'er

Eksemplet overfører `store=True` i hver agents standardindstillinger og kører `workflow.run(query, stream=True)`. For hver agent registreres hvert unikt `AgentResponseUpdate.response_id`. Et svar-id identificerer ét gemt modelsvar, ikke en hel samtale. De gemte svar er det rå
materiale til evaluering — du bedømmer *reelle* produktionslignende svar, ikke nygenererede
svar.

### Trin 2 — Opsummér det indsamlede

En hurtig opsummering viser, hvor mange svar hver agent producerede, så du kan bekræfte, at workflowet
rent faktisk aktiverede de agenter, du har til hensigt at bedømme.

### Trin 3 — Hent de endelige svar

For hver agent hentes det sidste `response_id` via projektets OpenAI-kompatible
klient (`project_client.get_openai_client().responses.retrieve(...)`) så du kan få vist en forhåndsvisning af den
tekst, der bliver bedømt.

### Trin 4 — Opret evalueringen

En evaluering oprettes med fire **indbyggede Foundry-evaluatorer**:

| Evaluator | `evaluator_name` | Hvad den måler |
|-----------|------------------|------------------|
| Relevans | `builtin.relevance` | Besvarer svaret brugerens anmodning? |
| Forankring | `builtin.groundedness` | Er svaret understøttet af hentede/værktøjsdata (og ikke hallucineret)? |
| Nøjagtighed af værktøjskald | `builtin.tool_call_accuracy` | Blev de rigtige værktøjer kaldt med de rigtige argumenter? |
| Udnyttelse af værktøjsoutput | `builtin.tool_output_utilization` | Brugte agenten faktisk værktøjsresultaterne i sit svar? |

Hver evaluator initialiseres med den installation, der er angivet af `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Hvorfor netop disse fire?** Relevans og forankring måler *svarkvalitet*; De to værktøjs-
> evaluatorer måler *agentisk adfærd* — den del, som traditionelle NLP-målinger slet ikke opfanger. I et
> system med værktøjsbrug og flere agenter er det ofte i værktøjsmålingerne, at de egentlige regressioner gemmer sig.

### Trin 5 — Kør evalueringen

De indsamlede `response_id`overføres til `evals.runs.create(...)` som datakilde. Tjenesten
genafspiller hvert gemt svar gennem alle evaluatorerne.

### Trin 6 — Overvåg, og læs resultaterne

Når kørslen er fuldført, udskriver eksemplet antallet af resultater og et
**`report_url`** — et dybt link til Foundry-portalen, hvor du kan undersøge point for hver måling,
beståede/og ikke-beståede resultater samt individuelt bedømte svar. En mislykket eller annulleret kørsel udløser en fejl. Eksemplet stopper med at afvente efter 15 minutter; det **annullerer** ikke skyens kørsel. Brug det udskrevne ID til at kontrollere portalen.

---

## Kør det

```bash
python lesson-3-agent-evals/agent-evals.py
```

Som standard evaluerer det den første eksempelforespørgsel
(`"I'm new here! Has anyone worked at Microsoft here?"`). Der er yderligere to eksempelforespørgsler om læring og kodning
i `run_evaluation_workflow()` — skift `query` variablen for at prøve routingscenarier
der aktiverer flere agenter i en enkelt kørsel.

Forventet konsolforløb:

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

## Observerbarhed og sporing

Evalueringer fortæller dig, *hvor gode* svarene var; **observerbarhed** fortæller dig, *hvad der skete*
for at frembringe dem. Evalueringsscriptet bruger gemte svar-id'er, aktiverer ikke sporing og kræver ikke en Application Insights-ressource. Hvis du vil tilvælge det, skal du tilknytte Application Insights til projektet, installere den valgfrie eksportør i dit virtuelle miljø og aktivere den én gang i `create_agents`, lige efter oprettelsen af `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Brug sporing til at undersøge en lav score: for eksempel om medarbejderagenten overhovedet kaldte filsøgning. Undlad at registrere følsomt indhold med rigtige medarbejderdata. Indlæsning og opbevaring af telemetri kan medføre omkostninger.

---

## Fra "kører" til "god": sådan bruger du det i praksis

- **Kontrol før udgivelse.** Kør evalueringer på et fast sæt repræsentative forespørgsler, før du
  promoverer en ny prompt eller model. Sammenlign scorerne med den forrige version — betragt et fald som en
  regression.
- **Natligt kvalitetssignal.** Planlæg evalueringen for at opdage afvigelser som følge af ændringer i data eller
  afhængigheder.
- **Kombinér med smoketests.** Kør [smoketesten fra lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  mod et udrullet slutpunkt. Brug evalueringer efter en tidsplan eller før udgivelse til en dybere kvalitetskontrol; ingen af de livekontroller køres automatisk ved hver sammenfletning i dette kursus.

---

## Bemærkning om SDK-kompatibilitet

Eksemplet bruger den projektafgrænsede OpenAI-klient og [evalueringskontrakten for gemte svar](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Brug kursets fastlåste afhængigheder, når du følger gennemgangen. Hvis en værktøjsspecifik måling ikke har en score, skal du kontrollere, om svaret faktisk indeholdt et værktøjskald eller dets output; et svar, der kun består af en overdragelse, er ikke et fuldstændigt svar.

OpenAI-klientbiblioteket kan udsende en advarsel om, at OpenAI's Evals API er forældet. Dette eksempel kalder **dit Foundry-projekts slutpunkt**, ikke `api.openai.com`; brug Microsoft Foundry-vejledningen ovenfor for Azure-tjenestekontrakten.

---

## Hvad er næste skridt?

Evalueringen slutter ikke ved lanceringen. [Lektion 12](../lesson-12-production-monitoring/README.md) bedømmer live trafik med løbende evaluering, [lektion 9](../lesson-9-agent-optimizer/README.md) bruger et evalueringsdatasæt til automatisk at forbedre en agent (forhåndsvisning), og [lektion 13](../lesson-13-agent-cicd/README.md) gør evalueringer og smoketests til pull request-kontroller.

---

## Ressourcer

- [Evaluering af generative AI-modeller og -applikationer (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Indbyggede evaluatorer til generativ AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observerbarhed i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestrering af agentoverdragelser](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harness med prompt-agenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harness og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenligning af deklarative agenter og agenter med brugerdefineret motor til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework-integration med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Oversigt over agents sporing og omkostningsovervejelser](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->