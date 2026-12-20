# Lektion 12: Agents in der Produktion überwachen (Tracing, KQL, kontinuierliche Auswertung)

> **Status:** geprüft am 10. Dezember 2026. Serverseitiges Tracing ist allgemein verfügbar; clientseitiges
> Tracing, kontinuierliche Auswertung und Evaluation Alerts sind **(Vorschau)**. Die ausgeführten Schritte
> für **Live-Microsoft-Foundry-Projekt validiert**.

[In Lektion 3](../lesson-3-agent-evals/README.md) haben Sie gelernt, einen Agent vor dem Start auszuwerten, und
die Observability kennengelernt. In dieser Lektion geht es darum, was **nach dem Start**: Sie erfahren, was echte Benutzer
erleben, wie schnell und kostspielig es ist und ob die Qualität nachlässt – ohne Protokolle manuell lesen zu müssen.

## Das lernen Sie

- Eine workspacebasierte **Application Insights** Ressource mit einem Foundry-Projekt verbinden, damit jeder Agentlauf Traces erzeugt.
- Fügen Sie **clientseitiges Tracing** (Vorschau) hinzu, damit Ihr eigener Code und der Agentlauf dieselbe Trace-ID verwenden.
- Fragen Sie die Telemetriedaten mit **KQL**: ab: aktuelle Läufe, Latenzperzentile, Fehlerrate, Tokenverbrauch und Kosten.
- Eine Regel für die **kontinuierliche Auswertung** (Vorschau) anhängen, damit ein Teil der Live-Antworten automatisch bewertet wird, und anschließend die Bewertungen lesen.
- Wissen, was `azd ai agent monitor` bewirkt (nur für gehostete Agents) gilt und wo Warnungen ins Spiel kommen.

## Voraussetzungen

- Lektion 1 bis 3 abgeschlossen; ein Microsoft-Foundry-Projekt mit einer `gpt-5.1` Bereitstellung; `az login` abgeschlossen.
- Python 3.12+ und `pip install -r requirements.txt` im Stammverzeichnis des Repositorys sowie
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Berechtigungen zum Erstellen einer Application-Insights-Ressource und eines Log-Analytics-Arbeitsbereichs, **Log Analytics Reader**
  dafür zum Ausführen von Abfragen und **Foundry User** für die verwaltete Identität des Projekts (erforderlich für Auswertungsregeln).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` und die Platzhalter ausfüllen.

## 1. Application Insights mit dem Projekt verbinden

Erstellen Sie einen Log-Analytics-Arbeitsbereich und eine workspacebasierte Application-Insights-Ressource und verbinden Sie sie anschließend:
Wählen Sie im Foundry-Portal **Operate > Admin** (oder **Build > Agents > Traces**) und **Connect** eine
Application-Insights-Ressource aus. Serverseitige Traces für Prompt- und gehostete Agents werden dann automatisch weitergeleitet;
Sie müssen keinen Code hinzufügen.

Im Portal geschieht dies mit einem Klick. Für die Skripterstellung erstellen Sie die Ressourcen mit `az`, und fügen dann eine Projekt
Verbindung der Kategorie `AppInsights` (hinzu; die Verbindung ist im ARM eine untergeordnete Ressource des Projekts):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Legen Sie die Verbindungszeichenfolge in `.env` als `APPLICATIONINSIGHTS_CONNECTION_STRING` und die ARM-ID der Komponente als
`APPINSIGHTS_RESOURCE_ID`fest. Beim Erstellen der App-Insights-Ressource wird außerdem eine Warnungsregel für den intelligenten Detektor *Failure Anomalies* erstellt
in Ihrer Ressourcengruppe; denken Sie daran, sie unter [Bereinigen](#clean-up).

## 2. Den Agent erstellen und Traces ausgeben

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (Clientseitiges Tracing, **Vorschau**) konfiguriert den Azure-Monitor-Exporter, stellt drei
Fragen über den Responses-Endpunkt des Projekts und gibt eine **Trace-ID**. aus. Anfragen müssen über den
Projektendpunkt mit einem `agent_reference`gesendet werden, andernfalls kann die kontinuierliche Auswertung sie nicht erkennen.
Prompts und Antworten werden **nicht** aufgezeichnet, sofern Sie nicht `--record-content`übergeben; verwenden Sie das nur in der Entwicklung.
`--entra-auth` exportiert mit Ihrer Entra-Identität statt mit dem Schlüssel der Verbindungszeichenfolge (nicht live überprüft).

Es dauert einige Minuten, bis Telemetriedaten in Application Insights erscheinen. Warten Sie einmal und führen Sie dann die Abfrage aus. Unmittelbar nach dem
Verbinden von Application Insights kann es einige Minuten dauern, bis der Dienst serverseitige Spans dorthin weiterleitet:
Bei der Live-Prüfung erzeugten die ersten drei direkt nach dem Verbinden gesendeten Läufe nur clientseitige Spans, während
später gesendete Läufe beide Arten erzeugten. Wenn die serverseitigen Spans fehlen, senden Sie nach kurzer Wartezeit weitere Fragen.

## 3. Telemetriedaten mit KQL abfragen

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Die oben genannten Preise sind Platzhalter; verwenden Sie die aktuellen Angaben auf der Foundry-Preisseite.
Agent-Spans werden in der Tabelle `dependencies` gespeichert. Die von den Abfragen verwendeten Felder wurden alle in einem Live-Lauf beobachtet:

| Feld in `customDimensions` | Bedeutung |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Welcher Agent und welche Version den Span erzeugt haben |
| `gen_ai.request.model`, `gen_ai.response.model` | Angefordertes und tatsächlich antwortendes Modell (die Antwort enthält ein Datumssuffix) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens pro Modellaufruf, in `chat` Spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Einen Trace einer Unterhaltung oder Antwort zuordnen |

Zwei Dinge überraschen oft:

- **Jeder Lauf erscheint zweimal..** Der Dienst gibt `invoke_agent <name>:<version>` aus und bei clientseitigem Tracing gibt
  Ihr Prozess `invoke_agent <name>`aus. Der Dienst-Span hat `gen_ai.agent.version`; in den Abfragen zu Läufen, Volumen und
  Fehlern wird nur dieser berücksichtigt, damit jeder Lauf einmal gezählt wird.
- **Modellnamen enthalten ein Datumssuffix** (zum Beispiel `gpt-5.1-2025-11-13`), gruppieren Sie also nach Modell und nicht nach Bereitstellungsnamen.

Im Live-Lauf beobachtet: (3 Fragen): `chat` p50 etwa 1,7 s, Dienst `invoke_agent` p50 etwa 2,5 s und
266 Eingabe- plus 505 Ausgabetokens. Die Fehlerabfrage lieferte keine Zeilen, da nichts fehlgeschlagen ist. Abfragen zu Tool-Aufruf
fehlern (`execute_tool`) werden auf dieselbe Weise geschrieben, waren aber **nicht live überprüft**: der Demo-Agent hat keine Tools.

## 4. Live-Traffic mit kontinuierlicher Auswertung bewerten (Vorschau)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

Die Regel wird ausgelöst für `responseCompleted`, beprobt einen Prozentsatz der Antworten (`--sampling-rate`) und begrenzt die Kosten mit
`--max-hourly-runs` (der Servicestandardwert beträgt 100 Läufe pro Stunde). Jede beprobte Antwort wird zu einem Auswertungs
lauf, der von den Auswertern bewertet wird (Standard: Relevanz, Aufgabenbefolgung, Gewalt). Verwenden Sie im echten
Traffic eine niedrige Stichprobenrate. Eine `scheduled` Variante (`--interval-hours`, `--max-traces`) bewertet aktuelle Traces nach Zeitplan; sie ist
**eine Vorschau** und wurde **nicht live überprüft**.

Live-Ergebnis: Drei Antworten ergaben drei abgeschlossene Läufe. Die themenfremde Anfrage, die der Agent korrekt
ablehnte, erhielt bei der Relevanz eine Bewertung von 1,0 und unterschritt diesen Schwellenwert. Das erinnert daran, Fehler zu lesen, bevor Sie
darauf reagieren: Eine Ablehnung kann das richtige Verhalten sein.

**Welche API??** Der Kurs verwendet `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
, denn das wird derzeit auf der Learn-Seite zur kontinuierlichen Auswertung dokumentiert. Das OpenAI SDK gibt eine Meldung aus,
`DeprecationWarning` dass die Evals API veraltet ist, und Learn erwähnt sie nicht. Prüfen Sie die Seite erneut,
bevor Sie darauf aufbauen; diese Lektion spekuliert nicht über einen Ersatz.

## 5. Live-Protokolle mit `azd ai agent monitor`

Für einen **gehosteten** Agenten (aus Lektion 4, 5 und 8) können Sie Containerprotokolle streamen:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Für den Prompt-Agenten in dieser Lektion funktioniert es nicht. Die Flags wurden mit `azd ai agent monitor
--help` (azd agents 1.3.1) überprüft, aber der Befehl wurde **nicht live überprüft**.

## 6. Warnungen und Dashboard (Wie geht es weiter?)

Nicht live überprüft, außer dass beim Erstellen von Application Insights auch eine Warnungsregel *Failure Anomalies* erstellt wird.
Die Registerkarte **Build > Agents > Monitor** in Foundry zeigt wiederkehrende Auswertungen und geplantes Red Teaming (Vorschau)
sowie Evaluation Alerts (Vorschau). Azure-Monitor-Warnungsregeln auf Basis eigener KQL-Abfragen, (zum Beispiel eine Fehlerrate über
einem Schwellenwert,) sind der nächste Schritt; erstellen Sie sie anhand der Abfragen unter `kql_queries.py`.

## Was wurde validiert?

Validiert am 10. Dezember 2026 mit azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 und openai 3.63.0 anhand eines Live-Projekts:
Erstellung der Ressourcen, der Projektverbindung, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` und `errors` mit dem abschließenden Filter auf `gen_ai.agent.version`, überprüft
anhand einer Rohzählung beider Span-Arten; `trace`, `latency` und `tokens` in einem früheren Lauf),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) sowie Bereinigung.
Die `errors` Abfrage lieferte keine Zeilen, da nichts fehlgeschlagen ist; der Fehlerpfad wurde daher nicht live getestet.
**Nicht live überprüft::** die geplante Regel, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
Abfragen zu Tool-Aufruffehlern, Warnungsregeln und Portalansichten. Die Offline-Tests in
`tests/test_production_monitoring.py` benötigen keine Netzwerkverbindung.

## Bereinigen

Löschen Sie in dieser Reihenfolge. Zuerst die geplanten Regeln, damit keine weiteren Kosten anfallen:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Problembehandlung

| Symptom | Lösung |
|---|---|
| Abfragen liefern keine Zeilen | Warten Sie nach dem Lauf einige Minuten; prüfen Sie den Zeitraum und `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Auf langsamem Rechner: festlegen `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Auswertungsläufe enden mit Fehler | Rufen Sie den Agenten über den Responses-Endpunkt des Projekts mit einem `agent_reference`. |
| Auswertungsregel wird verweigert | Weisen Sie der verwalteten Identität des Projekts die Rolle **Foundry User** für die Foundry-Ressource zu. |
| Abfrage ist unzulässig | Fügen Sie **Log Analytics Reader** (und Privileged Monitoring Data Reader für geschützte Tabellen hinzu). |
| HTTP 429 von der Abfrage-API | Der Helfer wartet mit exponentiellem Backoff und versucht es erneut; verkleinern Sie den Zeitraum. |
| Zählwerte sind doppelt so hoch | Sie zählen client- und serverseitige Spans; filtern Sie nach `gen_ai.agent.version`. |

## Quellen

- [Tracing für Foundry-Agents einrichten](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Clientseitiges Tracing (Vorschau)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Kontinuierliche und geplante Auswertung (Vorschau)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard zur Überwachung von Agents](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Nächste Schritte

- Verwenden Sie diese Signale, um den Agenten in [Lektion 9](../../../lesson-9-agent-optimizer).
- zu verbessern. Machen Sie Releases von Auswertungen abhängig und stellen Sie sie sicher mit [Lektion 13](../../../lesson-13-agent-cicd).
- Planen Sie wiederkehrende oder ereignisgesteuerte Läufe mit [Lektion 10: Routinen](../lesson-10-routines/README.md) (Vorschau).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->