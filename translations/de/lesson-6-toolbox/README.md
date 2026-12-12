# Lektion 6: Microsoft Toolbox — Verwaltete Tools für Agenten

Von [Lektion 5](../lesson-5-hosted-agents-production/README.md) läuft Ihr gehosteter Agent in
Produktion mit der Speicher- und Governance-Ausrichtung, die Ihre Organisation benötigt. Sehen Sie sich jedoch den
Agenten aus Lektion 4 an: Jedes Tool war **fest codiert** in `main.py` — die Microsoft Learn MCP-URL, der
Vektorspeicher für die Dateisuche usw. Das funktioniert für einen Agenten. Es **lässt sich** nicht auf eine
Organisation mit Dutzenden von Agenten und Teams skalieren.

In dieser Lektion wird **Microsoft Toolbox**: als Möglichkeit eingeführt, mit der Foundry kuratierte Gruppen von
Tools **einmalig**, zentral verwalten **und sie jedem Agenten über einen**, einzigen, **verwalteten Endpunkt
bereitstellen kann**. Der [Toolbox-Dienst ist allgemein verfügbar](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
Einzelne Tools und Clientintegrationen können einen anderen Veröffentlichungsstatus haben.

## Lernziele

Am Ende dieser Lektion können Sie:

- das Problem der Tool-Überfrachtung erklären, das Toolbox löst.
- beschreiben, wie Toolbox-Tools erstellt, gefunden, genutzt und verwaltet werden.
- **eine** Toolbox-Version mit dem Foundry SDK erstellen.
- **eine** Toolbox über einen MCP-Endpunkt von einem lokalen Microsoft Agent Framework-Agenten aus nutzen.
- mithilfe von **Versionierung** Tooländerungen ohne Änderungen am Agentencode oder erneute Bereitstellungen veröffentlichen.
- die **Governance**: mit RBAC, Anmeldedateninjektion und Guardrail- (RAI-) Richtlinien anwenden.

---

## Voraussetzungen

1. Lektion [4](../lesson-4-agentdeployment/README.md) und idealerweise
   [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Ein **Microsoft Foundry-** Projekt mit Berechtigung zum Erstellen und Verwalten von Toolbox-Ressourcen.
3. **Azure CLI,** authentifiziert: `az login`. Das Beispiel fordert Token für
   `https://ai.azure.com/.default` unter Verwendung Ihrer Entwickleridentität an.
4. **Python 3.12+** mit installierten Kursabhängigkeiten (`python -m pip install -r requirements.txt`
   aus dem Stammverzeichnis des Repositorys).
5. Eine Modelbereitstellung (zum Beispiel `gpt-5.1`). Legen Sie im Stammverzeichnis `.env`auf den Endpunkt Ihres Projekts und `FOUNDRY_PROJECT_ENDPOINT`
   auf den `FOUNDRY_MODEL` Bereitstellungsnamen **fest.**.

---

## 1. Das Problem: Tool-Überfrachtung

Ein einzelner Agent kann von vielen Tools abhängen – REST-APIs, MCP-Servern, Connectors und Flows –, jedes
mit einem eigenen Authentifizierungsmodell und einem zuständigen Team. Bei der Skalierung innerhalb einer Organisation:

- Teams **implementieren dieselben Tools** unabhängig voneinander neu.
- **Anmeldedaten werden** über Agenten und Repositories hinweg dupliziert.
- **Die Governance wird uneinheitlich** – jeder Agent setzt Richtlinien selbst durch (oder ignoriert sie) .
- Es gibt **nur wenig Einblick** darin, welche Tools vorhanden sind oder wer sie nutzt.

Die Arbeit von Entwicklern kommt ins Stocken – nicht, weil die Modelle nicht leistungsfähig genug wären, sondern weil **die Toolintegration zum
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

Unternehmen verfügen bereits über die Infrastruktur – Gateways, Anmeldedatentresore, Richtlinien und Beobachtbarkeit.
Was fehlte, war eine Entwicklererfahrung, die all das zu etwas **Wiederverwendbarem,
Auffindbarem und standardmäßig Verwaltetem bündelt**. Das ist Toolbox.

---

## 2. Was ist eine Toolbox?

Eine **Toolbox** ist eine **verwaltete Foundry-Ressource**. . Sie definieren einmalig eine kuratierte Gruppe von Tools, verwalten
sie zentral in Foundry und stellen sie über **einen einzelnen MCP-kompatiblen Endpunkt bereit,** den jeder
Agent nutzen kann. Zur Laufzeit übernimmt die Plattform **die Injektion von Anmeldedaten, die Tokenaktualisierung und die Durchsetzung von
Unternehmensrichtlinien**.

Da eine Toolbox eine verwaltete Ressource ist, können Sie Tools hinzufügen, entfernen oder neu konfigurieren, **ohne
den Code in Ihrem Agenten zu ändern** – der Agent verbindet sich immer mit demselben Endpunkt.

Die [Toolbox-Übersicht](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beschreibt vier Möglichkeiten, mit Tools zu arbeiten:

| Säule | Was sie ermöglicht |
|--------|-----------------|
| **Erstellen** | Tools auswählen, ihre Verbindungen konfigurieren und eine Version veröffentlichen. |
| **Entdecken** | Mit der Toolsuche relevante Tools finden, ohne in jeder Modellanfrage alle Definitionen aufzulisten. |
| **Nutzen** | Einen Agenten mit einem MCP-kompatiblen Endpunkt verbinden, um Tools zu finden und aufzurufen. |
| **Verwalten** | Zugriff, Richtlinien und Versionspromotion zentral verwalten. |

Die Nutzungsoberfläche ist **offen:**: Jede MCP-kompatible Laufzeitumgebung oder jeder Client kann eine Toolbox verwenden –
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio oder
benutzerdefinierter Code.

Toolboxes können von verschiedenen Agententypen gemeinsam genutzt werden und sind nicht auf gehostete Agenten beschränkt.
Ein Prompt-Agent, der den Microsoft Copilot-Harness verwendet **((Vorschau))** kann eine Toolbox aufrufen, aber seine eigene
Instanzidentität benötigt die Rolle **Foundry User** für das Projekt, zusätzlich zu Ihrer Benutzerrolle.
Weisen Sie diese Rolle erst zu, nachdem der Agent erstellt wurde; siehe
[Voraussetzungen für die Harness-Identität](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tooltypen, die eine Toolbox enthalten kann

Websuche · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-zu-Agent
((A2A))** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skillverweise ((Vorschau)), sowie eine
**Guardrail- (RAI-) Richtlinie,** die auf Toolbox-Ebene angewendet wird.

> **Tipp:** Verwenden Sie eindeutige Namen und klare Beschreibungen, damit das Modell ähnliche Tools unterscheiden kann.
> Sehen Sie im [Toolbox-Leitfaden](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> nach, welche Tools, Regionen, Modelle und Clients unterstützt werden.

---

## 3. Eine Toolbox erstellen

Verwenden Sie mit dem `azure-ai-projects` Paket des Kurses `project.toolboxes.create_version` und eine
Toolklasse speziell für Toolboxes. Das folgende Beispiel veröffentlicht eine Version, die die schreibgeschützte Suche in der
Microsoft Learn-Dokumentation enthält. **Bei der Ausführung wird in Ihr Foundry-Projekt geschrieben.**. Wenn Sie bereits
eine Toolbox haben, überspringen Sie diesen Schritt und verwenden Sie deren Consumer-Endpunkt.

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
konfigurieren Sie eine Foundry- **Verbindung** und verweisen Sie auf deren `project_connection_id`; legen Sie keinen API-
Schlüssel in Ihrem Agenten ab. Sie können Toolboxes auch mit der REST-API verwalten, `azd`oder mit dem Foundry Toolkit.

---

## 4. Eine Toolbox von Ihrem Agenten aus nutzen

Eine Toolbox stellt einen **MCP-Endpunkt bereit**. Es gibt zwei Muster:

| Rolle | Endpunkt | Verwendung |
|------|----------|-------------|
| **Toolbox-Consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Agenten verbinden. Stellt immer die **Standardversion bereit**. |
| **Toolbox-Entwickler** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Eine bestimmte Version testen, bevor sie hochgestuft wird. |

> **Verbinden Sie Agenten mit dem *Consumer-* Endpunkt.** Da immer die Standardversion bereitgestellt wird, können Sie
> neue Versionen hochstufen, **ohne Agentencode zu ändern oder erneut bereitzustellen.**.

### Den lokalen Agenten verbinden

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) verwendet `FoundryToolbox`, bereitgestellt vom
Vorabversion- `agent-framework-foundry-hosting` Paket. Anders als ein vom Modelldienst aufgerufenes gehostetes MCP-Tool
läuft dieser Adapter in Ihrem Agentenprozess. Er authentifiziert sowohl **die** Toolsuche als auch Toolaufrufe
und überträgt die Genehmigungseinstellungen der einzelnen Toolbox-Tools auf Genehmigungsanfragen des Agent Frameworks.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Legen Sie diese Variablen in Ihrem Stammverzeichnis fest `.env`. Verwenden Sie den vertrauenswürdigen HTTPS-Endpunkt Ihrer eigenen Toolbox:
Der Adapter sendet ein Foundry-Bearer-Token an diese URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Zuerst überprüfen.** Verwenden Sie einen authentifizierten MCP-Client mit dem **versionsspezifischen** Endpunkt und
> `tools/list` , um die Toolnamen zu überprüfen. Eine Auflistung bestätigt die Erkennung, nicht den nachgelagerten Zugriff: Testen Sie vor dem Hochstufen der Version einen
> schreibgeschützten Toolaufruf.

### Das Beispiel zur Nutzung ausführen

Führen Sie im Stammverzeichnis des Repositorys Folgendes aus:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Öffnen Sie die lokale DevUI-URL, die für Port **8096**. ausgegeben wird. Wenn Sie dazu aufgefordert werden, verwenden Sie das in
Ihrem Terminal ausgegebene DevUI-Token; es gilt nur für diese lokale Sitzung. Stellen Sie für das obige Beispiel die Frage: „Suchen Sie in Microsoft
Learn nach den Voraussetzungen für eine Foundry-Toolbox.“ Überprüfen Sie den Toolnamen und die Argumente, bevor Sie die Suche
genehmigen. Wenn die Suche oder der Aufruf `401` oder `403`zurückgibt, prüfen Sie, welche Identität
auf die Toolbox zugreift und – davon getrennt – welche Verbindung auf den nachgelagerten Dienst zugreift.

Um die Verdrahtung des Beispiels **ohne Azure**, zu überprüfen, führen Sie `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
aus. Dabei werden ein MCP-Server mit Loopback-Adresse und ein synthetisches Token verwendet, kein Foundry-Projekt.

---

## 5. Versionierung: Tooländerungen sicher veröffentlichen

Mit der Toolbox-Versionierung können Sie genau steuern, wann Änderungen wirksam werden:

1. **Erstellen Sie** eine neue Toolbox-Version mit der aktualisierten Toolgruppe.
2. **Testen Sie** sie mit dem versionsspezifischen (Entwickler-) Endpunkt.
3. **Stufen Sie sie** auf `default_version` hoch, wenn Sie bereit sind.

Jeder Agent, der auf den **Consumer-** Endpunkt verweist, übernimmt die hochgestufte Version automatisch – **ohne
Codeänderungen und ohne erneute Bereitstellung**. (Die erste erstellte Version wird automatisch zur Standardversion hochgestuft.)

Dies entspricht bei der Tool-Governance einer Blue-/Green-Bereitstellung: Sie validieren eine Änderung isoliert
und stellen dann für alle Consumer gleichzeitig die Standardversion um.

---

## 6. Governance: Wie Toolbox die Kontrolle verbessert

Toolbox ist **standardmäßig verwaltet**. Die Governance-Hebel, die Sie kennen sollten:

- **RBAC.** Weisen Sie dem **Foundry User-** Rolle im Projekt der Toolbox den **Entwicklern** zu, die
  Versionen verwalten, und bei OAuth-Flows jedem **Endbenutzer,** dessen Identität weitergegeben wird.
  Prompt-Agenten benötigen die Rollenzuweisung auch für ihre eigene Instanzidentität. Prüfen Sie bei gehosteten Agenten,
  welche Authentifizierungsanforderungen für die aufrufende Identität und die Verbindung gelten, statt davon auszugehen,
  dass Ihre Entwicklerberechtigungen auch zur Laufzeit gelten.
- **Zentralisierte Anmeldedaten.** Tool-Anmeldedaten werden in Foundry- **Verbindungen gespeichert,**, nicht im Agentencode
  oder in `.env` Dateien. Die Plattform fügt sie zur Laufzeit ein und aktualisiert Token.
- **Guardrails (RAI-Richtlinie).** Fügen Sie einer Toolbox-Version über
  `policies.rai_config.rai_policy_name`eine benannte Richtlinie für verantwortungsvolle KI hinzu. Sie wird auf der **Toolbox-Ebene**, unabhängig von jedem
  Filter für Modellinhalte ausgeführt und überprüft die Ein- und Ausgaben der Tools.
- **MCP-Genehmigung.** `tools/list` meldet die Richtlinie für die einzelnen Tools. Der Toolbox-Endpunkt **blockiert**
  Aufrufe `tools/call` nicht `require_approval="always"`: Die **Agentenlaufzeit** muss vor jedem Aufruf pausieren und auf
  die Entscheidung des Benutzers warten. Überschreiben Sie die Metadatenrichtlinie des Adapters nicht mit einer pauschalen Einstellung „Genehmigung nie erforderlich“. Siehe
  „Toolgenehmigung erzwingen“ [„Toolgenehmigung erzwingen“](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privates Netzwerk.** Toolbox unterstützt Konfigurationen für virtuelle Netzwerke für Unternehmen, die
  den Datenverkehr innerhalb ihres Netzwerks halten müssen.
- **Transparenz.** Da Tools zentral katalogisiert sind, erhalten Sie endlich eine Übersicht darüber, was
  vorhanden ist und wer es nutzt.

---

## Praktische Übungen

1. **Lektion 4 überarbeiten.** Der Agent aus Lektion 4 codiert das Microsoft Learn MCP-Tool fest. Skizzieren Sie, wie Sie
   dieses Tool in eine `agent-tools` Toolbox verschieben und `main.py` auf den Toolbox-Consumer-Endpunkt umstellen würden. Was ändert sich in
   ? Was ist dort nicht mehr enthalten? `main.py`?
2. **Eine Versionsanhebung planen.** Sie müssen einer aktiven Toolbox, die von fünf
   Agenten genutzt wird, ein Web Search-Tool hinzufügen. Beschreiben Sie die Schritte Erstellen → Testen → Hochstufen und erklären Sie, warum keiner der fünf Agenten
   erneut bereitgestellt werden muss.
3. **Authentifizierungsidentitäten auswählen.** Nennen Sie für einen gehosteten Agenten, der über eine
   Toolbox ein OAuth-basiertes MCP-Tool aufruft, welche Identitäten die Rolle **Foundry User** benötigen und warum.
4. **Platzierung von Guardrails.** Erklären Sie den Unterschied zwischen einem Filter für Modellinhalte und einem
   Toolbox-Guardrail, und nennen Sie ein Szenario, in dem Sie speziell das Toolbox-Guardrail benötigen.

---

## Verwandtes Thema: Skills

Eine Toolbox stellt **Tools** (bereit – Dinge, die ein Agent aufrufen kann). Ein **Skill** stellt **Anweisungen** (bereit – ein versioniertes Wissenspaket, dem ein Agent folgt). [Lektion 14](../lesson-14-memory-and-skills/README.md) ((Vorschau)) vergleicht die beiden und zeigt, wie ein Skill erstellt und versioniert wird.

---

## Ressourcen

- [Eine Toolbox in Foundry erstellen, testen und bereitstellen](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Toolkatalog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-Anbieter (Tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Übersicht über Guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Erste Schritte mit Foundry in VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agenten in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Den Microsoft Copilot-Harness mit Prompt-Agenten verwenden ((Vorschau))](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot-Harness und Ausfallsicherheit gehosteter Agenten](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenten in Copilot Studio, die auf dem Microsoft Copilot-Harness basieren](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Vergleich deklarativer und benutzerdefinierter Engine-Agents für Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Framework in Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Zurück:** [Lektion 5 – Gehostete Agents in der Produktion](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Weiter:** [Lektion 7 – Multi-Agenten und A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->