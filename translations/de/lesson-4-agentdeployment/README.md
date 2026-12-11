# Lektion 4: Agent-Bereitstellung mit Microsoft Foundry Hosted Agents + ChatKit

In dieser Lektion erfahren Sie, wie Sie einen Agenten mit Tool-Unterstützung als Hosted Agent in Microsoft Foundry bereitstellen und ein ChatKit-basiertes Frontend erstellen, über das Sie mit ihm interagieren können.

## Architektur

Der Hosted Agent ist ein **einzelner `DevOnboardingAgent`** (ausgeführt auf `gpt-5.1`) der Fragen zum Onboarding von Entwicklern mithilfe von zwei gehosteten Tools beantwortet: einem **File Search-** Tool für den Vektorspeicher des Mitarbeiterverzeichnisses und dem **Microsoft Learn MCP-** Tool. Ein ChatKit-React-Frontend kommuniziert mit einem FastAPI-Backend, das den Agenten über die Foundry **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Voraussetzungen

1. **Microsoft Foundry-Projekt** in einer Region, die Hosted Agents und die von Ihnen verwendeten Tools unterstützt
   (North Central US wird im Kurs als Beispiel verwendet; prüfen Sie die [aktuelle Verfügbarkeit](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** angemeldet (`az login`)
3. **Azure Developer CLI** (`azd`) mit der Microsoft Foundry-Erweiterung für die empfohlene Bereitstellung
4. **Python 3.13** für die gehostete Laufzeitumgebung (ChatKit unterstützt auch Python 3.12), und **Node.js 22.12+** für Vite
5. Eine `gpt-5.1` Bereitstellung und ein Vektorspeicher für das Mitarbeiterverzeichnis **im selben Projekt**. Verwenden Sie bei Bedarf das [Skript zur Einrichtung des Kurs-Vektorspeichers](../../../setup_vector_store.py) .
6. Die **Rolle „Foundry Project Manager“** zur Bereitstellung sowie geeigneter Modell- und Toolzugriff für die Identität des Agenten. Siehe [Berechtigungen für Hosted Agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Schnellstart

> **Warum ein Hosted Agent??** Ein Prompt-Agent lässt Foundry eine Konfiguration aus Modell, Anweisungen
> und unterstützten Tools ausführen; ein Hosted Agent führt Ihren eigenen Code und Ihr Framework aus.
> In diesem Kurs behalten Sie die Kontrolle über die Orchestrierung mit Microsoft Agent Framework, Abhängigkeiten und zukünftige
> Übergaben, während Foundry das Hosting verwaltet.
> Die folgende Bereitstellung beginnt mit einem einzelnen Onboarding-Agenten mit Tool-Unterstützung und nicht mit dem vollständigen Multi-Agenten-
> Workflow aus den Lektionen 2–3.
> Lesen Sie noch einmal [Auswahl eines Agententyps in Lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> bevor Sie eine Laufzeitumgebung für Ihr eigenes Szenario auswählen.

### 1. Umgebungsvariablen einrichten

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent bereitstellen

**Option A: Quellcode bereitstellen mit `azd` (empfohlen; kein Docker oder keine Registry erforderlich).** Beginnen Sie in
`lesson-4-agentdeployment`. Das Manifest verwendet das vorhandene Projekt und Modell; stellen Sie nicht
nur zur Ausführung dieses Beispiels ein neues Projekt bereit. Mit `azd` 1.40.2 und der `azure.ai.agents` 1.3.1
Erweiterung wird bei einem nicht interaktiven Python-Gerüst standardmäßig eine Codebereitstellung verwendet. Die Vorlage wählt sie hier
bereits aus: `codeConfiguration` gibt Python 3.13 an und `main.py`. `azd deploy` lädt
den Quellcode für einen Remote-Build hoch; die benachbarte Dockerfile wird **nicht** erstellt. Die
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) schließt die virtuelle Umgebung, `.env` Dateien und
andere lokale Artefakte vom Upload aus. Für Bereitstellungen und Aufrufe können Gebühren anfallen.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Verwenden Sie für `init`ein neues Zielverzeichnis; führen Sie spätere `azd` Befehle aus und nehmen Sie Änderungen am Agenten in dieser
initialisierten Kopie vor. Verwenden Sie die **Ressourcen-ID** des Projekts für `--project-id`, nicht dessen HTTPS-API-Endpunkt.
Die Bereitstellung liest die `azd` Umgebung, **nicht** Ihre Lektion `.env`. Foundry fügt `FOUNDRY_PROJECT_ENDPOINT`;
hinzu. Das Manifest stellt die Modell- und Vektorspeicherwerte bereit. Warten Sie, bis Ihre Version den Status
**active**, meldet, und legen Sie dann `HOSTED_AGENT_NAME` in der Lektion `.env` auf den **Namen des bereitgestellten Agenten**
aus `show`fest. Wenn Sie den Agentennamen einer anderen Person wiederverwenden, erstellen Sie eine Version ihres Agenten.
Informationen zum Überprüfen des Endpunkts, der Sitzungsdateien und der Protokolle finden Sie unter [Einen bereitgestellten Hosted Agent betreiben
Agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Siehe [Hosting mit Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Option B: Eigenen Linux-Container registrieren.** Verwenden Sie eine vorhandene Registry. Sie benötigen Push-Zugriff
und die verwaltete Identität des Foundry-Projekts benötigt **AcrPull** (oder **Container Registry Repository
Reader** für eine Registry mit aktiviertem ABAC). Siehe [Containeranforderungen und Berechtigungen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Legen Sie `IMAGE_URI` in der Lektion `.env` auf den Anmeldeserver, das Repository und ein eindeutiges Tag der Registry fest.
Unter `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

stellt Foundry jede registrierte Version automatisch bereit. Das optionale [Registry-Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
erstellt lediglich eine ACR und eine Ressourcengruppe; es konfiguriert Foundry nicht und weist keine Registry-Rollen zu.

### 3. ChatKit-Backend starten

Öffnen Sie ein **neues Terminal im Stammverzeichnis des Repositorys**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Der Server lädt `../.env`. Rufen Sie `http://127.0.0.1:8001/health` auf, um die lokale Bereitschaft zu prüfen,
ohne Foundry aufzurufen. Wenn Sie eine Nachricht senden, verwendet er Ihre Entwickleridentität und die Standardversion des benannten Agenten.
ChatKit speichert sein eigenes lokales SQLite-Transkript und sendet die letzten Nachrichten
bei jeder Runde mit.

### 4. ChatKit-Frontend starten

Öffnen Sie ein weiteres **neues Terminal im Stammverzeichnis des Repositorys**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Öffnen Sie `http://localhost:3000`. Vite leitet Anfragen weiter an `/chatkit` zu `127.0.0.1:8001`; wenn Sie den
Backend-Port ändern, legen Sie beim Starten von Vite `BACKEND_URL` fest. Beide Server sind **lokale Demos für Einzelbenutzer**.
Machen Sie den Proxy oder das Backend nicht für andere Benutzer zugänglich. Für den Produktiveinsatz sind Authentifizierung, ein benutzerspezifischer
Store-Kontext, eine gleichursprüngliche `/chatkit` Route und ein registrierter öffentlicher `VITE_CHATKIT_API_DOMAIN_KEY`
Wert zum Zeitpunkt des Frontend-Builds erforderlich. Der Browser benötigt außerdem Zugriff auf das OpenAI ChatKit CDN.

### 5. Anwendung testen

Öffnen Sie `http://localhost:3000` in Ihrem Browser und probieren Sie diese Abfragen aus:

**Mitarbeitersuche:**
- „Ich bin neu hier! Hat jemand bei Microsoft gearbeitet?“
- „Wer hat Erfahrung mit Azure Functions?“

**Lernressourcen:**
- „Erstelle einen Lernpfad für Kubernetes“
- „Welche Zertifizierungen sollte ich für Cloud-Architektur anstreben?“

**Hilfe beim Programmieren:**
- „Hilf mir, Python-Code für eine Verbindung mit CosmosDB zu schreiben“
- „Zeig mir, wie man eine Azure Function erstellt“

**Fragen, die zwei Tools umfassen:**
- „Ich fange als Cloud Engineer an. Mit wem sollte ich Kontakt aufnehmen und was sollte ich lernen?“

## Projektstruktur

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Der Agent und seine Tools

Der Hosted Agent ist ein **einzelner Agent** (`DevOnboardingAgent`, definiert in `hosted-agent/main.py`) , der drei Onboarding-Bereiche abdeckt. Anstatt separate Unteragenten zu orchestrieren, stellt er jede Funktion als Tool bereit (oder verlässt sich direkt auf das Modell):

| Funktion | Umsetzung | Tool |
|-----------|------------------|------|
| **Mitarbeitersuche und Kontakte** | Von Foundry gehostete File Search für den Vektorspeicher des Mitarbeiterverzeichnisses | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Lernen und Schulungen** | Microsoft Learn MCP-Server (gehostetes MCP-Tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Programmierhilfe** | Wird direkt vom `gpt-5.1` Modell übernommen – kein externes Tool | — |

Der Agent wird erstellt mit `Agent(client=client, ...)` und mit
`ResponsesHostServer(agent).run()`auf Port 8088 bereitgestellt. Der Hostadapter verwaltet den Verlauf der Responses; der interne Modell-
Client speichert nicht zusätzlich ein doppeltes Transkript.

> **Hinweis zum Entwurf.** Frühere Entwürfe dieser Lektion verwendeten einen `HandoffBuilder` Multi-Agenten-Workflow (Triage → Spezialisten). Beim veröffentlichten Agenten handelt es sich um einen einzelnen Agenten mit Tool-Unterstützung, der sich für Fragen zum Onboarding einfacher bereitstellen und nachvollziehen lässt. Ein Beispiel für Multi-Agenten-Orchestrierung und Übergaben finden Sie in Lektion 2 und Lektion 3.

## Smoke-Tests für den Hosted Agent (CI-Prüfung)

Eine „erfolgreiche“ Bereitstellung eines Hosted Agent beweist lediglich, dass die Steuerungsebene die
Definition akzeptiert hat – sie **beweist** nicht, dass der Agent tatsächlich Antworten gibt. Eine fehlende Abhängigkeit,
eine fehlerhafte Modellweiterleitung oder eine abgelaufene Verbindung kann dazu führen, dass der Agent zwar als erfolgreich gemeldet wird, aber stumm bleibt.

Diese Lektion enthält einen einfachen **Smoke-Test** als schnelle und kostengünstige Prüfung nach der Bereitstellung
. Er verwendet die [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action, um Prompts per POST an den Foundry- **Responses-** Endpunkt des Agenten zu senden
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
und den zurückgegebenen Text zu überprüfen. So werden fehlerhafte Bereitstellungen, Authentifizierungsregressionen,
Abweichungen im System-Prompt und Probleme mit Threads innerhalb von Sekunden erkannt.

> Smoke-Tests **sind** kein Ersatz für die vollständigen Evaluierungen in
> [Lektion 3](../lesson-3-agent-evals/README.md) – sie ergänzen diese. Smoke-Tests
> beantworten die Frage: *"Ist der Agent erreichbar, antwortet er und hält er sich an grundlegende Prompt-Erwartungen??"*;
> Evaluierungen beantworten die Frage: *"Wie gut ist die Antwort??"*. Führen Sie die kostengünstige Prüfung bei jeder Bereitstellung aus.

### Was getestet wird

Der Katalog befindet sich unter [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
und prüft die drei Bereiche des Agenten sowie die Einhaltung der Prompts und den Mehrfachrunden-Threadverlauf:

| Test | Was geprüft wird |
|------|------------------|
| `reachability` | Der Agent antwortet mit nicht leerem, themenbezogenem Text |
| `employee-search` | Die Dateisuche liefert eine erfolgreiche Antwort für den Bereich `200` (die Antwort ist datenabhängig) |
| `learning-path` | Der Lernbereich greift das Thema auf und erstellt eine Antwort in Form eines Lernpfads |
| `coding-assistance` | Der Programmierbereich liefert eine Python-Antwort in Codeform |
| `prompt-adherence-offtopic` | Die Antwort vermeidet bestimmte Begriffe aus Kuchenrezepten; dies ist ein Proxy, keine Qualitätsbewertung |
| `threading-turn-1/2` | Der Gesprächszustand bleibt über mehrere Runden mithilfe von `previous_response_id` |

### In CI ausführen

Der [Validierungsworkflow für den Foundry-Kurs](../../../.github/workflows/smoke-test-hosted-agent.yml)
prüft das Python-Verhalten, Frontend-Builds, Bereitstellungspakete und Dokumentation – ganz ohne Azure-
Konto. Siehe [Beispiele validieren](../README.md#validate-the-samples) für die lokalen Befehle.
Der Azure-verbundene Smoke-Test ist separat: Wählen Sie in Actions **Foundry course validation → Run
workflow** für `main`aus, wählen Sie `hosted` und geben Sie einen vorhandenen Agenten an. Dabei werden kostenpflichtige Prompts gesendet;
es werden keine Ressourcen bereitgestellt.

Konfigurieren Sie die folgenden Repository- **Variablen** und **Geheimnisse** für den Smoke-Test-Auftrag:

| Typ | Name | Wert |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Name des bereitgestellten Agenten (z. B. `dev-onboarding` – muss mit Ihrer Bereitstellung übereinstimmen) |
| Geheimnis | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-Verbundidentität für `azure/login` |

Die Runner-Identität benötigt die Rolle **Foundry User** mit dem Geltungsbereich **des Foundry-Projekts** für die
Responses- und Konversationsvorgänge dieses Beispiels. Diese Rolle hieß zuvor **Azure AI User**;
die Rollen-ID ist unverändert. Verwenden Sie während der Umbenennung die Rollen-ID:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Lokal ausführen

Sie können denselben Katalog vor dem Push ausführen. Rufen Sie ein Data-Plane-Token mit Gültigkeitsbereich für
`https://ai.azure.com/` ab und verweisen Sie den Runner auf Ihre Bereitstellung:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit-Codes: `0` alle bestanden, `1` eine Assertion fehlgeschlagen, `2` Runner-Fehler (fehlerhafter Katalog / Token).

## Was validiert wird

Am 10. Dezember 2026 anhand eines temporären Microsoft Foundry-Projekts mit einer `gpt-5.1` Bereitstellung überprüft.

| Schritt | Ergebnis |
|------|--------|
| `setup_vector_store.py` wartet auf die Indizierung; anschließend beantwortet der Agent Fragen zum Mitarbeiterverzeichnis | Live ausgeführt |
| Hosted Agent lokal ausgeführt: fundierte Antwort zum Verzeichnis und eine Programmierantwort | Live ausgeführt |
| Quellcodebereitstellung mit Option A, `show`, `doctor`, zwei Aufrufe in einer Sitzung, bei denen auf die erste Runde Bezug genommen wird | Live ausgeführt mit einem früheren Build der `azure.ai.agents` Erweiterung (beta.22) und erneut mit `azd` 1.40.2 und `azure.ai.agents` 1.3.1 |
| Smoke-Testfälle in `hosted-agent/tests/smoke-tests.json` für den bereitgestellten Agenten | Beim ersten Durchlauf bestanden 6 von 7 Tests, weil der Agent eine themenfremde Anfrage beantwortete. Die Anweisungen zum Geltungsbereich in `main.py` wurden präzisiert; die erneute Ausführung bestand anschließend 7 von 7 Tests – mit beiden Toolchains |
| ChatKit-Backend mit dem bereitgestellten Agenten: gestreamte Antwort, Gesprächswiedergabe nach einem Neustart | Nur mit dem früheren Build der Erweiterung live ausgeführt. Das Frontend wurde erstellt, aber nicht in einem Browser bedient |
| `azd ai agent delete --force` | Live ausgeführt; der Agent und seine Versionen wurden entfernt |
| Offline-Tests (`hosted-agent` 2, `chatkit-server` 4), Container-Build und `/readiness` Probe | Tests und Container-Build bestehen lokal; `/readiness` die Probe gibt HTTP 200 zurück und die Docker-Integritätsprüfung besteht. Diese sind als CI-Prüfungen für Pull Requests konfiguriert; der überarbeitete Workflow wurde jedoch noch nicht auf GitHub ausgeführt |

**Nicht ausgeführt:** Option B (`deploy.py` das Image in eine eigene Registry zu übertragen und zu registrieren), der
manuelle Smoke-Test-Job in GitHub Actions und der containerbasierte Build in der GitHub-gehosteten CI.

## Fehlerbehebung

### Agent antwortet nicht
- Prüfen Sie, ob der gehostete Agent in Microsoft Foundry bereitgestellt ist und ausgeführt wird
- Prüfen Sie, ob `HOSTED_AGENT_NAME` Ihrer Bereitstellung entspricht und eine Release-Version **aktiv ist**

### Vektorspeicherfehler
- Stellen Sie sicher, dass `VECTOR_STORE_ID` korrekt festgelegt ist
- Prüfen Sie, ob der Vektorspeicher die Mitarbeiterdaten enthält

### Authentifizierungsfehler
- Führen Sie `az login` aus, um die Anmeldedaten zu aktualisieren
- Stellen Sie sicher, dass Sie Zugriff auf das Microsoft Foundry-Projekt haben

## Ressourcen

- [In Microsoft Foundry gehostete Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Selbst gehostete Beispiele für OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action für KI-Smoke-Tests](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft Foundry-Agents mit GitHub Actions einem Smoke-Test unterziehen (Blogbeitrag)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Verwenden des Microsoft Copilot Harness mit Prompt-Agents (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot Harness und Resilienz gehosteter Agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents in Copilot Studio, die auf dem Microsoft Copilot Harness basieren](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative Agents und Agents mit benutzerdefinierter Engine für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollenbasierte Zugriffssteuerung in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Nächste Schritte

Für einen **dedizierten Test-Agenten**, führen Sie `azd ai agent show --output json` in der initialisierten Kopie aus
und bestätigen Sie den Namen vor der Ausführung `azd ai agent delete --force`. Dadurch werden **alle Versionen**
gelöscht und die Sitzungen des Agents beendet. Entfernen Sie alle Testunterhaltungen sowie den Mitarbeiterverzeichnis-
Vektorspeicher **und die separat hochgeladene Quelldatei** nur, wenn Sie sie für diese Übung erstellt haben.
Entfernen Sie alle von Ihnen erstellten Images. Löschen Sie eine dedizierte Labor-
Ressourcengruppe erst, nachdem Sie sich vergewissert haben, dass sie keine gemeinsam genutzten Projekte, Modelle oder Daten enthält. Beenden Sie die
lokalen Server und löschen Sie `chatkit-server/chatkit_onboarding.db` wenn Sie das Transkript nicht mehr benötigen.

Ihr Agent wird auf von Microsoft verwalteter Infrastruktur ausgeführt. Um ihn für den Unternehmenseinsatz produktiv zu nutzen –
mit Kontrolle darüber, wo seine Daten gespeichert sind (Datensouveränität, privates Networking, eigenes Azure
Cosmos DB / Storage / AI Search) und Verwaltung seiner Tools – fahren Sie fort mit
**[Lektion 5: Gehostete Agents in der Produktion](../lesson-5-hosted-agents-production/README.md)**, die
den entscheidenden Unterschied zwischen **Hosted Agents** und **Capability Hosts**.

Sobald der Agent bereitgestellt ist, können Sie ihn außerdem [mithilfe von Routines nach einem Zeitplan ausführen](../lesson-10-routines/README.md)
(Vorschau) und [in der Produktion überwachen](../lesson-12-production-monitoring/README.md).
Um Änderungen mit Smoke-Tests und Evaluierungen abzusichern und anschließend eine getestete Version bereitzustellen, siehe
[Lektion 13: CI/CD für Agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->