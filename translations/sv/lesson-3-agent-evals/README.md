# Lektion 3: Agentutvärderingar med Microsoft Foundry

Välkommen till den tredje lektionen i kursen **"Bygga AI-agenter från grunden till produktion"** !!

I [Lektion 2](../lesson-2-agent-development/README.md) byggde du agenter. I den här lektionen
får du lära dig att besvara en mycket svårare fråga: **är de tillräckligt bra?** Det är enkelt att leverera en agent som
körs; att veta om den dirigerar rätt, håller sig till dina data och använder sina
verktyg korrekt är det som skiljer en demo från ett produktionssystem.

I den här lektionen går vi igenom:

- Varför utvärdering av agenter är viktig och hur den skiljer sig från traditionella tester
- Skillnaden mellan **observerbarhet**, **röktester**, och **utvärderingar**
- Arbetsflödet med flera agenter som vi ska mäta
- De inbyggda **utvärderarna i Microsoft Foundry** (relevans, förankring, träffsäkerhet för verktygsanrop och användning av verktygsresultat)
- En stegvis genomgång av utvärderingsflödet i [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Så här kör du det och läser resultaten

---

## Varför utvärdera agenter?

Ett traditionellt enhetstest verifierar att `add(2, 2) == 4`. Agenter fungerar inte så – samma
prompt kan ge olika formuleringar varje gång, verktyg kan anropas i olika ordning och
”korrekt” är ofta en gradfråga snarare än ett booleskt värde. Du kan inte kontrollera exakta strängar.

I stället utvärderar du agenter utifrån **kvalitetsdimensioner** med hjälp av modellbaserade *utvärderare* (som också
kallas ”LLM-as-a-judge”) samt deterministiska kontroller av verktygsanvändningen. Det här visar dig exempelvis:

- Besvarade svaret faktiskt frågan? (**relevans**)
- Stöds svaret av den hämtade informationen eller hallucinerade agenten? (**förankring**)
- Anropade agenten rätt verktyg med rätt argument? (**träffsäkerhet för verktygsanrop**)
- Använde agenten faktiskt det som verktyget returnerade? (**användning av verktygsresultat**)

### Tre kompletterande kvalitetslager

Det här är inte konkurrerande tekniker – en produktionsagent använder alla tre:

| Lager | Fråga som besvaras | Kostnad | När det körs | Tas upp i |
|-------|--------------------|------|--------------|------------|
| **Observerbarhet / och spårning** | *Vad gjorde agenten, steg för steg?* | Inläsning och lagring av telemetri kan medföra kostnader | Kontinuerligt i produktion efter konfigurering | Den här lektionen |
| **Röktester** | *Är agenten nåbar och följer den sin grundläggande prompt??* | Ett eller flera anrop till en live-modell | Manuellt efter distribution i den här kursen | [Lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Utvärderingar** | *Hur **bra** är svaren?* | Långsammare, modellbaserad prissättning | På begäran / varje natt / före release | Den här lektionen |

Röktester besvarar frågan ”gick det sönder?”; utvärderingar besvarar frågan ”är det bra?”. Du behöver båda.

---

## Förkunskaper

1. Slutför [Lektion 2](../lesson-2-agent-development/README.md) (agenter + vektorlager).
2. Ett **Microsoft Foundry-projekt** med rollen **Foundry User** och en chattdistribution för utvärderaren. Kontrollera [förutsättningarna för molnutvärdering](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autentiserat: `az login`.
4. **Python 3.12+** och den virtuella miljön från lektion 2 aktiverad. Kör följande från lagringsplatsens rotkatalog:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Återanvänd variablerna från lagringsplatsens rotkatalog `.env`:

   | Variabel | Syfte |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Slutpunkten för ditt Foundry-projekt (`https://<account>.services.ai.azure.com/api/projects/<project>`). Läses av agenternas `FoundryChatClient` **och** utvärderingshjälpfunktionen. |
   | `FOUNDRY_MODEL` | Modelldistributionen som **agenterna** körs på (t.ex. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Distribution för kodningsförfrågningar (har standardvärdet `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorlagret för medarbetarkatalogen som skapades i lektion 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Modelldistribution som används **av utvärderarna** (har standardvärdet `FOUNDRY_MODEL`, sedan `gpt-5.1`) |

> Utvärderarna drivs själva av en modell, så `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> styr vilken distribution som utför bedömningen – den behöver inte vara samma modell som dina
> agenter använder.

---

## Arbetsflödet vi utvärderar

För att utvärdera något måste du först köra det. I den här lektionen återanvänds arbetsflödet **Introduktion för utvecklare**
med flera agenter: en **triage-** koordinator lämnar över arbetet till tre specialister.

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

Arbetsflödet har byggts med Microsoft Agent Frameworks **överlämnings-** orkestrering. Den centrala
tanken med utvärdering är att **varje agenttur sparas på serversidan** och identifieras med ett
`response_id`. Det är dessa ID:n vi skickar till utvärderingstjänsten.

---

## Utvärderingsflödet steg för steg

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementerar ett flöde i sex steg. Här beskrivs vad varje steg gör
och varför.

### Steg 1 – Kör arbetsflödet och spåra svars-ID:n

Exemplet skickar `store=True` i varje agents standardalternativ och kör `workflow.run(query, stream=True)`. För varje agent registreras varje unikt `AgentResponseUpdate.response_id`. Ett svars-ID identifierar ett sparat modellsvar, inte en hel konversation. Sparade svar är det ursprungliga
underlaget för utvärderingen – du bedömer *verkliga* svar som liknar produktionssvar, inte nyskapade
svar.

### Steg 2 – Sammanfatta det som samlats in

En snabb sammanfattning visar hur många svar varje agent producerade, så att du kan kontrollera att arbetsflödet
faktiskt använde de agenter du tänker utvärdera.

### Steg 3 – Hämta de slutliga svaren

Det sista `response_id` för varje agent hämtas via projektets OpenAI-kompatibla
klient (`project_client.get_openai_client().responses.retrieve(...)`) så att du kan förhandsgranska den
text som ska bedömas.

### Steg 4 – Skapa utvärderingen

En utvärdering skapas med fyra **inbyggda utvärderare i Foundry**:

| Utvärderare | `evaluator_name` | Vad den mäter |
|-----------|------------------|------------------|
| Relevans | `builtin.relevance` | Besvarar svaret användarens förfrågan? |
| Förankring | `builtin.groundedness` | Stöds svaret av hämtade/verktygsdata (i stället för att vara hallucinerat)? |
| Träffsäkerhet för verktygsanrop | `builtin.tool_call_accuracy` | Anropades rätt verktyg med rätt argument? |
| Användning av verktygsresultat | `builtin.tool_output_utilization` | Använde agenten faktiskt verktygsresultaten i sitt svar? |

Varje utvärderare initieras med den distribution som anges av `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Varför just dessa fyra??** Relevans och förankring mäter *svarskvalitet*; De två utvärderarna för verktyg
> mäter *agentbeteende* – det som traditionella NLP-mått helt missar. I ett
> system med verktygsanvändning och flera agenter är det ofta i verktygsmåtten som de verkliga regressionerna döljer sig.

### Steg 5 – Kör utvärderingen

De insamlade `response_id`s skickas till `evals.runs.create(...)` som datakälla. Tjänsten
kör om varje sparat svar genom alla utvärderare.

### Steg 6 – Övervaka och läsa resultaten

När körningen är klar skriver exemplet ut antalet resultat och en
**`report_url`** – en djuplänk till Foundry-portalen där du kan granska poäng per mätvärde,
godkända/och underkända antal samt enskilda bedömda svar. En misslyckad eller avbruten körning utlöser ett fel. Exemplet slutar fråga efter 15 minuter; det **avbryter** inte molnkörningen. Använd dess utskrivna ID för att kontrollera portalen.

---

## Kör det

```bash
python lesson-3-agent-evals/agent-evals.py
```

Som standard utvärderas den första exempelfrågan
(`"I'm new here! Has anyone worked at Microsoft here?"`). Ytterligare två exempelfrågor för inlärning och kodning
finns i `run_evaluation_workflow()` – byt ut `query` variabeln för att prova routningsscenarier
som använder fler agenter i en enda körning.

Förväntat konsolförlopp:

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

## Observerbarhet och spårning

Utvärderingar berättar *hur bra* svaren var; **observerbarhet** berättar *vad som hände*
för att skapa dem. Utvärderingsskriptet använder sparade svars-ID:n och aktiverar inte spårning eller kräver någon Application Insights-resurs. Om du vill aktivera det ansluter du Application Insights till projektet, installerar den valfria exportören i den virtuella miljön och aktiverar den en gång i `create_agents`, direkt efter att `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Använd spårning för att undersöka ett dåligt resultat: exempelvis om medarbetaragenten över huvud taget anropade filsökning. Låt inspelning av känsligt innehåll vara avstängd för riktiga medarbetardata. Inläsning och lagring av telemetri kan medföra kostnader.

---

## Från ”körs” till ”bra”: så använder du detta i praktiken

- **Grind före release.** Kör utvärderingar mot en fast uppsättning representativa frågor innan du
  befordrar en ny prompt eller modell. Jämför resultaten med den föregående versionen – betrakta en försämring som en
  regression.
- **Nattlig kvalitetssignal.** Schemalägg utvärderingen för att upptäcka avvikelser på grund av data- eller beroende-
  ändringar.
- **Kombinera med röktester.** Kör [röktestet i lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  mot en distribuerad slutpunkt. Använd utvärderingar enligt ett schema eller före release för en djupare kvalitetskontroll; i den här kursen körs ingen av kontrollerna automatiskt vid varje sammanslagning.

---

## Information om SDK-kompatibilitet

Exemplet använder den projektomfattande OpenAI-klienten och utvärderingskontraktet för [sparade svar](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Behåll kursens låsta beroenden när du följer genomgången. Om ett verktygsspecifikt mått saknar poäng kontrollerar du om svaret faktiskt innehöll ett verktygsanrop eller dess resultat; ett svar som enbart består av en överlämning är inte ett fullständigt svar.

OpenAI-klientbiblioteket kan visa en utfasningsvarning om OpenAI:s Evals API. Det här exemplet anropar **slutpunkten för ditt Foundry-projekt**, inte `api.openai.com`; följ guiden för Microsoft Foundry ovan för Azure-tjänstens kontrakt.

---

## Vad du kan göra härnäst

Utvärderingen slutar inte vid lanseringen. [Lektion 12](../lesson-12-production-monitoring/README.md) poängsätter live-trafik med kontinuerlig utvärdering, [Lektion 9](../lesson-9-agent-optimizer/README.md) använder en utvärderingsdatauppsättning för att automatiskt förbättra en agent i (förhandsversion), och [Lektion 13](../lesson-13-agent-cicd/README.md) omvandlar utvärderingar och röktester till krav för pull requests.

---

## Resurser

- [Utvärdera generativa AI-modeller och program (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Inbyggda utvärderare för generativ AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observerbarhet i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestrering av agentöverlämningar](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harnessen med promptagenter (förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tillkännagivande av Microsoft Copilot-harnessen och motståndskraft hos värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter med agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Översikt över agentsårning och kostnadsöverväganden](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->