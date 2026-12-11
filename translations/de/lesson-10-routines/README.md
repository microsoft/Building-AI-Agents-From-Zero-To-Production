# Lektion 10: Agents nach Zeitplan oder bei einem Ereignis mit Routinen ausführen (Vorschau)

> **Vorschau.** Routinen und die `azd ai routine` Erweiterung befinden sich in der Vorschau und können sich ändern. Diese Lektion wurde am 10. Dezember 2026 anhand von Microsoft Learn und des Live-Dienstes überprüft (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Bisher hast du jeden Agentenlauf selbst gestartet. Eine **Routine** weist Microsoft Foundry an, einen Agenten aufzurufen, wenn ein Auslöser ausgelöst wird: zu einer bestimmten Zeit, nach einem Cron-Zeitplan oder wenn ein Ereignis eintrifft. In dieser Lektion erstellst du einen kleinen „Standup-Digest“-Agenten, führst ihn über eine einmalige Routine und eine Cron-Routine aus, prüfst die Ausführungen und löschst alles.

## Was validiert wurde

| Teil | Status |
|------|--------|
| Offline-Tests (`tests/test_routines.py`): YAML-Schema, Cron-Mindestintervall, Hilfslogik, README-Befehle, keine Bezeichner | Lokal erfolgreich; CI führt sie bei jedem Pull Request aus |
| Agent und Routinen mit dem Python-SDK erstellen; sowohl eine einmalige Routine als auch eine `*/5` Cron-Routine wurden ausgelöst und abgeschlossen; `enable`, `disable`, `dispatch`, `list`, `delete` | Live-Ausführung am 10. Dezember 2026 |
| `azd ai routine create --file`, `show`, `delete` | Live-Ausführung. `list` gab „No routines found“ zurück, obwohl Routinen vorhanden waren; verwende das SDK `list` (siehe [Fehlerbehebung](#troubleshooting)) |
| Die Antwort des Agenten auf eine Routineausführung lesen | **Nicht verifiziert.** Der Ausführungsdatensatz enthält eine `response_id`, aber der Abruf über die Responses-API gab in unserem Test den Fehler 404 zurück |
| Ereignisauslöser (`github_issue`Teams `custom`) | **Nicht ausgeführt.** Sie benötigen eine GitHub- oder Teams-Verbindung; sie werden nur anhand von Learn beschrieben |
| `azd ai routine update`, und `create` mit `--trigger/--at/--time-zone` Flags | **Nicht live ausgeführt** |

## Lernziele

- Erklären, was eine Routine ist und was nicht.
- Einen Auslöser auswählen (einmalig, wiederkehrend, ereignisbasiert) und seine Grenzen beachten.
- Eine Routine als YAML-Datei schreiben oder über die Befehlszeile oder Python erstellen.
- Den Ausführungsverlauf lesen, eine Routine anhalten und **sie löschen** damit sie keine Token mehr verbraucht.

## Voraussetzungen

- Lektionen 1–2 (einen Prompt-Agenten) und für den gehosteten Fall [Lektion 4](../lesson-4-agentdeployment/README.md) und [Lektion 5](../lesson-5-hosted-agents-production/README.md).
- Ein Microsoft-Foundry-Projekt mit einer `gpt-5.1` Bereitstellung in einer [unterstützten Region](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nicht UK West, Switzerland West, Japan West, UAE North oder Norway East).
- Die **Rolle „Foundry User“** Rolle (oder höher) im Projekt.
- Python 3.12+, die Azure CLI (`az login`) und die Azure Developer CLI (`azd`) mit der Routinen-Erweiterung: `azd ext install azure.ai.routines`.

> **Kosten.** Eine Routine wird immer wieder ausgelöst, und bei jedem Auslösen wird das Modell ausgeführt, bis du sie löschst. Lösche jede Routine, die du erstellst. Der Abschnitt [Bereinigen](#clean-up) sollte dir zuerst in den Sinn kommen, nicht zuletzt.

## 1. Was eine Routine ist

Eine Routine ist eine gespeicherte Regel: **ein Auslöser** plus **eine Aktion**. Wenn der Auslöser ausgelöst wird, ruft Foundry deinen Agenten mit der von dir gespeicherten Eingabe auf. Eine Routine ist nicht:

| Das ist sie nicht | Warum |
|-----------|-----|
| Ein [A2A](../lesson-7-multi-agent-a2a/README.md) Aufruf | Bei A2A ruft ein Agent einen anderen auf, während du wartest. Eine Routine hat keinen Aufrufer: Die Plattform ist der spätere Aufrufer. |
| Ein CI-Job oder Cron auf deinem Rechner | Sie läuft in Foundry mit der Identität des Agenten, auch wenn dein Laptop ausgeschaltet ist. |
| Die eigene Schleife des gehosteten Agenten | Ein gehosteter Agent führt deinen Code aus, wenn er aufgerufen wird. Eine Routine entscheidet, *wann* er aufgerufen wird. Das nur für gehostete Agenten verfügbare Erinnerungstool ermöglicht es einem Agenten stattdessen, sich selbst einen Zeitplan zu setzen. |

### Auslöser

| Auslöser `type` | Wird ausgelöst | Grenzen |
|----------------|-------|--------|
| `schedule` | Nach einem Cron-Ausdruck mit 5 Feldern | Mindestens 5 Minuten zwischen den Ausführungen (der Dienst lehnt ab `*/2 * * * *`); `time_zone` erforderlich (IANA- oder Windows-Bezeichnung) |
| `timer` | Einmalig, zu einem ISO-8601-Zeitpunkt mit UTC-Offset | Einmalige Ausführung; keine Wiederholung |
| `github_issue` | Wenn ein Issue geöffnet oder geschlossen wird | Erfordert eine GitHub-Verbindung, einen Owner, ein Repository und `issue_event` |
| `custom` (Teams) | Bei einer neuen Kanalnachricht | Erfordert eine Teams-Verbindung und Kanalangaben |

### Aktion, Eingabe und Identität

- Die Aktion ist `invoke_agent_responses_api` (Responses-Protokoll) oder `invoke_agent_invocations_api`. Gib das Ziel mit genau einem dieser Felder an: `agent_name` oder `agent_endpoint_id`. Prompt- und gehostete Agenten funktionieren; Workflow-Agenten nicht.
- `input` ist das, was der Agent empfängt. Bei Ereignisauslösern wird sie durch die Ereignisnutzlast ersetzt.
- Standardmäßig wird die Routine mit der **Identität des Agenten**. `authorization.identity: creator` führt sie als du aus, aber du kannst dies nur beim Erstellen der Routine festlegen.
- Fehlgeschlagene Dispatches werden bis zu (5 Versuchen)erneut versucht. Eine Ausführung wird als abgeschlossen markiert, sobald der Agent-Endpunkt den Aufruf mit einem 2xx-Status akzeptiert, nicht wenn der Agent seine Arbeit beendet.

### YAML-Datei oder Befehlszeile?

| Verwenden | Wann |
|-----|------|
| Eine YAML-Datei (`--file`, oder `manage_routines.py create FILE`) | Prüfbar, wiederholbar, in der Quellcodeverwaltung |
| Flags (`azd ai routine create --trigger ...`) | Ein schnelles Experiment |

**Feldnamen unterscheiden sich je nach Tool.** Die Dateien in [`routines/`](../../../lesson-10-routines/routines) verwenden die camelCase-Namen `azd` erwartet (`cronExpression`, `timeZone`, `agentName`). `azd` abgelehnt snake_case in `--file` in unserem Test. Die REST-API und das Python-SDK verwenden snake_case (`cron_expression`), daher `manage_routines.py` wandelt für dich um.

## 2. Zielagent erstellen

Der Beispielagent enthält nur Anweisungen: Er verwandelt einige Notizen in einen Standup-Digest mit drei Aufzählungspunkten. Lege den Endpunkt fest und erstelle ihn dann.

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

## 3. Eine Routine in der Vorschau prüfen, ohne sie auszulösen

`--dry-run` validiert die Datei (Cron-Mindestintervall, Zeitzone, ein Auslöser, ein Agentenfeld) und gibt den SDK-Body aus. Es wird nichts erstellt.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Einmalig ausführen, fünf Minuten später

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

Direkt nach der Erstellung `runs` wird bereits eine Ausführung angezeigt, `Running` in der Phase `queued`. Prüfe sie nach Ablauf der Zeit erneut: Dann ist sie `Finished` / `completed`, mit `attempt_source` `timer_delivery`, einem `response_id` und einem `task_id`. In unserem Test endete die Ausführung etwa eine Sekunde nach dem Auslösezeitpunkt.

Eine Routine bei Bedarf mit `dispatch`auslösen; die Eingabe gilt nur für diese Ausführung:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Nach Zeitplan ausführen und dann anhalten

Erstelle die Wochentagsroutine, liste sie auf und deaktiviere sie dann und aktiviere sie wieder. Eine deaktivierte Routine wird nie ausgelöst.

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

Die beiden `*.disabled.yaml` Dateien zeigen Routinen, die mit `enabled: false`erstellt wurden: ein Freitagsrückblick und eine Routine mit `authorization.identity: creator`. Erstelle sie deaktiviert, lies sie mit `show`aus und aktiviere sie nur, wenn du es wirklich möchtest.

## 6. Dasselbe mit `azd`

`azd` liest dieselben Dateien. Für die Befehle ist ein Projektendpunkt erforderlich (`-p`oder `azd ai project set`) sowie eine angemeldete `az` Sitzung. Auf einem langsamen Rechner kann der erste Aufruf mit einem Anmeldefehler scheitern, bis das Azure-CLI-Token zwischengespeichert ist; führe `az account get-access-token` einmal aus und versuche es erneut.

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

Flags sind für schnelle Experimente gedacht, zum Beispiel `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Auslösertyp, Aktionstyp und Dispatch-Identität lassen sich nur bei der Erstellung festlegen; `update` ändert den Rest. Führe `azd ai routine create --help` aus, um die vollständige Liste anzuzeigen.

## Bereinigen

Lösche zuerst die **Routinen, dann den Agenten**. Eine zurückgelassene Routine löst weiterhin einen Agenten aus, den es nicht mehr gibt, oder verbraucht weiter Token, wenn es ihn noch gibt. Namen, die nie erstellt wurden, melden einfach „not found“.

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

`list` sollte nichts von dir anzeigen, bevor du den Agenten löschst.

## Offline-Teile testen

Im Stammverzeichnis des Repositorys: `python -m unittest discover -v -s tests -p test_routines.py`. Dafür ist kein Azure-Zugriff erforderlich.

## Fehlerbehebung

| Symptom | Ursache und Lösung |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-Intervall unter 5 Minuten. Verwende `*/5` oder länger. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Du hast dem `azd` Erstellungsbefehl eine snake_case Datei übergeben. Verwende camelCase oder erstelle sie mit `manage_routines.py`. |
| `azd` schlägt fehl mit `AzureDeveloperCLICredential: exit status 1` | Langsamer `az` Token-Abruf. Führe `az account get-access-token` einmal aus und versuche es erneut. |
| `azd ai routine list` meldet „No routines found“ | In Version 1.0.0 beobachtet, obwohl der Dienst Routinen hatte. Verwende `python manage_routines.py list`. |
| Eine einmalige Routine wird nie ausgelöst | `at` liegt in der Vergangenheit, hat keinen UTC-Offset oder die Routine ist deaktiviert. |
| 404 beim Abrufen der Ausführung `response_id` | In unserem Test beobachtet; lies den Ausführungsdatensatz stattdessen aus `runs` . |
| Berechtigungsfehler | Du benötigst im Projekt die Rolle „Foundry User“ oder höher. |

## Nächste Schritte

- Routineausführungen, Kosten und Fehler überwachen in [Lektion 12: Produktionsüberwachung](../lesson-12-production-monitoring/README.md).
- Mit Agent-zu-Agent-Aufrufen vergleichen in [Lektion 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Quellen

- [Agents mit Routinen ausführen (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Erinnerungstool für gehostete Agents (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->