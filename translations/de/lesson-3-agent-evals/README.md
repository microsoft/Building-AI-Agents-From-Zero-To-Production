# Lektion 3: Agentenevaluierungen mit Microsoft Foundry

Willkommen zur dritten Lektion des **"Kurses „KI-Agenten von Grund auf bis zur Produktionsreife entwickeln“"** Kurses!

In [Lektion 2](../lesson-2-agent-development/README.md) hast du Agenten erstellt. In dieser Lektion
lernst du, eine deutlich schwierigere Frage zu beantworten: **Sind sie wirklich gut?** Einen Agenten auszuliefern, der
läuft, ist einfach. Zu wissen, ob er korrekt weiterleitet, sich auf deine Daten stützt und seine
Tools richtig einsetzt, unterscheidet eine Demo von einem Produktionssystem.

In dieser Lektion behandeln wir:

- Warum die Evaluierung von Agenten wichtig ist und wie sie sich von herkömmlichen Tests unterscheidet
- Den Unterschied zwischen **Beobachtbarkeit**, **Smoke-Tests**, und **Evaluierungen**
- Den Multi-Agenten-Workflow, den wir messen werden
- Die integrierten **Evaluatoren von Microsoft Foundry** (Relevanz, Fundiertheit, Genauigkeit von Tool-Aufrufen und Nutzung von Tool-Ausgaben)
- Eine schrittweise Anleitung durch die Evaluierungspipeline in [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Wie du sie ausführst und die Ergebnisse liest

---

## Warum Agenten evaluieren?

Ein herkömmlicher Unit-Test prüft, ob `add(2, 2) == 4`. Agenten funktionieren nicht auf diese Weise – dieselbe
Eingabeaufforderung kann bei jedem Durchlauf anders formuliert werden, Tools können in unterschiedlicher Reihenfolge aufgerufen werden, und
„korrekt“ ist oft eine Frage des Grads und kein boolescher Wert. Du kannst nicht auf exakte Zeichenfolgen prüfen.

Stattdessen evaluierst du Agenten anhand von **Qualitätsdimensionen** mithilfe modellbasierter *Evaluatoren* (auch
„LLM-as-a-Judge“ genannt) sowie deterministischen Prüfungen der Tool-Nutzung. So erfährst du beispielsweise:

- Hat die Antwort die Frage tatsächlich beantwortet? (**Relevanz**)
- Wird die Antwort durch die abgerufenen Daten gestützt, oder hat der Agent halluziniert? (**Fundiertheit**)
- Hat der Agent das richtige Tool mit den richtigen Argumenten aufgerufen? (**Genauigkeit von Tool-Aufrufen**)
- Hat der Agent tatsächlich verwendet, was das Tool zurückgegeben hat? (**Nutzung von Tool-Ausgaben**)

### Drei sich ergänzende Qualitätsebenen

Diese Techniken stehen nicht miteinander in Konkurrenz – ein Produktionsagent nutzt alle drei:

| Ebene | Beantwortete Frage | Kosten | Ausführungszeitpunkt | Behandelt in |
|-------|--------------------|------|--------------|------------|
| **Beobachtbarkeit / (Tracing)** | *Was hat der Agent Schritt für Schritt getan??* | Für die Aufnahme und Aufbewahrung von Telemetriedaten können Gebühren anfallen | Kontinuierlich in der Produktion, nach der Konfiguration | Diese Lektion |
| **Smoke-Tests** | *Ist der Agent erreichbar und hält er sich an seine grundlegende Eingabeaufforderung??* | Ein oder mehrere Live-Modellaufrufe | In diesem Kurs manuell nach der Bereitstellung | [Lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluierungen** | *Wie **gut** sind die Antworten??* | Langsamer, Abrechnung nach Modellnutzung | Bei Bedarf / nächtlich / vor der Veröffentlichung | Diese Lektion |

Smoke-Tests beantworten die Frage „Ist etwas kaputtgegangen?“, Evaluierungen die Frage „Ist es gut?“. Du brauchst beides.

---

## Voraussetzungen

1. Abgeschlossen [Lektion 2](../lesson-2-agent-development/README.md) (Agenten + Vektorspeicher).
2. Ein **Microsoft Foundry** Projekt mit der **Foundry User** Rolle und einer Chatbereitstellung für den Bewertungsagenten. Prüfe die [Cloud-Voraussetzungen für die Evaluierung](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** angemeldet: `az login`.
4. **Python 3.12+** und die virtuelle Umgebung aus Lektion 2 aktiviert. Führe im Stammverzeichnis des Repositorys Folgendes aus:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Verwende die Variablen im Stammverzeichnis deines Repositorys erneut: `.env`:

   | Variable | Zweck |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpunkt deines Foundry-Projekts (`https://<account>.services.ai.azure.com/api/projects/<project>`). Wird von den Agenten aus `FoundryChatClient` **und** dem Evaluierungs-Hilfsprogramm gelesen. |
   | `FOUNDRY_MODEL` | Modellbereitstellung, auf der die **Agenten** ausgeführt werden (z. B. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Bereitstellung für Programmieraufgaben (standardmäßig `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Der in Lektion 2 erstellte Vektorspeicher mit Mitarbeiterverzeichnis |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Von den Evaluatoren verwendete **Modellbereitstellung** (standardmäßig `FOUNDRY_MODEL`, dann `gpt-5.1`) |

> Die Evaluatoren selbst werden von einem Modell unterstützt, daher `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> legt fest, welche Bereitstellung die Bewertung durchführt – es muss nicht dasselbe Modell sein, das deine
> Agenten verwenden.

---

## Der Workflow, den wir evaluieren

Um etwas zu evaluieren, musst du es zunächst ausführen. In dieser Lektion wird der **Entwickler-Onboarding-**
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

Der Workflow wird mit der **Handoff-** Orchestrierung des Microsoft Agent Framework erstellt. Die zentrale
Idee für die Evaluierung ist, dass **jeder Agenten-Turn serverseitig gespeichert** und durch eine
`response_id`gekennzeichnet wird. Diese IDs übergeben wir an den Evaluierungsdienst.

---

## Die Evaluierungspipeline Schritt für Schritt

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementiert eine sechsstufige Pipeline. Hier erfährst du, was die einzelnen Schritte tun
und warum.

### Schritt 1 – Workflow ausführen und Antwort-IDs erfassen

Das Beispiel übergibt `store=True` in den Standardoptionen jedes Agenten und führt `workflow.run(query, stream=True)`aus. Für jeden Agenten werden alle unterschiedlichen `AgentResponseUpdate.response_id`erfasst. Eine Antwort-ID kennzeichnet eine gespeicherte Modellantwort, nicht eine ganze Unterhaltung. Gespeicherte Antworten sind das Rohmaterial für die Evaluierung – du bewertest
echte *Antworten in* produktionsnaher Form und keine neu generierten
.

### Schritt 2 – Erfasste Daten zusammenfassen

Eine kurze Zusammenfassung gibt aus, wie viele Antworten jeder Agent erzeugt hat. So kannst du überprüfen, ob der Workflow
die Agenten, die du bewerten möchtest, tatsächlich ausgeführt hat.

### Schritt 3 – Endgültige Antworten abrufen

Für jeden Agenten wird die letzte `response_id` über den OpenAI-kompatiblen
Client (`project_client.get_openai_client().responses.retrieve(...)`) des Projekts abgerufen,
damit du den zu bewertenden Text vorab ansehen kannst.

### Schritt 4 – Evaluierung erstellen

Eine Evaluierung wird mit vier **integrierten Foundry-Evaluatoren**:

| Evaluator | `evaluator_name` | Was wird gemessen? |
|-----------|------------------|------------------|
| Relevanz | `builtin.relevance` | Geht die Antwort auf die Anfrage des Benutzers ein? |
| Fundiertheit | `builtin.groundedness` | Wird die Antwort durch abgerufene/Tool-Daten (gestützt und nicht halluziniert?)? |
| Genauigkeit von Tool-Aufrufen | `builtin.tool_call_accuracy` | Wurden die richtigen Tools mit den richtigen Argumenten aufgerufen? |
| Nutzung von Tool-Ausgaben | `builtin.tool_output_utilization` | Hat der Agent die Tool-Ergebnisse tatsächlich in seiner Antwort verwendet? |

Jeder Evaluator wird mit der in `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Warum gerade diese vier??** Relevanz und Fundiertheit messen die *Antwortqualität*; Die beiden Tool-
> Evaluatoren messen *agentisches Verhalten* – den Teil, den herkömmliche NLP-Metriken völlig übersehen. Bei einem
> Multi-Agenten-System mit Tool-Nutzung verbergen sich die eigentlichen Regressionen oft in den Tool-Metriken.

### Schritt 5 – Evaluierung ausführen

Die erfassten `response_id`s werden als Datenquelle an `evals.runs.create(...)` übergeben. Der
Dienst spielt jede gespeicherte Antwort erneut durch jeden Evaluator.

### Schritt 6 – Überwachen und Ergebnisse lesen

Nach Abschluss gibt das Beispiel die Anzahl der Ergebnisse und einen
**`report_url`** aus – einen direkten Link zum Foundry-Portal, in dem du die Bewertungen für die einzelnen Metriken,
Bestanden-/und Fehlerzahlen sowie einzelne bewertete Antworten einsehen kannst. Bei einem fehlgeschlagenen oder abgebrochenen Durchlauf wird ein Fehler ausgelöst. Das Beispiel beendet die Abfrage nach 15 Minuten; dadurch wird der Cloud-Durchlauf **nicht** abgebrochen. Verwende die ausgegebene ID, um den Status im Portal zu prüfen.

---

## Ausführen

```bash
python lesson-3-agent-evals/agent-evals.py
```

Standardmäßig wird die erste Beispielabfrage evaluiert
(`"I'm new here! Has anyone worked at Microsoft here?"`). Zwei weitere Beispielabfragen zum Lernen und Programmieren
sind in `run_evaluation_workflow()` enthalten. Ändere die `query` Variable, um Weiterleitungsszenarien auszuprobieren,
bei denen mehrere Agenten in einem Durchlauf zum Einsatz kommen.

Erwarteter Konsolenablauf:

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

Evaluierungen zeigen dir, *wie gut* die Antworten waren; **Beobachtbarkeit** zeigt dir, *was geschehen ist,*
um sie zu erzeugen. Das Evaluierungsskript verwendet gespeicherte Antwort-IDs, aktiviert kein Tracing und benötigt keine Application-Insights-Ressource. Um Tracing zu aktivieren, verbinde Application Insights mit dem Projekt, installiere den optionalen Exporter in deiner virtuellen Umgebung und aktiviere ihn einmal in `create_agents`, direkt nach der Erstellung von `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Nutze Tracing, um eine schlechte Bewertung zu untersuchen: Hat der Mitarbeiter-Agent beispielsweise überhaupt die Dateisuche aufgerufen? Lasse die Aufzeichnung sensibler Inhalte bei echten Mitarbeiterdaten deaktiviert. Für die Aufnahme und Aufbewahrung von Telemetriedaten können Gebühren anfallen.

---

## Von „läuft“ zu „gut“: So setzt du das in der Praxis um

- **Freigabe vor der Veröffentlichung.** Führe Evaluierungen mit einer festen Auswahl repräsentativer Abfragen durch, bevor du
  eine neue Eingabeaufforderung oder ein neues Modell einführst. Vergleiche die Bewertungen mit der vorherigen Version – behandle einen Rückgang als
  Regression.
- **Nächtliches Qualitätssignal.** Plane die Evaluierung, um Abweichungen aufgrund von Daten- oder Abhängigkeits-
  änderungen zu erkennen.
- **Mit Smoke-Tests kombinieren.** Führe den [Smoke-Test aus Lektion 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  für einen bereitgestellten Endpunkt aus. Nutze Evaluierungen planmäßig oder vor einer Veröffentlichung als umfassendere Qualitätsprüfung. In diesem Kurs wird keine der beiden Live-Prüfungen bei jedem Merge automatisch ausgeführt.

---

## Hinweis zur SDK-Kompatibilität

Das Beispiel verwendet den OpenAI-Client mit Projektbezug und den Evaluierungsvertrag für [gespeicherte Antworten](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Verwende bei der Anleitung die festgelegten Abhängigkeiten des Kurses. Wenn eine toolspezifische Metrik keinen Wert hat, prüfe, ob die betreffende Antwort tatsächlich einen Tool-Aufruf oder dessen Ausgabe enthielt; eine Antwort, die nur eine Übergabe enthält, ist keine vollständige Antwort.

Die OpenAI-Clientbibliothek kann eine Veraltungswarnung zur Evals-API von OpenAI ausgeben. Dieses Beispiel ruft **den Endpunkt deines Foundry-Projekts auf,**, nicht `api.openai.com`; verwende den obigen Leitfaden zu Microsoft Foundry für den Azure-Dienstvertrag.

---

## Wie geht es weiter?

Die Evaluierung endet nicht mit der Einführung. [Lektion 12](../lesson-12-production-monitoring/README.md) bewertet den Live-Datenverkehr durch kontinuierliche Evaluierung, [Lektion 9](../lesson-9-agent-optimizer/README.md) verwendet einen Evaluierungsdatensatz, um einen Agenten automatisch zu verbessern ((Vorschau)), und [Lektion 13](../lesson-13-agent-cicd/README.md) macht Evaluierungen und Smoke-Tests zu Pull-Request-Prüfungen.

---

## Ressourcen

- [Generative KI-Modelle und -Anwendungen evaluieren (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Integrierte Evaluatoren für generative KI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Beobachtbarkeit in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrierung der Agentenübergabe](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agenten in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot Harness mit Prompt-Agenten verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot Harness und Resilienz gehosteter Agenten](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenten mit Microsoft Copilot Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative und benutzerdefinierte Engine-Agenten für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Übersicht über Agent-Tracing und Kostenaspekte](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->