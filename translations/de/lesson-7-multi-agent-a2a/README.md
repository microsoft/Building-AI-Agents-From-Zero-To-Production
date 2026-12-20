# Lektion 7: Multi-Agenten-Orchestrierung und Agent-zu-Agent-Kommunikation (A2A)

Mit [Lektion 6](../lesson-6-toolbox/README.md) kannst du gesteuerte Tools und gehostete Agenten erstellen.
Aber reale Systeme verwenden selten **einen** Agenten. Mit zunehmender Skalierung kombinierst du **viele** Agenten – einige davon
dir gehören, einige anderen Teams und einige ganz anderen Organisationen. In dieser Lektion geht es darum,
wie Agenten **zusammenarbeiten**.

Eine Form des Multi-Agenten-Designs hast du bereits in
[Lektion 2s `agent-orchestration.py`](../lesson-2-agent-development/README.md)kennengelernt: das **Übergabe-**
Muster, bei dem ein Triage-Agent an spezialisierte Agenten weiterleitet **innerhalb eines einzelnen Prozesses**. In dieser Lektion gehen wir
eine Ebene höher – zu **Agent-zu-Agent-Kommunikation (A2A)**, dem offenen Protokoll für Agenten, die als unabhängige
**Netzwerkdienste** laufen und sich über Prozess-, Team- und Organisationsgrenzen hinweg aufrufen.

## Lernziele

Am Ende dieser Lektion kannst du:

- den Unterschied zwischen **Orchestrierung innerhalb eines Prozesses** (Übergabe-/Workflows) und
  **Agent-zu-Agent- (A2A-)** Kommunikation erläutern und die passende Variante auswählen.
- die A2A-Bausteine beschreiben: **Agent Card**, **Skills**, **Tasks**, und **Discovery**.
- **einen Agenten des Microsoft Agent Frameworks** als A2A-Dienst bereitstellen mit `A2AExecutor`.
- **einen Remote-Agenten** als vernetzten Peer nutzen mit `A2AAgent`.
- Unternehmensanforderungen auf A2A anwenden: **Sicherheit, Identität, Governance, Beobachtbarkeit und Kosten**.

---

## Voraussetzungen

1. Abgeschlossen [Lektion 2](../lesson-2-agent-development/README.md) (Agentenentwicklung und -orchestrierung).
2. Für den **Server**, ein **Microsoft Foundry-** Projekt mit einer `gpt-5-codex` Bereitstellung sowie
   **Azure CLI** angemeldet mit `az login`. Der lokale Client benötigt keine Azure-Anmeldeinformationen.
3. **Python 3.12+** mit installierten Kursabhängigkeiten (`python -m pip install -r requirements.txt`
   im Repository-Stammverzeichnis). Der `agent-framework-a2a` **Adapter** ist eine Vorabversion; das Beispiel verwendet
   das A2A-Python-SDK der Version 1.x mit dem `http-server` Extra sowie Uvicorn zum Bereitstellen über HTTP.
4. Lege `FOUNDRY_PROJECT_ENDPOINT` im Stammverzeichnis `.env`fest. Wenn deine Coding-Bereitstellung einen benutzerdefinierten
   Namen hat, lege `FOUNDRY_CODING_MODEL` auf diesen Namen fest; standardmäßig gilt `gpt-5-codex`.

---

## 1. Zwei Möglichkeiten, wie Agenten zusammenarbeiten

Es gibt kein einzelnes „Multi-Agenten“-Muster. Wähle dasjenige, das zu deiner **Abgrenzung**:

| Muster | Wo Agenten laufen | Wie sie verbunden sind | Verwenden, wenn |
|---------|------------------|------------------|----------|
| **Übergabe- / Workflow** (Lektion 2) | Ein Prozess, eine Codebasis | In-Memory-Graph (`HandoffBuilder`, `WorkflowBuilder`) | Du besitzt alle Agenten und stellst sie gemeinsam bereit. |
| **Agent-zu-Agent-Kommunikation (A2A)** (diese Lektion) | Getrennte Dienste, getrennte Lebenszyklen | Offenes **A2A-Protokoll** über HTTP, auffindbar über **Agent Cards** | Die Agenten gehören verschiedenen Teams oder/Organisationen, skalieren unabhängig oder wurden mit unterschiedlichen Frameworks entwickelt. |

Bei der Übergabe geht es um **das Routing innerhalb einer Anwendung**. Bei A2A geht es darum, **Agenten als
unabhängige Dienste** zusammenzusetzen – das Agenten-Pendant zum Wechsel von Funktionsaufrufen zu Microservices.

Die benutzerdefinierte Multi-Agenten-Orchestrierung und die vernetzten A2A-Peers, die du hier erstellst, passen zum
**gehosteten Agenten-** Pfad in Foundry; Microsoft 365 Copilot **unterstützt benutzerdefinierte Engine-Agenten** ebenfalls für
Agent-zu-Agent-Szenarien.
Die Microsoft Copilot-Harness **(Vorschau)** in Foundry kann an integrierte Subagenten delegieren, aber
das ist nicht dieselbe Abgrenzung wie bei unabhängig bereitgestellten, vernetzten A2A-Peers.
Foundrys [verwaltetes A2A-Tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ist eine separate Möglichkeit, **Remote-Agenten aufzurufen:** Remote-Agenten aufzurufen: `a2a` für Protokoll 1.0 ist allgemein verfügbar;
`a2a_preview` für Protokoll 0.3 ist weiterhin eine Vorschau. Hier führst du den **Server und Client selbst aus**;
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

> **Sie lassen sich kombinieren.** Ein Orchestrator, den du mit `HandoffBuilder` erstellst, kann **Remote-A2A-Agenten**
> als Teilnehmer haben – Routing innerhalb des Prozesses zu Diensten, die selbst überall laufen können.

---

## 2. Die A2A-Bausteine

A2A ist ein **offenes Protokoll** (und nicht spezifisch für Microsoft), daher kann ein A2A-Agent von Microsoft
Agent Framework, LangGraph, benutzerdefiniertem Code oder dem Stack eines anderen Unternehmens genutzt werden. Vier Konzepte sind wichtig:

- **Agent Card** – ein kleines JSON-Dokument, veröffentlicht unter
  `/.well-known/agent-card.json`, das den **Namen, die Beschreibung, URL, Version,
  Skills und Fähigkeiten des Agenten bekannt gibt**. So kann ein Client **ermitteln,** was ein Remote-Agent tun kann.
- **Skills** – die deklarierten Aufgaben, die der Agent ausführen kann (`id`, `name`, `description`, `tags`,
  `examples`). Clients (und Modelle) nutzen sie, um zu entscheiden, ob sie den Agenten aufrufen sollen.
- **Tasks** – ein Dienst kann eine Nachricht direkt zurückgeben oder eine Anfrage als **Task** (eingereicht →
  in Bearbeitung → abgeschlossen/fehlgeschlagen). Dieser Server verfolgt Tasks im Arbeitsspeicher und veröffentlicht den
  gestreamten Text als **Artefakt**: , also die Ausgabe, die der Client aus dem abgeschlossenen Task liest.
- **Discovery** – ein Client, dem nur eine URL vorliegt, ruft die Agent Card ab und erfährt, wie der Agent aufgerufen wird.

---

## 3. Einen Agenten als A2A-Dienst bereitstellen — `a2a_server.py`

Die **Erstellen-/Bereitstellen-** Seite kapselt den Coding-Assistenten mit `A2AExecutor`. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` geschieht zweierlei. Erstens
deklariert `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: Der Client
erfährt sowohl, wohin er eine Nachricht senden als auch wie er sie kodieren muss. Zweitens bindet der Server zwei Routen ein:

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

Beachte, dass der Agentencode **unverändert** — `A2AExecutor` deinen vorhandenen Agenten an das Protokoll anpasst.
Das `FoundryTextExecutor` des Beispiels bewahrt ein Detail des Responses-Streams: Der abschließende
Text-Snapshot **ersetzt** die gestreamten Fragmente, statt die Antwort ein zweites Mal anzuhängen.
Die Agent Card macht den Agenten **auffindbar** für jeden A2A-Client.

---

## 4. Einen Remote-Agenten nutzen — `a2a_client.py`

Die **Nutzen-** Seite verbindet sich über eine URL mit einem Remote-Agenten, **über eine URL,**, ruft dessen Agent Card ab und verwendet ihn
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

Hier `url` ist die Basis-URL des vertrauenswürdigen Servers. Nur `url` zu übergeben, `A2AAgent` würde eine
minimale Karte erstellen, statt die veröffentlichte abzurufen.

Das ist der ganze Sinn von A2A: Aus Sicht des Aufrufers verhält sich ein Remote-Agent wie jeder andere
`agent_framework` Agent, sodass du ihn in einen Workflow einfügen oder an ihn übergeben kannst – obwohl er
in einem anderen Prozess, auf einem anderen Computer und im Besitz eines anderen Teams läuft.

### Von Anfang bis Ende ausführen

Führe diese Befehle im **Repository-Stammverzeichnis**, in beiden Terminals mit der Kursumgebung aus.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Die Antwort des Coding-Assistenten wird über das A2A-Protokoll eintreffen. Öffne
`http://localhost:9000/.well-known/agent-card.json` in einem Browser, um die veröffentlichte Agent Card anzuzeigen.
Wenn Port 9000 belegt ist, ändere sowohl `A2A_PORT` als auch `A2A_SERVER_URL` in `.env`. Belasse `A2A_HOST`
auf Loopback: Die Demo hat **keine Authentifizierung**. Beende den Server mit Ctrl+C.

**Ohne Azure:** führe `python -m unittest discover -s tests -p test_toolbox_a2a.py`aus. Der A2A-
Test startet einen Server an einem verfügbaren Loopback-Port, ermittelt die Agent Card und sendet eine echte
JSON-RPC-Anfrage über `A2AAgent`. Nur der modellgestützte Agent wird durch einen deterministischen Agenten ersetzt.

---

## 5. Anforderungen in Unternehmen

Wenn Agenten zu vernetzten Diensten werden, gelten dieselben Anforderungen wie für jedes verteilte System –
und zusätzlich einige KI-spezifische Anforderungen:

- **Identität und Authentifizierung.** Die Agent Card-Felder `security_schemes` und `security_requirements`
  **beschreiben die Authentifizierung,**, erzwingen sie aber nicht. Erzwinge vor der Bereitstellung die Authentifizierung und
  autorisiere die Task- und Kontext-IDs jedes Aufrufers. Clients können Anmeldeinformationen mit einem
  `auth_interceptor`übermitteln; verwende HTTPS und vertrauenswürdige Agent-URLs für vernetzte Peers.
- **Governance.** Kombiniere A2A mit [der Toolbox aus Lektion 6](../lesson-6-toolbox/README.md): Ein Remote-
  Agent kann als **A2A-Tool** in einer gesteuerten Toolbox veröffentlicht werden, sodass RBAC, das Einfügen von Anmeldeinformationen
  und Leitplankenrichtlinien zentral angewendet werden.
- **Beobachtbarkeit.** Eine Anfrage überschreitet jetzt Prozessgrenzen. Daher muss die Ablaufverfolgung über den gesamten Aufruf weitergegeben werden.
  Aktiviere [Foundry Observability / und OpenTelemetry](../lesson-3-agent-evals/README.md) für **sowohl** den
  Orchestrator als auch jeden Remote-Agenten, damit du eine durchgängige Ablaufverfolgung erhältst.
- **Versionierung.** Die Agent Card enthält eine `version`. Behandle sie wie eine API: Ergänzende Änderungen sind sicher;
  Änderungen, die den Vertrag eines Skills verletzen, erfordern eine neue Version und einen Migrationszeitraum für Nutzer.
- **Zuverlässigkeit.** Remote-Agenten können unabhängig voneinander ausfallen. Lege Timeouts fest (`A2AAgent(timeout=...)`) und
  behandle Teilausfälle. `InMemoryTaskStore` verliert Tasks bei einem Neustart; Produktionsreplikate benötigen
  einen gemeinsamen, dauerhaften Speicher mit Besitzprüfungen.
- **Kosten.** Ein Remote-Agent kann null, einen oder mehrere Modellaufrufe ausführen. Die Verteilung auf mehrere Agenten kann die Token-
  Kosten vervielfachen; bevorzuge das Routing an **einen** geeigneten Agenten gegenüber einer Weiterleitung an viele.

Wenn ein Agent später nach einem Zeitplan oder Ereignis ausgeführt werden soll, statt sofort einen Peer aufzurufen, siehe
[Lektion 10: Routinen](../lesson-10-routines/README.md) (Vorschau).

---

## Praktische Übungen

1. **Einen zweiten Dienst hinzufügen.** Kopiere `a2a_server.py` um den **employee-search-** Agenten an Port
   9001 mit eigener Agent Card und eigenen Skills bereitzustellen. Führe beide aus und lasse einen Client jeden aufrufen.
2. **Remote-Peers orchestrieren.** Erstelle einen kleinen `HandoffBuilder` (oder einfachen Router,) dessen Teilnehmer
   zwei `A2AAgent`enthalten, die auf deine beiden Dienste verweisen. Leite eine Abfrage an den passenden Agenten weiter.
3. **Absichern.** Füge ein `auth_interceptor` zum Client hinzu und fordere serverseitig ein Bearer-Token an.
   Was passiert, wenn das Token fehlt? Wo würdest du es in der Produktion speichern?
4. **Übergabe im Vergleich zu A2A.** Schreibe zwei kurze Absätze: Wann würdest du die prozessinterne
   Übergabe aus Lektion 2 beibehalten und wann ist der zusätzliche Aufwand von A2A gerechtfertigt? Nenne jeweils ein konkretes Beispiel.

---

## Ressourcen

- [A2A-Agenten selbst hosten — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Workflow-Funktionen und Multi-Agenten-Orchestrierung — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-Protokollspezifikation](https://a2a-protocol.org/)
- [A2A-Python-SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Von Foundry Agent Service aus eine Verbindung zu einem A2A-Endpunkt herstellen](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agenten in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Die Microsoft Copilot-Harness mit Prompt-Agenten verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung der Microsoft Copilot-Harness und Ausfallsicherheit gehosteter Agenten](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Von der Microsoft Copilot-Harness unterstützte Agenten in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative und benutzerdefinierte Engine-Agenten für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Frameworks mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Mit Microsoft Agent Framework eine Verbindung zu Remote-A2A-Agenten herstellen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Zurück:** [Lektion 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->