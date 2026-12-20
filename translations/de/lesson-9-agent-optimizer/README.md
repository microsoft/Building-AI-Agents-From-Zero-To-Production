# Lektion 9: Deinen Agenten mit Agent Optimizer optimieren (Vorschau)

In [Lektion 3](../lesson-3-agent-evals/README.md) hast du einen Agenten evaluiert. Jetzt lässt du Microsoft
Foundry **ihn für dich verbessern**. Der **Agent Optimizer** führt deinen Agenten mit einem kleinen Testsatz aus,
bewertet die Antworten, schlägt bessere Konfigurationen vor, bewertet auch diese und sagt dir, welche die beste ist.
Du überprüfst den besten Vorschlag, wendest ihn an und stellst ihn erneut bereit.

> **Vorschau.** Agent Optimizer und der `azd ai agent optimize` Befehl befinden sich in der **Vorschau**
> (Microsoft Learn zuletzt geprüft am 10. Dezember 2026). Das bedeutet für dich: Befehle, Flags und Ausgaben können sich
> zwischen Releases ändern. Es gelten die
> [ergänzenden Nutzungsbedingungen für Microsoft Azure-Vorschauen](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , und dein Abonnement muss möglicherweise dafür freigeschaltet sein (Learn führt einen HTTP 400 bei
> `optimize` als „Abonnement nicht auf der Zulassungsliste“ auf). Fixiere deine Toolversionen und lies
> `azd ai agent optimize --help` erneut, bevor du dich auf ein Flag verlässt. Bei jedem Durchlauf **werden deine Modelle und dein
> Agent**, aufgerufen, wodurch Kosten entstehen.

> **Was in diesem Repository validiert wird.** Am 10. Dezember 2026 live ausgeführt mit `azd` 1.40.2 und
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direkte Flags, `gpt-5.1` für beide
> Modelle, 2 Kandidaten), `status`, `status --candidate`, `list`, `download`, `apply`, ein
> erneutes Bereitstellen sowie Aufrufen des besten Vorschlags und die Bereinigungsbefehle (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Nicht live verifiziert:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, und `cancel` bei einem laufenden Auftrag
> (liefert cancel bei einem abgeschlossenen Auftrag einen Fehler). Offline-Tests prüfen die Befehle, Flags und Beispieldateien.

## Lernziele

Am Ende dieser Lektion kannst du:

- erklären, was der Agent Optimizer ändert (Anweisungen, Toolbeschreibungen, Modell) und was er
  niemals ändert (deinen Code, die Toollogik, Parametertypen).
- einen gehosteten Agenten **für den Optimizer vorbereiten** mit `load_config()` und einem `.agent_configs/baseline/` Ordner.
- einen kleinen Evaluierungsdatensatz mit aufgabenbezogenen Kriterien schreiben und den Ablauf ausführen: Baseline, Datensatz,
  Evaluator, Ziel, Kandidaten, Status, Anwenden oder Bereitstellen, Herunterladen, Abbrechen und Auflisten.
- die Ergebnistabelle lesen und entscheiden, ob eine Bewertungsverbesserung real ist.
- zwischen **Optimieren**, **die Anweisungen selbst bearbeiten** und **einer Evaluierung aus Lektion 3**.

---

## Voraussetzungen

1. [Lektion 3](../lesson-3-agent-evals/README.md) (Evaluierungen) und
   [Lektion 4](../lesson-4-agentdeployment/README.md) (du hast einen gehosteten Agenten aus dem Quellcode bereitgestellt).
2. Ein Microsoft Foundry-Projekt in einer Region, in der
   [gehostete Agenten verfügbar sind](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Die Optimierung gehosteter Agenten ist überall dort verfügbar, wo gehostete Agenten verfügbar sind, außer in „Norway East“.
3. Rollen: **Foundry User** im Projekt (zum Bereitstellen, Aufrufen und Ausführen von Optimierungen). Zum Erstellen eines
   Projekts oder einer Modelld bereitstellung ist eine höhere Rolle erforderlich: (Owner oder Contributor plus eine Rolle für Rollenzuweisungen).
4. Eine **`gpt-5.1` Bereitstellung** im Projekt. Diese Lektion verwendet sie für den Agenten, das *Evaluierungsmodell*
   (bewertet Antworten) und das *Optimierungsmodell* (erstellt Kandidaten). Verwende `gpt-5.1` für alle drei dasselbe Modell.
   Prüfe den [Zeitplan für die Einstellung von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   , bevor du mit einem Modell planst.
5. Tools: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** und die
   **`azure.ai.agents` 1.3.1** Erweiterung (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Kosten.** Bei einem Durchlauf mit 8 Aufgaben, 1 Evaluator und 2 Kandidaten wird der Agent mit
   (1 Baseline + 2 Kandidaten) x 8 Zeilen evaluiert, und der Judge bewertet jede Antwort. Die Kostenschätzungsformel von Learn
   findest du unter [Kosten und Tokenverbrauch von Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Weder die Schätzung noch der Portalwert ist eine Ausgabenobergrenze. Lösche alles, was du erstellst (siehe
   [Bereinigen](#clean-up)).

> **Sicherheit geht vor.** Während eines Durchlaufs **ruft der Optimizer die Tools deines Agenten tatsächlich auf**, und zwar mit den
> Berechtigungen des Agenten. Optimiere niemals einen Agenten, dessen Tools in einem
> echten System etwas schreiben, senden oder löschen. Die Tools in dieser Lektion lesen nur fiktive In-Memory-Daten.

---

## 1. Was der Optimizer tut (und was nicht)

Du gibst dem Optimizer eine **Baseline** (die Konfiguration, die dein Agent heute lädt), einen **Datensatz**
(mit Aufgaben und Prüfungen), **Evaluatoren** (zur Bewertung) und ein **Ziel**. Anschließend durchläuft er diese Schritte:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Er ändert | Er ändert nicht |
| --- | --- |
| **Anweisungen** (`instructions.md`) | deinen Python-Code, das Framework oder den Hosting-Adapter |
| **Toolbeschreibungen** und Parameterbeschreibungen (`tools.json`) | Toollogik, Parametertypen, Standardwerte und Pflichtfelder |
| **Skills** (einen `skills/` Ordner; nur für gehostete Agenten, in dieser Lektion nicht verwendet) | deine Daten, Wissensquellen oder Infrastruktur |
| **Modell** (nur, wenn du ihm weitere Bereitstellungen zur Suche überlässt `--target-model`) | den Datensatz und die Evaluatoren |

Dein Agent lädt `load_config()` beim Start. Wenn kein Durchlauf aktiv ist, wird die Baseline zurückgegeben; während eines
Durchlaufs verweist der Dienst denselben *Code* auf einen Kandidaten, sodass du zum Ausprobieren keinen Code bearbeiten musst.

### Welcher Agententyp?

Laut Learn-Übersicht werden **Prompt-Agenten** im Foundry-Portal optimiert (– über die **Registerkarte „Optimize“**
– und) gehostete Agenten **über die Azure Developer CLI. In dieser Lektion wird die CLI verwendet, daher ist das Ziel** ein kleiner
gehosteter Agent **. Für Prompt-Agenten ist keine Codeänderung nötig, und das Portal zeigt vor dem Absenden eine Kostenschätzung an**. . Das ist ein guter Grund, später bei einem Prompt-Agenten das Portal auszuprobieren
Schnellstart: Einen Prompt-Agenten optimieren
([Optimieren, manuell bearbeiten oder evaluieren?](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Situation

| Verwenden | Du weißt noch nicht, ob der Agent gut ist |
| --- | --- |
| Zuerst eine | Evaluierung aus [Lektion 3](../lesson-3-agent-evals/README.md) . Ohne eine vertrauenswürdige Baseline zu optimieren, ist Geldverschwendung. |
| Ein eindeutiger Fehler (falscher Tonfall, eine fehlende Regel) | Bearbeite die Anweisungen selbst. Das geht schneller und kostet nichts. |
| Viele kleinere Schwächen bei verschiedenen Aufgaben oder du möchtest mehrere Überarbeitungen und Modelle fair ausprobieren | Den Optimizer: Er testet jeden Kandidaten mit demselben Datensatz. |
| Die Schwäche liegt im Toolcode, in den Daten oder im Abruf | Korrigiere den Code oder die Daten. Der Optimizer ändert nur, was das Modell liest. |
| Der Agent erzielt bereits fast die höchstmögliche Bewertung | Es gibt nichts zu gewinnen: Laut Learn sind Verbesserungen unter 0,03 „Rauschen“. |

---

## 2. Das Beispiel: ein absichtlich schwacher Onboarding-Agent

`onboarding-agent/` ist ein kleiner gehosteter Agent für ein fiktives Unternehmen (Contoso). Er verfügt über drei
schreibgeschützte Tools (Kollegen suchen, einen Lernpfad suchen, eine Checkliste abrufen). Seine Baseline ist absichtlich schwach,
damit der Optimizer etwas verbessern kann:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` bildet die gesamte Integration:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Da in den Baseline-Anweisungen „zehn Wörter oder weniger“ steht, kann der Agent keine Checkliste auflisten und
keinen funktionierenden Code zurückgeben. Daher ist die Vollständigkeit gemäß den Kriterien für jede Aufgabe `ground_truth` niedrig. Diese Lücke schließt der Optimizer.

### Der Datensatz

Ein Datensatz ist eine **JSONL-Datei**: mit einer Aufgabe pro Zeile, einer eindeutigen `name`, einer `query`und optionalen aufgabenbezogenen
`criteria` (jeweils eine `name` sowie einem konkreten, überprüfbaren `instruction`). Die von dir ausgewählten Evaluatoren werden für jede
Aufgabe ausgeführt; die Kriterien fügen aufgabenspezifische Prüfungen hinzu.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Beschränke dich beim Lernen auf 3 bis 10 Aufgaben. Nimm Grenzfälle auf: (ein unbekanntes Thema, eine nicht unterstützte
Anfrage), denn dort versagen schwache Anweisungen.

---

## 3. Praktische Übung

Führe alles von `lesson-9-agent-optimizer`aus. Verwende einen **neuen, eindeutigen Agentennamen**. Foundry-Agenten
haben innerhalb eines Projekts eindeutige Namen. Bei Wiederverwendung eines Namens wird daher eine neue Version dieses Agenten erstellt.

### Schritt 1. Erstelle das azd-Projekt und stelle die Baseline bereit

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Beobachtung: Die Baseline antwortet knapp, mit höchstens zehn Wörtern.*

> Wenn `init` meldet, dass du nicht angemeldet bist, oder versucht, eine Vorlage von GitHub zu klonen, führe es in
> einem Git-Repository aus (also in deinem Klon dieses Kurses) und versuche es erneut. Mit `--debug` hat es bei uns funktioniert, obwohl der einfache Aufruf fehlschlug.
> In unserer Umgebung war die Anmeldung unzuverlässig; dies ist kein dokumentiertes Verhalten.

### Schritt 2. Führe den Optimizer aus

Bei der einfachsten Variante werden Datensatz und Evaluatoren direkt übergeben. `builtin.task_adherence` bewertet
ob der Agent die Anweisung befolgt hat; `builtin.response_completeness` vergleicht jede Antwort mit den Kriterien der
Zeile `ground_truth`, wodurch eine zu knappe Baseline sichtbar wird.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flag | Bedeutung |
| --- | --- |
| `--dataset` | Eine lokale JSONL-Datei oder ein registrierter Datensatz als `name:version`. |
| `--evaluator` | Ein integrierter oder benutzerdefinierter Evaluator. Wiederhole das Flag, um weitere hinzuzufügen. |
| `--eval-model` | Das Modell, das **Antworten** bewertet. |
| `--optimize-model` | Das Modell, das **Kandidaten** erstellt (`gpt-5.1` in diesem Kurs). Erforderlich. |
| `--goal` | `improve_quality` (Standardwert) oder `reduce_cost`. |
| `--max-candidates` | Anzahl der zu erstellenden Kandidaten. Learn: 2 dauern etwa 5 bis 10 Minuten; der Standardwert ist 5. |
| `--target-model` | Weitere Bereitstellungen, die als Serving-Modell durchsucht werden sollen. Verwende dies mit `--goal reduce_cost`. Ein Modell, das dem aktuellen Agentenmodell entspricht, wird ausgeschlossen. |
| `--no-wait` | Absenden und die Vorgangs-ID zurückgeben, statt zu warten. |

> `azd` 1.40.2 weist `azure.ai.agents` 1.3.1 **das veraltete Agenten-Flag zurück `eval.yaml`**. Falls deine
> älteren Notizen es erwähnen: Erstelle eine Evaluierung mit `azd ai eval init` (siehe
> [Einen Evaluierungsdatensatz und Evaluatoren erstellen](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> und übergib `--eval <name>`, oder verwende `--config` mit einer Optimierungsanforderungsdatei.

### Schritt 3. Beobachte den Durchlauf

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Ein Durchlauf mit 2 Kandidaten und 8 Aufgaben dauert ungefähr 8 bis 16 Minuten. Ein Kandidat kann den Status `-`
anzeigen, wenn die Suche vor Abschluss der Validierung ins Stocken gerät; der Durchlauf ist dennoch erfolgreich.

### Schritt 4. Überprüfe einen Kandidaten

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Schritt 5. Wende den besten Kandidaten an, überprüfe den Diff und stelle ihn erneut bereit

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` schreibt den Kandidaten nach `.agent_configs/<candidate-id>/` und `azd deploy` stellt ihn bereit.
`azd ai agent optimize deploy --candidate <candidate-id>` erstellt die Version direkt über die
API, ohne deine Dateien anzufassen. Learn empfiehlt `apply` danach `deploy` für alles, was über einen schnellen
Test hinausgeht, denn so ist die Änderung überprüfbar und wird in der Versionsverwaltung erfasst.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Schritt 6. Vergleiche Baseline und optimierte Version

Rufe dieselbe Frage erneut auf und vergleiche sie mit Schritt 1.

### Schritt 7. Verwalte Durchläufe

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` funktioniert nur, solange ein Auftrag in der Warteschlange steht oder gerade ausgeführt wird. `download` ruft eine Datei ab, die ein Kandidat
angibt (zum Beispiel einen Bericht zur Trace-Analyse); die Pfade erhältst du über
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Ergebnisse lesen

Echter Durchlauf aus der Validierung (8 Aufgaben, 2 Evaluatoren, `--max-candidates 2`, etwa 16 Minuten):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

So liest du die Ergebnisse:

- Der Score ist ein zusammengesetzter Wert zwischen 0,0 und 1,0. Learn behandelt Zugewinne unter 0,03 als Rauschen. Dieser Zugewinn
  (+0.28) ist groß, basiert aber auf **8 Aufgaben**, und sollte daher als Signal, nicht als Beweis verstanden werden.
- **Kosten pro Aufgabe** sind wichtig. Der Gewinner kostet pro Aufgabe etwa 2,7-mal so viel wie die Baseline.
- **Prüfe den Diff, bevor du ihn bereitstellst.** Die Anweisungen des Gewinners wuchsen von einer Zeile auf etwa 66
  und enthalten zitierte Namen und Antworten aus dem Datensatz. Das ist **Overfitting auf deinen Testsatz**.
  Teste den angewendeten Agenten erneut mit Aufgaben, die der Optimierer noch nie gesehen hat (einer zurückgehaltenen Datei oder einer Evaluation aus Lektion 3
  Evaluation) bevor du ihn veröffentlichst.
- Wenn jeder Kandidat schlechter abschneidet als die Baseline, stelle ihn nicht bereit. Auch das ist ein gültiges Ergebnis.
- Wenn die Baseline bereits 1,0 erreicht, wird der Auftrag vorzeitig beendet („alle Kandidaten erreichen bereits
  perfekte Ergebnisse“). Zwei Validierungsläufe haben dies gezeigt: Eine Baseline, die den Judge bereits zufriedenstellt,
  lässt dem Optimierer nichts, was er verbessern könnte. Mache den Datensatz daher schwieriger oder verzichte auf die Optimierung.

Praktische Erkenntnisse aus der Validierung:

- `builtin.task_adherence` allein erzielte bei einer knappen Baseline 1,0, weil der Agent seine
  eigene Anweisung befolgte. Durch das Hinzufügen von `builtin.response_completeness` sowie einer `ground_truth` pro Zeile wurde die Schwachstelle
  sichtbar. Wähle Evaluatoren, die genau das messen, was du verbessern möchtest.
- In den heruntergeladenen Ergebnissen pro Aufgabe bezogen sich die Begründungen des Judges nicht auf die Aufgabe
  `criteria`, verlasse dich also nicht allein auf sie; verwende `ground_truth` und Evaluatoren.
- Der Kandidat, der nur Tools enthielt, erzielte in einem Lauf ein schlechteres Ergebnis als die Baseline. Kandidaten können schlechter sein.
- `apply` schreibt `.agent_configs/<candidate>/`, einen `baseline_opt_<job>` Sicherungsordner und legt
  `OPTIMIZATION_CANDIDATE_ID` unter dem Dienst `env` in `azure.yaml`an. Auf diese Weise
  `load_config()` wählt den Kandidaten nach `azd deploy <service-name>`.
- Die CLI schreibt `metadata.yaml` mit dem Schlüssel `tool_file` (Singular).
- `azd ai agent init` hat deinen Projektendpunkt in `azure.yaml`geschrieben; nimm diese Datei aus der Versionskontrolle aus.

---

## Bereinigen

Optimierungsläufe hinterlassen Ressourcen in deinem Projekt. Lösche sie, wenn du fertig bist:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Führe den Befehl im azd-Projektordner aus. `<service-name>` ist der Schlüssel unter `services:` in `azure.yaml`,
und kann sich vom bereitgestellten Agenten unterscheiden `name:`. azd akzeptiert keinen Agentennamen, der nicht zugleich ein Dienstname ist. Behalte
bei, `--force` sobald der Agent aufgerufen wurde: Ohne diesen Wert kann der Dienst mit
HTTP 409 antworten, da Sitzungen die Löschung verhindern.

Es wird nicht nur der Agent erstellt. Jeder Auftrag registriert außerdem eine **Evaluation**
(`agent_optimization_eval_...`), einen `opt-inline-...` **Datensatz**, und einen `eval-data-<timestamp>`
Datensatz für jeden Evaluierungslauf. Bei der Validierung für diese Lektion hinterließen drei Aufträge 3 Evaluationen und
43 Datensätze (40 Evaluierungsläufe). Die Evaluierungsbefehle stammen aus der `azure.ai.evaluations`
Erweiterung und die Datensatzbefehle aus der separaten `azure.ai.dataset` Erweiterung. Beide sind
**Beta**, und das `microsoft.foundry` Paket enthält keines davon. Installiere sie und lösche anschließend die
übrig gebliebenen Ressourcen aus dem azd-Projektordner:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Beim Löschen einer Evaluation werden deren Läufe entfernt, nicht aber die zugehörigen Datensätze. Lösche daher beides. Das `eval-data-`
Präfix wird auch für Datensätze verwendet, die andere `azd ai eval` Workflows hinterlassen, zum Beispiel in
[Lektion 13](../lesson-13-agent-cicd/README.md). Öffne daher einen Datensatz und überprüfe seine Zeilen und den Erstellungszeitpunkt,
bevor du ihn anhand des Präfixes löschst. In Version 1.3.1 gibt es keinen `optimize delete` Befehl, daher bleiben Aufträge im
`optimize list` Verlauf.

---

## Fehlerbehebung

| Symptom | Wahrscheinliche Ursache | Lösung |
| --- | --- | --- |
| `optimize` gibt HTTP 400 zurück | Abonnement für die Vorschau nicht zugelassen | Bitte deinen Microsoft-Ansprechpartner um Zugriff (Learn). |
| `legacy optimization/eval configuration is not supported` | Ein Legacy-Agent `eval.yaml` oder eine `--config` Datei mit einem Schlüssel auf oberster Ebene `agent` Schlüssel | Verwende Flags, `--eval`oder eine aktuelle Optimierungsanforderungsdatei. |
| `a dataset is required` / `at least one evaluator is required` | Fehlt `--dataset` oder `--evaluator` | Übergib beides. |
| `optimization_model ... required` | Kein `--optimize-model` | Übergib ein bereitgestelltes `gpt-5.1` Modell. |
| Beim Start wurde keine Konfiguration gefunden | `.agent_configs/baseline` ist nicht bereitgestellt | Lege den Ordner neben `main.py` ab und nicht in `.agentignore`. |
| Auftrag hängt fest | Dienstproblem | `azd ai agent optimize cancel <operation-id>` und versuche es erneut. |
| HTTP 429 | Gemeinsames Modellkontingent | Warte und versuche es erneut; verwende weniger Zeilen und Kandidaten. |

---

## Quellen

- [Was ist der Agent-Optimierer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Mache deinen Agenten für den Agent-Optimierer bereit](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimiere Agentenanweisungen, Skills, Tools und Modelle](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Erstelle einen Evaluierungsdatensatz und Evaluatoren](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Kosten und Tokenverbrauch des Agent-Optimierers](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Schnellstart: Einen gehosteten Agenten optimieren](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Nächste Schritte

- Zurück zu [Lektion 3: Agentenevaluierungen](../lesson-3-agent-evals/README.md) um bessere Evaluatoren zu erstellen.
- Weiter zu [Lektion 12: Produktionsüberwachung](../lesson-12-production-monitoring/README.md) um den optimierten Agenten in der Produktion zu überwachen.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->