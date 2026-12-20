# Lektion 4: Agent-Bereitstellung mit Microsoft Foundry Hosted Agents + ChatKit

In dieser Lektion wird gezeigt, wie ein Agent mit Tool-Nutzung als gehosteter Agent in Microsoft Foundry bereitgestellt und ein ChatKit-basiertes Frontend erstellt wird, über das mit ihm interagiert werden kann.

## Architektur

Der gehostete Agent ist ein **einzelner `DevOnboardingAgent`** (laufender `gpt-5.1`) der mithilfe zweier gehosteter Tools Fragen zum Onboarding von Entwicklern beantwortet: einem **File Search** -Tool für den Vektorspeicher des Mitarbeiterverzeichnisses und dem **Microsoft Learn MCP** -Tool. Ein ChatKit-React-Frontend kommuniziert mit einem FastAPI-Backend, das den Agent über die Foundry **Responses API**.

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

1. **Microsoft Foundry-Projekt** in einer Region, die gehostete Agents und die von Ihnen verwendeten Tools unterstützt
   (North Central US ist das Beispiel aus dem Kurs. Prüfen Sie die [aktuelle Verfügbarkeit](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** authentifiziert (`az login`)
3. **Azure Developer CLI** (`azd`) mit der Microsoft Foundry-Erweiterung für die empfohlene Bereitstellung
4. **Python 3.13** für die gehostete Laufzeitumgebung (ChatKit unterstützt auch Python 3.12), und **Node.js 22.12+** für Vite
5. Eine `gpt-5.1` Bereitstellung und ein Vektorspeicher für das Mitarbeiterverzeichnis **im selben Projekt**. Verwenden Sie bei Bedarf das [Skript zur Einrichtung des Kurs-Vektorspeichers](../../../setup_vector_store.py) .
6. Die **Rolle Foundry Project Manager** für die Bereitstellung sowie geeigneten Modell- und Toolzugriff für die Identität des Agents. Siehe [Berechtigungen für gehostete Agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Schnellstart

> **Warum ein gehosteter Agent??** Bei einem Prompt-Agent lässt Foundry eine Konfiguration aus Modell, Anweisungen
> und unterstützten Tools ausführen; ein gehosteter Agent führt eigenen Code und ein eigenes Framework aus.
> In diesem Kurs bleiben die Orchestrierung mit Microsoft Agent Framework, die Abhängigkeiten und künftige
> Übergaben in Ihrer Verantwortung, während Foundry das Hosting verwaltet.
> Die folgende Bereitstellung beginnt mit einem einzelnen Onboarding-Agent mit Tool-Nutzung und nicht mit dem vollständigen Multi-Agent-
> Workflow aus den Lektionen 2–3.
> Lesen Sie noch einmal [Auswahl eines Agenttyps in Lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> bevor Sie eine Laufzeitumgebung für Ihr eigenes Szenario auswählen.

### 1. Umgebungsvariablen einrichten

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Gehosteten Agent bereitstellen

**Option A: Quellcode bereitstellen mit `azd` (empfohlen; Docker oder eine Registry sind nicht erforderlich).** Beginnen Sie in
`lesson-4-agentdeployment`. Das Manifest verwendet das vorhandene Projekt und Modell. Stellen Sie kein
neues Projekt nur für dieses Beispiel bereit. Mit `azd` 1.40.2 und der `azure.ai.agents` 1.3.1
Erweiterung wird bei einem nicht interaktiven Python-Gerüst standardmäßig die Codebereitstellung verwendet. Die Vorlage
wählt sie bereits aus: `codeConfiguration` legt Python 3.13 fest und `main.py`. `azd deploy` lädt
Quellcode für einen Remotebuild hoch; die Datei **wird nicht** nebenstehende Dockerfile erstellt. Die Datei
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

Verwenden Sie für `init`ein neues Zielverzeichnis; führen Sie spätere `azd` Befehle aus und nehmen Sie Änderungen am Agent in dieser
initialisierten Kopie vor. Verwenden Sie die **Ressourcen-ID** des Projekts für `--project-id`, nicht dessen HTTPS-API-Endpunkt.
Die Bereitstellung liest die `azd` Umgebung, **nicht** Ihre Lektion `.env`. Foundry injiziert `FOUNDRY_PROJECT_ENDPOINT`;
die Werte für Modell und Vektorspeicher aus dem Manifest. Warten Sie, bis für Ihre Version
**active**, angezeigt wird, und legen Sie dann `HOSTED_AGENT_NAME` in der Lektion `.env` auf den **Namen des bereitgestellten Agents**
aus `show`fest. Wenn Sie den Agentnamen einer anderen Person wiederverwenden, wird eine Version ihres Agents erstellt.
Informationen zum Überprüfen des Endpunkts, der Sitzungsdateien und der Protokolle finden Sie unter [Einen bereitgestellten gehosteten Agent
betreiben](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Siehe [Hosting mit Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Option B: Eigenen Linux-Container registrieren.** Verwenden Sie eine vorhandene Registry. Sie benötigen Push-Zugriff
und die verwaltete Identität des Foundry-Projekts benötigt **AcrPull** (oder **Container Registry Repository
Reader** für eine ABAC-fähige Registry). Siehe [Containeranforderungen und Berechtigungen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Legen Sie `IMAGE_URI` in der Lektion `.env` auf den Anmeldeserver der Registry, das Repository und ein eindeutiges Tag fest.
Ausgehend von `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

stellt Foundry jede registrierte Version automatisch bereit. Die optionale [Registry-Bicep-Datei](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
erstellt lediglich eine ACR und eine Ressourcengruppe; sie konfiguriert Foundry nicht und weist keine Registry-Rollen zu.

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
ohne Foundry aufzurufen. Beim Senden einer Nachricht verwendet der Server Ihre Entwickleridentität und die Standardversion des benannten Agents.
ChatKit speichert sein eigenes lokales SQLite-Transkript und sendet die letzten Nachrichten
bei jeder Gesprächsrunde mit.

### 4. ChatKit-Frontend starten

Öffnen Sie ein weiteres **neues Terminal im Stammverzeichnis des Repositorys**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Öffnen Sie `http://localhost:3000`. Vite leitet `/chatkit` an `127.0.0.1:8001`weiter; wenn Sie den
Backend-Port ändern, legen Sie beim Starten von Vite `BACKEND_URL` fest. Beide Server sind **lokale Demos für einzelne Benutzer**.
Das Backend akzeptiert `/chatkit` Anfragen nur vom exakten Browser-Origin
`http://localhost:3000` mit einem `application/json` Content-Type. Anfragen mit fehlendem,
`null`, oder abweichendem Origin werden abgelehnt, einschließlich API-Aufrufen über die Befehlszeile ohne Origin.
Diese Prüfungen von Browseranfragen sind keine Authentifizierung.
Machen Sie den Proxy oder das Backend nicht für andere Benutzer zugänglich. Für den Produktionseinsatz sind Authentifizierung, ein benutzerspezifischer
Speicherkontext, eine Same-Origin- `/chatkit` Route und ein registrierter öffentlicher `VITE_CHATKIT_API_DOMAIN_KEY`
Wert zur Build-Zeit des Frontends erforderlich. Außerdem muss der Browser auf das OpenAI ChatKit CDN zugreifen können.

### 5. Anwendung testen

Öffnen Sie `http://localhost:3000` in Ihrem Browser und probieren Sie diese Abfragen aus:

**Mitarbeitersuche:**
- „Ich bin neu hier! Hat jemand bei Microsoft gearbeitet?“
- „Wer hat Erfahrung mit Azure Functions?“

**Lernressourcen:**
- „Erstelle einen Lernpfad für Kubernetes“
- „Welche Zertifizierungen sollte ich für Cloudarchitektur anstreben?“

**Programmierhilfe:**
- „Hilf mir, Python-Code für die Verbindung mit CosmosDB zu schreiben“
- „Zeig mir, wie ich eine Azure Function erstelle“

**Fragen, die zwei Tools umfassen:**
- „Ich fange als Cloud Engineer an. Mit wem sollte ich mich vernetzen und was sollte ich lernen?“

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

Der gehostete Agent ist ein **einzelner Agent** (`DevOnboardingAgent`, definiert in `hosted-agent/main.py`) der drei Onboarding-Bereiche abdeckt. Anstatt separate Sub-Agents zu orchestrieren, stellt er jede Funktion als Tool bereit (oder überlässt die Aufgabe direkt dem Modell):

| Funktion | Umsetzung | Tool |
|-----------|------------------|------|
| **Mitarbeitersuche und Kontakte** | Gehostetes Foundry File Search für den Vektorspeicher des Mitarbeiterverzeichnisses | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Lernen und Schulungen** | Microsoft Learn MCP-Server (gehostetes MCP-Tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Programmierhilfe** | Wird direkt vom `gpt-5.1` Modell übernommen – kein externes Tool | — |

Der Agent wird mit `Agent(client=client, ...)` erstellt und mit
`ResponsesHostServer(agent).run()`auf Port 8088 bereitgestellt. Der Hostadapter verwaltet den Responses-Verlauf; der interne Modell-
Client speichert kein zusätzliches Transkript.

> **Hinweis zum Entwurf.** Frühere Entwürfe dieser Lektion verwendeten einen `HandoffBuilder` Multi-Agent-Workflow (Triage → Spezialisten). Beim bereitgestellten Agent handelt es sich um einen einzelnen Agent mit Tool-Nutzung, der sich für Fragen zum Onboarding einfacher bereitstellen und nachvollziehen lässt. Ein Beispiel für Multi-Agent-Orchestrierung und Übergaben finden Sie in Lektion 2 und Lektion 3.

## Smoke-Test des gehosteten Agents (CI-Prüfung)

Die erfolgreiche Bereitstellung eines gehosteten Agents beweist lediglich, dass die Steuerungsebene die
Definition akzeptiert hat – sie **beweist nicht,** dass der Agent tatsächlich antwortet. Eine fehlende Abhängigkeit,
fehlerhafte Modellweiterleitung oder eine abgelaufene Verbindung kann dazu führen, dass ein Agent zwar als erfolgreich angezeigt wird, aber nicht antwortet.

Diese Lektion enthält einen einfachen **Smoke-Test,** der als schnelle und kostengünstige Prüfung nach der Bereitstellung dient
. Er verwendet die [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action, um Prompts per POST an den Foundry- **Responses** -Endpunkt des Agents zu senden
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
und den zurückgegebenen Text zu überprüfen. Damit werden fehlerhafte Bereitstellungen, Authentifizierungsregressionen,
Abweichungen im System-Prompt und Probleme mit dem Gesprächsverlauf in Sekunden erkannt.

> Smoke-Tests **sind keine** Alternative zu den vollständigen Evaluierungen in
> [Lektion 3](../lesson-3-agent-evals/README.md) – sie ergänzen diese. Smoke-Tests beantworten die Frage:
> Ist *"der Agent erreichbar, antwortet er und erfüllt er grundlegende Prompt-Erwartungen??"*;
> Evaluierungen beantworten die Frage: *"Wie gut ist die Antwort??"*. Führen Sie diese kostengünstige Prüfung bei jeder Bereitstellung aus.

### Was getestet wird

Der Katalog befindet sich unter [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
und prüft die drei Bereiche des Agents sowie die Prompt-Einhaltung und den Gesprächsverlauf über mehrere Nachrichten hinweg:

| Test | Was überprüft wird |
|------|------------------|
| `reachability` | Der Agent antwortet mit nicht leerem, themenbezogenem Text |
| `employee-search` | Der File-Search-Bereich liefert eine gültige `200` (Antwort, die von Daten abhängt) |
| `learning-path` | Der Lernbereich greift das Thema auf und erstellt eine Antwort in Form eines Lernpfads |
| `coding-assistance` | Der Programmierbereich liefert eine Python-Antwort in Codeform |
| `prompt-adherence-offtopic` | Die Antwort vermeidet bestimmte Begriffe zu Kuchenrezepten; dies ist ein Proxy und keine Qualitätsbewertung |
| `threading-turn-1/2` | Der Gesprächsstatus bleibt über mehrere Nachrichten hinweg mithilfe von erhalten `previous_response_id` |

### In CI ausführen

Der [Validierungsworkflow für den Foundry-Kurs](../../../.github/workflows/smoke-test-hosted-agent.yml)
prüft das Python-Verhalten, Frontend-Builds, die Verpackung der Bereitstellung und die Dokumentation – ganz ohne Azure-
Konto. Siehe [Beispiele validieren](../README.md#validate-the-samples) für lokale Befehle.
Der Azure-verbundene Smoke-Test wird separat ausgeführt: Wählen Sie in Actions **Foundry-Kursvalidierung → Workflow
ausführen** für `main`und wählen Sie `hosted` aus. Verweisen Sie auf einen vorhandenen Agent. Es werden gebührenpflichtige Prompts gesendet;
Ressourcen werden nicht bereitgestellt.

Konfigurieren Sie für den Smoke-Test die folgenden Repository- **Variablen** und **Geheimnisse** :

| Typ | Name | Wert |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Name des bereitgestellten Agents (z. B. `dev-onboarding` – muss mit Ihrer Bereitstellung übereinstimmen) |
| Geheimnis | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-Identität mit föderiertem Zugriff für `azure/login` |

Die Identität des Runners benötigt die Rolle **Foundry User** auf Ebene des **Foundry-Projektumfangs** für die
Responses- und Gesprächsvorgänge dieses Beispiels. Diese Rolle hieß früher **Azure AI User**;
ihre Rollen-ID ist unverändert. Verwenden Sie während der Umbenennung die Rollen-ID:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Lokal ausführen

Sie können denselben Katalog vor dem Push ausführen. Rufen Sie ein Data-Plane-Token mit dem Geltungsbereich
`https://ai.azure.com/` ab und verweisen Sie den Runner auf Ihre Bereitstellung:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exitcodes: `0` alle bestanden, `1` eine Assertion fehlgeschlagen, `2` Runner-Fehler (fehlerhafter Katalog / Token).

## Was validiert wird

Am 10. Dezember 2026 anhand eines temporären Microsoft Foundry-Projekts mit einer `gpt-5.1` Bereitstellung überprüft.

| Schritt | Ergebnis |
|------|--------|
| `setup_vector_store.py` wartet auf die Indizierung und beantwortet anschließend Fragen zum Mitarbeiterverzeichnis | Live ausführen |
| Gehosteten Agent lokal ausführen: fundierte Antwort zum Verzeichnis und eine Programmierantwort | Live ausführen |
| Quellcodebereitstellung mit Option A, `show`, `doctor`, zwei Aufrufe in einer Sitzung, bei denen die erste Gesprächsrunde erinnert wird | Live ausführen mit einer früheren Version der `azure.ai.agents` Erweiterung (beta.22) und erneut mit `azd` 1.40.2 und `azure.ai.agents` 1.3.1 |
| Smoke-Testfälle in `hosted-agent/tests/smoke-tests.json` mit dem bereitgestellten Agent | Der erste Durchlauf bestand 6 von 7 Tests, weil der Agent auf eine themenfremde Anfrage antwortete. Die Bereichsanweisungen in `main.py` wurden präzisiert; beim erneuten Durchlauf bestanden dann beide Toolchains 7 von 7 Tests |
| ChatKit-Backend mit dem bereitgestellten Agent: gestreamte Antwort, Wiederherstellung der Unterhaltung nach einem Neustart | Nur mit dem vorherigen Erweiterungs-Build live ausgeführt. Das Frontend wurde erstellt, aber nicht in einem Browser getestet |
| `azd ai agent delete --force` | Live ausgeführt; der Agent und seine Versionen wurden entfernt |
| Offline-Tests (`hosted-agent` 2, `chatkit-server` 4), Container-Build und `/readiness` Probe | Tests und Container-Build laufen lokal erfolgreich; `/readiness` gibt HTTP 200 zurück und die Docker-Integritätsprüfung besteht. Diese sind als CI-Prüfungen für Pull Requests konfiguriert; der überarbeitete Workflow wurde auf GitHub noch nicht ausgeführt |

**Nicht ausgeführt:** Option B (`deploy.py` in eine eigene Registry pushen und das Image registrieren), der
manuelle GitHub-Actions-Smoke-Test-Job und der von GitHub gehostete CI-Container-Build.

## Fehlerbehebung

### Agent antwortet nicht
- Stellen Sie sicher, dass der gehostete Agent in Microsoft Foundry bereitgestellt wurde und ausgeführt wird
- Prüfen Sie, ob `HOSTED_AGENT_NAME` mit Ihrer Bereitstellung übereinstimmt und eine Release-Version **aktiv**

### Fehler im Vektorspeicher
- Stellen Sie sicher, dass `VECTOR_STORE_ID` korrekt festgelegt ist
- Prüfen Sie, ob der Vektorspeicher die Mitarbeiterdaten enthält

### Authentifizierungsfehler
- Führen Sie `az login` aus, um die Anmeldedaten zu aktualisieren
- Stellen Sie sicher, dass Sie Zugriff auf das Microsoft-Foundry-Projekt haben

## Ressourcen

- [In Microsoft Foundry gehostete Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Beispiele für selbst gehostetes OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub-Aktion für KI-Smoke-Tests](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft-Foundry-Agents mit GitHub Actions per Smoke-Test prüfen (Blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot-Harness mit Prompt-Agents verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot-Harness und Ausfallsicherheit gehosteter Agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents mit Microsoft Copilot-Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative Agents und Agents mit eigener Engine für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration von Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollenbasierte Zugriffssteuerung in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Nächste Schritte

Für einen **dedizierten Test-Agent**, führen Sie `azd ai agent show --output json` in der initialisierten Kopie aus
und bestätigen Sie vor der Ausführung den Namen `azd ai agent delete --force`. Dadurch werden **alle Versionen**
gelöscht und die Sitzungen des Agents beendet. Entfernen Sie alle Testunterhaltungen sowie den Mitarbeiterverzeichnis-
Vektorspeicher **und die separat hochgeladene Quelldatei** nur, wenn Sie sie für diese Übung erstellt haben.
Entfernen Sie alle von Ihnen erstellten Images. Löschen Sie eine dedizierte Lab-
Ressourcengruppe erst, nachdem Sie sich vergewissert haben, dass sie keine gemeinsam genutzten Projekte, Modelle oder Daten enthält. Beenden Sie die
lokalen Server und löschen Sie `chatkit-server/chatkit_onboarding.db` wenn Sie dessen Transkript nicht mehr benötigen.

Ihr Agent wird auf einer von Microsoft verwalteten Infrastruktur ausgeführt. Um ihn für den Unternehmenseinsatz produktionsreif zu machen –
zu kontrollieren, wo seine Daten gespeichert werden (Datensouveränität, private Netzwerke, eigene Azure
Cosmos DB / Storage / AI Search) und die Steuerung seiner Tools –, fahren Sie fort mit
**[Lektion 5: Gehostete Agents für den Produktiveinsatz](../lesson-5-hosted-agents-production/README.md)**, in der
der entscheidende Unterschied zwischen **gehosteten Agents** und **Capability Hosts erklärt wird.**.

Sobald der Agent bereitgestellt ist, können Sie ihn auch [mit Routinen nach einem Zeitplan ausführen](../lesson-10-routines/README.md)
(Vorschau) und [in der Produktion überwachen](../lesson-12-production-monitoring/README.md).
Um Änderungen mit Smoke-Tests und Evaluierungen abzusichern und anschließend eine getestete Version bereitzustellen, lesen Sie
[Lektion 13: CI/CD für Agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->