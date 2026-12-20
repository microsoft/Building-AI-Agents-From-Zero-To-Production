# Leksjon 3: Evaluering av agenter med Microsoft Foundry

Velkommen til den tredje leksjonen i kurset **"Bygging av AI-agenter fra grunnen av til produksjon"** kurset!

I [Leksjon 2](../lesson-2-agent-development/README.md) bygde du agenter. I denne leksjonen
skal du lære å svare på et langt vanskeligere spørsmål: **er de egentlig gode?** Det er enkelt å levere en agent som
fungerer; å vite om den ruter forespørsler riktig, holder seg til dataene dine og bruker
verktøyene sine riktig, er det som skiller en demo fra et produksjonssystem.

I denne leksjonen går vi gjennom:

- Hvorfor evaluering av agenter er viktig, og hvordan den skiller seg fra tradisjonell testing
- Forskjellen mellom **observerbarhet**, **røyk-tester**, og **evalueringer**
- Arbeidsflyten med flere agenter som vi skal måle
- De innebygde **evaluatorene i Microsoft Foundry** (relevans, forankring, nøyaktighet i verktøykall, utnyttelse av verktøyresultater)
- En trinnvis gjennomgang av evalueringspipelinen i [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Slik kjører du den og leser resultatene

---

## Hvorfor evaluere agenter?

En tradisjonell enhetstest kontrollerer at `add(2, 2) == 4`. Agenter fungerer ikke slik – den samme
forespørselen kan gi ulike formuleringer hver gang, verktøy kan kalles i forskjellig rekkefølge, og
«riktig» er ofte et spørsmål om grad snarere enn et ja/nei-svar. Du kan ikke kontrollere nøyaktige tekststrenger.

I stedet evaluerer du agenter ut fra **kvalitetsdimensjoner** ved hjelp av modellbaserte *evaluatorer* (også
kalt «LLM-som-dommer») samt deterministiske kontroller av verktøybruken. Dette forteller deg blant annet:

- Svarte svaret faktisk på spørsmålet? (**relevans**)
- Er svaret støttet av de hentede dataene, eller hallusinerte agenten? (**forankring**)
- Kalte agenten riktig verktøy med riktige argumenter? (**nøyaktighet i verktøykall**)
- Brukte agenten faktisk det verktøyet returnerte? (**utnyttelse av verktøyresultater**)

### Tre komplementære kvalitetslag

Dette er ikke konkurrerende teknikker – en produksjonsagent bruker alle tre:

| Lag | Spørsmål det besvarer | Kostnad | Når det kjøres | Dekket i |
|-------|--------------------|------|--------------|------------|
| **Observerbarhet / sporing** | *Hva gjorde agenten, steg for steg?* | Innsamling og oppbevaring av telemetri kan medføre kostnader | Kontinuerlig i produksjon, etter konfigurering | Denne leksjonen |
| **Røyktester** | *Er agenten tilgjengelig og følger den den grunnleggende instruksen?* | Ett eller flere direkte modellkall | Manuelt etter distribusjon i dette kurset | [Leksjon 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evalueringer** | *Hvor **gode** er svarene?* | Tregere, med kostnader basert på modellbruk | Ved behov / nattlig / før lansering | Denne leksjonen |

Røyktester svarer på «gikk det i stykker?»; evalueringer svarer på «er det bra?». Du trenger begge.

---

## Forutsetninger

1. Fullført [Leksjon 2](../lesson-2-agent-development/README.md) (agenter + vektorbutikk).
2. Et **Microsoft Foundry** prosjekt med rollen **Foundry User** og en chatdistribusjon for dommeren. Se [forutsetningene for skyevaluering](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autentisert: `az login`.
4. **Python 3.12+** og det virtuelle miljøet fra leksjon 2 aktivert. Kjør følgende fra rotkatalogen til repositoriet:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Bruk variablene fra rotkatalogen til repositoriet på nytt `.env`:

   | Variabel | Formål |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endepunktet for Foundry-prosjektet ditt (`https://<account>.services.ai.azure.com/api/projects/<project>`). Leses av agentenes `FoundryChatClient` **og** evalueringshjelperen. |
   | `FOUNDRY_MODEL` | Modellimplementasjonen som **agentene** kjører på (f.eks. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Distribusjon for kodeforespørsler (bruker som standard `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorbutikken med ansattkatalogen som ble opprettet i leksjon 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Modellimplementasjonen som brukes **av evaluatorene** (bruker som standard `FOUNDRY_MODEL`, deretter `gpt-5.1`) |

> Evaluatorene er selv drevet av en modell, så `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> styrer hvilken distribusjon som utfører bedømmingen – den trenger ikke være den samme modellen som
> agentene dine bruker.

---

## Arbeidsflyten vi evaluerer

For å evaluere noe må du først kjøre det. I denne leksjonen bruker vi på nytt arbeidsflyten **Utviklerintroduksjon**
med flere agenter: en **triage-** koordinator som overfører oppgaver til tre spesialister.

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
til evaluering er at **hver agenttur lagres på serversiden** og identifiseres med en
`response_id`. Det er disse ID-ene vi sender til evalueringstjenesten.

---

## Evalueringspipelinen, steg for steg

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementerer en pipeline med seks steg. Her er hva hvert steg gjør
og hvorfor.

### Steg 1 – Kjør arbeidsflyten og spor svar-ID-er

Eksemplet sender `store=True` i standardalternativene til hver agent og kjører `workflow.run(query, stream=True)`. For hver agent registreres hvert unike `AgentResponseUpdate.response_id`. En svar-ID identifiserer ett lagret modellresultat, ikke en hel samtale. De lagrede svarene er rå
grunnlag for evalueringen – du vurderer *reelle* svar som ligner produksjonssvar, ikke nygenererte
svar.

### Steg 2 – Oppsummer det som ble fanget opp

En kort oppsummering viser hvor mange svar hver agent produserte, slik at du kan bekrefte at arbeidsflyten
faktisk brukte agentene du har tenkt å vurdere.

### Steg 3 – Hent de endelige svarene

For hver agent hentes det siste `response_id` via prosjektets OpenAI-kompatible
klient (`project_client.get_openai_client().responses.retrieve(...)`) slik at du kan forhåndsvise
teksten som skal vurderes.

### Steg 4 – Opprett evalueringen

En evaluering opprettes med fire **innebygde Foundry-evaluatorer**:

| Evaluator | `evaluator_name` | Hva den måler |
|-----------|------------------|------------------|
| Relevans | `builtin.relevance` | Besvarer svaret brukerens forespørsel? |
| Forankring | `builtin.groundedness` | Er svaret støttet av hentede/verktøydata (og ikke hallusinert)? |
| Nøyaktighet i verktøykall | `builtin.tool_call_accuracy` | Ble de riktige verktøyene kalt med de riktige argumentene? |
| Utnyttelse av verktøyresultater | `builtin.tool_output_utilization` | Brukte agenten faktisk verktøyresultatene i svaret sitt? |

Hver evaluator initialiseres med distribusjonen som er angitt av `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Hvorfor akkurat disse fire?** Relevans og forankring måler *svarkvalitet*; de to verktøy-
> evaluatorene måler *agentisk atferd* – det tradisjonelle NLP-måltall overser fullstendig. I et
> system med verktøybruk og flere agenter er det ofte i verktøymåltallene de reelle regresjonene skjuler seg.

### Steg 5 – Kjør evalueringen

De innsamlede `response_id`sene sendes til `evals.runs.create(...)` som datakilde. Tjenesten
kjører hvert lagrede svar gjennom alle evaluatorene på nytt.

### Steg 6 – Følg med på og les resultatene

Når kjøringen er fullført, skriver eksemplet ut antall resultater og en
**`report_url`** – en direktelenke til Foundry-portalen der du kan undersøke poengsummer per måltall,
bestått/og antall mislykkede, samt individuelle svar som er bedømt. En mislykket eller avbrutt kjøring utløser en feil. Eksemplet slutter å spørre etter status etter 15 minutter; dette **vil ikke** avbryte skykjøringen. Bruk den utskrevne ID-en til å kontrollere portalen.

---

## Kjør den

```bash
python lesson-3-agent-evals/agent-evals.py
```

Som standard evaluerer den det første eksempelspørsmålet
(`"I'm new here! Has anyone worked at Microsoft here?"`). To andre eksempelspørsmål for læring og koding
er inkludert i `run_evaluation_workflow()` – bytt ut `query` variabelen for å prøve rutingsscenarioer
som bruker flere agenter i én og samme kjøring.

Forventet konsollforløp:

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
for å produsere dem. Evalueringsskriptet bruker lagrede svar-ID-er og aktiverer ikke sporing eller trenger en Application Insights-ressurs. Hvis du vil aktivere sporing, kobler du Application Insights til prosjektet, installerer den valgfrie eksportøren i det virtuelle miljøet og aktiverer den én gang i `create_agents`, rett etter at du har opprettet `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Bruk sporing til å undersøke en dårlig poengsum: for eksempel om ansattagenten i det hele tatt kalte filsøk. La registrering av sensitivt innhold være deaktivert når du bruker reelle ansattdata. Innsamling og oppbevaring av telemetri kan medføre kostnader.

---

## Fra «kjører» til «bra»: slik bruker du dette i praksis

- **Port før lansering.** Kjør evalueringer mot et fast sett representative forespørsler før du
  fremmer en ny instruks eller modell. Sammenlign poengsummene med forrige versjon – behandle en nedgang som en
  regresjon.
- **Nattlig kvalitetssignal.** Planlegg evalueringen slik at du fanger opp avvik som skyldes endringer i data eller
  avhengigheter.
- **Kombiner med røyk-tester.** Kjør [røyk-testen i leksjon 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  mot et distribuert endepunkt. Bruk evalueringer etter en tidsplan eller før lansering for en grundigere kvalitetskontroll; ingen av disse direkte kontrollene kjøres automatisk ved hver sammenslåing i dette kurset.

---

## Merknad om SDK-kompatibilitet

Eksemplet bruker den prosjektavgrensede OpenAI-klienten og [evalueringskontrakten for lagrede svar](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Behold de låste avhengighetsversjonene for kurset når du følger gjennomgangen. Hvis et verktøyspesifikt måltall mangler en poengsum, bør du sjekke om svaret faktisk inneholdt et verktøykall eller resultatet av det; et svar som bare overfører oppgaven, er ikke et fullstendig svar.

OpenAI-klientbiblioteket kan vise en advarsel om at OpenAIs Evals API er foreldet. Dette eksemplet kaller **endepunktet for Foundry-prosjektet ditt**, ikke `api.openai.com`; bruk Microsoft Foundry-veiledningen ovenfor for tjenestekontrakten i Azure.

---

## Hva nå?

Evalueringen stopper ikke når løsningen lanseres. [Leksjon 12](../lesson-12-production-monitoring/README.md) poengsetter levende trafikk med kontinuerlig evaluering, [Leksjon 9](../lesson-9-agent-optimizer/README.md) bruker et evalueringsdatasett til å forbedre en agent automatisk (forhåndsversjon), og [Leksjon 13](../lesson-13-agent-cicd/README.md) gjør evalueringer og røyk-tester til godkjenningskrav for pull requests.

---

## Ressurser

- [Evaluer generative AI-modeller og -applikasjoner (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Innebygde evaluatorer for generativ AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observerbarhet i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestrering av agentoverleveringer](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot-harnessen og robusthet for vertsbaserte agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med tilpasset motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Oversikt over agentsperring og kostnadshensyn](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->