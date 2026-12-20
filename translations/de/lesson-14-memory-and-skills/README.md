# Lektion 14: Langzeitgedächtnis und wiederverwendbare Skills für Foundry-Agents (Vorschau)

> **Status: Vorschau. Zuletzt geprüft am 10. Dezember 2026.** Memory-Speicher, das Memory-Suchtool, Foundry
> Skills und der Microsoft Copilot-Harness sind Vorschaufunktionen. Namen, Grenzwerte und Regionen können sich
> ändern. Siehe die [Ergänzenden Nutzungsbedingungen für Microsoft Azure-Vorschauen](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Das lernen Sie

- Wie ein **Memory-Speicher** Fakten über einen Benutzer über mehrere Unterhaltungen hinweg speichert und worin er sich von der
  Unterhaltungsspeicherung aus [Lektion 5](../lesson-5-hosted-agents-production/README.md).
- Wie Sie Memory auf einen Benutzer beschränken, es mithilfe des Memory-Suchtools an einen Agent anfügen und die
  Erinnerungen eines Benutzers löschen.
- Wie Sie einen **Skill** (als versioniertes `SKILL.md` Paket)erstellen, Version 2 veröffentlichen und eine angeheftete
  Version an einen Agent anfügen.
- Wie sich Skills von den Tools und MCP-Servern unterscheiden, die Sie in [Lektion 6](../lesson-6-toolbox/README.md).

## Voraussetzungen

| Benötigt | Details |
|------|--------|
| Foundry-Projekt | Microsoft Foundry-Projekt in einer Region, die Memory unterstützt (und den Copilot-Harness für den Schritt zum Anfügen des Skills). Sehen Sie in den Learn-Seiten unter [Quellen](#sources). |
| Rolle | Foundry User für das Projekt |
| Chatmodell | Eine `gpt-5.1` Bereitstellung (`FOUNDRY_MODEL`) |
| Einbettungsmodell | Eine Einbettungsbereitstellung im selben Projekt (`MEMORY_EMBEDDING_MODEL`). Das Beispiel in Learn verwendet `text-embedding-3-small`. Prüfen Sie vor der Auswahl den Zeitplan für die Außerbetriebnahme von Modellen. |
| Tools | Python 3.12+, Azure CLI angemeldet (`az login`), `azd` 1.40.2 oder höher mit der Erweiterung `azure.ai.skills` 1.0.1 |
| Pakete | `pip install -r requirements.txt` (verwendet `azure-ai-projects` 2.11.0) |
| Kosten | Die Einbettungsbereitstellung, Modellaufrufe und Memory-Extraktion werden in Rechnung gestellt. Halten Sie die Kapazität gering und räumen Sie am Ende auf. |

## 1. Konzepte

### Memory im Vergleich zum Unterhaltungsverlauf

| | Unterhaltungsspeicherung (Lektion 5) | Memory-Speicher (diese Lektion, Vorschau) | Verlauf, den Sie selbst speichern |
|---|---|---|---|
| Enthält | Jeden Turn einer Unterhaltung | Verdichtete Fakten über Benutzer, Zusammenfassungen und gelernte Anweisungen | Was auch immer Sie entwerfen |
| Lebensdauer | Eine Unterhaltung | Unterhaltungsübergreifend, anhand eines `scope` | Bis Sie es löschen |
| Extraktion | Keine (Wiedergabe) | Wird von einem Chatmodell für Sie erledigt und anschließend für die Suche eingebettet | Sie schreiben es selbst |
| Benötigt | Eine Unterhaltungs-ID | Chatmodell, Einbettungsmodell, einen Geltungsbereich pro Benutzer | Eine Datenbank und Abrufcode |
| Löschen | Die Unterhaltung löschen | `delete_scope` für einen Benutzer oder den Speicher löschen | Ihr Code |

Verwenden Sie Memory für Fakten, die der Agent *gelernt* hat. Verwenden Sie Foundry IQ oder AI Search für kuratierte
Unternehmenskenntnisse und die Dateisuche für die eigenen Dokumente des Benutzers.

### Skills im Vergleich zu Tools und MCP

| | Tool oder MCP-Server ([Lektion 6](../lesson-6-toolbox/README.md)) | Skill (diese Lektion, Vorschau) |
|---|---|---|
| Was es ist | Ein aufrufbarer Endpunkt, der *etwas* tut | Ein Ordner mit einer `SKILL.md` die dem Modell sagt, *wie* es etwas tun soll |
| Versionierung | Toolbox-Versionen | Unveränderliche Skill-Versionen plus ein verschiebbarer Standard |
| Führt Code aus | Ja, auf dem Server | Nein, es sind Anweisungen (plus optionale Referenzdateien) |

Ein Skill kann an einen Prompt-Agent angeheftet werden, der den Microsoft Copilot-Harness verwendet (Vorschau), an
eine Toolbox angefügt oder in ein Agent-Projekt heruntergeladen werden.

## 2. Memory

### Einbettungsbereitstellung erstellen

Ein Memory-Speicher benötigt eine Einbettungsbereitstellung. Erstellen Sie eine in Ihrem Foundry-Konto (Bereitstellungen befinden sich auf
dem Konto, nicht im Abonnement). Kapazität 1 reicht für diese Lektion aus. Falls `Standard` nicht angeboten wird
in Ihrer Region, verwenden Sie `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Umgebung festlegen

Kopieren `.env.example`, ausfüllen und exportieren. Beispiel für eine Sitzung:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Speicher und Agent erstellen und anschließend die Demo ausführen

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` erstellt den Memory-Speicher (`MemoryStoreDefaultDefinition` mit Ihren Chat- und Einbettungsmodellen,
aktiviertem Benutzerprofil und Chat-Zusammenfassung) und einem Prompt-Agent mit `MemorySearchPreviewTool`. Der
Geltungsbereich des Tools ist `{{$userId}}`, den Foundry aus dem `x-memory-user-id` Header übernimmt, den Sie bei jedem Aufruf senden.

`demo` führt drei Unterhaltungen aus:

1. Alice sagt, dass sie Vegetarierin ist, dunkle Röstungen mag und mit Python arbeitet.
2. Das Skript wartet **einmal** (standardmäßig 70 s) weil die Extraktion asynchron erfolgt und durch
   `update_delay`.
3. Eine brandneue Unterhaltung für Alice fragt, was sie bestellen soll. Der Agent erinnert sich an ihre Fakten.
4. Eine neue Unterhaltung für Bob stellt dieselbe Frage. Der Agent weiß nichts über ihn.

Beobachtete Ausgabe (gekürzt):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Erinnerungen eines Benutzers überprüfen und löschen

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Die fünf Elemente umfassten Profilfakten, eine Chat-Zusammenfassung und zwei *prozedurale* Elemente (gelernte
Anweisungen). Prozedurales Memory ist standardmäßig aktiviert; rechnen Sie also mit mehr als den von Ihnen eingegebenen Fakten.

### Datenschutz und Sicherheit

- Memory-Speicher enthalten personenbezogene Daten. Informieren Sie Benutzer darüber, was gespeichert wird, und ermöglichen Sie ihnen, es zu löschen
  (`delete_scope` pro Benutzer; das Löschen des Speichers kann nicht rückgängig gemacht werden).
- Verwenden Sie `user_profile_details` zum Ausschließen sensibler Daten und `default_ttl_seconds` (beim Erstellen festgelegt)
  für den automatischen Ablauf.
- Memory kann durch Prompt-Injection manipuliert werden. Verwenden Sie Content Safety und testen Sie gezielt auf Angriffe.
- Grenzwerte: 100 Bereiche pro Speicher und 10.000 Erinnerungen pro Bereich. Mit einem VNet nicht unterstützt.

## 3. Skills

Die beiden Skill-Versionen in diesem Ordner sind `skills/dev-onboarding/v1` und `v2`. Version 2 fügt einen
verpflichtenden Schritt zur Sicherheitsschulung hinzu. Jeder Ordner enthält eine `SKILL.md` mit `name` und `description` Front
Matter (beide ohne Anführungszeichen; der Name besteht aus Kleinbuchstaben, Ziffern und Bindestrichen und darf höchstens 64 Zeichen lang sein).

### Mit azd

Die Befehlsgruppe steht im `azd ai skill` (Singular). Die Front Matter `name` muss dem Skill-Namen entsprechen;
verwenden Sie daher eine Kopie des Ordners, deren `name` dem erstellten Skill entspricht.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` ändert nie eine vorhandene Version, sondern erstellt die nächste. `--set-default-version` verschiebt den
Standard für ein Rollback.

### Mit dem SDK

`manage_skill.py` verwendet `project.beta.skills`. Es packt den Ordner in eine ZIP-Datei (mit `SKILL.md` im Archiv
Stammverzeichnis), überprüft den Namen und lädt die Datei hoch.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Beim Hochladen einer Version wurde diese auch zum Standard. Führen Sie daher `default` aus, wenn Sie ein Rollback durchführen möchten.

### An einen Agent anfügen und eine Frage stellen

Zum Anfügen wird eine Region und ein Projekt benötigt, die den Microsoft Copilot-Harness unterstützen (Vorschau). Heften Sie eine
Version an, damit sich der Agent nicht ändert, wenn sich der Standard ändert:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Die Antwort folgte der Checkliste des Skills einschließlich des Sicherheitsschritts aus Version 2. Harness-Agents sind
nur über ihren eigenen Agent-Endpunkt erreichbar und benötigen bei jedem Aufruf eine Unterhaltung; dies
`ask` übernimmt.

## 4. Bereinigen

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Löschen Sie den Skill-Agent mit der Agents-API (`force`), und löschen Sie anschließend die Einbettungsbereitstellung:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Problembehandlung

| Symptom | Lösung |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Verwenden Sie `--sku-name GlobalStandard`. |
| Alices zweite Sitzung ruft keine Erinnerungen ab | Die Extraktion erfolgt asynchron. Warten Sie länger als `MEMORY_UPDATE_DELAY`oder erhöhen Sie `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` schlägt mit einem Authentifizierungsfehler fehl | azd verwaltet eine eigene Anmeldung: Führen Sie `azd auth login`aus. Das SDK-Skript verwendet `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Verwenden Sie `get_openai_client(agent_name=...)` als `manage_skill.py ask` ebenfalls. |
| `conversation parameter is required` | Erstellen Sie zuerst eine Unterhaltung und übergeben Sie deren ID. |
| Skill-Upload abgelehnt | Ohne Anführungszeichen `name` und `description`, der Name entspricht dem Skill-Namen, höchstens 512 Dateien. |

## Was überprüft wurde

**Live (10. Dezember 2026, Wegwerfprojekt, North Central US):** Erstellen der Einbettungsbereitstellung,
des Memory-Speichers und des Agents; Abruf über Unterhaltungen hinweg für einen Benutzer und Isolation für einen anderen;
`search_memories`, `delete_scope`, Löschen von Speicher und Agent; SDK-Skill erstellen, zweite Version, auflisten,
Versionen, Standard wechseln, an einen Copilot-Harness-Agent anfügen, einen `ask`und löschen; Einbettungs
bereitstellung löschen.

**Nicht live überprüft:** die `azd ai skill` Befehle (azd-Authentifizierung schlug in der Test
umgebung fehl, daher wurden sie nur offline anhand der CLI-Hilfe überprüft), `azd ai skill download`, sowie
das Anfügen eines Skills an eine Toolbox.

**Offline:** `tests/test_memory_and_skills.py` überprüft die Skill-Front-Matter und Versionen, die README
Befehle und die Beispielhelfer, ohne Netzwerkzugriff.

## Quellen

- [Memory in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Memory erstellen und verwenden](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skills](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Tools und Skills mit dem Copilot-Harness verwenden](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Zeitplan für die Außerbetriebnahme von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent-Skills-Format](https://agentskills.io)

## Nächste Schritte

Kehren Sie zurück zu [Lektion 5](../lesson-5-hosted-agents-production/README.md) für die Unterhaltungsspeicherung oder
wechseln Sie zu [Lektion 6](../lesson-6-toolbox/README.md) um Tools zu verwalten und Skills an eine Toolbox anzufügen.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->