# Lektion 10: Agents nach Zeitplan oder bei einem Ereignis mit Routinen ausführen (Vorschau)

> **Vorschau.** Routinen und die `azd ai routine` -Erweiterung befinden sich in der Vorschau und können sich ändern. Diese Lektion wurde am 10. Dezember 2026 anhand von Microsoft Learn und dem Live-Dienst überprüft (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Bisher haben Sie jeden Agentlauf selbst gestartet. Eine **Routine** weist Microsoft Foundry an, einen Agent für Sie aufzurufen, wenn ein Auslöser ausgelöst wird: zu einem bestimmten Zeitpunkt, nach einem Cron-Zeitplan oder beim Eintreffen eines Ereignisses. In dieser Lektion erstellen Sie einen kleinen „Standup-Digest“-Agent, führen ihn mit einer einmaligen Routine und einer Cron-Routine aus, überprüfen die Ausführungen und löschen alles.

## Was überprüft wurde

| Teil | Status |
|------|--------|
| Offline-Tests (`tests/test_routines.py`): YAML-Schema, Cron-Mindestintervall, Hilfslogik, README-Befehle, keine Bezeichner | Lokal erfolgreich; CI führt sie bei jedem Pull Request aus |
| Erstellen des Agents und der Routinen mit dem Python-SDK; eine einmalige Routine und eine `*/5` Cron-Routine wurden jeweils ausgelöst und abgeschlossen; `enable`, `disable`, `dispatch`, `list`, `delete` | Live-Ausführung am 10. Dezember 2026 |
| `azd ai routine create --file`, `show`, `delete` | Live-Ausführung. `list` gab „No routines found“ zurück, obwohl Routinen vorhanden waren; verwenden Sie das SDK `list` (siehe [Problembehandlung](#troubleshooting)) |
| Antwort des Agents für einen Routinenlauf lesen | **Nicht überprüft.** Der Ausführungsdatensatz enthält eine `response_id`, aber der Abruf über die Responses API ergab in unserem Test den Status 404 |
| Ereignisauslöser (`github_issue`Teams `custom`) | **Nicht ausgeführt.** Sie benötigen eine GitHub- oder Teams-Verbindung; sie werden nur anhand von Learn beschrieben |
| `azd ai routine update`, und `create` mit `--trigger/--at/--time-zone` Flags | **Nicht live ausgeführt** |

## Lernziele

- Erklären, was eine Routine ist und was nicht.
- Einen Auslöser auswählen (einmalig, wiederkehrend, ereignisbasiert) und seine Einschränkungen berücksichtigen.
- Eine Routine als YAML-Datei schreiben oder über die Befehlszeile oder Python erstellen.
- Ausführungsverlauf lesen, eine Routine anhalten und **löschen** , damit sie keine Tokens mehr verbraucht.

## Voraussetzungen

- Lektionen 1–2 (einen Prompt-Agent) und für den gehosteten Fall [Lektion 4](../lesson-4-agentdeployment/README.md) und [Lektion 5](../lesson-5-hosted-agents-production/README.md).
- Ein Microsoft Foundry-Projekt mit einer `gpt-5.1` Bereitstellung in einer [unterstützten Region](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nicht UK West, Switzerland West, Japan West, UAE North oder Norway East).
- Die Rolle **Foundry User** oder höher (oder höher) für das Projekt.
- Python 3.12+, die Azure CLI (`az login`) und die Azure Developer CLI (`azd`) mit der Routines-Erweiterung: `azd ext install azure.ai.routines`.

> **Kosten.** Eine Routine wird weiterhin ausgelöst, und bei jeder Auslösung wird das Modell ausgeführt, bis Sie sie löschen. Löschen Sie jede Routine, die Sie erstellen. Der Abschnitt [Bereinigung](#clean-up) sollte Ihnen als Erstes in den Sinn kommen, nicht zuletzt.

## 1. Was eine Routine ist

Eine Routine ist eine gespeicherte Regel: **ein Auslöser** plus **eine Aktion**. Wenn der Auslöser ausgelöst wird, ruft Foundry Ihren Agent mit der gespeicherten Eingabe auf. Eine Routine ist nicht:

| Das ist sie nicht | Warum |
|-----------|-----|
| Ein [A2A](../lesson-7-multi-agent-a2a/README.md) Aufruf | Bei A2A ruft ein Agent einen anderen auf, während Sie warten. Eine Routine hat keinen Aufrufer: Die Plattform ist der Aufrufer, und zwar später. |
| Ein CI-Auftrag oder Cronjob auf Ihrem Computer | Die Ausführung erfolgt in Foundry mit der Identität des Agents, auch wenn Ihr Laptop ausgeschaltet ist. |
| Die eigene Schleife des gehosteten Agents | Ein gehosteter Agent führt Ihren Code aus, wenn er aufgerufen wird. Eine Routine entscheidet, *wann* der Agent aufgerufen wird. Das nur für gehostete Agents verfügbare Erinnerungstool ermöglicht einem Agent stattdessen, sich selbst zu planen. |

### Auslöser

| Auslöser `type` | Wird ausgelöst | Einschränkungen |
|----------------|-------|--------|
| `schedule` | Bei einem Cron-Ausdruck mit 5 Feldern | Mindestens 5 Minuten zwischen den Ausführungen (Der Dienst lehnt es ab `*/2 * * * *`); `time_zone` erforderlich (IANA- oder Windows-Name) |
| `timer` | Einmalig, zu einem Zeitpunkt im ISO-8601-Format mit UTC-Versatz | Einmalige Ausführung; wird nicht wiederholt |
| `github_issue` | Wenn ein Issue geöffnet oder geschlossen wird | Benötigt eine GitHub-Verbindung, einen Besitzer, ein Repository und `issue_event` |
| `custom` (Teams) | Bei einer neuen Kanalnachricht | Benötigt eine Teams-Verbindung und Kanaldetails |

### Aktion, Eingabe und Identität

- Die Aktion ist `invoke_agent_responses_api` (Responses-Protokoll) oder `invoke_agent_invocations_api`. Geben Sie das Ziel mit genau einem der folgenden Werte an: `agent_name` oder `agent_endpoint_id`. Prompt- und gehostete Agents funktionieren; Workflow-Agents nicht.
- `input` ist der Inhalt, den der Agent erhält. Bei Ereignisauslösern ersetzt die Ereignisnutzlast diesen Inhalt.
- Standardmäßig wird die Routine mit der **Identität des Agents**. `authorization.identity: creator` wird als Sie ausgeführt, aber Sie können dies nur beim Erstellen der Routine festlegen.
- Fehlgeschlagene Übermittlungen werden wiederholt (bis zu 5 Versuche). Eine Ausführung wird als abgeschlossen markiert, wenn der Agent-Endpunkt den Aufruf mit einem 2xx-Statuscode akzeptiert, nicht wenn der Agent seine Arbeit beendet hat.

### YAML-Datei oder Befehlszeile?

| Verwenden Sie | Wann |
|-----|------|
| Eine YAML-Datei (`--file`, oder `manage_routines.py create FILE`) | Überprüfbar, wiederholbar und für die Versionsverwaltung geeignet |
| Flags (`azd ai routine create --trigger ...`) | Ein schnelles Experiment |

**Feldnamen unterscheiden sich je nach Tool.** Die Dateien in [`routines/`](../../../lesson-10-routines/routines) verwenden die camelCase-Namen, die `azd` erwartet (`cronExpression`, `timeZone`, `agentName`). `azd` abgelehnt snake_case in `--file` in unserem Test. Die REST-API und das Python-SDK verwenden snake_case (`cron_expression`), daher `manage_routines.py` übersetzt für Sie.

## 2. Ziel-Agent erstellen

Der Beispiel-Agent besteht nur aus Anweisungen: Er wandelt einige Notizen in einen Standup-Digest mit drei Aufzählungspunkten um. Legen Sie den Endpunkt fest und erstellen Sie den Agent.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Eine Routine in der Vorschau anzeigen, ohne sie zu senden

`--dry-run` überprüft die Datei (Cron-Mindestintervall, Zeitzone, einen Auslöser, ein Agent-Feld) und gibt den SDK-Body aus. Es wird nichts erstellt.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Einmal ausführen, fünf Minuten später

`--run-in-minutes` ersetzt das Platzhalterdatum in der Datei durch „jetzt plus N Minuten“ in UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Direkt nach der Erstellung `runs` wird bereits eine Ausführung angezeigt, `Running` in der Phase `queued`. Führen Sie die Abfrage nach Ablauf des Zeitpunkts erneut aus: Der Status lautet dann `Finished` / `completed`, mit `attempt_source` `timer_delivery`, einem `response_id` und einem `task_id`. In unserem Test endete die Ausführung etwa eine Sekunde nach dem Auslösezeitpunkt.

Lösen Sie eine Routine bei Bedarf mit `dispatch`aus; die Eingabe gilt nur für diese Ausführung:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Nach Zeitplan ausführen und dann anhalten

Erstellen Sie die Routine für Wochentage, listen Sie sie auf und deaktivieren Sie sie dann und aktivieren Sie sie erneut. Eine deaktivierte Routine wird nie ausgelöst.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Die beiden `*.disabled.yaml` Dateien zeigen Routinen, die mit `enabled: false`erstellt wurden: eine Freitagszusammenfassung sowie eine mit `authorization.identity: creator`. Erstellen Sie sie deaktiviert, lesen Sie sie mit `show`aus und aktivieren Sie sie nur, wenn Sie es beabsichtigen.

## 6. Dasselbe mit `azd`

`azd` liest dieselben Dateien. Für die Befehle ist ein Projektendpunkt erforderlich (`-p`, oder `azd ai project set`) sowie eine angemeldete `az` Sitzung. Auf einem langsamen Computer kann der erste Aufruf fehlschlagen, bis das Azure-CLI-Token zwischengespeichert ist. Führen Sie `az account get-access-token` einmal aus und versuchen Sie es erneut.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Flags eignen sich für schnelle Experimente, zum Beispiel `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Auslösertyp, Aktionstyp und Übermittlungsidentität können nur bei der Erstellung festgelegt werden; `update` ändert die übrigen Einstellungen. Führen Sie `azd ai routine create --help` aus, um die vollständige Liste anzuzeigen.

## Bereinigung

Löschen Sie zuerst die **Routinen und dann den Agent**. Eine zurückgelassene Routine löst weiterhin bei einem Agent aus, der nicht mehr vorhanden ist, oder verbraucht weiterhin Tokens, falls er noch existiert. Namen, für die nie etwas erstellt wurde, liefern einfach „not found“.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` sollte nichts von Ihnen anzeigen, bevor Sie den Agent löschen.

## Offline-Teile testen

Führen Sie im Repository-Stammverzeichnis Folgendes aus: `python -m unittest discover -v -s tests -p test_routines.py`. Dafür ist kein Azure-Zugriff erforderlich.

## Problembehandlung

| Symptom | Ursache und Abhilfe |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-Intervall unter 5 Minuten. Verwenden Sie `*/5` oder ein längeres Intervall. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Sie haben dem `azd` Erstellungsbefehl eine snake_case Datei übergeben. Verwenden Sie camelCase oder erstellen Sie die Datei mit `manage_routines.py`. |
| `azd` schlägt fehl mit `AzureDeveloperCLICredential: exit status 1` | langsamer `az` Tokenabruf. Führen Sie `az account get-access-token` einmal aus und versuchen Sie es dann erneut. |
| `azd ai routine list` zeigt „No routines found“ an | In Version 1.0.0 beobachtet, obwohl der Dienst Routinen hatte. Verwenden Sie `python manage_routines.py list`. |
| Eine einmalige Routine wird nie ausgelöst | `at` liegt in der Vergangenheit, hat keinen UTC-Versatz oder die Routine ist deaktiviert. |
| 404 beim Abrufen des `response_id` | Ausführungsdatensatzes in unserem Test beobachtet; lesen Sie den Datensatz stattdessen über `runs` aus. |
| Berechtigungsfehler | Sie benötigen Foundry User oder eine höhere Rolle für das Projekt. |

## Nächste Schritte

- Überwachen Sie Routinenläufe, Kosten und Fehler in [Lektion 12: Produktionsüberwachung](../lesson-12-production-monitoring/README.md).
- Vergleichen Sie dies mit Agent-zu-Agent-Aufrufen in [Lektion 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Quellen

- [Agents mit Routinen ausführen (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Erinnerungstool für gehostete Agents (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->