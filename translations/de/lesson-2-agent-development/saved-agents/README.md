# Dieselbe Onboarding-Aufgabe mit zwei Foundry-Prompt-Runtimes ausführen

Ein [gespeicherter Prompt-Agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) hat einen Namen und eine Version in Ihrem Foundry-Projekt. Foundry führt seine Anweisungen aus. Das unterscheidet sich von einem DevUI-Beispiel aus Lektion 2, in dem Python Modellaufrufe orchestriert, und von [gehosteten Agenten aus Lektion 4](../../lesson-4-agentdeployment/README.md), bei dem Foundry **Ihren Code**.

| Das können Sie ausprobieren | Worauf Sie achten sollten |
| --- | --- |
| [Standard-Prompt-Runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Ein versionierter Agent beantwortet eine Frage zu einer Checkliste. Kein Container, keine eigene Orchestrierung und keine Harness-Tools. |
| [Microsoft-Copilot-Harness (Vorschau)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Es handelt sich weiterhin um einen Prompt-Agenten. Er kann die Checkliste in seinen verwalteten Arbeitsbereich schreiben und im nächsten Durchlauf lesen. Es ist weder ein Docker-Image noch ein lokal auszuführendes Harness erforderlich. |

## 1. Einen Standard-Prompt-Agenten erstellen

Installieren Sie die [Abhängigkeiten im Stammverzeichnis](../../../../requirements.txt), melden Sie sich mit `az login`an und kopieren Sie [`.env.example`](../../../../.env.example) nach `.env` im Stammverzeichnis des Repositorys. Legen Sie `FOUNDRY_PROJECT_ENDPOINT` und `FOUNDRY_MODEL` auf Ihren **Projekt-** endpunkt und **Bereitstellungsnamen**. Ihre Identität benötigt **Foundry User** Zugriff auf dieses Projekt.

Führen Sie im Stammverzeichnis des Repositorys Folgendes aus:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Achten Sie auf `Created onboarding-…, version …` gefolgt von einer nicht leeren Checkliste. Das Skript erstellt einen eindeutig benannten Agenten, startet eine Unterhaltung, ruft den Responses-Endpunkt des Agenten auf und löscht beim Beenden die Unterhaltung und den Beispiel-Agenten. Das SDK `allow_preview=True` ermöglicht den **auf den Agenten beschränkten Client**; aktiviert nicht das Copilot-Harness. Dieser Aufruf verursacht Modellnutzung. Wenn Sie den Prozess vor der Bereinigung abbrechen, löschen Sie in Foundry nur den ausgegebenen Beispiel-Agenten.

## 2. Das verwaltete Copilot-Harness ausprobieren (öffentliche Vorschau)

Verwenden Sie einen **neuen Agentennamen**: Während dieser Vorschau können Sie ein Harness nicht durch Ändern einer vorhandenen Agentenversion hinzufügen oder entfernen. Prüfen Sie zuerst die [unterstützten Regionen und Modelle](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) Der Reihe nach. Die Bereitstellung muss Reasoning und Tool-Aufrufe unterstützen; Bereitstellungen mit eigenen Modellen werden nicht unterstützt. Für diese Vorschau gibt es keine Produktions-SLA.

Verwenden Sie ein **vorhandenes Lernprojekt** und eine Modellbereitstellung. Installieren Sie [azd und die Foundry-Erweiterungen](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), melden Sie sich mit `azd auth login`an und öffnen Sie `managed-harness` in einem Terminal. Aktivieren Sie die Vorschau für diese Shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Verwenden Sie in Bash `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Legen Sie die azd-Umgebung explizit fest: Sie ist von der Python-Umgebung des Repositorys getrennt `.env`Ersetzen Sie die Platzhalter unten durch Ihre vorhandenen Werte. Wenn `onboarding-checklist` bereits verwendet wird, ändern Sie den `name` in `azure.yaml` vor der Bereitstellung in einen neuen Namen.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Überprüfen Sie die veröffentlichte Version: Ihre Definition sollte `kind: prompt`, `harness.type: microsoft_copilot_preview`und nur das Lesen von Dateien/und Schreiben im Harness-Toolset aktiviert haben. Das Beispiel benötigt weder Shell noch Webzugriff, Subagenten oder eine Tool-Verbindung.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Achten Sie in der Antwortablaufverfolgung auf die Dateioperationen und nicht nur auf die Behauptung, dass eine Datei geschrieben wurde. In der SDK-Ausgabe sind dies `function_call` Elemente wie `create` und `view`, jeweils gefolgt von einem `function_call_output`. Der zweite Durchlauf muss dieselbe **Unterhaltung**. verwenden. Eine neue Unterhaltung erhält einen eigenen Arbeitsbereich und kann die Datei nicht sehen; dieser Speicher ist nicht dauerhaft. Verwenden Sie im SDK-Code den **des Agenten** Responses-Endpunkt und bei jeder Anfrage eine explizite Unterhaltung. Der Responses-Endpunkt auf Projektebene ist hier nicht austauschbar.

Die Checkliste als Text zurückzulesen ist etwas anderes, als eine herunterladbare Datei bereitzustellen. Um generierte Dateien zurückzugeben oder eine Toolbox zu verwenden, benötigt die **Agentenidentität** ebenfalls Foundry User für das Projekt; nur dem Entwickler diese Rolle zuzuweisen, reicht nicht aus. Dieses Lab benötigt keine dieser Funktionen.

Führen Sie nach Abschluss `azd ai agent delete` im Verzeichnis dieses Beispiels aus. Überprüfen Sie den Zielnamen an der Bestätigungsaufforderung; löschen Sie **nicht** das freigegebene Projekt oder die Ressourcengruppe. In einem Skript benötigt `--no-prompt` außerdem `--force` als ausdrückliche Zustimmung. Weitere Informationen finden Sie unter [Copilot-Harness verwenden](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) zu den aktuellen Einschränkungen für Tools, Dateien, Identität und Vorschau.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->