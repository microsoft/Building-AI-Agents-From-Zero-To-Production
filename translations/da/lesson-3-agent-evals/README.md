# Lektion 3: Agentvurderinger med Microsoft Foundry

Velkommen til tredje lektion i kurset **"Opbygning af AI-agenter fra bunden til produktion"** !!

I [Lektion 2](../lesson-2-agent-development/README.md) byggede du agenter. I denne lektion
lærer du at besvare et langt sværere spørgsmål: **er de gode?** Det er nemt at sende en agent i produktion, når den
kører; at vide, om den videresender korrekt, holder sig til dine data og bruger sine
værktøjer korrekt, er det, der adskiller en demo fra et produktionssystem.

I denne lektion gennemgår vi:

- Hvorfor evaluering af agenter er vigtig, og hvordan den adskiller sig fra traditionel test
- Forskellen mellem **observerbarhed**, **røgt tests**, og **evalueringer**
- Arbejdsgangen med flere agenter, som vi skal måle
- De indbyggede **Microsoft Foundry-evaluatorer** (relevans, forankring, nøjagtighed af værktøjskald, udnyttelse af værktøjsoutput)
- En trinvis gennemgang af evalueringsforløbet i [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Sådan kører du det og læser resultaterne

---

## Hvorfor evaluere agenter?

En traditionel enhedstest kontrollerer, at `add(2, 2) == 4`. Agenter fungerer ikke sådan — den samme
prompt kan give forskellige formuleringer hver gang, værktøjer kan blive kaldt i forskellig rækkefølge, og
"korrekt" er ofte et spørgsmål om grad snarere end et ja/nej. Du kan ikke kontrollere nøjagtige strenge.

I stedet evaluerer du agenter ud fra **kvalitetsdimensioner** ved hjælp af modelbaserede *evaluatorer* (også
kaldet "LLM som dommer") samt deterministiske kontroller af værktøjsbrug. Det fortæller dig blandt andet:

- Besvarede svaret rent faktisk spørgsmålet? (**relevans**)
- Understøttes svaret af de hentede data, eller hallucinerede agenten? (**forankring**)
- Kaldte agenten det rigtige værktøj med de rigtige argumenter? (**nøjagtighed af værktøjskald**)
- Brugte agenten rent faktisk det, værktøjet returnerede? (**udnyttelse af værktøjsoutput**)

### Tre supplerende kvalitetslag

Det er ikke konkurrerende teknikker — en agent i produktion bruger alle tre:

| Lag | Spørgsmål, det besvarer | Pris | Hvornår det køres | Dækket i |
|-------|--------------------|------|--------------|------------|
| **Observerbarhed / sporing** | *Hvad gjorde agenten, trin for trin?* | Indlæsning og opbevaring af telemetri kan medføre omkostninger | Løbende i produktion efter konfiguration | Denne lektion |
| **Røgt tests** | *Er agenten tilgængelig og følger den sin grundlæggende prompt?* | Et eller flere live modelkald | Manuelt efter installation i dette kursus | [Lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evalueringer** | *Hvor **gode** er svarene?* | Langsommere, modelbaserede omkostninger | Efter behov / hver nat / før udgivelse | Denne lektion |

Røgt tests besvarer spørgsmålet "gik det i stykker?"; evalueringer besvarer "er det godt?". Du har brug for begge dele.

---

## Forudsætninger

1. Gennemført [Lektion 2](../lesson-2-agent-development/README.md) (agenter + vektorlager).
2. Et **Microsoft Foundry** projekt med rollen **Foundry User** og en chatinstallation til dommeren. Se [forudsætningerne for skybaseret evaluering](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** godkendt: `az login`.
4. **Python 3.12+** og det virtuelle miljø fra Lektion 2 aktiveret. Kør følgende fra roden af lageret:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Genbrug variablerne fra roden af lageret `.env`:

   | Variabel | Formål |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Dit Foundry-projekts slutpunkt (`https://<account>.services.ai.azure.com/api/projects/<project>`). Læses af agenternes `FoundryChatClient` **og** evalueringshjælperen. |
   | `FOUNDRY_MODEL` | Modelinstallation, som **agenterne** kører på (f.eks. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Installation til kodeforespørgsler (bruger som standard `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Medarbejderkatalogets vektorlager, der blev oprettet i Lektion 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Modelinstallation, der bruges **af evaluatorerne** (bruger som standard `FOUNDRY_MODEL`, derefter `gpt-5.1`) |

> Evaluatorerne drives selv af en model, så `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> styrer, hvilken installation der udfører vurderingen — det behøver ikke at være den samme model, som dine
> agenter bruger.

---

## Arbejdsgangen, vi evaluerer

Først skal du køre det, du vil evaluere. I denne lektion genbruger vi arbejdsgangen **Developer Onboarding**
med flere agenter: en **triage-** koordinator overdrager opgaver til tre specialister.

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

Arbejdsgangen er bygget med Microsoft Agent Frameworks **overdragelses-** orkestrering. Det centrale
for evalueringen er, at **hver agenttur gemmes på serversiden** og identificeres med et
`response_id`. Det er disse id'er, vi sender til evalueringstjenesten.

---

## Evalueringsforløbet trin for trin

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementerer et forløb med seks trin. Her er, hvad hvert trin gør
og hvorfor.

### Trin 1 — Kør arbejdsgangen, og registrer svar-id'er

Eksemplet sender `store=True` med i hver agents standardindstillinger og kører `workflow.run(query, stream=True)`. For hver agent registrerer det hvert unikt `AgentResponseUpdate.response_id`. Et svar-id identificerer ét gemt modelsvar, ikke en hel samtale. De gemte svar er det rå
materiale til evaluering — du bedømmer *ægte* produktionslignende svar, ikke svar, der er genereret på ny
.

### Trin 2 — Opsummér det, der blev registreret

En hurtig oversigt viser, hvor mange svar hver agent producerede, så du kan bekræfte, at arbejdsgangen
rent faktisk afprøvede de agenter, du vil bedømme.

### Trin 3 — Hent de endelige svar

For hver agent hentes det sidste `response_id` via projektets OpenAI-kompatible
klient (`project_client.get_openai_client().responses.retrieve(...)`) så du kan få vist et eksempel på den
tekst, der skal bedømmes.

### Trin 4 — Opret evalueringen

Der oprettes en evaluering med fire **indbyggede Foundry-evaluatorer**:

| Evaluator | `evaluator_name` | Hvad den måler |
|-----------|------------------|------------------|
| Relevans | `builtin.relevance` | Besvarer svaret brugerens anmodning? |
| Forankring | `builtin.groundedness` | Understøttes svaret af de hentede/værktøjsdata (og er det ikke hallucineret)? |
| Nøjagtighed af værktøjskald | `builtin.tool_call_accuracy` | Blev de rigtige værktøjer kaldt med de rigtige argumenter? |
| Udnyttelse af værktøjsoutput | `builtin.tool_output_utilization` | Brugte agenten rent faktisk værktøjets resultater i sit svar? |

Hver evaluator initialiseres med den installation, der er angivet af `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Hvorfor netop disse fire?** Relevans og forankring måler *svarenes kvalitet*; de to evaluatorer af værktøjer
> måler *agentisk adfærd* — den del, som traditionelle NLP-målinger slet ikke fanger. I et
> system med værktøjer og flere agenter er det ofte værktøjsmålingerne, der afslører de egentlige regressioner.

### Trin 5 — Kør evalueringen

De indsamlede `response_id`s sendes til `evals.runs.create(...)` som datakilde. Tjenesten
afspiller hvert gemt svar gennem alle evaluatorerne.

### Trin 6 — Overvåg og læs resultaterne

Når kørslen er færdig, udskriver eksemplet antallet af resultater og et
**`report_url`** — et dybt link til Foundry-portalen, hvor du kan undersøge point for hver måling,
beståede/og ikke-beståede resultater samt individuelle svar, der er blevet bedømt. En mislykket eller annulleret kørsel udløser en fejl. Eksemplet stopper med at afvente efter 15 minutter; det **annullerer** ikke skyens kørsel. Brug det udskrevne id til at kontrollere portalen.

---

## Kør det

```bash
python lesson-3-agent-evals/agent-evals.py
```

Som standard evaluerer det den første eksempelforespørgsel
(`"I'm new here! Has anyone worked at Microsoft here?"`). To yderligere eksempelforespørgsler om læring og kodning
findes i `run_evaluation_workflow()` — skift `query` variablen for at afprøve scenarier for videresendelse
der afprøver flere agenter i én kørsel.

Forventet forløb i konsollen:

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
for at frembringe dem. Evalueringsscriptet bruger gemte svar-id'er og aktiverer ikke sporing eller kræver en Application Insights-ressource. Hvis du vil tilvælge det, skal du knytte Application Insights til projektet, installere den valgfrie eksportør i dit virtuelle miljø og aktivere den én gang i `create_agents`, lige efter oprettelsen af `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Brug sporing til at undersøge en dårlig score: Kaldte medarbejderagenten for eksempel overhovedet filsøgning? Lad registrering af følsomt indhold være slået fra, når du arbejder med rigtige medarbejderdata. Indlæsning og opbevaring af telemetri kan medføre omkostninger.

---

## Fra "kører" til "god": sådan bruger du det i praksis

- **Kvalitetskontrol før udgivelse.** Kør evalueringer på et fast sæt repræsentative forespørgsler, før du
  udruller en ny prompt eller model. Sammenlign resultaterne med den tidligere version — betragt et fald som en
  regression.
- **Natligt kvalitetssignal.** Planlæg evalueringen, så den opdager afvigelser som følge af data- eller afhængigheds-
  ændringer.
- **Kombinér med røgt tests.** Kør [røgt testen fra Lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  mod et installeret slutpunkt. Brug evalueringer efter en tidsplan eller før udgivelse til en grundigere kvalitetskontrol; i dette kursus køres ingen af de to livekontroller automatisk ved hver sammenfletning.

---

## Bemærkning om SDK-kompatibilitet

Eksemplet bruger den projektbaserede OpenAI-klient og [evalueringskontrakten for gemte svar](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Behold kursets fastlåste afhængigheder, når du følger gennemgangen. Hvis en værktøjsspecifik måling ikke har nogen score, skal du kontrollere, om svaret rent faktisk indeholdt et værktøjskald eller dets output; et svar, der kun består af en overdragelse, er ikke et fuldstændigt svar.

OpenAI-klientbiblioteket kan udsende en advarsel om, at OpenAI's Evals API er forældet. Dette eksempel kalder **dit Foundry-projekts slutpunkt**, ikke `api.openai.com`; brug Microsoft Foundry-vejledningen ovenfor for at få oplysninger om Azure-tjenestens kontrakt.

---

## Hvad nu?

Evaluering stopper ikke, når løsningen er lanceret. [Lektion 12](../lesson-12-production-monitoring/README.md) evaluerer live trafik løbende, [Lektion 9](../lesson-9-agent-optimizer/README.md) bruger et evalueringsdatasæt til automatisk at forbedre en agent (forhåndsvisning), og [Lektion 13](../lesson-13-agent-cicd/README.md) omdanner evalueringer og røgt tests til kontroller for pull requests.

---

## Ressourcer

- [Evaluer generative AI-modeller og -programmer (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Indbyggede evaluatorer til generativ AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observerbarhed i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestrering af agentoverdragelser](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harnessen med promptagenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harnessen og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter med agenter med brugerdefineret motor til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Oversigt over agentsporting og overvejelser om omkostninger](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->