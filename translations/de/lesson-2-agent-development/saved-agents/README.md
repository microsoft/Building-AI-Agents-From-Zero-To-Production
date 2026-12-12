# Führen Sie dieselbe Onboarding-Aufgabe mit zwei Foundry-Prompt-Runtimes aus

Ein [gespeicherter Prompt-Agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) hat einen Namen und eine Version in Ihrem Foundry-Projekt. Foundry führt seine Anweisungen aus. Das unterscheidet sich von einem DevUI-Beispiel aus Lektion 2, bei dem Python Modellaufrufe orchestriert, sowie von [dem gehosteten Agenten aus Lektion 4](../../lesson-4-agentdeployment/README.md), bei dem Foundry **Ihren Code**.

| Ausprobieren | Worauf Sie achten sollten |
| --- | --- |
| [Standard-Prompt-Runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Ein versionierter Agent beantwortet eine Frage zu einer Checkliste. Kein Container, keine benutzerdefinierte Orchestrierung und keine Harness-Tools. |
| [Microsoft Copilot-Harness (Vorschau)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Immer noch ein Prompt-Agent. Er kann die Checkliste in seinen verwalteten Arbeitsbereich schreiben und im nächsten Durchlauf lesen. Kein Docker-Image und kein lokaler Harness, der ausgeführt werden muss. |

## 1. Einen Standard-Prompt-Agenten erstellen

Installieren Sie die [Abhängigkeiten im Stammverzeichnis](../../../../requirements.txt), melden Sie sich mit `az login`an und kopieren Sie [`.env.example`](../../../../.env.example) nach `.env` im Stammverzeichnis des Repositorys. Legen Sie `FOUNDRY_PROJECT_ENDPOINT` und `FOUNDRY_MODEL` auf Ihren **Projekt** Endpunkt und **Bereitstellungsnamen**. Ihre Identität benötigt **Foundry User** Zugriff auf dieses Projekt.

Im Stammverzeichnis des Repositorys:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Achten Sie auf `Created onboarding-…, version …` gefolgt von einer nicht leeren Checkliste. Das Skript erstellt einen Agenten mit eindeutigem Namen, startet eine Unterhaltung, ruft den Responses-Endpunkt des Agenten auf und löscht beim Beenden die Unterhaltung und den Beispiel-Agenten. Das SDK `allow_preview=True` ermöglicht den **Agent-beschränkten Client**; es aktiviert nicht den Copilot-Harness. Dieser Aufruf verursacht Modellnutzungskosten. Wenn Sie den Prozess vor der Bereinigung unterbrechen, löschen Sie in Foundry nur den ausgegebenen Beispiel-Agenten.

## 2. Den verwalteten Copilot-Harness ausprobieren (öffentliche Vorschau)

Verwenden Sie einen **neuen Agentennamen**: Sie können den Harness während dieser Vorschau nicht durch Ändern einer vorhandenen Agentenversion hinzufügen oder entfernen. Prüfen Sie zuerst die [unterstützten Regionen und Modelle](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Die Bereitstellung muss Reasoning und Tool-Aufrufe unterstützen; Bereitstellungen mit eigenen Modellen werden nicht unterstützt. Für diese Vorschau gibt es keine Produktions-SLA.

Verwenden Sie ein **vorhandenes Lernprojekt** und eine Modellbereitstellung. Installieren Sie [azd und die Foundry-Erweiterungen](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), melden Sie sich mit `azd auth login`an und öffnen Sie `managed-harness` in einem Terminal. Aktivieren Sie die Vorschau für diese Shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Verwenden Sie in Bash `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Legen Sie die azd-Umgebung explizit fest: Sie ist unabhängig von der Python-Umgebung des Repositorys `.env`. Ersetzen Sie die Platzhalter unten durch Ihre vorhandenen Werte. Wenn `onboarding-checklist` bereits verwendet wird, ändern Sie vor der Bereitstellung den Wert des Dienstes `name` in `azure.yaml` in einen neuen Namen.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Prüfen Sie die veröffentlichte Version: Ihre Definition sollte enthalten `kind: prompt`, `harness.type: microsoft_copilot_preview`und im Harness-Toolset sollte nur Dateilesen/Dateischreiben aktiviert sein

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Achten Sie auf Dateioperationen im Antwort-Trace und nicht nur auf die Behauptung, dass eine Datei geschrieben wurde. In der SDK-Ausgabe sind dies `function_call` Elemente wie `create` und `view`, jeweils gefolgt von einem `function_call_output`Der zweite Durchlauf muss **dieselbe Unterhaltung verwenden**. Eine neue Unterhaltung erhält einen separaten Arbeitsbereich und kann die Datei nicht sehen; dies ist keine dauerhafte Dokumentenspeicherung. Verwenden Sie im SDK-Code den **Agenten-** Responses-Endpunkt und bei jeder Anfrage eine explizite Unterhaltung. Der Responses-Endpunkt auf Projektebene ist hier kein austauschbarer Ersatz.

Das Zurücklesen der Checkliste als Text unterscheidet sich davon, eine herunterladbare Datei zurückzugeben oder eine Toolbox zu verwenden. Um generierte Dateien zurückzugeben oder eine Toolbox zu verwenden, benötigt die **Agentenidentität** ebenfalls Foundry User-Zugriff auf das Projekt; es reicht nicht, diesen nur dem Entwickler zu gewähren. Dieses Lab benötigt keine dieser Fähigkeiten.

Wenn Sie fertig sind, führen Sie `azd ai agent delete` in diesem Beispielverzeichnis aus. Prüfen Sie den Zielnamen an der Bestätigungsabfrage; löschen Sie **nicht** das gemeinsame Projekt oder die Ressourcengruppe. In einem Skript `--no-prompt` benötigt außerdem `--force` als ausdrückliche Zustimmung. Siehe [Copilot-Harness verwenden](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) zu aktuellen Einschränkungen für Tools, Dateien, Identitäten und Vorschau.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->