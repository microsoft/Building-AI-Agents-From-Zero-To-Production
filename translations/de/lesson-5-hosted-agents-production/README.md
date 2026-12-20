# Lektion 5: Gehostete Agents in der Produktion – Speicher, Arbeitsspeicher und Governance

In [Lektion 4](../lesson-4-agentdeployment/README.md) haben Sie den Developer Onboarding
Agent als **von Microsoft Foundry gehosteten Agent** bereitgestellt und ihm ein ChatKit-Frontend vorgeschaltet. Diese
Lektion beantwortete die Frage *"Wie bringe ich einen Agent in den Produktivbetrieb?"*. Diese Lektion beantwortet die Fragen, die sich als Nächstes stellen
in einem Unternehmen: **Wo werden die Daten meines Agents gespeichert? Wer hat die Kontrolle darüber? Wie erfülle ich Anforderungen an Compliance,
Netzwerk und Governance?**

Die wichtigste Erkenntnis dieser Lektion ist der Unterschied zwischen einem **gehosteten Agent** und einem
**Capability Host** – zwei leicht zu verwechselnde Konzepte, die jedoch völlig unterschiedliche
Probleme lösen.

## Lernziele

Am Ende dieser Lektion können Sie:

- erklären, was Ihnen ein **gehosteter Agent** bietet (von Microsoft verwaltete Ausführung) und was er **nicht**.
- entscheiden, wem die Orchestrierung gehört: einem Prompt-Agent, dem Microsoft-Copilot-Harness **((Vorschau))** in
  Foundry oder Ihrem Code für gehostete Agents.
- erklären, was ein **Capability Host** ist und wann genau Sie einen benötigen.
- zwischen einer **einfachen Agent-Einrichtung** (mit von Microsoft verwaltetem Speicher) und einer **Standard-Agent-Einrichtung**
  (mit eigenen Azure-Ressourcen).
- wählen. **verstehen, wie** Unterhaltungsverlauf, Datei-Uploads und Vektorspeicher
  gespeichert und wie sie auf Ihre eigenen Azure Cosmos DB-, Azure Storage- und Azure AI Search-Ressourcen umgeleitet werden.
- Governance-Kontrollen anwenden: Datenhoheit, private Netzwerke und **Genehmigung gehosteter MCP-Tools**.

---

## Voraussetzungen

1. Abgeschlossen [Lektion 4](../lesson-4-agentdeployment/README.md) – Sie haben einen gehosteten Agent bereitgestellt.
2. Ein **Microsoft Foundry** -Projekt und ein Azure-Konto mit Berechtigung zum Erstellen von Ressourcen
   ((Cosmos DB, Storage, Azure AI Search)) sowie zum Zuweisen von Rollen im Abonnement/und in der Ressourcengruppe.
3. **Azure CLI** authentifiziert: `az login` (und `az account set --subscription <id>` falls Sie
   mehr als ein Abonnement).
4. verwenden. Wenn Sie dem optionalen Bereitstellungsverfahren folgen, benötigen Sie **Azure CLI mit Bicep** und Kontingent für
   das gewählte Modell, die SKU und die Region. Für diese Lektion muss kein Python-Paket installiert werden.

> Diese Lektion ist größtenteils konzeptionell und auf die Steuerungsebene ausgerichtet. Sie können sie vollständig lesen, ohne
> etwas bereitzustellen, und die praktischen Übungen später nutzen, wenn Sie bereit sind, eine
> Standard-Einrichtung zu konfigurieren.

---

## 1. Gehostete Agents: Was Foundry für Sie verwaltet

Ein **gehosteter Agent** ist ein Agent, dessen *Ausführungsumgebung* vollständig von Microsoft verwaltet wird
(Foundry Agent Service). Wenn Sie einen gehosteten Agent bereitstellen, (wie in Lektion 4), stellt Foundry Folgendes bereit:

- **Compute** – die Laufzeitumgebung, in der Ihr Agent-Code und Ihre Tools ausgeführt werden.
- **Compute-Größe** – Foundry verwaltet die Sandbox-Zuweisung; die in Lektion 4 angegebene `azure.yaml` fordert
  CPU und Arbeitsspeicher für jede Sandbox an.
- **Identität** – eine verwaltete Identität für den Agent, damit er sich ohne Geheimnisse bei Azure authentifizieren kann.
- **Beobachtbarkeit** – Tracing und Telemetrie (siehe Abschnitt zur Beobachtbarkeit in Lektion 3).
- **Sitzungsverwaltung** – die Plattform verwaltet gehostete Sitzungen. Aufrufende müssen weiterhin
  die Unterhaltung identifizieren, Antworten verketten oder den für den nächsten Zug benötigten Verlauf senden.

> **Wichtiger Hinweis:** Sie müssen **keinen** Capability Host konfigurieren, nur um einen *auszuführen* gehosteten
> Agent. Ein gehosteter Agent funktioniert sofort mit der von Microsoft verwalteten Infrastruktur.

> **Hostingoption ((Vorschau)).** Standardmäßig betreibt Foundry auch die Compute-Ressourcen. Wenn Ihre
> Organisation Agent-Workloads innerhalb ihrer eigenen Kubernetes-Umgebung ausführen muss, kann Foundry
> denselben Container-Agent auf einem **Ihnen gehörenden AKS-Cluster hosten.**. Damit liegt der Clusterbetrieb in Ihrer Verantwortung,
> und es gibt Funktionsunterschiede. Siehe [Lektion 8](../lesson-8-hosted-agents-on-aks/README.md).

### Einen bereitgestellten gehosteten Agent betreiben

Untersuchen Sie im **initialisierten Bereitstellungsverzeichnis** aus Lektion 4 die Version und ihren aufrufbaren
Endpunkt. `show` gibt an, ob die Version aktiv ist; `endpoint show` gibt an, wie Clients sie
erreichen können. Keiner der beiden Befehle sendet eine Modellanforderung.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Verwenden Sie den `agent_session_id` zurückgegebenen Wert von `create` für `SESSION_ID` unten (Bash). Diese Sitzung ist
eine VM-isolierte Sandbox, **kein** Transkript. Normalerweise wird bei Ihrem ersten Aufruf automatisch eine erstellt;
erstellen Sie explizit eine, wenn Sie vor der ersten Anforderung eine Datei bereitstellen müssen.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` gibt laufende Compute-Ressourcen frei und erhält die Dateien einer normalen Sitzung; `delete` entfernt
die Sitzung und ihre Dateien dauerhaft. Keiner der Befehle ersetzt das Löschen einer Responses-Unterhaltung.
Foundry skaliert **pro Sitzung**, und nicht pro Replikat: Die in Lektion 4 angegebene CPU- und RAM-Zuweisung wird
für jede aktive Sandbox abgerechnet, einschließlich Leerlaufzeit bis zur Aussetzung. Prüfen Sie [die regionale Verfügbarkeit gehosteter Agents
und die Preise](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
bevor Sie eine Bereitstellungsregion auswählen. Für diese Übung sind keine Vorschauoptionen erforderlich.
Informationen zum automatischen Aufrufen des Agents nach Zeitplan oder Ereignis finden Sie unter [Lektion 10: Routinen](../lesson-10-routines/README.md) ((Vorschau).).
Informationen zu Pull-Request-Prüfungen, Smoke-Tests sowie stufenweiser Bereitstellung und Höherstufung finden Sie unter
[Lektion 13: CI/und CD für Agents](../lesson-13-agent-cicd/README.md).

---

## 2. Gehosteter Agent, Prompt-Agent oder Copilot-Harness?

In [Lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)haben Sie vor der Auswahl der Bereitstellungsdetails einen Agent-Typ gewählt. Ein
gehosteter Agent **betrifft** den Ort, an dem Ihr Agent ausgeführt wird, *aber*, die Auswahl von Typ und Laufzeit legt außerdem fest,
wem die Orchestrierung gehört. **Das Hosting durch Foundry bedeutet nicht, dass Foundry den Kontrollfluss Ihres Codes festlegt.**. Foundry-Hosting
Ihr Code bedeutet nicht, dass Foundry dessen Kontrollfluss bestimmt.

| Auswahl in Foundry | Wem gehört die Orchestrierung? | Was Sie verwalten | Wählen Sie diese Option, wenn |
|---|---|---|---|
| **Prompt-Agent** | Foundry koordiniert das konfigurierte Modell und die unterstützten Tools | Eine versionierte Definition: Modell, Anweisungen und Tools | Die Konfiguration deckt die Aufgabe ab |
| **Prompt-Agent mit Microsoft-Copilot-Harness ((Vorschau))** | Microsoft betreibt die verwaltete Schleife, Tools, Skills, Sandbox-Arbeitsbereich und integrierte Delegierung an Subagents | Die Prompt-Agent-Definition sowie geprüfte Tools und Skills | Sie mehrstufige Arbeit mit Tools, Skills, Dateien oder Befehlen benötigen, ohne die Laufzeitumgebung zu betreiben |
| **Gehosteter Agent** | Sie besitzen das Framework und den Anwendungs-Kontrollfluss; Foundry verwaltet das Hosting | Code, Container, Abhängigkeiten, Middleware und Wiederherstellungsverhalten | Sie benutzerdefinierten Zustand, Verzweigungen, menschliche Genehmigungen, Übergaben oder Multi-Agent-Orchestrierung benötigen |

Das Harness ist eine **Laufzeitoption für einen Prompt-Agent,**, kein weiterer Agent-Typ. Prompt-Agents
werden mit oder ohne Harness über die Responses API aufgerufen. Wählen Sie einen gehosteten Agent, wenn
Sie das Framework, die Abhängigkeiten oder das Prozessmodell ändern müssen, statt die
verwaltete Schleife zu konfigurieren. Die Ausfallsicherheit für lange Ausführungen bei gehosteten Agents wurde am
**28. Oktober 2026**; allgemein verfügbar. Ihre Anwendung benötigt weiterhin Prüfpunkte und Schutz vor doppelten Aktionen.
Sie wird nicht allein dadurch aktiviert, dass eine Unterhaltung beibehalten wird.

> **Wichtiger Hinweis:** Das Microsoft-Copilot-Harness in Foundry ist eine **(Vorschau)**. Wählen Sie es nur
> bei der Agent-Erstellung aus; ein Wechsel bei einem vorhandenen Agent wird nicht unterstützt. Bring-your-own-model wird
> nicht unterstützt, und Microsoft empfiehlt diese Vorschau-Laufzeit nicht für Produktionsworkloads.

Treffen Sie die Entscheidung über die Daten getrennt davon. **Capability Hosts** legen weiterhin fest, wo die unterstützten Daten des Agent Service
gespeichert werden – unabhängig vom gewählten Agent-Typ; sie bestimmen nicht die Orchestrierungs-Engine.
Der Unterhaltungsarbeitsbereich des Harnesses ersetzt keinen dauerhaften Speicher für Ausgaben, und ein
Capability Host ist kein Schalter, um die Daten sämtlicher Sandbox-Dateien oder externer Tools umzuleiten.
Prüfen Sie die Speicher- und Genehmigungsgrenzen jedes verbundenen Dienstes.

Copilot Studio bietet neben seinem Standard-Harness ebenfalls das Microsoft-Copilot-Harness an.
Die Erstellung in natürlicher Sprache, **(Skills (Vorschau), Hooks, der native Code Interpreter und der Arbeitsspeicher)**, (Vorschau)
**(haben eigene Supportbedingungen und eine nutzungsabhängige Abrechnung über Copilot Credits.)** Das Upgrade in Studio
(Vorschau) **(erstellt aus einem Standard-Agent einen neuen Harness-Agent, statt)** den vorhandenen Agent direkt umzustellen.
Übertragen Sie die Vorschau-Einschränkungen oder Abrechnungsannahmen von Foundry nicht auf eine andere Plattform.
3. Gehostete Agents und Capability Hosts

---

## Gehostete Agents und Capability Hosts lösen unterschiedliche Probleme

**Gehostete Agents.**

**stellen die von Microsoft verwaltete Ausführungsumgebung bereit, einschließlich Compute, Skalierung,** Identität, Beobachtbarkeit und Sitzungsverwaltung. Sie benötigen
keine **Capability Hosts, nur um** einen gehosteten Agent auszuführen.
Capability Hosts

**sind nur erforderlich, wenn der Agent Service** kundeneigene **Ressourcen
statt des von Microsoft verwalteten Speichers verwenden soll. Wenn der standardmäßige** von Microsoft verwaltete Speicher, die Vektorsuche und die Speicherung von Unterhaltungen für Sie ausreichen, ist
keine Capability-Host- **Konfiguration erforderlich.
Wenn Ihre Organisation.**

Datenhoheit, Compliance-Kontrollen oder die Speicherung in eigenen **Azure Cosmos DB-, Azure Storage Account- und Azure AI Search-Ressourcen
verlangt,**, konfigurieren Sie Capability Hosts, damit der Agent Service eine Verbindung zu diesen Ressourcen herstellen kann.
Wählen Sie das Netzwerk unabhängig davon: Private Netzwerke werden sowohl mit der einfachen als auch mit der Standard-Einrichtung unterstützt,
vorbehaltlich der
Netzwerkanforderungen. [Kurz gesagt:](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Ein

> gehosteter Agent **betrifft** den Ort, an dem Ihr Agent ausgeführt wird. *Ein*. Capability Host **betrifft** den Speicherort der Daten Ihres *Agents.
> Aspekt*.

| Gehosteter Agent | Capability Host | Compute |
|---------|--------------|-----------------|
| Skalierung / Identität / ✅ Wird bereitgestellt | Beobachtbarkeit | — |
| Tracing / ✅ Wird bereitgestellt | Verwaltung von Unterhaltungen und Thread-Sitzungen | — |
| ✅ Wird bereitgestellt | Legt den Speicherort fest | Speicherort des Unterhaltungsverlaufs *Standardmäßig von Microsoft verwaltet* |
| Ihre Azure Cosmos DB | Speicherort hochgeladener Dateien | Standardmäßig von Microsoft verwaltet |
| Ihr Azure Storage Account | Speicherort von Vektoreinbettungen | Standardmäßig von Microsoft verwaltet |
| Ihre Azure AI Search | Zum Ausführen eines Agents erforderlich? | Nur bei Auswahl des Typs „gehosteter Agent“ |
| ❌ Nein – optional | Für Datenhoheit erforderlich | Eigener Speicher? |
| ❌ Allein nicht ausreichend / ✅ Ja | 4. Einfache oder Standard-Agent-Einrichtung | Foundry bezeichnet die beiden Datenkonfigurationen als |

---

## einfache

und **Standard-** Agent-Einrichtung. **Wann Sie bei der einfachen Einrichtung bleiben sollten** (kein Capability Host)

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Entwicklung, Prototyping und Tests. (Interne Tools, bei denen der von Microsoft verwaltete Speicher Ihre Richtlinien zur Datenverarbeitung erfüllt.)

- Sie möchten möglichst schnell einen funktionierenden Agent mit minimaler Infrastruktur einrichten.
- Wann Sie eine Standard-Einrichtung benötigen
- (Capability Hosts)

### Datenhoheit (– unterstützte Daten des Agent Service müssen in Ihrer Azure-Abonnementregion verbleiben.)

- **Sicherheitskontrolle** – Sie müssen Ihre eigenen Speicherkonten, Datenbanken und Suchdienste verwenden./Compliance
- **– Sie haben behördliche oder organisatorische Anforderungen an den Speicherort der Daten.** Allein für private Netzwerke ist keine Standard-Einrichtung erforderlich. Sowohl die einfache als auch die Standard-Einrichtung unterstützen
- **eigene virtuelle Netzwerke; bei der Standard-Einrichtung werden zusätzlich unterstützte Agent-Daten in Ihren Ressourcen gespeichert.** Empfehlung von Microsoft

Verwenden Sie
separate

> **Foundry-Konten:** und Projekte für die Standard- bzw. *einfache Einrichtung. Vorhandene Agent-Definitionen, Dateien, Unterhaltungen und Vektorspeicher* werden nicht/migriert,
> wenn Sie den Speicher wechseln. Experimentieren Sie nicht mit Ihrem produktiv genutzten Projekt aus Lektion 4. **5. Funktionsweise von Capability Hosts
> Ein** Capability Host

---

## ist eine Unterressource, die Sie auf

zwei Ebenen **konfigurieren: beim Foundry-** Konto **und beim Foundry-**: Projekt. **Damit wird dem Agent Service mitgeteilt, wo Agent-Daten gespeichert und verarbeitet werden sollen:**
Unterhaltungsverlauf, Datei-Uploads und Vektorspeicher. **Zwei Regeln sind besonders wichtig:**. Konto vor Projekt
Sie können keinen Projekt-Capability-Host erstellen, wenn nicht bereits ein

Capability Host auf Kontoebene vorhanden ist.

1. **Keine Vererbung der Konfiguration.** Der
   Projekt-
2. **Capability Host ist derjenige, den der Agent Service.** tatsächlich liest, um zu ermitteln, welche Speicher-, Unterhaltungs- und **Vektorressourcen verwendet werden sollen. Verbindungen auf Kontoebene** werden
   nicht/automatisch von einem Projekt verwendet – der Projekt-Capability-Host muss/explizit auf sie verweisen.
   Für eine Standard-Einrichtung erforderliche Verbindungen *Capability Hosts verweisen auf* Verbindungen,
   die in Ihrem Foundry-Konto

### bzw. Projekt erstellt wurden und auf

Ihre Azure-Ressourcen verweisen: **Eigenschaft des Capability Hosts** (Speichert/Ihre Azure-Ressource) Agent-Definitionen und Unterhaltungsverlauf
Azure Cosmos DB

| Datei-Uploads | Blob-Speicher | Azure Storage Account |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Vektoreinbettungen für den Abruf | Suche |
| `storageConnections` | Azure AI Search / optional | Ihre eigenen Model-Bereitstellungen |
| `vectorStoreConnections` | Azure OpenAI/Für jede Verbindung müssen | der Dienstendpunkt |
| `aiServicesConnections` *((Endpoint-URL))* | und nicht die | Ressourcen-ID |

sowie die vollständige Azure-Ressourcen-ID `authType`, `category`, `target` (angegeben sein, andernfalls kann der Agent Service **die Ressource zur Laufzeit nicht auflösen.**, Konfigurieren der Capability Hosts
(Steuerungsebene))Verwenden Sie für eine neue Testumgebung die von Microsoft bereitgestellte `metadata.ResourceId` (Bicep-Vorlage für die Standard-Einrichtung.) Sie stellt die Speicherdienste bereit oder verbindet sie, konfiguriert Verbindungen und Rollenzuweisungen
und erstellt die Capability Hosts in der erforderlichen Reihenfolge. Lesen Sie die Parameter der Vorlage,

### bevor Sie (die Bereitstellung starten: Wählen Sie die unterstützte)

Modellversion und Kapazität für Ihre Region aus, statt [ein Standardmodell zu übernehmen, und prüfen Sie die optionalen Telemetrieressourcen. Dabei können Kosten anfallen,](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
auch wenn niemand den Agent aufruft. Verwenden Sie bei Bedarf die
Einrichtung für private Netzwerke **anstelle der Vorlage für öffentliche Netzwerke.**
x `gpt-5.1` x
x
x [x](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
x

Die folgenden **Azure Resource Manager** Anforderungen veranschaulichen nur die beiden Capability-Host-
Ressourcen; sie erstellen **nicht** die zugrunde liegenden Dienste, Berechtigungen oder Verbindungen. Erstellen Sie zunächst
den **Konto-** Capability Host und warten Sie, bis die Bereitstellung erfolgreich abgeschlossen ist:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Erstellen Sie anschließend den **Projekt-** Capability Host, der auf Ihre Verbindungen verweist:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Zu beachtende Einschränkungen:**
> - **Ein Capability Host pro Bereich.** Ein zweiter im selben Bereich führt zu `409 Conflict`.
> - **Keine Aktualisierungen.** Um die Konfiguration zu ändern, müssen Sie den Capability Host **löschen und neu erstellen** .
> - **Das Löschen ist destruktiv.** Beim Löschen eines Capability Hosts verlieren Agents den Zugriff auf die Dateien,
>   Unterhaltungen und Vektorspeicher, auf die er verwiesen hat.

### Funktion überprüfen

Führen Sie nach der Konfiguration eine Testunterhaltung aus und bestätigen Sie Folgendes:

- Unterhaltungen erscheinen in **Ihrer Azure Cosmos DB**.
- Hochgeladene Dateien erscheinen in **Ihrem Azure Storage-Konto**.
- Vektordaten erscheinen in **Ihrem Azure AI Search-Index**.

---

## 6. Arbeitsspeicher- und Kontextverwaltung

„Sitzungsverwaltung“ (eine Hosted-Agent-Funktion) und die Frage, „wo Threads gespeichert werden“, (ein Capability Host
betreffen) sorgen gemeinsam für den **Arbeitsspeicher Ihres Agents**:

- Eine Foundry- **Konversation** enthält geordnete Chat-Elemente. Alternativ kann die Responses API
  Aufrufe über `previous_response_id`verknüpfen, wie in den Smoke-Tests aus Lektion 4. Das ist nicht
  dasselbe wie das Speichern beliebiger Prozesszustände oder das Erinnern an alle früheren Chats.
- Bei einer **einfachen Einrichtung**, ist der Thread- bzw./Unterhaltungszustand im von Microsoft verwalteten Speicher abgelegt.
- Bei einer **Standard-Einrichtung**, wird derselbe Zustand in **Ihrer Azure Cosmos DB** gespeichert, und zwar über
  `threadStorageConnections` — so erhalten Sie einen dauerhaft gespeicherten, abfragbaren Unterhaltungsverlauf, dessen Datenhoheit bei Ihnen liegt.

Der **ChatKit-Thread** aus Lektion 4 ist ein separater Datensatz in der SQLite-Datenbank des Backends. Seine
letzten Elemente werden bei der nächsten Anfrage erneut abgespielt. Ein Capability Host **verschiebt** diese
Datenbank, Traces, MCP-Datenverkehr oder Daten externer Tools nicht nach Cosmos DB. Berücksichtigen Sie diese Kopien
separat, wenn Sie Aufbewahrungs-, Zugriffs- und Löschrichtlinien entwerfen.

**Langzeitspeicher (Vorschau).** Eine Unterhaltung merkt sich einen Chat. Um Fakten über einen Benutzer
über mehrere separate Unterhaltungen hinweg zu speichern, verwenden Sie einen Foundry-Speicher für Erinnerungen, der in
[Lektion 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Checkliste für Governance und Sicherheit

Verwenden Sie diese Checkliste, wenn Sie einen gehosteten Agent vom Prototyp in die Produktion überführen:

- [ ] **Agenttyp und Laufzeitentscheidung dokumentieren;** Bringen Sie keine Vorschau-Laufzeiten wie den
      Microsoft Copilot-Harness **(Vorschau-)** Modus in Foundry in die Produktion.
- [ ] **Einfache oder Standard-Einrichtung festlegen** Entscheidung anhand der Fragen in §4 treffen und dokumentieren.
- [ ] **Datenhoheit:** Konfigurieren Sie bei Bedarf Capability Hosts so, dass der Unterhaltungsverlauf
      (in Cosmos DB,)Dateien in (Storage)und Vektoren in (AI Search) in Ihrem Abonnement und/Ihrer Region bleiben.
- [ ] **Privates Netzwerk:** Wählen Sie eine unterstützte BYO-Konfiguration für virtuelle Netzwerke für die einfache oder
      Standard-Einrichtung, und prüfen Sie ausgehende Abhängigkeiten, statt davon auszugehen, dass der gesamte Tool-Datenverkehr
      innerhalb Ihres Netzwerks bleibt.
- [ ] **RBAC:** Gewähren Sie nur die geringsten erforderlichen Berechtigungen. Zum Erstellen von Capability Hosts ist die Rolle **Contributor** für das
      Foundry-Konto erforderlich; zum Zuweisen des Zugriffs auf Ihre Azure-Ressourcen benötigen Sie **User Access Administrator**
      oder **Owner**.
- [ ] **Governance gehosteter MCP-Tools:** Überprüfen Sie jeden MCP-Server, den Ihr Agent aufrufen kann, und legen Sie einen
      **Genehmigungsmodus fest** (siehe §8). Stellen Sie einem Produktions-Agent niemals ein ungeprüftes externes Tool zur Verfügung.
- [ ] **Beobachtbarkeit:** Bestätigen Sie, dass Tracing/und Telemetrie aktiviert sind ((Lektion 3),) damit Sie Tool-Aufrufe überprüfen können.
- [ ] **Kosten:** BYO-Ressourcen wie (Cosmos DB, AI Search und Storage) werden Ihrem *eigenen* Abonnement in Rechnung gestellt –
      dimensionieren und überwachen Sie sie. Bei der einfachen Einrichtung ist der Speicher im verwalteten Dienst enthalten.

---

## 8. Gehostete MCP-Tools und Genehmigungsworkflows

Der Developer Onboarding Agent aus Lektion 4 verwendet bereits ein **gehostetes MCP-Tool** – den
[Microsoft Learn-MCP-Server](https://learn.microsoft.com/en-us/training/support/mcp) – hinzugefügt mit:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Das **Model Context Protocol ((MCP))** ist ein offener Standard, mit dem ein Agent
externe Tools über eine einheitliche Schnittstelle entdecken und aufrufen kann. **Gehostete MCP-Tools** ermöglichen Foundry, im Namen des
Agents einen MCP-Server aufzurufen. Für die Produktion sind zwei Governance-Mechanismen wichtig:

- **`approval_mode`** – legt fest, ob ein menschlicher/Aufrufer jeden Tool-Aufruf genehmigen muss.
  - `never_require` ist praktisch für einen vertrauenswürdigen, schreibgeschützten Server wie Microsoft Learn.
  - Bei Servern, die **Daten schreiben** oder auf sensible Systeme zugreifen können, sollten Sie eine Genehmigung verlangen, damit ein Aufruf
    vor seiner Ausführung geprüft wird. Dies ist Ihr **Genehmigungsworkflow**.
- **Zulassungsliste für Server** – verbinden Sie nur MCP-Server, die Sie geprüft haben und denen Sie vertrauen. Behandeln Sie eine MCP-
  URL wie jede andere Produktionsabhängigkeit.

> **Übung zum Entwurf:** Ändern Sie die Richtlinie gedanklich zu `always_require`. Wo würden Sie
> den Tool-Namen und die Argumente anzeigen, die prüfende Person authentifizieren und ihre Genehmigung oder Ablehnung
> an den Agent zurücksenden? Der textbasierte ChatKit-Adapter aus Lektion 4 **setzt** diesen Rundlauf nicht um;
> allein durch Ändern des Flags entsteht keine Bestätigungsoberfläche.

---

## Was überprüft wurde

Am 10. Dezember 2026 überprüft mit `azd` 1.40.2 und `azure.ai.agents` 1.3.1 anhand eines eigens dafür erstellten
Microsoft Foundry-Projekts unter Verwendung des Agents aus Lektion 4.

- **Live ausgeführt:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` und `delete --force`.
- **Live über das SDK ausgeführt, nicht über die CLI:** Erstellen, Auflisten und Anzeigen einer Sitzung. Die Anmeldeverzögerung auf dem
  Testcomputer ließ die entsprechenden `azd ai agent sessions create`, `list` und `show` Aufrufe zeitweise fehlschlagen; daher wurden
  die genauen Befehle unter [Einen bereitgestellten gehosteten Agent betreiben](#operate-a-deployed-hosted-agent) für diese drei Unterbefehle nicht
  live überprüft ((sie sind in der CLI-Hilfe vorhanden).).
- **Nicht ausgeführt:** eine Standard-Einrichtung mit Capability Hosts ((Abschnitte 3 bis 5),)eigener Speicherinfrastruktur und der
  Governance-Checkliste. Betrachten Sie diese Abschnitte als Entwurfshilfe und prüfen Sie jeden Befehl anhand der verlinkten
  Learn-Seite, bevor Sie ihn in Ihrer Umgebung ausführen.

---

## Praktische Übungen

1. **Ein Szenario einordnen.** Entscheiden Sie für jedes der folgenden Szenarien, ob es sich um eine *einfache* oder eine *Standard-* Einrichtung handelt, und begründen Sie Ihre Entscheidung:
   (a) eine Hackathon-Demo, (b) ein Assistent für die Anmeldung im Gesundheitswesen, der personenbezogene Daten verarbeitet, (c) ein internes
   FAQ-Bot, (d) ein Agent für eine Bank, der alle Daten innerhalb einer Region halten muss.
2. **Speicherorte zuordnen.** Listen Sie für den Agent aus Lektion 4 auf, welche Eigenschaft des Capability Hosts Folgendes speichern würde:
   seinen (a) Chatverlauf, (b) hochgeladene Mitarbeiterdateien, (c) Vektoreinbettungen.
3. **Einen Genehmigungsworkflow entwerfen.** Fügen Sie dem Agent ein hypothetisches MCP-Tool „Jira-Ticket erstellen“ hinzu.
   Was `approval_mode` würden Sie verwenden und warum?
4. **Kostenabwägung.** Schreiben Sie zwei oder drei Sätze zu den Kostenfolgen eines Wechsels von der einfachen
   zur Standard-Einrichtung bei einem Agent mit hohem Datenverkehr.
5. **Szenario einordnen: Prompt-Agent, Prompt-Agent + Copilot-Harness oder gehosteter Agent.**
   Wählen Sie für (a) ein FAQ mit unterstützten Suchtools, (b) ein Experiment, das nur in der Vorschau verfügbar ist und Dateien
   mit Skills und Shell-Befehlen untersucht, und (c) einen Produktionsworkflow für die Anmeldung mit benutzerdefinierter
   Middleware, Genehmigungen und Übergaben an Spezialisten. Erklären Sie, wer die Orchestrierung verantwortet und warum der
   Microsoft Copilot-Harness **(als Vorschau)** in Foundry keine Option für die Produktion ist.

---

## Ressourcen

- [Bicep-Vorlage und Voraussetzungen für die Standard-Einrichtung](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts – Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standard-Agent-Einrichtung (integrierte Bereitschaft für den Unternehmenseinsatz)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Eigene Ressourcen verwenden](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Agent-Umgebung einrichten (einfache oder Standard-Einrichtung)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Privates Netzwerk für Foundry Agent Service einrichten](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Eine Verbindung zu Ihrem Projekt hinzufügen](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn-MCP-Server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot-Harness mit Prompt-Agents verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot-Harness und Resilienz gehosteter Agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents mit Microsoft Copilot-Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative Agents und Agents mit benutzerdefinierter Engine für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration von Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resilienz für lang laufende gehostete Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Netzwerkoptionen für Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Gehosteter Agent in Ihrem eigenen AKS-Cluster (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) – siehe [Lektion 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Upgrade auf das Microsoft Copilot-Harness in Copilot Studio (Vorschau)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Bereinigung:** Wenn Sie eine dedizierte Laborumgebung bereitgestellt haben, überprüfen Sie deren Ressourcen und entfernen Sie nach Abschluss die
Ressourcengruppe der Laborumgebung. Wenn Sie nur den Agent löschen, werden die Kosten für die zugehörigen BYO-
Such-, Datenbank-, Speicher- oder Überwachungsressourcen nicht gestoppt. Löschen Sie keine gemeinsam genutzten Ressourcen.

**Zurück:** [Lektion 4 – Agent-Bereitstellung](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Weiter:** [Lektion 6 – Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->