# Lektion 5: Gehostete Agents in der Produktion – Speicher, Arbeitsspeicher und Governance

In [Lektion 4](../lesson-4-agentdeployment/README.md) haben Sie den Developer Onboarding
Agent als **Microsoft Foundry Hosted Agent** bereitgestellt und ihm ein ChatKit-Frontend vorgeschaltet. Diese
Lektion beantwortete die Frage *"Wie bringe ich einen Agent in den Betrieb?"*. Diese Lektion beantwortet die anschließenden Fragen
in einem Unternehmen: **Wo werden die Daten meines Agents gespeichert? Wer kontrolliert sie? Wie erfülle ich Compliance-,
Netzwerk- und Governance-Anforderungen?**

Der wichtigste Gedanke dieser Lektion ist der Unterschied zwischen einem **Hosted Agent** und einem
**Capability Host** – zwei leicht zu verwechselnden Konzepten, die jedoch völlig unterschiedliche
Probleme lösen.

## Lernziele

Am Ende dieser Lektion können Sie:

- erläutern, was Ihnen ein **Hosted Agent** bietet (von Microsoft verwaltete Ausführung) und was er **nicht**.
- entscheiden, wem die Orchestrierung gehört: einem Prompt-Agent, dem Microsoft-Copilot-Harness **((Vorschau))** in
  Foundry oder Ihrem Code für gehostete Agents.
- erläutern, was ein **Capability Host** ist und wann genau Sie einen benötigen.
- zwischen **einfacher Agent-Einrichtung** (mit von Microsoft verwaltetem Speicher) und **Standard-Agent-Einrichtung**
  (mit eigenen Azure-Ressourcen).
- entscheiden. **verstehen, wie** Unterhaltungsverlauf, Datei-Uploads und Vektorspeicher
  gespeichert und wie sie an Ihre eigene Azure Cosmos DB, Azure Storage und Azure AI Search umgeleitet werden.
- Governance-Kontrollen anwenden: Datensouveränität, privates Netzwerk und **Genehmigung gehosteter MCP-Tools**.

---

## Voraussetzungen

1. Abgeschlossen [Lektion 4](../lesson-4-agentdeployment/README.md) – Sie haben einen gehosteten Agent bereitgestellt.
2. Ein **Microsoft Foundry** -Projekt und ein Azure-Konto mit Berechtigung zum Erstellen von Ressourcen
   (Cosmos DB, Storage, Azure AI Search) sowie zum Zuweisen von Rollen im Abonnement/und in der Ressourcengruppe.
3. **Azure CLI** authentifiziert: `az login` (und `az account set --subscription <id>` falls Sie
   mehr als ein Abonnement haben).
4. Wenn Sie dem optionalen Bereitstellungsverfahren folgen, benötigen Sie **Azure CLI mit Bicep** sowie Kontingent für
   das gewählte Modell, die SKU und die Region. Für diese Lektion muss kein Python-Paket installiert werden.

> Diese Lektion ist größtenteils konzeptionell und auf die Steuerungsebene ausgerichtet. Sie können sie vollständig lesen, ohne etwas
> bereitzustellen, und anschließend die praktischen Übungen nutzen, wenn Sie bereit sind, eine
> Standardkonfiguration einzurichten.

---

## 1. Gehostete Agents: Was Foundry für Sie verwaltet

Ein **Hosted Agent** ist ein Agent, dessen *Ausführungsumgebung* vollständig von Microsoft verwaltet wird
(Foundry Agent Service). Wenn Sie einen gehosteten Agent bereitstellen, (wie in Lektion 4), stellt Foundry Folgendes bereit:

- **Compute** – die Laufzeitumgebung, in der Ihr Agent-Code und Ihre Tools ausgeführt werden.
- **Compute-Größe** – Foundry verwaltet die Zuweisung der Sandbox; in Lektion 4 werden `azure.yaml` Anforderungen
  an CPU und Arbeitsspeicher für jede Sandbox angegeben.
- **Identität** – eine verwaltete Identität für den Agent, damit er sich ohne Geheimnisse bei Azure authentifiziert.
- **Beobachtbarkeit** – Ablaufverfolgung und Telemetrie (siehe Abschnitt zur Beobachtbarkeit in Lektion 3).
- **Sitzungsverwaltung** – die Plattform verwaltet gehostete Sitzungen. Aufrufende müssen weiterhin
  die Unterhaltung identifizieren, Antworten verketten oder den für den nächsten Schritt benötigten Verlauf senden.

> **Wichtiger Hinweis:** Sie müssen **keinen** Capability Host konfigurieren, nur um einen *auszuführen* Hosted
> Agent. Ein gehosteter Agent funktioniert sofort auf der von Microsoft verwalteten Infrastruktur.

> **Hostingoption ((Vorschau)).** Standardmäßig betreibt Foundry auch die Compute-Ressourcen. Wenn Ihre
> Organisation Agent-Workloads innerhalb ihrer eigenen Kubernetes-Grenze ausführen muss, kann Foundry
> denselben Container-Agent in einem **von Ihnen verwalteten AKS-Cluster hosten.**. Dadurch liegt der Clusterbetrieb in Ihrer Verantwortung,
> und es gibt Unterschiede bei den Funktionen. Siehe [Lektion 8](../lesson-8-hosted-agents-on-aks/README.md).

### Einen bereitgestellten gehosteten Agent betreiben

Wechseln Sie aus dem **initialisierten Bereitstellungsverzeichnis** aus Lektion 4 und überprüfen Sie die Version sowie ihren aufrufbaren
Endpunkt. `show` gibt an, ob die Version aktiv ist; `endpoint show` gibt an, wie Clients sie
erreichen können. Keiner der beiden Befehle sendet eine Modellanforderung.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Verwenden Sie den `agent_session_id` von `create` zurückgegebenen Wert `SESSION_ID` im Folgenden (Bash). Diese Sitzung ist
eine VM-isolierte Sandbox, **kein** Transkript. Normalerweise wird sie beim ersten Aufruf erstellt;
erstellen Sie sie explizit, wenn Sie vor der ersten Anforderung eine Datei bereitstellen müssen.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` gibt ausgeführte Compute-Ressourcen frei und bewahrt die Dateien einer normalen Sitzung auf; `delete` löscht
die Sitzung und ihre Dateien dauerhaft. Keiner der beiden Befehle ersetzt das Löschen einer Responses-Unterhaltung.
Foundry skaliert **pro Sitzung,**, nicht pro Replikat: Die CPU- und RAM-Zuweisung aus Lektion 4 wird
für jede aktive Sandbox abgerechnet, auch während Leerlaufzeiten bis zur Aussetzung. Prüfen Sie die [regionale Verfügbarkeit gehosteter Agents
und die Preise,](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
bevor Sie eine Bereitstellungsregion auswählen. Für diese Übung sind keine Vorschauoptionen erforderlich.
Informationen zum automatischen Aufrufen des Agents nach Zeitplan oder Ereignis finden Sie unter [Lektion 10: Routinen](../lesson-10-routines/README.md) ((Vorschau)).
Informationen zu Gates für Pull-Request-Auswertungen, Smoke-Tests, gestaffelter Bereitstellung und Höherstufung finden Sie unter
[Lektion 13: CI/und CD für Agents](../lesson-13-agent-cicd/README.md).

---

## 2. Gehosteter Agent, Prompt-Agent oder Copilot-Harness?

In [Lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)haben Sie vor der Auswahl der Bereitstellungsdetails einen Agent-Typ ausgewählt. Ein
Hosted Agent **betrifft** den Ort, an dem Ihr Agent ausgeführt wird, *aber*, die Wahl von Typ und Laufzeitumgebung bestimmt auch,
wem die Orchestrierung gehört. **Das Foundry-Hosting bedeutet nicht, dass Foundry den Kontrollfluss Ihres Codes festlegt.**. Foundry-Hosting
bedeutet nicht, dass Foundry den Kontrollfluss Ihres Codes festlegt.

| Auswahl in Foundry | Wem gehört die Orchestrierung? | Was Sie verwalten | Wählen Sie diese Option, wenn |
|---|---|---|---|
| **Prompt-Agent** | Foundry koordiniert das konfigurierte Modell und unterstützte Tools | Eine versionierte Definition: Modell, Anweisungen und Tools | Die Konfiguration deckt die Aufgabe ab |
| **Prompt-Agent mit Microsoft-Copilot-Harness ((Vorschau))** | Microsoft betreibt die verwaltete Schleife, Tools, Skills, Sandbox-Arbeitsbereich und integrierte Delegierung an Subagents | Die Prompt-Agent-Definition sowie geprüfte Tools und Skills | Sie mehrstufige Arbeit mit Tools, Skills, Dateien oder Befehlen benötigen, ohne die Laufzeitumgebung zu betreiben |
| **Hosted Agent** | Sie verantworten Framework und Kontrollfluss der Anwendung; Foundry verwaltet das Hosting | Code, Container, Abhängigkeiten, Middleware und Wiederherstellungsverhalten | Sie benutzerdefinierten Zustand, Verzweigungen, menschliche Genehmigungen, Übergaben oder Orchestrierung mehrerer Agents benötigen |

Das Harness ist eine **Laufzeitoption für einen Prompt-Agent,**, kein weiterer Agent-Typ. Prompt-Agents
werden mit oder ohne Harness über die Responses API aufgerufen. Wählen Sie einen gehosteten Agent, wenn
Sie das Framework, die Abhängigkeiten oder das Prozessmodell ändern müssen, statt die
verwaltete Schleife zu konfigurieren. Die Resilienz bei langer Laufzeit für gehostete Agents wurde am
**28. Oktober 2026**; allgemein verfügbar; Ihre Anwendung benötigt weiterhin Prüfpunkte und Schutz vor doppelten Aktionen.
Sie wird nicht allein dadurch aktiviert, dass eine Unterhaltung beibehalten wird.

> **Wichtiger Hinweis:** Das Microsoft-Copilot-Harness in Foundry ist eine **(Vorschau.)**. Wählen Sie es nur bei der
> Erstellung des Agents aus; ein Wechsel bei einem vorhandenen Agent wird nicht unterstützt. BYOM wird nicht
> unterstützt, und Microsoft empfiehlt diese Vorschau-Laufzeitumgebung nicht für Produktionsworkloads.

Treffen Sie die Entscheidung zum Speicher getrennt davon. **Capability Hosts** bestimmen weiterhin, wo die Daten des unterstützten Agent Service
gespeichert werden – unabhängig vom gewählten Agent-Typ; sie legen nicht die Orchestrierungs-Engine fest.
Der Unterhaltungsarbeitsbereich des Harness ersetzt keinen dauerhaften Ausgabespeicher, und ein
Capability Host ist kein Schalter, um die Daten aller Sandbox-Dateien oder externer Tools umzuleiten.
Prüfen Sie Speicher- und Genehmigungsgrenzen für jeden verbundenen Dienst.

Copilot Studio bietet das Microsoft-Copilot-Harness ebenfalls neben seinem Standard-Harness an.
Die Erstellung per natürlicher Sprache, **((Vorschau),)**, Skills, Hooks, nativer Code-Interpreter und Arbeitsspeicher
**((Vorschau))** unterliegen eigenen Supportbedingungen und einer nutzungsabhängigen Abrechnung mit Copilot Credits.
Das Upgrade in Studio **((Vorschau))** erstellt aus einem Standard-Agent einen neuen Harness-Agent, statt
den vorhandenen Agent direkt umzustellen.
Übertragen Sie die Vorschau-Einschränkungen oder Abrechnungsannahmen von Foundry nicht auf eine andere Plattform.

---

## 3. Gehostete Agents und Capability Hosts

**Gehostete Agents und Capability Hosts lösen unterschiedliche Probleme..**

**Gehostete Agents** stellen die von Microsoft verwaltete Ausführungsumgebung bereit, einschließlich Compute, Skalierung,
Identität, Beobachtbarkeit und Sitzungsverwaltung. Sie benötigen **keine** Capability Hosts, nur um einen
Hosted Agent auszuführen.

**Capability Hosts** sind nur erforderlich, wenn der Agent Service **kundeneigene
Ressourcen** anstelle von durch Microsoft verwaltetem Speicher verwenden soll. Wenn der standardmäßig
von Microsoft verwaltete Speicher, die Vektorsuche und die Speicherung von Unterhaltungen für Sie passend sind, ist **keine Konfiguration eines Capability Hosts
erforderlich..**

Wenn Ihre Organisation **Datensouveränität, Compliance-Kontrollen oder Speicherung in eigenen
Azure Cosmos DB-, Azure Storage-Konto- und Azure AI Search-Ressourcen**, verlangt,
konfigurieren Sie Capability Hosts, um den Agent Service mit diesen Ressourcen zu verbinden.
Wählen Sie das Netzwerk separat aus: Privates Netzwerk wird sowohl bei der einfachen als auch bei der Standardkonfiguration unterstützt,
vorbehaltlich der [Netzwerkanforderungen](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

In einem Satz:

> Ein **Hosted Agent** betrifft den Ort, *an dem Ihr Agent ausgeführt wird.*. Ein **Capability Host** betrifft den Ort, *an dem die Daten Ihres
> Agents gespeichert werden.*.

| Aspekt | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Compute, / Skalierung, / Identität | ✅ Wird bereitgestellt | — |
| Beobachtbarkeit, / Ablaufverfolgung | ✅ Wird bereitgestellt | — |
| Verwaltung von Unterhaltungen und Sitzungsthreads | ✅ Wird bereitgestellt | Leitet um, *wo es gespeichert wird* |
| Speicherort des Unterhaltungsverlaufs | Standardmäßig von Microsoft verwaltet | Ihre Azure Cosmos DB |
| Speicherort hochgeladener Dateien | Standardmäßig von Microsoft verwaltet | Ihr Azure Storage-Konto |
| Speicherort von Vektoreinbettungen | Standardmäßig von Microsoft verwaltet | Ihre Azure AI Search |
| Erforderlich, um einen Agent auszuführen? | Nur, wenn Sie den Typ „Hosted Agent“ wählen | ❌ Nein – optional |
| Erforderlich für Datensouveränität / Eigener Speicher? | ❌ Allein nicht ausreichend | ✅ Ja |

---

## 4. Einfache und Standard-Agent-Einrichtung

Foundry bezeichnet die beiden Datenkonfigurationen als **einfache** und **Standard-** Agent-Einrichtung.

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

### Wann die einfache Einrichtung ausreicht (kein Capability Host)

- Entwicklung, Prototyping und Tests.
- Interne Tools, bei denen der von Microsoft verwaltete Speicher Ihren Richtlinien zur Datenverarbeitung entspricht.
- Sie möchten auf dem schnellsten Weg mit möglichst wenig Infrastruktur einen funktionierenden Agent bereitstellen.

### Wann Sie die Standard-Einrichtung benötigen (Capability Hosts)

- **Datensouveränität** – die Daten des unterstützten Agent Service müssen in Ihrer Azure-Abonnement-/region verbleiben.
- **Sicherheitskontrolle** – Sie müssen Ihre eigenen Speicherkonten, Datenbanken und Suchdienste verwenden.
- **Compliance** – Sie müssen regulatorische oder organisatorische Anforderungen an den Speicherort der Daten erfüllen.

Privates Netzwerk allein erfordert keine Standard-Einrichtung. Sowohl die einfache als auch die Standard-Einrichtung unterstützen
eigene virtuelle Netzwerke; bei der Standard-Einrichtung werden außerdem die unterstützten Agent-Daten in Ihren Ressourcen gespeichert.

> **Empfehlung von Microsoft:** Verwenden Sie *separate* Foundry-Konten und/-Projekte für die Standard- bzw.
> einfache Einrichtung. Vorhandene Agent-Definitionen, Dateien, Unterhaltungen und Vektorspeicher **werden
> nicht** migriert, wenn Sie den Speicher wechseln. Experimentieren Sie nicht mit Ihrem funktionierenden Projekt aus Lektion 4.

---

## 5. Funktionsweise von Capability Hosts

Ein **Capability Host** ist eine Unterressource, die Sie auf **zwei Ebenen**: konfigurieren: im Foundry- **Konto**
und im Foundry- **Projekt.**. Er teilt dem Agent Service mit, wo Agent-Daten gespeichert und verarbeitet werden sollen:
Unterhaltungsverlauf, Datei-Uploads und Vektorspeicher.

Zwei Regeln sind besonders wichtig:

1. **Konto vor Projekt.** Sie können keinen Capability Host auf Projektebene erstellen, wenn nicht bereits ein
   Capability Host auf Kontoebene vorhanden ist.
2. **Keine Vererbung der Konfiguration.** Der **Capability Host auf** Projektebene ist derjenige, den der Agent Service
   tatsächlich auswertet, um zu entscheiden, welche Speicher-,/Unterhaltungs- und/Vektorressourcen verwendet werden sollen. Verbindungen auf Kontoebene
   werden *nicht* automatisch von einem Projekt verwendet – der Capability Host des Projekts muss
   explizit auf sie verweisen.

### Erforderliche Verbindungen für eine Standard-Einrichtung

Capability Hosts verweisen auf **Verbindungen,** (die in Ihrem Foundry-Konto/oder -Projekt erstellt wurden) und auf
Ihre Azure-Ressourcen verweisen:

| Eigenschaft des Capability Hosts | Speichert | Ihre Azure-Ressource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agent-Definitionen und Unterhaltungsverlauf | Azure Cosmos DB |
| `storageConnections` | Datei-Uploads / Blob-Speicher | Azure Storage-Konto |
| `vectorStoreConnections` | Vektoreinbettungen für den Abruf/Suchindex | Azure AI Search |
| `aiServicesConnections` *(optional)* | Ihre eigenen Modelld bereitstellungen | Azure OpenAI |

Für jede Verbindung müssen `authType`, `category`, `target` (der Dienst **die Endpunkt-URL**, und nicht die
Ressourcen-ID)sowie `metadata.ResourceId` (die vollständige Azure-Ressourcen-ID) angegeben sein, andernfalls kann der Agent Service
die Ressource zur Laufzeit nicht auflösen.

### Konfigurieren der Capability Hosts (über die Steuerungsebene)

Verwenden Sie für eine neue Testumgebung die [Bicep-Vorlage von Microsoft für die Standard-Einrichtung](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Sie stellt Speicherdienste bereit oder verbindet sie, konfiguriert Verbindungen und Rollenzuweisungen
und erstellt die Capability Hosts in der erforderlichen Reihenfolge. Lesen Sie vor der **Bereitstellung**
die Parameter der Vorlage: Wählen Sie die unterstützte `gpt-5.1` Modellversion und Kapazität für Ihre Region aus, statt ein Standardmodell
zu übernehmen, und prüfen Sie die optionalen Telemetrieressourcen. Dabei können Kosten anfallen,
auch wenn niemand den Agent aufruft. Verwenden Sie stattdessen die [Einrichtung für private Netzwerke,](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
wenn die Vorlage für öffentliche Netzwerke nicht den Anforderungen entspricht.

Die folgenden **Azure Resource Manager** Anfragen veranschaulichen lediglich die beiden Capability-Host-
Ressourcen; sie **erstellen** nicht die zugrunde liegenden Dienste, Berechtigungen oder Verbindungen. Erstellen Sie zuerst
den **Account-** Capability-Host und warten Sie, bis die Bereitstellung erfolgreich abgeschlossen ist:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Erstellen Sie anschließend den **Projekt-** Capability-Host, der auf Ihre Verbindungen verweist:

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
> - **Ein Capability-Host pro Geltungsbereich.** Ein zweiter Host im selben Geltungsbereich führt zu `409 Conflict`.
> - **Keine Aktualisierungen.** Um die Konfiguration zu ändern, müssen Sie den Capability-Host **löschen und neu erstellen** .
> - **Das Löschen ist unwiderruflich.** Durch das Löschen eines Capability-Hosts verlieren Agents den Zugriff auf die Dateien,
>   Unterhaltungen und Vektorspeicher, auf die er verwiesen hat.

### Überprüfen, ob alles funktioniert

Führen Sie nach der Konfiguration eine Testunterhaltung aus und bestätigen Sie Folgendes:

- Unterhaltungen werden in **Ihrer Azure Cosmos DB**.
- hochgeladene Dateien werden in **Ihrem Azure Storage-Konto**.
- Vektordaten werden in **Ihrem Azure AI Search-Index**.

---

## 6. Speicher- und Kontextverwaltung

„Sitzungsverwaltung“ (ist eine Hosted-Agent-Funktion) und „wo Threads gespeichert werden“ (ein Capability-Host-
Aspekt) ergeben zusammen den **Speicher**:

- Eine Foundry- **Unterhaltung** enthält geordnete Chat-Elemente. Alternativ kann die Responses API
  Aufrufe über `previous_response_id`verketten, wie in den Smoke-Tests aus Lektion 4. Das ist nicht
  dasselbe wie das Speichern beliebiger Prozesszustände oder das Erinnern an alle früheren Chats.
- Bei der **einfachen Einrichtung**, liegen Thread- und/Unterhaltungszustand im von Microsoft verwalteten Speicher.
- Bei der **Standard-Einrichtung**, wird derselbe Zustand in **Ihrer Azure Cosmos DB** über
  `threadStorageConnections` gespeichert – dadurch erhalten Sie einen dauerhaften, abfragbaren und souveränen Unterhaltungsverlauf.

Der **ChatKit-Thread** aus Lektion 4 ist ein separater Eintrag in der SQLite-Datenbank des Back-Ends. Seine
letzten Elemente werden bei der nächsten Anfrage erneut abgespielt. Ein Capability-Host **verschiebt** diese
Datenbank, Ablaufverfolgungen, MCP-Datenverkehr oder Daten externer Tools nicht in Cosmos DB. Berücksichtigen Sie diese Kopien
bei der Planung von Aufbewahrungs-, Zugriffs- und Löschrichtlinien separat.

**Langzeitspeicher (Vorschau).** Eine Unterhaltung erinnert sich an einen Chat. Um Fakten über einen Benutzer
über mehrere separate Unterhaltungen hinweg zu speichern, verwenden Sie einen Foundry-Speicher, der in
[Lektion 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Checkliste für Governance und Sicherheit

Verwenden Sie diese Checkliste, wenn Sie einen gehosteten Agent vom Prototyp in die Produktion überführen:

- [ ] **Agenttyp und Laufzeit auswählen und dokumentieren;** Bringen Sie keine Vorschau-Laufzeiten wie den
      Microsoft Copilot-Harness **(Vorschau)** in Foundry in die Produktion.
- [ ] **Einfache oder Standard-Einrichtung festlegen** anhand der Fragen in §4 – und die Entscheidung dokumentieren.
- [ ] **Datenhoheit:** Konfigurieren Sie bei Bedarf Capability-Hosts so, dass der Unterhaltungsverlauf
      (in Cosmos DB,)Dateien (in Storage)und Vektoren (in AI Search) in Ihrem Abonnement/und Ihrer Region verbleiben.
- [ ] **Privates Netzwerk:** Wählen Sie eine unterstützte BYO-Konfiguration für virtuelle Netzwerke für die einfache oder
      Standard-Einrichtung und überprüfen Sie ausgehende Abhängigkeiten, statt davon auszugehen, dass der gesamte Datenverkehr der Tools
      innerhalb Ihres Netzwerks bleibt.
- [ ] **RBAC:** Gewähren Sie die geringsten erforderlichen Berechtigungen. Zum Erstellen von Capability-Hosts ist **Contributor** für das
      Foundry-Konto erforderlich; zum Zuweisen des Zugriffs auf Ihre Azure-Ressourcen ist **User Access Administrator**
      oder **Owner**.
- [ ] **Governance gehosteter MCP-Tools:** Überprüfen Sie jeden MCP-Server, den Ihr Agent aufrufen kann, und legen Sie einen
      **Genehmigungsmodus** (siehe §8)fest. Machen Sie niemals ein ungeprüftes externes Tool für einen Produktionsagent verfügbar.
- [ ] **Beobachtbarkeit:** Vergewissern Sie sich, dass Ablaufverfolgung/und Telemetrie aktiviert sind (Lektion 3) damit Sie Toolaufrufe überwachen können.
- [ ] **Kosten:** BYO-Ressourcen (Cosmos DB, AI Search, Storage) werden Ihrem *Abonnement* in Rechnung gestellt –
      dimensionieren und überwachen Sie sie. Bei der einfachen Einrichtung ist der Speicher im verwalteten Dienst enthalten.

---

## 8. Gehostete MCP-Tools und Genehmigungsabläufe

Der Developer Onboarding Agent aus Lektion 4 verwendet bereits ein **gehostetes MCP-Tool** – den
[Microsoft Learn MCP-Server](https://learn.microsoft.com/en-us/training/support/mcp) – hinzugefügt mit:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Das **Model Context Protocol (MCP)** ist ein offener Standard, mit dem ein Agent über eine einheitliche Schnittstelle
externe Tools entdecken und aufrufen kann. **Gehostete MCP-Tools** ermöglichen Foundry, im Auftrag des
Agents einen MCP-Server aufzurufen. Für die Produktion sind zwei Governance-Hebel wichtig:

- **`approval_mode`** – legt fest, ob ein menschlicher/Aufrufer jeden Toolaufruf genehmigen muss.
  - `never_require` ist praktisch für einen vertrauenswürdigen, schreibgeschützten Server wie Microsoft Learn.
  - Bei Servern, die **schreiben** oder auf vertrauliche Systeme zugreifen können, ist eine Genehmigung erforderlich, damit ein Aufruf
    vor der Ausführung überprüft wird. Dies ist Ihr **Genehmigungsablauf**.
- **Server-Zulassungsliste** – verbinden Sie nur MCP-Server, die Sie überprüft haben und denen Sie vertrauen. Behandeln Sie eine MCP-
  URL wie jede andere Produktionsabhängigkeit.

> **Designübung:** Ändern Sie die Richtlinie gedanklich zu `always_require`. Wo würden Sie
> den Toolnamen und die Argumente anzeigen, den Prüfer authentifizieren und dessen Genehmigung oder Ablehnung
> an den Agent zurücksenden? Der textbasierte ChatKit-Adapter aus Lektion 4 **implementiert** diesen Hin- und Rückweg nicht;
> allein durch Ändern des Flags entsteht keine Bestätigungsoberfläche.

---

## Was überprüft wurde

Am 10. Dezember 2026 überprüft mit `azd` 1.40.2 und `azure.ai.agents` 1.3.1 anhand eines eigens dafür erstellten
Microsoft Foundry-Projekts mit dem Agent aus Lektion 4.

- **Live ausgeführt:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` und `delete --force`.
- **Live über das SDK ausgeführt, nicht über die CLI:** beim Erstellen, Auflisten und Anzeigen einer Sitzung. Die Anmeldeverzögerung auf dem
  Testcomputer führte dazu, dass die entsprechenden `azd ai agent sessions create`, `list` und `show` Aufrufe zeitweise fehlschlugen. Daher wurden
  die genauen Befehle unter [Einen bereitgestellten gehosteten Agent betreiben](#operate-a-deployed-hosted-agent) für diese drei Unterbefehle nicht
  live überprüft (sie sind jedoch in der CLI-Hilfe aufgeführt).
- **Nicht ausgeführt:** eine Standard-Einrichtung mit Capability-Hosts ((Abschnitte 3 bis 5)), eigenem Speicher und der
  Governance-Checkliste. Betrachten Sie diese Abschnitte als Designleitfaden und überprüfen Sie jeden Befehl anhand der verlinkten
  Learn-Seite, bevor Sie ihn in Ihrer Umgebung ausführen.

---

## Praktische Übungen

1. **Ein Szenario einordnen.** Entscheiden Sie für jedes der folgenden Szenarien, ob eine *einfache* oder *Standard-* Einrichtung passt, und begründen Sie Ihre Wahl:
   (a) eine Hackathon-Demo, (b) ein Assistent für die Aufnahme im Gesundheitswesen, der personenbezogene Daten verarbeitet, (c) ein interner
   FAQ-Bot, (d) ein Bank-Agent, der alle Daten in der Region halten muss.
2. **Speicherorte zuordnen.** Listen Sie für den Agent aus Lektion 4 auf, welche Eigenschaft des Capability-Hosts Folgendes speichern würde:
   seinen (a) Chatverlauf, (b) hochgeladene Mitarbeiterdateien, (c) Vektoreinbettungen.
3. **Einen Genehmigungsablauf entwerfen.** Fügen Sie dem Agent hypothetisch ein MCP-Tool „Jira-Ticket erstellen“ hinzu.
   Was `approval_mode` würden Sie verwenden und warum?
4. **Kostenabwägung.** Schreiben Sie zwei oder drei Sätze zu den Kostenfolgen eines Wechsels von der einfachen
   zur Standard-Einrichtung für einen stark ausgelasteten Agent.
5. **Szenario einordnen: Prompt-Agent, Prompt-Agent + Copilot-Harness oder gehosteter Agent.**
   Wählen Sie für (a) eine FAQ mit unterstützten Suchtools, (b) ein reines Vorschau-Experiment, das
   Dateien mit Skills und Shell-Befehlen untersucht, und (c) einen produktiven Aufnahme-Workflow mit benutzerdefinierter
   Middleware, Genehmigungen und Übergaben an Spezialisten. Erklären Sie, wem die Orchestrierung gehört und warum das
   Microsoft Copilot-Harness **(Vorschau)** in Foundry keine Option für die Produktion ist.

---

## Ressourcen

- [Bicep-Vorlage und Voraussetzungen für die Standard-Einrichtung](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability-Hosts – Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standard-Agent-Einrichtung (integrierte Einsatzbereitschaft für Unternehmen)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Eigene Ressourcen verwenden](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Agent-Umgebung einrichten (Einfache oder Standard-Einrichtung)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Privates Netzwerk für Foundry Agent Service einrichten](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Eine Verbindung zu Ihrem Projekt hinzufügen](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-Server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Übersicht über Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-Agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot-Harness mit Prompt-Agents verwenden (Vorschau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ankündigung des Microsoft Copilot-Harness und Resilienz gehosteter Agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents mit Microsoft Copilot-Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklarative und benutzerdefinierte Engine-Agents für Microsoft 365 Copilot vergleichen](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration des Microsoft Agent Framework mit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resilienz für lang laufende gehostete Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Netzwerkoptionen für Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Gehosteter Agent in Ihrem eigenen AKS-Cluster (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) – siehe [Lektion 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Auf das Microsoft Copilot-Harness in Copilot Studio umsteigen (Vorschau)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Bereinigung:** Wenn Sie ein dediziertes Lab bereitgestellt haben, überprüfen Sie dessen Ressourcen und entfernen Sie die Lab-
Ressourcengruppe, wenn Sie fertig sind. Wenn Sie nur den Agent löschen, werden die Kosten für die zugehörigen BYO-
Such-, Datenbank-, Speicher- oder Überwachungsressourcen nicht gestoppt. Löschen Sie keine gemeinsam genutzten Ressourcen.

**Zurück:** [Lektion 4 – Agent-Bereitstellung](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Weiter:** [Lektion 6 – Microsoft-Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->