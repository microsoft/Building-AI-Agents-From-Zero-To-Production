# Lektion 2 Agentenentwicklung

In Lektion 1 hast du Onboarding-Fragen Tools zugeordnet. Hier konfigurierst du deinen ersten lokalen Agenten, überprüfst eine Antwort anhand des Mitarbeiterverzeichnisses und siehst, wie ein Koordinator eine Anfrage an einen Spezialisten weitergibt.

## Werkzeuge und Einrichtungshinweise

### Microsoft Foundry

Die Beispiele laufen in deinem Python-Prozess und verwenden [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) für die Modellinferenz und gehostete Tools. Das Öffnen der DevUI stellt keinen Agenten bereit. Das Senden von Nachrichten und Speichern von Dateien kann Kosten verursachen.

### OpenAI-Modelle

Die Agent-Codebeispiele in diesem Kurs sind so eingerichtet, dass sie OpenAI-Modelle über [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Führen Sie [Microsoft Foundry-Ressourcen einrichten](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) aus, um `gpt-5.1` für den Chat bereitzustellen. Stellen Sie für Programmieranfragen außerdem `gpt-5-codex` im selben Projekt bereit. Notieren Sie die **Bereitstellungsnamen**, die nicht mit den Modellnamen übereinstimmen müssen.

### Microsoft Agent Framework

Wie bereits erwähnt, verwenden wir das [Microsoft Agent Framework](https://github.com/microsoft/agent-framework), um unsere KI-Agenten zu erstellen und zu orchestrieren.

Erstellen Sie im Stammverzeichnis des Repositorys eine virtuelle Umgebung mit **Python 3.12 oder höher** und aktivieren Sie sie. Installieren Sie dann die versionsfixierten Kurspakete:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Authentifizierung mit Azure

Die Agenten authentifizieren sich bei Microsoft Foundry über Ihre Azure CLI-Anmeldedaten
(`AzureCliCredential`), daher müssen Sie sich vor dem Ausführen eines Beispiels anmelden:

```bash
az login
# Wenn Sie mehr als ein Abonnement haben, wählen Sie dasjenige mit Ihrem Foundry-Projekt aus:
az account set --subscription "<your-subscription-id>"
```

Stellen Sie sicher, dass Ihr Konto über die **Foundry User** Rolle im Foundry-Projekt verfügt, damit es Agents erstellen
und testen kann. Diese Rolle hieß zuvor **Azure AI User**; ihre Rollen-ID und ihre Kern
Berechtigungen sind unverändert. Siehe [rollenbasierte Zugriffskontrolle für Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
falls im Portal während der Umbenennung weiterhin der alte Name angezeigt wird.

### Einrichtung der .env-Variablen

Um die Codebeispiele in diesem Kurs auszuführen, müssen Sie im Stammverzeichnis dieses Projekts eine `.env`-Datei erstellen.

Zur Vereinfachung können Sie die bereitgestellte `.env.example`-Datei kopieren:

```bash
cp .env.example .env
``` 

Füllen Sie diese Bereitstellungseinstellungen aus:

| Variable | Was es ist | Wo es zu finden ist |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Ihr **Foundry-Projekt** Endpunkt, der auf `/api/projects/<project>` | Foundry-Portal → Ihr Projekt → **Übersicht** → *Endpunkte* |
| `FOUNDRY_MODEL` | Der Name der Modellbereitstellung, auf der Ihre Agents ausgeführt werden (zum Beispiel `gpt-5.1`) | Foundry-Portal → **Modelle + Endpunkte** |
| `FOUNDRY_CODING_MODEL` | Für die Programmierung verwendete Bereitstellung (standardmäßig `gpt-5-codex`) | Dasselbe Projekt → **Modelle + Endpunkte** |

### Erstellen des Mitarbeiter-Vektor-Stores

Der Mitarbeiter-Agent, der Übergabe-Workflow und Lektion 3 durchsuchen ein Mitarbeiterverzeichnis, das in einem
Microsoft Foundry **Vektorspeicher**. Erstellen Sie es einmal und kopieren Sie die ausgegebene ID in Ihre `.env`
als `VECTOR_STORE_ID` (Führen Sie es vom Stammverzeichnis des Repositorys aus, damit es Ihre `.env`):

```bash
python setup_vector_store.py
```

Beide Setup-Einstiegspunkte laden dasselbe [`data/employees.md`](../data/employees.md) in einen neuen Speicher hoch; führen Sie nur einen davon aus. Wenn Sie Ihr eigenes Speicherkonto verwenden, überprüfen Sie die [Berechtigungen für die Dateisuche](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), einschließlich **Storage Blob Data Contributor** für Uploads.

### Führen Sie ein Beispiel aus

Jeder Agent läuft mit einer eigenen lokalen DevUI. Zum Beispiel:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Öffne `http://localhost:8090`. Wenn DevUI nach einem Bearer-Token fragt, füge den **lokalen DevUI-Token** aus dem Terminal, nicht deine Azure- oder GitHub-Anmeldedaten. Stelle die Frage „Wer verwaltet das AI Engineering Team?“ und überprüfe die Antwort anhand von [`data/employees.md`](../data/employees.md). Beende den Server mit Ctrl+C. Verwende den Vektorspeicher für Lesson 3 erneut; entferne ihn und die hochgeladene Datei aus dem Projekt, wenn du den Kurs abgeschlossen hast.

## Die Agenten in dieser Lektion

Jedes Beispiel ist ein eigenständiger Agent, der mit dem Microsoft Agent Framework gebaut wurde. Zusammen
implementieren sie die in [Lektion 1](../lesson-1-agent-design/README.md) entworfenen Szenarien:

| Beispiel | Szenario in Lektion 1 | Verwendetes Tool | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Szenario 1 — Mitarbeitersuche | von Foundry gehostete **Dateisuche** über einen Vektorspeicher | 8090 |
| `task-recommendation-agent.py` | Szenario 2 — Aufgabenempfehlung | **GitHub MCP** Server (gehostetes MCP-Tool) | 8095 |
| `azure-learning-agent.py` | Szenario 3 — Code-Assistent (Recherche) | **Microsoft Learn MCP** Server (gehostetes MCP-Tool) | 8092 |
| `coding-agent.py` | Szenario 3 — Code-Assistent (Code) | Programmiermodell direkt; kein Code-Interpreter-Tool | 8093 |
| `learning-recommendation-agent.py` | Unterstützender Agent | Learn MCP + Schlussfolgerungen | 8091 |
| `agent-orchestration.py` | Leitet Fragen zu Personen, Lernen und Programmierung weiter (ruft GitHub nicht auf) | Multi-Agenten- **Übergabe** Orchestrierung | 8094 |

Um eine Übergabe auszuprobieren, starte `python lesson-2-agent-development/agent-orchestration.py` und öffne Port 8094. Frage: „Zeig mir ein Python-Beispiel für eine Azure Function, die durch HTTP ausgelöst wird.“ Achte darauf, dass die Triage zur Dokumentation an den Lernagenten und anschließend für ein Snippet an den Coding-Agenten übergibt. Überprüfe den generierten Code, bevor du ihn selbst ausführst.

> **Hinweis zum Task Recommendation Agent.** `task-recommendation-agent.py` benötigt ein
> `GITHUB_PERSONAL_ACCESS_TOKEN` in deinem `.env` (erstelle einen unter
> <https://github.com/settings/personal-access-tokens/new>). Es liest die letzten
> GitHub-Commits und offenen Issues im angegebenen Repository. Verwende ein fein abgestuftes, kurzlebiges
> Token mit schreibgeschütztem Zugriff auf die Bereiche **Contents** und **Issues** beschränkt auf die gewünschten Repositories.
> Der Agent leitet das Token über Foundry an GitHub weiter. Füge es nicht in DevUI ein.

Um diese prozessinternen Agenten mit einer versionierten Ressource in Foundry zu vergleichen, fahren Sie mit den [Beispielen für gespeicherte Prompt-Agenten und Microsoft-Copilot-Harnesses](./saved-agents/README.md). Wenn ein Benutzer mit einem Agenten sprechen soll, statt zu tippen, lesen Sie [Lektion 11: Sprachagenten](../lesson-11-voice-agents/README.md).

## Ressourcen

- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agenten in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Den Microsoft Copilot-Harness mit Prompt-Agenten verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot-Harness und Ausfallsicherheit gehosteter Agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents mit Microsoft Copilot-Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative Agents und Agents mit benutzerdefinierter Engine für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollenbasierte Zugriffssteuerung in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->