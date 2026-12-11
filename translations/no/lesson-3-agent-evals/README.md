# Leksjon 3: Agent-evalueringer med Microsoft Foundry

Velkommen til den tredje leksjonen i **"Bygging av AI-agenter fra grunnen av til produksjon"** kurset!

I [Leksjon 2](../lesson-2-agent-development/README.md) bygget du agenter. I denne leksjonen
lærer du å svare på et langt vanskeligere spørsmål: **er de gode?** Det er enkelt å sende ut en agent som
kjører; å vite om den ruter riktig, holder seg til dataene dine og bruker
verktøyene sine riktig, er det som skiller en demo fra et produksjonssystem.

I denne leksjonen går vi gjennom:

- Hvorfor agentevaluering er viktig, og hvordan den skiller seg fra tradisjonell testing
- Forskjellen mellom **observerbarhet**, **røykprøver**, og **evalueringer**
- Arbeidsflyten med flere agenter som vi skal måle
- De innebygde **Microsoft Foundry-evaluatorene** (relevans, forankring, nøyaktighet ved verktøykall og utnyttelse av verktøyresultater)
- En trinnvis gjennomgang av evalueringsprosessen i [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Slik kjører du den og leser resultatene

---

## Hvorfor evaluere agenter?

En tradisjonell enhetstest fastslår at `add(2, 2) == 4`. Agenter fungerer ikke slik – den samme
ledeteksten kan gi forskjellige formuleringer hver gang, verktøy kan kalles i forskjellig rekkefølge, og
«riktig» er ofte et spørsmål om grad snarere enn et ja/nei-svar. Du kan ikke teste mot nøyaktige strenger.

I stedet evaluerer du agenter etter **kvalitetsdimensjoner** ved hjelp av modellbaserte *evaluatorer* (også
kalt «LLM som dommer») samt deterministiske kontroller av verktøybruken. Dette forteller deg blant annet:

- Svarte svaret faktisk på spørsmålet? (**relevans**)
- Er svaret støttet av de innhentede dataene, eller hallusinerte agenten? (**forankring**)
- Kalte agenten riktig verktøy med riktige argumenter? (**nøyaktighet ved verktøykall**)
- Brukte agenten faktisk det verktøyet returnerte? (**utnyttelse av verktøyresultater**)

### Tre komplementære kvalitetslag

Dette er ikke teknikker som konkurrerer med hverandre – en produksjonsagent bruker alle tre:

| Lag | Spørsmålet det besvarer | Kostnad | Når det kjøres | Gjennomgås i |
|-------|--------------------|------|--------------|------------|
| **Observerbarhet / og sporing** | *Hva gjorde agenten, trinn for trinn?* | Inntak og oppbevaring av telemetri kan medføre kostnader | Kontinuerlig i produksjon etter konfigurering | Denne leksjonen |
| **Røykprøver** | *Er agenten tilgjengelig og følger den den grunnleggende ledeteksten sin??* | Ett eller flere aktive modellkall | Manuelt etter distribusjon i dette kurset | [Leksjon 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evalueringer** | *Hvor **gode** er svarene?* | Tregere, modellbasert prising | Ved behov / hver natt / før lansering | Denne leksjonen |

Røykprøver svarer på «ble det ødelagt?», mens evalueringer svarer på «er det bra?». Du trenger begge deler.

---

## Forutsetninger

1. Fullført [Leksjon 2](../lesson-2-agent-development/README.md) (agenter + vektorbutikk).
2. Et **Microsoft Foundry-** prosjekt med rollen **Foundry User** og en chatdistribusjon for dommeren. Sjekk [forutsetningene for skyevaluering](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autentisert: `az login`.
4. **Python 3.12+** og det virtuelle miljøet fra leksjon 2 aktivert. Kjør fra rotmappen til repositoriet:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Bruk variablene fra roten av repositoriet på nytt `.env`:

   | Variabel | Formål |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endepunktet for Foundry-prosjektet (`https://<account>.services.ai.azure.com/api/projects/<project>`). Leses av agentenes `FoundryChatClient` **og** evalueringshjelperen. |
   | `FOUNDRY_MODEL` | Modell-distribusjonen agentene **kjører** på (f.eks. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Distribusjon for kodeforespørsler (har standardverdien `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorbutikken for medarbeiderkatalogen som ble opprettet i leksjon 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Modell-distribusjonen som brukes **av evaluatorene** (har standardverdien `FOUNDRY_MODEL`, deretter `gpt-5.1`) |

> Evaluatorene drives selv av en modell, så `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> bestemmer hvilken distribusjon som utfører vurderingen – det trenger ikke å være den samme modellen som
> agentene bruker.

---

## Arbeidsflyten vi evaluerer

For å evaluere noe må du først kjøre det. Denne leksjonen bruker på nytt **utviklerintroduksjonens**
arbeidsflyt med flere agenter: en **triage-** koordinator overleverer oppgaver til tre spesialister.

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

Arbeidsflyten er bygget med Microsoft Agent Frameworks **overleverings-** orkestrering. Nøkkelen
til evalueringen er at **hver agenttur lagres på serversiden** og identifiseres med en
`response_id`. Det er disse ID-ene vi sender til evalueringstjenesten.

---

## Evalueringsprosessen, trinn for trinn

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementerer en prosess med seks trinn. Her er hva hvert trinn gjør
og hvorfor.

### Trinn 1 – Kjør arbeidsflyten og spor svar-ID-er

Eksempelet sender `store=True` til standardalternativene for hver agent og kjører `workflow.run(query, stream=True)`. For hver agent registrerer det hver unike `AgentResponseUpdate.response_id`. En svar-ID identifiserer ett lagret modellsvar, ikke en hel samtale. Lagrede svar er råmaterialet
for evaluering – du vurderer *ekte* svar som ligner produksjonssvar, ikke nygenererte
svar.

### Trinn 2 – Oppsummer det som ble registrert

En rask oppsummering viser hvor mange svar hver agent produserte, slik at du kan bekrefte at arbeidsflyten
faktisk brukte agentene du har tenkt å evaluere.

### Trinn 3 – Hent de endelige svarene

For hver agent hentes det siste `response_id` gjennom prosjektets OpenAI-kompatible
klient (`project_client.get_openai_client().responses.retrieve(...)`) slik at du kan forhåndsvise
teksten som skal vurderes.

### Trinn 4 – Opprett evalueringen

En evaluering opprettes med fire **innebygde Foundry-evaluatorer**:

| Evaluator | `evaluator_name` | Hva den måler |
|-----------|------------------|------------------|
| Relevans | `builtin.relevance` | Besvarer svaret brukerens forespørsel? |
| Forankring | `builtin.groundedness` | Er svaret støttet av innhentede/verktøydata (og ikke hallusinert)? |
| Nøyaktighet ved verktøykall | `builtin.tool_call_accuracy` | Ble de riktige verktøyene kalt med de riktige argumentene? |
| Utnyttelse av verktøyresultater | `builtin.tool_output_utilization` | Brukte agenten faktisk verktøyresultatene i svaret sitt? |

Hver evaluator initialiseres med distribusjonen som er angitt i `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Hvorfor disse fire?** Relevans og forankring måler *svarenes kvalitet*; De to verktøy-
> evaluatorene måler *agentisk atferd* – den delen tradisjonelle NLP-målinger ikke fanger opp i det hele tatt. I et
> system med verktøy og flere agenter er det ofte i verktøymålingene de egentlige regresjonene skjuler seg.

### Trinn 5 – Kjør evalueringen

De registrerte `response_id`sene sendes til `evals.runs.create(...)` som datakilde. Tjenesten
kjører hvert lagrede svar gjennom hver evaluator på nytt.

### Trinn 6 – Følg med på og les resultatene

Når kjøringen er fullført, skriver eksempelet ut antall resultater og en
**`report_url`** – en direkte lenke til Foundry-portalen der du kan undersøke poengsummer for hver måling,
beståtte/og mislykkede kjøringer samt enkeltvurderte svar. En mislykket eller avbrutt kjøring utløser en feil. Eksempelet slutter å spørre etter 15 minutter; dette **av** bryter ikke den pågående skykjøringen. Bruk ID-en som skrives ut, for å kontrollere portalen.

---

## Kjør den

```bash
python lesson-3-agent-evals/agent-evals.py
```

Som standard evalueres det første eksempelspørsmålet
(`"I'm new here! Has anyone worked at Microsoft here?"`). To andre eksempelspørsmål om læring og koding
er inkludert i `run_evaluation_workflow()` – bytt ut `query` variabelen for å prøve rutingsscenarioer
som bruker flere agenter i én kjøring.

Forventet konsollflyt:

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

## Observerbarhet og sporing

Evalueringer forteller deg *hvor gode* svarene var; **observerbarhet** forteller deg *hva som skjedde*
for å produsere dem. Evalueringsskriptet bruker lagrede svar-ID-er og aktiverer ikke sporing eller krever en Application Insights-ressurs. Hvis du vil aktivere dette, kobler du Application Insights til prosjektet, installerer den valgfrie eksportøren i det virtuelle miljøet og aktiverer den én gang i `create_agents`, rett etter at du har opprettet `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Bruk sporing til å undersøke en lav poengsum: for eksempel om medarbeideragenten i det hele tatt kalte filsøk. La registrering av sensitivt innhold være deaktivert når du bruker ekte medarbeiderdata. Inntak og oppbevaring av telemetri kan medføre kostnader.

---

## Fra «kjører» til «bra»: slik bruker du dette i praksis

- **Kvalitetsport før lansering.** Kjør evalueringer mot et fast sett med representative forespørsler før du
  promoterer en ny ledetekst eller modell. Sammenlign poengsummene med forrige versjon – betrakt en nedgang som en
  regresjon.
- **Nattlig kvalitetssignal.** Planlegg evalueringen for å fange opp avvik som skyldes endringer i data eller
  avhengigheter.
- **Kombiner med røykprøver.** Kjør [røykprøven fra leksjon 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  mot et distribuert endepunkt. Bruk evalueringer etter en plan eller før en lansering for en grundigere kvalitetskontroll; i dette kurset kjøres ingen av de aktive kontrollene automatisk ved hver sammenslåing.

---

## Merknad om SDK-kompatibilitet

Eksempelet bruker den prosjekttilknyttede OpenAI-klienten og [evalueringskontrakten for lagrede svar](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Bruk kursets låste avhengigheter når du følger gjennomgangen. Hvis en verktøyspesifikk måling ikke har noen poengsum, bør du kontrollere om svaret faktisk inneholdt et verktøykall eller resultatet av det; et svar som bare overleverer oppgaven, er ikke et fullstendig svar.

OpenAI-klientbiblioteket kan vise en advarsel om at OpenAIs Evals-API er foreldet. Dette eksempelet kaller **endepunktet til Foundry-prosjektet ditt**, ikke `api.openai.com`; bruk Microsoft Foundry-veiledningen ovenfor for kontrakten til Azure-tjenesten.

---

## Hva du kan gjøre videre

Evalueringen stopper ikke ved lansering. [Leksjon 12](../lesson-12-production-monitoring/README.md) evaluerer løpende trafikk kontinuerlig, [Leksjon 9](../lesson-9-agent-optimizer/README.md) bruker et evalueringsdatasett til å forbedre en agent automatisk i (forhåndsversjon), og [Leksjon 13](../lesson-13-agent-cicd/README.md) gjør evalueringer og røykprøver til godkjenningskrav for pull requests.

---

## Ressurser

- [Evaluer generative KI-modeller og -applikasjoner (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Innebygde evaluatorer for generativ KI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observerbarhet i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestrering av agentoverlevering](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med promptagenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot-harnessen og robusthet for vertsbaserte agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter med agenter med tilpasset motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasjon mellom Microsoft Agent Framework og Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Oversikt over agentsporing og kostnadshensyn](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->