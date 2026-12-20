# Lektion 2: Agentenentwicklung

In Lektion 1 haben Sie Onboarding-Fragen Tools zugeordnet. Hier konfigurieren Sie Ihren ersten lokalen Agenten, überprüfen eine Antwort anhand des Mitarbeiterverzeichnisses und sehen, wie ein Koordinator eine Anfrage an einen Spezialisten weiterleitet.

## Tools und Einrichtungsanweisungen

### Microsoft Foundry

Die Beispiele werden in Ihrem Python-Prozess ausgeführt und verwenden [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) für die Modellinferenz und gehostete Tools. Wenn Sie die DevUI öffnen, wird dadurch kein Agent bereitgestellt. Das Senden von Nachrichten und Speichern von Dateien kann Kosten verursachen.

### OpenAI-Modelle

Die Codebeispiele für Agenten in diesem Kurs sind so eingerichtet, dass sie OpenAI-Modelle über [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Folgen Sie den Anweisungen unter [Microsoft Foundry-Ressourcen einrichten](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) um `gpt-5.1` für den Chat bereitzustellen. Für Programmieranforderungen sollten Sie außerdem `gpt-5-codex` im selben Projekt bereitstellen. Notieren Sie sich die **Bereitstellungsnamen**, die nicht mit den Modellnamen übereinstimmen müssen.

### Microsoft Agent Framework

Wie bereits erwähnt, verwenden wir das [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) um unsere KI-Agenten sowohl zu erstellen als auch zu orchestrieren.

Erstellen Sie im Stammverzeichnis des Repositorys eine virtuelle Umgebung mit **Python 3.12 oder höher** und aktivieren Sie sie. Installieren Sie anschließend die festgelegten Kurspakete:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Mit Azure authentifizieren

Die Agenten authentifizieren sich bei Microsoft Foundry mit Ihren Azure-CLI-Anmeldeinformationen
(`AzureCliCredential`), daher müssen Sie sich anmelden, bevor Sie ein Beispiel ausführen:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Stellen Sie sicher, dass Ihrem Konto im Foundry-Projekt die Rolle **Foundry User** zugewiesen ist, damit es Agenten erstellen
und testen kann. Diese Rolle hieß früher **Azure AI User**; ; ihre Rollen-ID und Kern
berechtigungen sind unverändert. Weitere Informationen finden Sie unter [Rollenbasierte Zugriffssteuerung in Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
falls das Portal während der schrittweisen Umbenennung noch den alten Namen anzeigt.

### Variablen in .env einrichten

Um die Codebeispiele in diesem Kurs auszuführen, müssen Sie eine `.env` Datei im Stammverzeichnis dieses Projekts erstellen. 

Zur Vereinfachung können Sie die bereitgestellte `.env.example` Datei kopieren:

```bash
cp .env.example .env
``` 

Tragen Sie die folgenden Bereitstellungseinstellungen ein:

| Variable | Beschreibung | Fundort |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Der Endpunkt Ihres Foundry- **Projekts** , der auf `/api/projects/<project>` | Foundry-Portal → Ihr Projekt → **Übersicht** → *Endpunkte* |
| `FOUNDRY_MODEL` | Der Name der Modellbereitstellung, mit der Ihre Agenten ausgeführt werden (zum Beispiel `gpt-5.1`) | Foundry-Portal → **Modelle + Endpunkte** |
| `FOUNDRY_CODING_MODEL` | Für die Programmierung verwendete Bereitstellung (standardmäßig `gpt-5-codex`) | dasselbe Projekt → **Modelle + Endpunkte** |

### Mitarbeiter-Vektorspeicher erstellen

Der Mitarbeiter-Agent, der Handoff-Workflow und die Suche in Lektion 3 verwenden ein Mitarbeiterverzeichnis, das in einem
Microsoft Foundry **Vektorspeicher**. Erstellen Sie ihn einmal und kopieren Sie die ausgegebene ID in Ihre `.env`
als `VECTOR_STORE_ID` (Führen Sie den Befehl im Stammverzeichnis des Repositorys aus, damit Ihre `.env`):

```bash
python setup_vector_store.py
```

Beide Einrichtungseinstiegspunkte laden dieselbe [`data/employees.md`](../data/employees.md) in einen neuen Speicher hoch; führen Sie nur einen davon aus. Wenn Sie Ihr eigenes Speicherkonto verwenden, überprüfen Sie die [Berechtigungen für die Dateisuche](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), einschließlich **Storage Blob Data Contributor** für Uploads.

### Beispiel ausführen

Jeder Agent verfügt über eine eigene lokale DevUI. Zum Beispiel:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Öffnen Sie `http://localhost:8090`. Wenn DevUI nach einem Bearer-Token fragt, fügen Sie das **lokale DevUI-Token** aus dem Terminal ein, nicht Ihre Azure- oder GitHub-Anmeldeinformationen. Fragen Sie „Wer ist für das AI Engineering Team zuständig?“ und überprüfen Sie die Antwort anhand von [`data/employees.md`](../data/employees.md). Beenden Sie den Server mit Ctrl+C. Verwenden Sie den Vektorspeicher für Lektion 3 erneut; löschen Sie ihn und die hochgeladene Datei aus dem Projekt, wenn Sie den Kurs abgeschlossen haben.

## Die Agenten in dieser Lektion

Jedes Beispiel ist ein eigenständiger Agent, der mit dem Microsoft Agent Framework erstellt wurde. Zusammen
setzen sie die Szenarien um, die Sie in [Lektion 1](../lesson-1-agent-design/README.md):

| Beispiel | Szenario aus Lektion 1 | Verwendetes Tool | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Szenario 1 — Mitarbeitersuche | Von Foundry gehostete **Dateisuche** in einem Vektorspeicher | 8090 |
| `task-recommendation-agent.py` | Szenario 2 — Aufgabenempfehlung | **GitHub-MCP** Server (gehostetes MCP-Tool) | 8095 |
| `azure-learning-agent.py` | Szenario 3 — Programmierassistent (Recherche) | **Microsoft Learn-MCP** Server (gehostetes MCP-Tool) | 8092 |
| `coding-agent.py` | Szenario 3 — Programmierassistent (Programmierung) | Programmiermodell direkt; kein Code-Interpreter-Tool | 8093 |
| `learning-recommendation-agent.py` | Unterstützender Agent | Learn MCP + Schlussfolgerungen | 8091 |
| `agent-orchestration.py` | Leitet Fragen zu Personen, Lernen und Programmierung weiter (ruft GitHub nicht auf) | Multi-Agenten- **Handoff-** Orchestrierung | 8094 |

Um einen Handoff auszuprobieren, starten Sie `python lesson-2-agent-development/agent-orchestration.py` und öffnen Sie Port 8094. Fragen Sie: „Zeige mir ein Python-Beispiel für eine HTTP-ausgelöste Azure Function.“ Achten Sie darauf, dass die Anfrage zunächst zur Dokumentation an den Lern-Agenten und anschließend für einen Codeausschnitt an den Programmier-Agenten weitergeleitet wird. Überprüfen Sie den generierten Code, bevor Sie ihn selbst ausführen.

> **Hinweis zum Agenten für Aufgabenempfehlungen.** `task-recommendation-agent.py` benötigt ein
> `GITHUB_PERSONAL_ACCESS_TOKEN` in Ihrem `.env` (Erstellen Sie eines unter
> <https://github.com/settings/personal-access-tokens/new>). Er liest die letzten
> GitHub-Commits und offenen Issues des von Ihnen angegebenen Repositorys. Verwenden Sie ein kurzlebiges, fein abgestuftes
> Token mit schreibgeschütztem Zugriff auf **Contents** und **Issues** nur für die gewünschten Repositorys.
> Der Agent leitet das Token über Foundry an GitHub weiter. Fügen Sie es nicht in DevUI ein.

Wenn Sie diese prozessinternen Agenten mit einer versionierten Ressource in Foundry vergleichen möchten, fahren Sie fort mit den Beispielen für [gespeicherte Prompt-Agenten und das Microsoft Copilot-Harness](./saved-agents/README.md). Informationen dazu, wie ein Benutzer mit einem Agenten sprechen kann, statt Eingaben zu tippen, finden Sie unter [Lektion 11: Sprachagenten](../lesson-11-voice-agents/README.md).

## Ressourcen

- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agenten in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot-Harness mit Prompt-Agenten verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot-Harness und Ausfallsicherheit gehosteter Agenten](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenten mit Microsoft Copilot-Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative und benutzerdefinierte Engine-Agenten für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollenbasierte Zugriffssteuerung in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->