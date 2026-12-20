# Lektion 3: Agentenbewertungen mit Microsoft Foundry

Willkommen zur dritten Lektion des Kurses **"KI-Agenten von Grund auf bis zur Produktionsreife entwickeln"** Kurs!

In [Lektion 2](../lesson-2-agent-development/README.md) haben Sie Agenten erstellt. In dieser Lektion
lernen Sie, wie Sie eine viel schwierigere Frage beantworten: **Sind sie überhaupt gut??** Einen Agenten bereitzustellen, der
läuft, ist einfach. Zu wissen, ob er korrekt weiterleitet, sich auf Ihre Daten stützt und seine
Tools richtig einsetzt, unterscheidet eine Demo von einem Produktionssystem.

In dieser Lektion behandeln wir:

- Warum die Bewertung von Agenten wichtig ist und wie sie sich von herkömmlichen Tests unterscheidet
- Den Unterschied zwischen **Beobachtbarkeit**, **Rauchtests**, und **Bewertungen**
- Den Multi-Agenten-Workflow, den wir messen werden
- Die integrierten **Evaluatoren von Microsoft Foundry** (Relevanz, Fundierung, Genauigkeit von Tool-Aufrufen und Nutzung von Tool-Ausgaben)
- Eine Schritt-für-Schritt-Anleitung durch die Bewertungspipeline in [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- So führen Sie sie aus und lesen die Ergebnisse

---

## Warum Agenten bewerten?

Ein herkömmlicher Unit-Test prüft, ob `add(2, 2) == 4`. Agenten funktionieren nicht auf diese Weise: Derselbe
Prompt kann bei jedem Durchlauf anders formuliert werden, Tools können in unterschiedlicher Reihenfolge aufgerufen werden, und
„korrekt“ ist oft eine Frage des Grades und kein boolescher Wert. Exakte Zeichenfolgen lassen sich nicht überprüfen.

Stattdessen bewerten Sie Agenten anhand von **Qualitätsdimensionen** mithilfe modellbasierter *Evaluatoren* (auch
„LLM-as-a-Judge“ genannt) sowie deterministischen Prüfungen der Tool-Nutzung. So erhalten Sie Antworten auf Fragen wie:

- Hat die Antwort die Frage tatsächlich beantwortet? (**Relevanz**)
- Wird die Antwort durch die abgerufenen Daten gestützt, oder hat der Agent halluziniert? (**Fundierung**)
- Hat der Agent das richtige Tool mit den richtigen Argumenten aufgerufen? (**Genauigkeit von Tool-Aufrufen**)
- Hat der Agent tatsächlich verwendet, was das Tool zurückgegeben hat? (**Nutzung von Tool-Ausgaben**)

### Drei sich ergänzende Qualitätsebenen

Diese Techniken stehen nicht in Konkurrenz zueinander – ein Produktionsagent nutzt alle drei:

| Ebene | Beantwortete Frage | Kosten | Ausführungszeitpunkt | Behandelt in |
|-------|--------------------|------|--------------|------------|
| **Beobachtbarkeit / und Tracing** | *Was hat der Agent Schritt für Schritt getan??* | Für Telemetrieaufnahme und -aufbewahrung können Gebühren anfallen | Kontinuierlich in der Produktion, nach der Konfiguration | Diese Lektion |
| **Rauchtests** | *Ist der Agent erreichbar und hält er sich an seinen grundlegenden Prompt??* | Ein oder mehrere Live-Modellaufrufe | In diesem Kurs manuell nach der Bereitstellung | [Lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Bewertungen** | *Wie **gut** sind die Antworten??* | Langsamer, modellbasierte Abrechnung | Bei Bedarf / Nächtlich / Vor der Veröffentlichung | Diese Lektion |

Rauchtests beantworten die Frage „Ist etwas kaputtgegangen?“, Bewertungen die Frage „Ist es gut?“. Sie brauchen beides.

---

## Voraussetzungen

1. Abgeschlossen [Lektion 2](../lesson-2-agent-development/README.md) (Agenten und Vektorspeicher).
2. Ein **Microsoft Foundry** Projekt mit der Rolle **Foundry User** und einer Chatbereitstellung für den Judge. Prüfen Sie die [Cloudvoraussetzungen für Bewertungen](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** authentifiziert: `az login`.
4. **Python 3.12+** und die virtuelle Umgebung aus Lektion 2 aktiviert. Führen Sie im Stammverzeichnis des Repositorys Folgendes aus:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Verwenden Sie die Variablen aus dem Stammverzeichnis Ihres Repositorys erneut `.env`:

   | Variable | Zweck |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpunkt Ihres Foundry-Projekts (`https://<account>.services.ai.azure.com/api/projects/<project>`). Wird von den Agenten aus `FoundryChatClient` **und dem Bewertungshelfer gelesen.** Bereitstellung des Modells, auf dem die |
   | `FOUNDRY_MODEL` | Agenten **ausgeführt werden** z. B. (z. B. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Bereitstellung für Codierungsanfragen (ist standardmäßig `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Der Mitarbeiterverzeichnis-Vektorspeicher, der in Lektion 2 erstellt wurde |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Vom **Evaluator verwendete Modellbereitstellung** (ist standardmäßig `FOUNDRY_MODEL`, dann `gpt-5.1`) |

> Die Evaluatoren selbst werden von einem Modell betrieben, daher `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> legt fest, welche Bereitstellung die Bewertung durchführt – es muss nicht dasselbe Modell sein, das Ihre
> Agenten verwenden.

---

## Der Workflow, den wir bewerten

Um etwas zu bewerten, müssen Sie es zunächst ausführen. In dieser Lektion wird der **Developer Onboarding**
Multi-Agenten-Workflow wiederverwendet: Ein **Triage-** Koordinator übergibt Aufgaben an drei Spezialisten.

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

Der Workflow wurde mit der **Handoff-** Orchestrierung des Microsoft Agent Framework erstellt. Der entscheidende
Gedanke bei der Bewertung ist, dass **jeder Agenten-Turn serverseitig gespeichert** und durch eine
`response_id`identifiziert wird. Diese IDs übergeben wir an den Bewertungsdienst.

---

## Die Bewertungspipeline Schritt für Schritt

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementiert eine sechsstufige Pipeline. Im Folgenden wird erläutert, was die einzelnen Schritte bewirken
und warum.

### Schritt 1 – Workflow ausführen und Antwort-IDs erfassen

Das Beispiel übergibt `store=True` in den Standardoptionen jedes Agenten und führt `workflow.run(query, stream=True)`aus. Für jeden Agenten erfasst es jede eindeutige `AgentResponseUpdate.response_id`. Eine Antwort-ID identifiziert eine einzelne gespeicherte Modellantwort und nicht ein ganzes Gespräch. Gespeicherte Antworten sind das Rohmaterial für die Bewertung – Sie beurteilen
echte *Antworten in produktionsähnlicher Form, keine neu generierten* Antworten.
Antworten.

### Schritt 2 – Erfassenes zusammenfassen

Eine kurze Zusammenfassung gibt aus, wie viele Antworten jeder Agent erzeugt hat. So können Sie überprüfen, ob der Workflow
tatsächlich die Agenten ausgeführt hat, die Sie bewerten möchten.

### Schritt 3 – Endgültige Antworten abrufen

Für jeden Agenten wird die letzte `response_id` über den OpenAI-kompatiblen
Client (`project_client.get_openai_client().responses.retrieve(...)`) des Projekts abgerufen, damit Sie den
Text ansehen können, der bewertet wird.

### Schritt 4 – Bewertung erstellen

Eine Bewertung wird mit vier **integrierten Foundry-Evaluatoren**:

| Evaluator | `evaluator_name` | Was er misst |
|-----------|------------------|------------------|
| Relevanz | `builtin.relevance` | Beantwortet die Antwort die Anfrage des Benutzers? |
| Fundierung | `builtin.groundedness` | Wird die Antwort durch abgerufene/Tool-Daten (gestützt und nicht halluziniert?)? |
| Genauigkeit von Tool-Aufrufen | `builtin.tool_call_accuracy` | Wurden die richtigen Tools mit den richtigen Argumenten aufgerufen? |
| Nutzung von Tool-Ausgaben | `builtin.tool_output_utilization` | Hat der Agent die Tool-Ergebnisse tatsächlich in seiner Antwort verwendet? |

Jeder Evaluator wird mit der in `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Warum gerade diese vier??** Relevanz und Fundierung messen die *Qualität der Antwort*; Die beiden Tool-
> Evaluatoren messen *agentisches Verhalten* – den Bereich, den herkömmliche NLP-Metriken vollständig übersehen. Bei einem
> Multi-Agenten-System, das Tools verwendet, verbergen sich echte Regressionen häufig in den Tool-Metriken.

### Schritt 5 – Bewertung ausführen

Die erfassten `response_id`s werden als Datenquelle an `evals.runs.create(...)` übergeben. Der
Dienst spielt jede gespeicherte Antwort erneut durch jeden Evaluator ab.

### Schritt 6 – Fortschritt überwachen und Ergebnisse lesen

Nach Abschluss gibt das Beispiel die Anzahl der Ergebnisse und einen
**`report_url`** aus – einen Deeplink zum Foundry-Portal, in dem Sie die Bewertungen für jede Metrik,
Erfolgs-/und Fehleranzahlen sowie einzeln bewertete Antworten überprüfen können. Bei einem fehlgeschlagenen oder abgebrochenen Durchlauf wird ein Fehler ausgelöst. Das Beispiel fragt höchstens 15 Minuten lang den Status ab; dadurch wird der Cloud-Durchlauf **nicht** abgebrochen. Verwenden Sie die ausgegebene ID, um den Status im Portal zu prüfen.

---

## Ausführen

```bash
python lesson-3-agent-evals/agent-evals.py
```

Standardmäßig wird die erste Beispielabfrage bewertet
(`"I'm new here! Has anyone worked at Microsoft here?"`). Zwei weitere Beispielabfragen zum Lernen und Programmieren
sind in `run_evaluation_workflow()` enthalten – ändern Sie die `query` Variable, um Routing-Szenarien auszuprobieren,
bei denen in einem Durchlauf mehr Agenten ausgeführt werden.

Erwarteter Ablauf in der Konsole:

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

## Beobachtbarkeit und Tracing

Bewertungen zeigen Ihnen, *wie gut* die Antworten waren; **Beobachtbarkeit** zeigt Ihnen, *was passiert ist,*
um sie zu erzeugen. Das Bewertungsskript verwendet gespeicherte Antwort-IDs, aktiviert kein Tracing und benötigt keine Application-Insights-Ressource. Um Tracing zu aktivieren, verbinden Sie Application Insights mit dem Projekt, installieren Sie den optionalen Exporter in Ihrer virtuellen Umgebung und aktivieren Sie ihn einmalig in `create_agents`, direkt nach der Erstellung von `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Untersuchen Sie mit Tracing eine schlechte Bewertung: Hat der Mitarbeiter-Agent beispielsweise überhaupt die Dateisuche aufgerufen? Lassen Sie die Aufzeichnung sensibler Inhalte bei echten Mitarbeiterdaten deaktiviert. Für Telemetrieaufnahme und -aufbewahrung können Gebühren anfallen.

---

## Von „läuft“ zu „gut“: praktische Anwendung

- **Freigabe vor der Veröffentlichung.** Führen Sie Bewertungen anhand eines festen Satzes repräsentativer Abfragen aus, bevor Sie
  einen neuen Prompt oder ein neues Modell freigeben. Vergleichen Sie die Bewertungen mit der vorherigen Version – behandeln Sie einen Rückgang als
  Regression.
- **Nächtlicher Qualitätsindikator.** Planen Sie die Bewertung, um Abweichungen aufgrund von Daten- oder Abhängigkeits-
  änderungen zu erkennen.
- **Mit Rauchtests kombinieren.** Führen Sie den [Rauchtest aus Lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  für einen bereitgestellten Endpunkt aus. Nutzen Sie Bewertungen planmäßig oder vor einer Veröffentlichung für eine eingehendere Qualitätsprüfung. In diesem Kurs wird keine der beiden Live-Prüfungen bei jedem Merge automatisch ausgeführt.

---

## Hinweis zur SDK-Kompatibilität

Das Beispiel verwendet den OpenAI-Client auf Projektebene und den Vertrag zur Bewertung [gespeicherter Antworten](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Verwenden Sie bei der Anleitung die festgelegten Abhängigkeiten des Kurses. Wenn für eine tool-spezifische Metrik keine Bewertung vorliegt, prüfen Sie, ob diese Antwort tatsächlich einen Tool-Aufruf oder dessen Ausgabe enthielt. Eine Antwort, die nur aus einer Übergabe besteht, ist keine vollständige Antwort.

Die OpenAI-Clientbibliothek gibt möglicherweise eine Deprecation-Warnung zur Evals API von OpenAI aus. Dieses Beispiel ruft **den Endpunkt Ihres Foundry-Projekts auf,**, nicht `api.openai.com`; verwenden Sie den obigen Leitfaden zu Microsoft Foundry für den Azure-Dienstvertrag.

---

## Wie geht es weiter?

Die Bewertung endet nicht mit der Einführung. [Lektion 12](../lesson-12-production-monitoring/README.md) bewertet den Liveverkehr mit kontinuierlicher Bewertung, [Lektion 9](../lesson-9-agent-optimizer/README.md) verwendet einen Bewertungsdatensatz, um einen Agenten automatisch zu verbessern ((Vorschau)), und [Lektion 13](../lesson-13-agent-cicd/README.md) macht Bewertungen und Rauchtests zu Pull-Request-Prüfungen.

---

## Ressourcen

- [Generative KI-Modelle und -Anwendungen bewerten (Microsoft Learn) (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Integrierte Evaluatoren für generative KI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Beobachtbarkeit in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Handoff-Orchestrierung für Agenten](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Übersicht über den Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agenten im Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot Harness mit Prompt-Agenten verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot Harness und Resilienz gehosteter Agenten](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenten mit Microsoft Copilot Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative und benutzerdefinierte Engine-Agenten für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Framework mit dem Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Übersicht über Agent-Tracing und Kostenaspekte](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->