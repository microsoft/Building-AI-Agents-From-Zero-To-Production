# Lektion 6: Microsoft Toolbox — verwaltete Tools für Agents

Von [Lektion 5](../lesson-5-hosted-agents-production/README.md) läuft dein gehosteter Agent in
der Produktion mit dem Speicher- und Governance-Konzept, das deine Organisation benötigt. Sieh dir jedoch den
Agent aus Lektion 4 an: Jedes Tool war **fest codiert** in `main.py` — die Microsoft Learn MCP-URL, den
Vektorspeicher für die Dateisuche usw. Für einen Agent funktioniert das. Es **skaliert** jedoch nicht für eine
Organisation mit Dutzenden von Agents und Teams.

In dieser Lektion wird **Microsoft Toolbox**: vorgestellt – so kannst du in Foundry eine kuratierte Gruppe von
Tools **einmalig**, zentral verwalten **und sie jedem Agent über einen**, einzigen, **verwalteten
Endpunkt bereitstellen**. Der [Toolbox-Dienst ist allgemein verfügbar](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
Einzelne Tools und Clientintegrationen können einen anderen Veröffentlichungsstatus haben.

## Lernziele

Am Ende dieser Lektion kannst du:

- das Problem der Tool-Vielfalt erklären, das Toolbox löst.
- beschreiben, wie Toolbox-Tools erstellt, gefunden, verwendet und verwaltet werden.
- **Erstellen** einer Toolbox-Version mit dem Foundry SDK.
- **Verwenden** einer Toolbox über einen einzigen MCP-Endpunkt mit einem lokalen Microsoft Agent Framework-Agent.
- Nutzen **der Versionierung** zum Bereitstellen von Tooländerungen ohne Änderungen am Agent-Code oder erneute Bereitstellung.
- Anwenden **von Governance**: RBAC, Anmeldedateninjektion und Guardrail- (RAI-) Richtlinien.

---

## Voraussetzungen

1. Abschluss von [Lektion 4](../lesson-4-agentdeployment/README.md) und idealerweise
   [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Ein **Microsoft Foundry-** Projekt mit Berechtigung zum Erstellen und Verwalten von Toolbox-Ressourcen.
3. **Azure CLI** authentifiziert: `az login`. Das Beispiel fordert Token für
   `https://ai.azure.com/.default` an und verwendet dafür deine Entwickleridentität.
4. **Python 3.12+** mit installierten Kursabhängigkeiten (`python -m pip install -r requirements.txt`
   im Stammverzeichnis des Repositorys).
5. Eine Modellbereitstellung (zum Beispiel `gpt-5.1`). Lege im Stammverzeichnis `.env`auf deinen Projektendpunkt und `FOUNDRY_PROJECT_ENDPOINT`
   auf den `FOUNDRY_MODEL` Bereitstellungsnamen **fest.**.

---

## 1. Das Problem: zu viele Tools

Ein einzelner Agent kann von vielen Tools abhängen – REST-APIs, MCP-Servern, Connectors und Flows –, die jeweils
ein eigenes Authentifizierungsmodell und ein verantwortliches Team haben. Bei der Skalierung auf eine Organisation gilt:

- Teams **implementieren dieselben Tools erneut** und unabhängig voneinander.
- **Anmeldedaten werden** über Agents und Repos hinweg dupliziert.
- **Die Governance wird uneinheitlich** – jeder Agent setzt (Richtlinien selbst durch) oder ignoriert sie.
- Es gibt **kaum Transparenz** darüber, welche Tools vorhanden sind oder wer sie verwendet.

Entwickler kommen nicht weiter – nicht, weil die Modelle zu wenig können, sondern weil **die Toolintegration zum
Engpass wird**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Unternehmen verfügen bereits über die Infrastruktur – Gateways, Anmeldedatentresore, Richtlinien und Observability.
Was fehlte, war eine Entwicklererfahrung, die all das in etwas **Wiederverwendbares
und Auffindbares verpackt und standardmäßig verwaltet**. Genau das ist Toolbox.

---

## 2. Was ist eine Toolbox?

Eine **Toolbox** ist eine **verwaltete Foundry-Ressource**. Du definierst einmalig eine kuratierte Gruppe von Tools und verwaltest sie
zentral in Foundry. Anschließend stellst du sie über **einen einzelnen MCP-kompatiblen Endpunkt** bereit, den jeder
Agent verwenden kann. Zur Laufzeit übernimmt die Plattform **das Einfügen von Anmeldedaten, die Tokenaktualisierung und die
Durchsetzung von Unternehmensrichtlinien**.

Da eine Toolbox eine verwaltete Ressource ist, kannst du Tools hinzufügen, entfernen oder neu konfigurieren, **ohne
den Code deines Agents zu ändern** – der Agent stellt immer eine Verbindung mit demselben Endpunkt her.

Die [Toolbox-Übersicht](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beschreibt vier Möglichkeiten, mit Tools zu arbeiten:

| Säule | Ermöglichte Funktion |
|--------|-----------------|
| **Erstellen** | Tools auswählen, ihre Verbindungen konfigurieren und eine Version veröffentlichen. |
| **Finden** | Mit der Toolsuche relevante Tools finden, ohne in jeder Modellanforderung alle Definitionen aufzulisten. |
| **Verwenden** | Einen Agent mit einem einzelnen MCP-kompatiblen Endpunkt verbinden, um Tools zu finden und aufzurufen. |
| **Verwalten** | Zugriff, Richtlinien und Versionspromotion zentral verwalten. |

Die Nutzungsschnittstelle ist **offen**: jede MCP-kompatible Laufzeitumgebung oder jeder Client kann eine Toolbox verwenden –
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio oder
eigener Code.

Toolboxes werden von verschiedenen Agenttypen gemeinsam genutzt und sind nicht auf gehostete Agents beschränkt.
Ein Prompt-Agent, der den Microsoft Copilot-Harness verwendet, **(in der Vorschau)** kann eine Toolbox aufrufen, aber seine eigene
Instanzidentität benötigt die Rolle **Foundry User** für das Projekt, zusätzlich zu deiner Benutzerrolle.
Weise diese Rolle erst zu, nachdem der Agent erstellt wurde; siehe die
[Voraussetzungen für die Harness-Identität](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tooltypen, die eine Toolbox enthalten kann

Websuche · MCP · Azure AI Search · Code Interpreter · Dateisuche · OpenAPI · **Agent-zu-Agent
(A2A)** · Fabric IQ · Toolsuche · Work IQ · Browserautomatisierung · Skillverweise (in der Vorschau), außerdem eine
**Guardrail- (RAI-) Richtlinie,** die auf Toolbox-Ebene angewendet wird.

> **Tipp:** Verwende eindeutige Namen und klare Beschreibungen, damit das Modell ähnliche Tools unterscheiden kann.
> Weitere Informationen findest du im [Toolbox-Leitfaden](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> zu unterstützten Tools, Regionen, Modellen und Clients.

---

## 3. Eine Toolbox erstellen

Verwende mit dem `azure-ai-projects` Paket des Kurses `project.toolboxes.create_version` und einer
Toolklasse speziell für Toolboxes. Das folgende Beispiel veröffentlicht eine Version mit der schreibgeschützten
Microsoft Learn-Dokumentationssuche. **Bei der Ausführung werden Daten in dein Foundry-Projekt geschrieben.**. Wenn du bereits
eine Toolbox hast, überspringe diesen Schritt und verwende ihren Consumer-Endpunkt.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Der öffentliche Learn-MCP-Server benötigt keine nachgelagerten Anmeldedaten. Für einen geschützten Server
konfiguriere eine Foundry- **Verbindung** und verweise darauf mit `project_connection_id`; füge keinen API-
Schlüssel in deinen Agent ein. Du kannst Toolboxes auch über die REST-API verwalten, `azd`oder mit dem Foundry Toolkit.

---

## 4. Eine Toolbox über deinen Agent verwenden

Eine Toolbox stellt einen **MCP-Endpunkt**. bereit. Es gibt zwei Muster:

| Rolle | Endpunkt | Verwendung |
|------|----------|-------------|
| **Toolbox-Consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Agents verbinden. Stellt immer die **Standardversion**. |
| **Toolbox-Entwickler** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Eine bestimmte Version vor ihrer Promotion testen. |

> **Verbinde Agents mit dem *Consumer-* Endpunkt.** Da dort immer die Standardversion bereitgestellt wird, kannst du
> neue Versionen promoten, **ohne den Agent-Code zu ändern oder den Agent erneut bereitzustellen.**.

### Den lokalen Agent verbinden

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) verwendet `FoundryToolbox`, bereitgestellt vom
Vorabversion- `agent-framework-foundry-hosting` Paket. Anders als ein vom Modelldienst aufgerufenes gehostetes MCP-Tool
wird dieser Adapter in deinem Agent-Prozess ausgeführt. Er authentifiziert **sowohl** die Toolsuche als auch Toolaufrufe
und bildet die Genehmigungseinstellungen der einzelnen Toolbox-Tools auf Genehmigungsanforderungen des Agent Framework ab.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Lege diese Variablen in deinem Stammverzeichnis fest `.env`. Verwende den vertrauenswürdigen HTTPS-Endpunkt deiner eigenen Toolbox:
der Adapter sendet ein Foundry-Bearer-Token an diese URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Zuerst überprüfen.** Verwende einen authentifizierten MCP-Client mit dem **versionsspezifischen** Endpunkt und
> `tools/list` um die Toolnamen zu überprüfen. Die Auflistung bestätigt die Auffindbarkeit, nicht den nachgelagerten Zugriff: Teste einen
> schreibgeschützten Toolaufruf, bevor du die Version promotest.

### Das Beispiel zur Verwendung ausführen

Führe Folgendes im Stammverzeichnis des Repositorys aus:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Öffne die lokale DevUI-URL, die für Port **8096**. ausgegeben wird. Falls du dazu aufgefordert wirst, verwende das in
deinem Terminal ausgegebene DevUI-Token; es gilt nur für diese lokale Sitzung. Bitte im obigen Beispiel um „Suche in Microsoft
Learn nach den Voraussetzungen für eine Foundry-Toolbox.“ Überprüfe den Toolnamen und die Argumente, bevor du
die Suche genehmigst. Wenn die Suche oder der Aufruf `401` oder `403`zurückgibt, prüfe, welche Identität
auf die Toolbox zugreift und separat, welche Verbindung auf ihren nachgelagerten Dienst zugreift.

Um die Beispielkonfiguration **ohne Azure**, zu überprüfen, führe `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
aus. Dabei wird ein MCP-Server mit Loopback-Adresse und ein synthetisches Token verwendet, kein Foundry-Projekt.

---

## 5. Versionierung: Tooländerungen sicher bereitstellen

Mit der Toolbox-Versionierung kannst du genau festlegen, wann Änderungen wirksam werden:

1. **Erstelle** eine neue Toolbox-Version mit der aktualisierten Toolgruppe.
2. **Teste** sie über den versionsspezifischen (Entwickler-) Endpunkt.
3. **Promote** sie zu `default_version` , sobald du bereit bist.

Jeder Agent, der auf den **Consumer-** Endpunkt verweist, erhält automatisch die promotete Version – **ohne
Codeänderungen und ohne erneute Bereitstellung**. (Die erste erstellte Version wird automatisch zur Standardversion promotet.)

Dies entspricht bei der Tool-Governance einer Blue-/Green-Bereitstellung: Du überprüfst eine Änderung isoliert
und änderst anschließend für alle Consumer gleichzeitig die Standardversion.

---

## 6. Governance: So verbessert Toolbox die Kontrolle

Toolbox wird **standardmäßig verwaltet**. Folgende Governance-Möglichkeiten solltest du kennen:

- **RBAC.** Weise dem **Foundry User-** Projekt der Toolbox die Rolle für den **Entwickler** zu, der
  Versionen verwaltet, sowie bei OAuth-Abläufen jedem **Endbenutzer,** dessen Identität als Proxy verwendet wird.
  Auch Prompt-Agents benötigen diese Zuweisung für ihre eigene Instanzidentität. Überprüfe bei gehosteten Agents
  die Authentifizierungsanforderungen der aufrufenden Identität und der Verbindung, statt anzunehmen, dass
  deine Entwicklerberechtigungen auch für die Laufzeit gelten.
- **Zentrale Anmeldedaten.** Toolanmeldedaten werden in Foundry- **Verbindungen**, und nicht im Agent-Code
  oder in `.env` Dateien gespeichert. Die Plattform fügt sie ein und aktualisiert Token zur Laufzeit.
- **Guardrails (RAI-Richtlinie).** Füge einer Toolbox-Version über
  `policies.rai_config.rai_policy_name`eine benannte Richtlinie für verantwortungsvolle KI hinzu. Sie wird auf der **Toolbox-Ebene**, unabhängig von jedem
  Inhaltsfilter auf Modellebene ausgeführt und prüft Tool-Ein- und -Ausgaben.
- **MCP-Genehmigung.** `tools/list` meldet die Richtlinie für jedes Tool. Der Toolbox-Endpunkt **blockiert**
  Aufrufe `tools/call` nicht `require_approval="always"`: die **Agent-Laufzeit** muss vor jedem Aufruf pausieren und auf die Entscheidung des Benutzers warten. Überschreibe die Metadatenrichtlinie des Adapters nicht mit einer
  pauschalen Einstellung wie „nie erforderlich“. Siehe
  „Toolgenehmigung erzwingen“ [Private Netzwerke](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Toolbox unterstützt Konfigurationen für virtuelle Netzwerke für Unternehmen, die.** den Datenverkehr innerhalb ihres Netzwerks halten möchten.
  Transparenz
- **Da Tools zentral katalogisiert werden, erhältst du endlich eine Übersicht darüber, was.** vorhanden ist und von wem es verwendet wird.
  Praktische Übungen

---

## Lektion 4 umgestalten

1. **Der Agent aus Lektion 4 enthält das Microsoft Learn MCP-Tool fest codiert. Skizziere, wie du.** dieses Tool in eine
   Toolbox verschieben und `agent-tools` auf den Consumer-Endpunkt der Toolbox `main.py` umstellen würdest. Was ändert sich in
   ? Was ist dort nicht mehr enthalten? `main.py`Ein Versionsupdate planen
2. **Du musst einer aktiven Toolbox, die von fünf Agents verwendet wird, eine Websuche hinzufügen..** Beschreibe die Abfolge Erstellen → Testen → Promoten und erkläre, warum keiner der fünf Agents
   erneut bereitgestellt werden muss.
   Authentifizierungsidentitäten auswählen
3. **Nenne für einen gehosteten Agent, der über eine.** Toolbox ein OAuth-basiertes MCP-Tool aufruft, welche Identitäten die Rolle
   Foundry User **benötigen und warum.** Platzierung von Guardrails
4. **Erkläre den Unterschied zwischen einem Inhaltsfilter auf Modellebene und einem.** Toolbox-Guardrail und nenne ein Szenario, in dem du ausdrücklich das Toolbox-Guardrail benötigst.
   Verwandtes Thema: Skills

---

## Eine Toolbox stellt

Tools **bereit** (– Dinge, die ein Agent aufrufen kann). Ein **Skill** stellt **Anweisungen** (bereit – ein versioniertes Paket mit Wissen, dem ein Agent folgt). [Lektion 14](../lesson-14-memory-and-skills/README.md) (in der Vorschau) vergleicht die beiden und zeigt, wie ein Skill erstellt und versioniert wird.

---

## Ressourcen

- [Eine Toolbox in Foundry erstellen, testen und bereitstellen](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Toolkatalog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-Anbieter für (Tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Übersicht über Guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Erste Schritte mit Foundry in VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Den Microsoft Copilot-Harness mit Prompt-Agents verwenden (in der Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot-Harness und Ausfallsicherheit gehosteter Agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents in Copilot Studio mit Microsoft Copilot-Harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative und benutzerdefinierte Engine-Agents für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Zurück:** [Lektion 5 — Produktive gehostete Agents](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Weiter:** [Lektion 7 — Multi-Agenten und A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->