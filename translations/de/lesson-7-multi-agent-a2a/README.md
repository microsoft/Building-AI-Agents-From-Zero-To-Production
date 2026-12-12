# Lektion 7: Multi-Agent-Orchestrierung und Agent-zu-Agent (A2A)

Nach [Lektion 6](../lesson-6-toolbox/README.md) können Sie verwaltete Tools und gehostete Agents erstellen.
Doch reale Systeme verwenden selten **einen** Agenten. Mit zunehmender Skalierung kombinieren Sie **viele** Agents – manche gehören
Ihnen, manche anderen Teams und manche laufen sogar vollständig in anderen Organisationen. In dieser Lektion geht es darum,
wie Agents zusammenarbeiten **zusammen**.

Eine Form des Multi-Agent-Designs haben Sie bereits in
[Lektion 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md)kennengelernt: das **Übergabe-**
Muster, bei dem ein Triage-Agent Anfragen an spezialisierte Agents weiterleitet **innerhalb eines einzelnen Prozesses**. In dieser Lektion gehen wir
eine Ebene höher – zu **Agent-zu-Agent (A2A)**, dem offenen Protokoll für Agents, die als unabhängige
**vernetzte Dienste** laufen und einander über Prozess-, Team- und Organisationsgrenzen hinweg aufrufen.

## Lernziele

Am Ende dieser Lektion können Sie:

- den Unterschied zwischen **Orchestrierung innerhalb eines Prozesses** (Übergabe-/Workflows) und
  **Agent-zu-Agent- (A2A-)** Kommunikation erklären und die passende Variante auswählen.
- die Bausteine von A2A beschreiben: **Agent Card**, **Skills**, **Tasks**, und **Discovery**.
- **einen** Agent des Microsoft Agent Framework als A2A-Dienst bereitstellen mit `A2AExecutor`.
- **einen** Remote-Agenten als vernetzten Peer verwenden mit `A2AAgent`.
- Unternehmensanforderungen auf A2A anwenden: **Sicherheit, Identität, Governance, Beobachtbarkeit und Kosten**.

---

## Voraussetzungen

1. Abgeschlossene [Lektion 2](../lesson-2-agent-development/README.md) (Agentenentwicklung und -orchestrierung).
2. Für den **Server**, ein **Microsoft Foundry-** Projekt mit einer `gpt-5-codex` Bereitstellung und
   **Azure CLI** mit Authentifizierung über `az login`. Der lokale Client benötigt keine Azure-Anmeldeinformationen.
3. **Python 3.12+** mit installierten Kursabhängigkeiten (`python -m pip install -r requirements.txt`
   im Stammverzeichnis des Repositorys). Der `agent-framework-a2a` **Adapter** ist eine Vorabversion; das Beispiel verwendet
   das A2A-Python-SDK 1.x mit seinem `http-server` Extra und Uvicorn für die Bereitstellung über HTTP.
4. Legen Sie `FOUNDRY_PROJECT_ENDPOINT` im Stammverzeichnis fest `.env`. Wenn Ihre Coding-Bereitstellung einen benutzerdefinierten
   Namen hat, legen Sie `FOUNDRY_CODING_MODEL` auf diesen Namen fest; standardmäßig gilt `gpt-5-codex`.

---

## 1. Zwei Möglichkeiten, wie Agents zusammenarbeiten

Es gibt kein einzelnes „Multi-Agent“-Muster. Wählen Sie dasjenige, das zu Ihrer **Abgrenzung**:

| Muster | Wo Agents ausgeführt werden | Wie sie verbunden werden | Verwenden, wenn |
|---------|------------------|------------------|----------|
| **Übergabe / Workflow** (Lektion 2) | Ein Prozess, eine Codebasis | In-Memory-Graph (`HandoffBuilder`, `WorkflowBuilder`) | Sie alle Agents besitzen und gemeinsam bereitstellen. |
| **Agent-zu-Agent (A2A)** (diese Lektion) | Separate Dienste, separate Lebenszyklen | Offenes **A2A-Protokoll** über HTTP, entdeckt über **Agent Cards** | Agents verschiedenen Teams gehören,/Organisationen umfassen, unabhängig skalieren oder mit unterschiedlichen Frameworks erstellt wurden. |

Bei einer Übergabe geht es um **Weiterleitung innerhalb einer Anwendung**. Bei A2A geht es darum, **Agents als
unabhängige Dienste** zu kombinieren – das Gegenstück zu Agents beim Wechsel von Funktionsaufrufen zu Microservices.

Die benutzerdefinierte Multi-Agent-Orchestrierung und die vernetzten A2A-Peers, die Sie hier erstellen, passen zum
**Hosted-Agent-** Pfad in Foundry; Microsoft 365 Copilot **Agents mit benutzerdefinierter Engine** unterstützen ebenfalls
Agent-zu-Agent-Szenarien.
Die Microsoft Copilot-Harness- **(Vorschau)** in Foundry kann integrierte Subagents delegieren, aber
das ist nicht dieselbe Abgrenzung wie bei unabhängig bereitgestellten, vernetzten A2A-Peers.
Foundrys [verwaltetes A2A-Tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ist eine separate Möglichkeit, **Remote-Agents** aufzurufen: `a2a` für Protokoll 1.0 ist allgemein verfügbar;
`a2a_preview` für Protokoll 0.3 ist weiterhin eine Vorschau. Hier führen Sie den **Server und den Client selbst aus**;
keiner von beiden wird mit dem Beispiel bereitgestellt.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Sie lassen sich kombinieren.** Ein Orchestrator, den Sie mit `HandoffBuilder` erstellen, **kann Remote-A2A-Agents**
> als Teilnehmer haben – Weiterleitung innerhalb des Prozesses an Dienste, die an beliebiger Stelle laufen können.

---

## 2. Die Bausteine von A2A

A2A ist ein **offenes Protokoll** (und nicht auf Microsoft beschränkt), sodass ein A2A-Agent von Microsoft
Agent Framework, LangGraph, benutzerdefiniertem Code oder dem Stack eines anderen Unternehmens verwendet werden kann. Vier Konzepte sind wichtig:

- **Agent Card** – ein kleines JSON-Dokument, veröffentlicht unter
  `/.well-known/agent-card.json`, das den **Namen, die Beschreibung, URL, Version,
  Skills und Funktionen des Agents bekannt macht**. So kann ein Client **ermitteln,** was ein Remote-Agent tun kann.
- **Skills** – die angegebenen Aufgaben, die der Agent erledigen kann (`id`, `name`, `description`, `tags`,
  `examples`). Clients (und Modelle) verwenden diese Angaben, um zu entscheiden, ob sie den Agenten aufrufen.
- **Tasks** – ein Dienst kann eine Nachricht direkt zurückgeben oder eine Anfrage als **Task** (eingereicht →
  in Bearbeitung → abgeschlossen/fehlgeschlagen). Dieser Server verfolgt Tasks im Speicher und veröffentlicht den
  gestreamten Text als **Artefakt**: , also die Ausgabe, die der Client aus dem abgeschlossenen Task liest.
- **Discovery** – ein Client, der nur eine URL erhält, ruft die Agent Card ab und weiß dann, wie er den Agenten aufruft.

---

## 3. Einen Agenten als A2A-Dienst bereitstellen – `a2a_server.py`

Die **Erstellen-/Bereitstellen-** Seite verpackt den Coding-Assistenten mit `A2AExecutor`. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` werden zwei Dinge erledigt. Zunächst
deklariert `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: Der Client
erfährt sowohl, wohin er eine Nachricht senden muss, als auch, wie er sie codiert. Zweitens bindet der Server zwei Routen ein:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Beachten Sie, dass der Agentencode **unverändert** — `A2AExecutor` bleibt – der Adapter bindet Ihren vorhandenen Agenten in das Protokoll ein.
Das Beispiel `FoundryTextExecutor` bewahrt ein Detail des Responses-Streams: Der abschließende
Text-Snapshot **ersetzt** die gestreamten Fragmente, statt die Antwort ein zweites Mal anzuhängen.
Durch die Agent Card ist der Agent **auffindbar** für jeden A2A-Client.

---

## 4. Einen Remote-Agenten verwenden – `a2a_client.py`

Die **Verwenden-** Seite verbindet sich mit einem Remote-Agenten **über eine URL,**, ruft dessen Agent Card ab und verwendet ihn
genau wie einen lokalen Agenten. Siehe [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Hier `url` ist die Basis-URL des vertrauenswürdigen Servers. Wenn Sie nur `url` übergeben, `A2AAgent` würde
eine minimale Card erstellt, anstatt die veröffentlichte abzurufen.

Das ist der ganze Sinn von A2A: Aus Sicht des Aufrufers verhält sich ein Remote-Agent wie jeder andere
`agent_framework` Agent, sodass Sie ihn in einen Workflow einfügen oder an ihn übergeben können – obwohl er
in einem anderen Prozess und auf einem anderen Computer läuft und einem anderen Team gehört.

### Von Anfang bis Ende ausführen

Führen Sie diese Befehle im **Stammverzeichnis des Repositorys**, mit der Kursumgebung in beiden Terminals aus.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Die Antwort des Coding-Assistenten wird über das A2A-Protokoll eintreffen. Öffnen Sie
`http://localhost:9000/.well-known/agent-card.json` in einem Browser, um die veröffentlichte Agent Card anzuzeigen.
Falls Port 9000 belegt ist, ändern Sie sowohl `A2A_PORT` als auch `A2A_SERVER_URL` in `.env`. Lassen Sie `A2A_HOST`
an die Loopback-Schnittstelle gebunden: Die Demo hat **keine Authentifizierung**. Beenden Sie den Server mit Ctrl+C.

**Ohne Azure:** führen Sie `python -m unittest discover -s tests -p test_toolbox_a2a.py`aus. Der A2A-
Test startet einen Server an einem verfügbaren Loopback-Port, ermittelt die Agent Card und sendet eine echte
JSON-RPC-Anfrage über `A2AAgent`. Nur der modellgestützte Agent wird durch einen deterministischen Agenten ersetzt.

---

## 5. Unternehmensanforderungen

Wenn Agents zu vernetzten Diensten werden, gelten dieselben Anforderungen wie für jedes verteilte System –
und zusätzlich einige KI-spezifische Aspekte:

- **Identität und Authentifizierung.** Die Agent Card enthält `security_schemes` und `security_requirements`
  **beschreiben die Authentifizierung,**, setzen sie aber nicht durch. Erzwingen Sie vor der Bereitstellung die Authentifizierung und
  autorisieren Sie den Task und die Kontext-IDs jedes Aufrufers. Clients können Anmeldeinformationen mit einem
  `auth_interceptor`mitsenden; verwenden Sie HTTPS und vertrauenswürdige Agent-URLs für vernetzte Peers.
- **Governance.** Kombinieren Sie A2A mit [der Toolbox aus Lektion 6](../lesson-6-toolbox/README.md): Ein Remote-
  Agent kann als **A2A-Tool** in einer verwalteten Toolbox veröffentlicht werden, sodass RBAC, das Einfügen von Anmeldeinformationen
  und Leitplankenrichtlinien zentral angewendet werden.
- **Beobachtbarkeit.** Eine Anfrage überschreitet jetzt Prozessgrenzen. Leiten Sie daher Traces über den Aufruf hinweg weiter.
  Aktivieren Sie [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) für **sowohl** den
  Orchestrator als auch jeden Remote-Agenten, damit Sie einen durchgängigen Trace erhalten.
- **Versionsverwaltung.** Die Agent Card enthält eine `version`. Behandeln Sie sie wie eine API: Ergänzende Änderungen sind sicher;
  bei Änderungen, die den Vertrag eines Skills brechen, ist eine neue Version und ein Migrationszeitraum für die Nutzer erforderlich.
- **Zuverlässigkeit.** Remote-Agents können unabhängig voneinander ausfallen. Legen Sie Timeouts fest (`A2AAgent(timeout=...)`) und
  behandeln Sie Teilausfälle. `InMemoryTaskStore` verliert Tasks bei einem Neustart; Produktionsreplikate benötigen
  einen gemeinsam genutzten, dauerhaften Speicher mit Besitzprüfungen.
- **Kosten.** Ein Remote-Agent kann null, einen oder mehrere Modellaufrufe ausführen. Durch Auffächerung kann sich der Token-
  verbrauch vervielfachen; bevorzugen Sie die Weiterleitung an **einen** geeigneten Agenten statt der Übertragung an viele.

Informationen zu Agents, die später nach einem Zeitplan oder Ereignis statt sofort beim Aufruf eines Peers ausgeführt werden sollen, finden Sie in
[Lektion 10: Routinen](../lesson-10-routines/README.md) (Vorschau).

---

## Praktische Übungen

1. **Einen zweiten Dienst hinzufügen.** Kopieren Sie `a2a_server.py` um den **employee-search-** Agenten auf Port
   9001 mit einer eigenen Agent Card und Skills bereitzustellen. Führen Sie beide aus und lassen Sie einen Client jeden aufrufen.
2. **Remote-Peers orchestrieren.** Erstellen Sie einen kleinen `HandoffBuilder` (oder einfachen Router,) dessen Teilnehmer
   zwei `A2AAgent`enthalten, die auf Ihre beiden Dienste verweisen. Leiten Sie eine Anfrage an den passenden Dienst weiter.
3. **Absichern.** Fügen Sie dem Client ein `auth_interceptor` hinzu und verlangen Sie serverseitig ein Bearer-Token.
   Was passiert, wenn das Token fehlt? Wo würden Sie das Token in der Produktion speichern?
4. **Übergabe oder A2A.** Schreiben Sie zwei kurze Absätze: Wann würden Sie die prozessinterne
   Übergabe aus Lektion 2 beibehalten und wann ist die zusätzliche Komplexität von A2A gerechtfertigt? Nennen Sie jeweils ein konkretes Beispiel.

---

## Ressourcen

- [A2A-Agents selbst hosten – Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Workflowfunktionen und Multi-Agent-Orchestrierung – Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-Protokollspezifikation](https://a2a-protocol.org/)
- [A2A-Python-SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Von Foundry Agent Service aus eine Verbindung zu einem A2A-Endpunkt herstellen](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Die Microsoft Copilot-Harness mit Prompt-Agents verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung der Microsoft Copilot-Harness und Resilienz gehosteter Agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents mit Microsoft Copilot-Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative Agents und Agents mit benutzerdefinierter Engine für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration von Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Mit Microsoft Agent Framework eine Verbindung zu Remote-A2A-Agents herstellen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Zurück:** [Lektion 6 – Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->