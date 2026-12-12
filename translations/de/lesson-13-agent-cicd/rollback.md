# Einen gehosteten Agent zurücksetzen

Eine Version eines gehosteten Agents ist unveränderlich, und Versionsnummern werden nie wiederverwendet. Ein Rollback ist daher eine **Routingänderung:**: den Endpunkt des Agents auf die letzte funktionierende Version zeigen lassen. Nichts wird neu erstellt oder erneut bereitgestellt, und die fehlerhafte Version bleibt zur Diagnose verfügbar.

> **Status:** geprüft am 10. Dezember 2026 mit azd 1.40.2 und der `azure.ai.agents` Erweiterung 1.3.1. Teile der Learn-Anleitung für CI/CD mit gehosteten Agents/sind als **(Vorschau)**, gekennzeichnet, daher können sich Befehle und Ausgaben ändern. Dieses Runbook ist Teil von [Lektion 13](README.md).

## Bevor Sie beginnen

Sie benötigen drei Dinge:

- Den **Agent-Namen** (den `name` des Dienstes in `azure.yaml`) und den **Dienstnamen** (Schlüssel unter `services:`). In der Lektion lauten sie `dev-onboarding` für beide. Die `azd ai agent` Befehle erwarten den Dienstnamen. azd bricht mit `no azure.ai.agent service named '<agent-name>' found in azure.yaml` ab, wenn Sie einen Agent-Namen angeben, der sich vom Dienstnamen unterscheidet. Die folgenden Anforderungs-URLs verwenden den Agent-Namen.
- Die **Nummer der letzten funktionierenden Version**. Die Jobzusammenfassung des fehlgeschlagenen Laufs führt sie als `Previous version`auf. Sie können sie auch im Foundry-Portal ablesen.
- Die azd-Umgebung für die Phase, die Sie korrigieren, erstellt mit `azd env new` oder ausgewählt mit `azd env select <environment>`, sowie angemeldete Anmeldeinformationen für das Projekt.

## 1. Endpunkt auf die funktionierende Version festlegen

Der Endpunkt stellt die neueste Version bereit, sofern kein Versionsselektor etwas anderes vorgibt. Fügen Sie dem Dienst in `azure.yaml`einen Selektor hinzu. Verwenden Sie eine konkrete Versionsnummer, eine einzelne Regel und 100 Prozent des Datenverkehrs. azd löst `${VAR}` Verweise innerhalb dieses Blocks nicht auf.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Wenden Sie die Änderung an. Dadurch wird keine neue Version erstellt:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Der Schritt **Vorherige Version wiederherstellen** der Pipeline erledigt dasselbe automatisch, wenn ein Schritt nach der Hochstufung fehlschlägt, und gibt eine Warnung aus. Dieser Schritt stellt nur die vorherige Version wieder her. Er löscht niemals den Kandidaten.

## 2. Prüfen, was der Endpunkt bereitstellt

Rufen Sie den Selektor erneut ab. Die Ausgabe muss eine Regel für die funktionierende Version mit 100 Prozent anzeigen:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Bestätigen Sie dies anschließend mit einer echten Anfrage. Senden Sie eine **ohne** Sitzung, denn eine an eine Version gebundene Sitzung bleibt bei dieser Version, solange deren Compute ausgeführt wird. Die Antwort nennt die Version, die geantwortet hat, in: `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Führen Sie abschließend die Smoke-Tests genauso erneut aus wie die Pipeline in ([Schritt 2 der Lektion](README.md#step-2-replay-the-smoke-cases)). Sie geben keine Version an und testen daher die Route, die Ihre Clients verwenden.

## 3. Verstehen, wer noch die fehlerhafte Version verwendet

- **Neue Anfragen** folgen dem Endpunkt und erreichen daher die funktionierende Version, sobald die Aktualisierung erfolgreich ist.
- **An eine Version gebundene Sitzungen** laufen dort weiter. Nach dem Leerlauf-Timeout (standardmäßig 15 Minuten) wird eine solche Sitzung mit der Version des Endpunkts fortgesetzt.

## 4. Dauerhaft beheben

Eine erneute Bindung ist nur eine Übergangslösung. Sobald Sie die Ursache kennen, liefern Sie die Korrektur über die Pipeline aus:

1. Machen Sie die Änderung auf `main`rückgängig oder beheben Sie sie. Die Pipeline stellt dann eine **neue** Version bereit, bindet die Produktion an die aktuell aktive Version, führt Smoke-Tests für den Kandidaten aus und stuft ihn nach der Genehmigung hoch.
2. Führen Sie den Workflow-Lauf eines älteren Commits nicht erneut aus. Sein erster Schritt wird absichtlich angehalten, wenn `main` einen neueren Commit enthält, damit ein veralteter Lauf niemals eine neuere Version überschreiben kann.
3. Notieren Sie die Versionsnummer und den Grund im Release-Eintrag (der Pull-Anfrage oder eines Issues). Eine manuelle erneute Bindung wird nicht in Git gespeichert, da die Pipeline `azure.yaml` nur in der Kopie des Runners ändert.

## Eine fehlerhafte Version nur als Bereinigung löschen

Das Löschen einer Version ist kein Rollback, da dadurch nicht geändert wird, was der Endpunkt bereitstellt. Sobald der Endpunkt sicher gebunden ist und die Version nicht mehr benötigt wird, löschen Sie nur diese Version:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Ohne `--version`löscht der Befehl den gesamten Agent und alle seine Versionen. `--force` beendet aktive Sitzungen und ist als Zustimmung erforderlich, wenn Sie den Befehl mit `--no-prompt`.

## ausführen.

| Symptom | Wahrscheinliche Ursache | Maßnahme |
| --- | --- | --- |
| `endpoint update` fordert Sie auf, eine Änderung zu bestätigen | azd bittet um Zustimmung zu einer inkompatiblen Änderung. `--force` überspringt die Bestätigung. | Lesen Sie die Meldung und übergeben Sie dann `--force` , wenn dies die beabsichtigte Änderung ist. |
| `endpoint show` führt weiterhin die fehlerhafte Version auf | Die Regel wurde nicht in der Datei `azure.yaml` gespeichert, die azd gelesen hat. | Prüfen Sie, ob Sie sich im Agent-Ordner befinden und der Dienstname übereinstimmt, und aktualisieren Sie dann erneut. |
| Anfragen stammen weiterhin von der fehlerhaften Version | Der Aufrufer verwendet eine Sitzung, die an diese Version gebunden ist. | Starten Sie eine neue Sitzung oder warten Sie auf das Leerlauf-Timeout. |
| `azd ai agent show` schlägt fehl | Es liest Werte, die `azd deploy` in die azd-Umgebung schreibt, und diese Umgebung enthält noch keine. | Verwenden Sie `azd ai agent endpoint show`. Das funktioniert in einer neuen Umgebung. |
| Die Pipeline hat die Version nicht wiederhergestellt | Der Fehler trat vor der Hochstufung auf, daher wurde die Produktion nie umgestellt. | Nichts zu tun. Prüfen Sie zur Sicherheit den Endpunkt. |

## Siehe auch

- [Lektion 13: Agents mit CI/CD ausliefern/CI/CD](README.md)
- [Gehostete Agents verwalten](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Gehostete Agents mit der Azure Developer CLI in die Produktion hochstufen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->