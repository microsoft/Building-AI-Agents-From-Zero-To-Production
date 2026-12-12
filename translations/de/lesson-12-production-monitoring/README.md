# Lektion 12: Agents in der Produktion überwachen (Tracing, KQL, kontinuierliche Auswertung)

> **Status:** geprüft am 10. Dezember 2026. Serverseitiges Tracing ist allgemein verfügbar; clientseitiges
> Tracing, kontinuierliche Auswertung und Evaluation Alerts sind **(Vorschau)**. Ausgeführte Schritte
> für ein aktives Microsoft-Foundry-Projekt sind unter **Validiert**.

[Lektion 3](../lesson-3-agent-evals/README.md) hat dir beigebracht, einen Agenten vor dem Start auszuwerten und
die Beobachtbarkeit eingeführt. In dieser Lektion geht es darum, **nach dem Start**: findest du heraus, was echte Benutzer
erleben, wie schnell und wie teuer das ist und ob die Qualität nachlässt, ohne Protokolle manuell zu lesen.

## Das lernst du

- Verbinde eine arbeitsbereichsbasierte **Application-Insights** Ressource mit einem Foundry-Projekt, damit bei jedem Agentenlauf Traces erstellt werden.
- Füge **clientseitiges Tracing** (in der Vorschau) hinzu, damit dein eigener Code und der Agentenlauf dieselbe Trace-ID verwenden.
- Frage die Telemetriedaten mit **KQL**: ab: aktuelle Ausführungen, Latenzperzentile, Fehlerrate, Tokenverbrauch und Kosten.
- Füge eine Regel zur **kontinuierlichen Auswertung** (in der Vorschau) hinzu, damit eine Stichprobe aktiver Antworten automatisch bewertet wird, und lies anschließend die Ergebnisse aus.
- Wisse, was `azd ai agent monitor` bewirkt (nur bei gehosteten Agents) und welche Rolle Warnungen spielen.

## Voraussetzungen

- Lektionen 1–3 abgeschlossen; ein Microsoft-Foundry-Projekt mit einer `gpt-5.1` Bereitstellung; `az login` abgeschlossen.
- Python 3.12+ und `pip install -r requirements.txt` im Stammverzeichnis des Repositorys sowie
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Berechtigungen zum Erstellen einer Application-Insights-Ressource und eines Log-Analytics-Arbeitsbereichs, **Log Analytics Reader**
  für diese Ressourcen zum Ausführen von Abfragen und **Foundry User** für die verwaltete Identität des Projekts (erforderlich für Auswertungsregeln).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` und fülle die Platzhalter aus.

## 1. Application Insights mit dem Projekt verbinden

Erstelle einen Log-Analytics-Arbeitsbereich und eine arbeitsbereichsbasierte Application-Insights-Ressource und verbinde sie anschließend:
Wähle im Foundry-Portal **Betrieb > Verwaltung** (oder **Erstellen > Agents > Traces**) und **Verbinden** eine
Application-Insights-Ressource. Serverseitige Traces für Prompt- und gehostete Agents fließen dann automatisch ein;
du musst keinen Code hinzufügen.

Das Portal erledigt dies mit einem Klick. Um es per Skript auszuführen, erstelle die Ressourcen mit `az`und füge dann eine Projekt
verbindung der Kategorie `AppInsights` (die Verbindung ist in ARM ein untergeordnetes Element des Projekts):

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

Lege die Verbindungszeichenfolge in `.env` als `APPLICATIONINSIGHTS_CONNECTION_STRING` und die ARM-ID der Komponente als
`APPINSIGHTS_RESOURCE_ID`fest. Beim Erstellen der App-Insights-Ressource wird außerdem eine Warnungsregel für *Failure Anomalies* als Smart Detector
in deiner Ressourcengruppe erstellt; denk daran, sie unter [Bereinigen](#clean-up).

## 2. Agent erstellen und Traces ausgeben

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (clientseitiges Tracing **in der Vorschau**) konfiguriert den Azure-Monitor-Exporter, stellt drei
Fragen über den Responses-Endpunkt des Projekts und gibt eine **Trace-ID**. Anfragen müssen über den
Projektendpunkt mit einem `agent_reference`gesendet werden, andernfalls kann die kontinuierliche Auswertung sie nicht sehen.
Prompts und Antworten werden **nicht** aufgezeichnet, es sei denn, du übergibst `--record-content`; verwende dies nur während der Entwicklung.
`--entra-auth` exportiert mit deiner Entra-Identität statt mit dem Schlüssel der Verbindungszeichenfolge (nicht live überprüft).

Es dauert einige Minuten, bis die Telemetriedaten in Application Insights angezeigt werden. Warte einmal und führe dann die Abfrage aus. Unmittelbar nach dem
Verbinden von Application Insights kann es einige Minuten dauern, bis der Dienst beginnt, serverseitige Spans dorthin weiterzuleiten:
Bei der Live-Prüfung erzeugten die ersten drei direkt nach dem Verbinden gesendeten Ausführungen nur clientseitige Spans, während
später gesendete Ausführungen beide erzeugten. Wenn die serverseitigen Spans fehlen, sende nach kurzer Wartezeit weitere Fragen.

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

Die oben genannten Preise sind Platzhalter; verwende die aktuellen Angaben auf der Foundry-Preisseite.
Agent-Spans werden in der Tabelle `dependencies` gespeichert. Die von den Abfragen verwendeten Felder wurden alle in einem Live-Lauf beobachtet:

| Feld in `customDimensions` | Bedeutung |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Welcher Agent und welche Version den Span erzeugt haben |
| `gen_ai.request.model`, `gen_ai.response.model` | Angefordertes und antwortendes Modell (die Antwort enthält ein Datumsuffix) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token pro Modellaufruf, bei `chat` Spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Eine Trace mit einer Unterhaltung oder einer Antwort verknüpfen |

Zwei Dinge überraschen viele:

- **Jeder Lauf erscheint zweimal.** Der Dienst gibt `invoke_agent <name>:<version>` aus, und beim clientseitigen Tracing gibt
  dein Prozess `invoke_agent <name>`aus. Der Dienst-Span hat `gen_ai.agent.version`; die Abfragen zu Ausführungen, Volumen und
  Fehlern behalten nur diesen Span bei, damit jeder Lauf nur einmal gezählt wird.
- **Modellnamen enthalten ein Datumsuffix** (zum Beispiel `gpt-5.1-2025-11-13`), gruppiere also nach Modell und nicht nach Bereitstellungsname.

Im Live-Lauf beobachtet (3 Fragen): `chat` p50 etwa 1,7 s, Dienst `invoke_agent` p50 etwa 2,5 s und
266 Eingabe- plus 505 Ausgabetoken. Die Fehlerabfrage lieferte keine Zeilen, weil nichts fehlgeschlagen ist. Abfragen zu Tool-Aufruf-
fehlern (`execute_tool`) werden auf dieselbe Weise erstellt, wurden aber **nicht live überprüft**: der Demo-Agent hat keine Tools.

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

Die Regel wird für `responseCompleted`ausgelöst, entnimmt einen Prozentsatz der Antworten als Stichprobe (`--sampling-rate`) und begrenzt die Kosten mit
`--max-hourly-runs` (der Dienststandardwert beträgt 100 Ausführungen pro Stunde). Jede Antwort in der Stichprobe wird zu einem Auswertungs
lauf, der von den Auswertern bewertet wird (Standard: Relevanz, Aufgabenerfüllung, Gewalt). Verwende im echten
Datenverkehr eine niedrige Stichprobenrate. Eine `scheduled` Variante (`--interval-hours`, `--max-traces`) bewertet aktuelle Traces nach einem Zeitplan; sie ist
**in der Vorschau** und wurde **nicht live überprüft**.

Live-Ergebnis: Drei Antworten führten zu drei abgeschlossenen Ausführungen. Die themenfremde Anfrage, die der Agent richtigerweise
ablehnte, erhielt für Relevanz die Bewertung 1,0 und unterschritt diesen Schwellenwert. Das erinnert daran, Fehler erst zu prüfen, bevor du
darauf reagierst: Eine Ablehnung kann das richtige Verhalten sein.

**Welche API?** Der Kurs verwendet `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
weil dies derzeit auf der Learn-Seite zur kontinuierlichen Auswertung dokumentiert ist. Das OpenAI SDK gibt eine Meldung aus,
`DeprecationWarning` dass die Evals API veraltet ist; Learn erwähnt sie jedoch nicht. Prüfe die Seite erneut,
bevor du darauf aufbaust; diese Lektion rät nicht über einen Ersatz.

## 5. Live-Protokolle mit `azd ai agent monitor`

Für einen **gehosteten** Agenten (in den Lektionen 4, 5 und 8) kannst du Containerprotokolle streamen:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Das funktioniert nicht für den Prompt-Agenten in dieser Lektion. Die Flags wurden mit `azd ai agent monitor
--help` (azd agents 1.3.1) überprüft, aber der Befehl wurde **nicht live überprüft**.

## 6. Warnungen und Dashboard (Wie geht es weiter?)

Nicht live überprüft, außer dass beim Erstellen von Application Insights auch eine Warnungsregel für *Failure Anomalies* erstellt wird.
Die Registerkarte **Erstellen > Agents > Überwachen** in Foundry zeigt wiederkehrende Auswertungen und geplantes Red Teaming (in der Vorschau)
sowie Evaluation Alerts (in der Vorschau). Azure-Monitor-Warnungsregeln auf Basis eigener KQL-Abfragen, (zum Beispiel eine Fehlerrate über
einem Schwellenwert,) sind der nächste Schritt; erstelle sie anhand der Abfragen unter `kql_queries.py`.

## Validiert

Validiert am 10. Dezember 2026 mit azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 und openai 3.63.0 für ein aktives Projekt:
Erstellen der Ressourcen, der Projektverbindung, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` und `errors` mit dem abschließenden Filter auf `gen_ai.agent.version`, geprüft
anhand einer Rohzählung beider Span-Arten; `trace`, `latency` und `tokens` bei einem früheren Lauf),
`create_evaluation_rule.py` (Auswerter, continuous, list, results, pause, resume, delete) und Bereinigung.
Die `errors` Abfrage lieferte keine Zeilen, da nichts fehlgeschlagen ist; der Fehlerpfad wurde daher nicht live getestet.
**Nicht live überprüft:** die geplante Regel, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
Abfragen zu Fehlern bei Tool-Aufrufen, Warnungsregeln und Portalansichten. Die Offline-Tests in
`tests/test_production_monitoring.py` benötigen keine Netzwerkverbindung.

## Bereinigen

Lösche die Elemente in dieser Reihenfolge. Zuerst geplante Regeln, damit sie keine Kosten mehr verursachen:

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
| Abfragen liefern keine Zeilen | Warte nach dem Lauf einige Minuten; überprüfe das Zeitfenster und `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Langsamer Rechner; setze `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Auswertungen enden mit Fehlerstatus | Rufe den Agenten über den Responses-Endpunkt des Projekts mit einem `agent_reference`. |
| Auswertungsregel wird verweigert | Weise der verwalteten Identität des Projekts die Rolle **Foundry User** für die Foundry-Ressource zu. |
| Abfrage ist unzulässig | Füge **Log Analytics Reader** (und Privileged Monitoring Data Reader für geschützte Tabellen hinzu). |
| HTTP 429 von der Abfrage-API | Der Hilfsmechanismus wartet und versucht es erneut; verkleinere das Zeitfenster. |
| Anzahlen scheinen verdoppelt | Du zählst client- und serverseitige Spans; filtere nach `gen_ai.agent.version`. |

## Quellen

- [Tracing für Foundry-Agents einrichten](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Clientseitiges Tracing (Vorschau)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Kontinuierliche und geplante Auswertung (Vorschau)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard zur Überwachung von Agents](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Nächste Schritte

- Verwende diese Signale, um den Agenten in [Lektion 9](../../../lesson-9-agent-optimizer).
- zu verbessern. Mache Auswertungen zur Freigabevoraussetzung und veröffentliche sicher in [Lektion 13](../../../lesson-13-agent-cicd).
- Plane wiederkehrende oder ereignisgesteuerte Ausführungen mit [Lektion 10: Routinen](../lesson-10-routines/README.md) (Vorschau).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->