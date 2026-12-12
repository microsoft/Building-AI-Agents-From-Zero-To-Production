# Lektion 9: Deinen Agenten mit Agent Optimizer optimieren (Vorschau)

In [Lektion 3](../lesson-3-agent-evals/README.md) hast du einen Agenten ausgewertet. Jetzt lässt du Microsoft
Foundry **ihn für dich verbessern**. Der **Agent Optimizer** führt deinen Agenten mit einer kleinen Testsammlung aus,
bewertet die Antworten, schlägt bessere Konfigurationen vor, bewertet auch diese und teilt dir mit, welche am besten abgeschnitten hat.
Du überprüfst den Gewinner, wendest ihn an und stellst ihn erneut bereit.

> **Vorschau.** Der Agent Optimizer und der `azd ai agent optimize` Befehl befinden sich in der **Vorschau**
> (Microsoft Learn am 10. Dezember 2026 geprüft). Das bedeutet für dich: Befehle, Flags und Ausgaben können sich
> zwischen Versionen ändern. Es gelten die
> [Ergänzenden Nutzungsbedingungen für Microsoft Azure-Vorschauen](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , und dein Abonnement muss möglicherweise dafür freigeschaltet sein (Learn führt für
> `optimize` den Fehler HTTP 400 mit der Meldung „Abonnement nicht auf der Zulassungsliste“ auf). Fixiere deine Toolversionen und lies
> `azd ai agent optimize --help` erneut, bevor du dich auf ein Flag verlässt. Jeder Durchlauf **ruft deine Modelle und deinen
> Agenten**, auf und verursacht daher Kosten.

> **Was in diesem Repository überprüft wurde.** Am 10. Dezember 2026 live ausgeführt mit `azd` 1.40.2 und
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direkte Flags, `gpt-5.1` für beide
> Modelle, 2 Kandidaten), `status`, `status --candidate`, `list`, `download`, `apply`, ein
> erneutes Deployment mit anschließendem Aufruf des Gewinners sowie die Bereinigungsbefehle (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Nicht live überprüft:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, und `cancel` bei einem laufenden Auftrag
> (cancel für einen abgeschlossenen Auftrag gibt einen Fehler zurück). Offline-Tests prüfen die Befehle, Flags und Beispieldateien.

## Lernziele

Am Ende dieser Lektion kannst du:

- erklären, was der Agent Optimizer ändert (Anweisungen, Toolbeschreibungen, Modell) und was er
  niemals ändert (deinen Code, die Toollogik, Parametertypen).
- einen gehosteten Agenten **für den Optimizer vorbereiten** mit `load_config()` und einem `.agent_configs/baseline/` Ordner.
- einen kleinen Evaluierungsdatensatz mit Kriterien auf Aufgabenebene schreiben und den Ablauf ausführen: Baseline, Datensatz,
  Evaluator, Ziel, Kandidaten, Status, Anwenden oder Bereitstellen, Herunterladen, Abbrechen und Auflisten.
- die Ergebnistabelle lesen und entscheiden, ob ein Bewertungszuwachs tatsächlich aussagekräftig ist.
- zwischen **Optimieren**, **selbstständigem Bearbeiten der Anweisungen** und **einer Evaluierung aus Lektion 3**.

---

## Voraussetzungen

1. [Lektion 3](../lesson-3-agent-evals/README.md) (Evaluierungen) und
   [Lektion 4](../lesson-4-agentdeployment/README.md) (du hast einen gehosteten Agenten aus dem Quellcode bereitgestellt).
2. Ein Microsoft Foundry-Projekt in einer Region, in der
   [gehostete Agenten verfügbar sind](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Die Optimierung gehosteter Agenten ist überall verfügbar, wo gehostete Agenten verfügbar sind, außer in Norway East.
3. Rollen: **Foundry User** für das Projekt (zum Bereitstellen, Aufrufen und Ausführen von Optimierungen). Zum Erstellen eines
   Projekts oder einer Modellbereitstellung ist außerdem (Owner oder Contributor plus eine Rolle zur Rollenzuweisung).
4. Eine **`gpt-5.1` Bereitstellung** im Projekt. In dieser Lektion wird sie für den Agenten, das *Evaluierungsmodell*
   (bewertet Antworten) und das *Optimierungsmodell* (erstellt Kandidaten). Verwende `gpt-5.1` für alle drei.
   Prüfe den [Zeitplan für die Einstellung von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   , bevor du deine Planung auf ein Modell stützt.
5. Tools: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** und die
   **`azure.ai.agents` 1.3.1** Erweiterung (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Kosten.** Bei einem Durchlauf mit 8 Aufgaben, 1 Evaluator und 2 Kandidaten wird der Agent mit
   (1 Baseline + 2 Kandidaten) x 8 Zeilen ausgewertet, und der Bewertungsdienst bewertet jede Antwort. Die Schätzformel von Learn
   findest du unter [Kosten und Tokenverbrauch des Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Weder die Schätzung noch der Portalwert begrenzen die Ausgaben. Lösche, was du erstellst (siehe
   [Bereinigen](#clean-up)).

> **Sicherheit geht vor.** Während eines Durchlaufs **ruft der Optimizer die Tools deines Agenten tatsächlich auf**, und zwar mit den
> Berechtigungen des Agenten. Optimiere niemals einen Agenten, dessen Tools in einem
> echten System Daten schreiben, senden oder löschen. Die Tools in dieser Lektion lesen nur fiktive Daten im Arbeitsspeicher.

---

## 1. Was der Optimizer tut (und was nicht)

Du übergibst dem Optimizer eine **Baseline** (die Konfiguration, die dein Agent heute lädt), einen **Datensatz**
(mit Aufgaben und Prüfkriterien), **Evaluatoren** (zur Bewertung) und ein **Ziel**. . Anschließend durchläuft er eine Schleife:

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
| **Anweisungen** (`instructions.md`) | deinen Python-Code, das Framework oder den Hostingadapter |
| **Toolbeschreibungen** und Parameterbeschreibungen (`tools.json`) | Toollogik, Parametertypen, Standardwerte und Pflichtfelder |
| **Skills** (einen `skills/` Ordner; nur für gehostete Agenten, wird in dieser Lektion nicht verwendet) | deine Daten, Wissensquellen oder Infrastruktur |
| **Modell** (nur, wenn du ihm andere Bereitstellungen zur Suche angibst `--target-model`) | den Datensatz und die Evaluatoren |

Dein Agent lädt `load_config()` beim Start. Wenn kein Durchlauf aktiv ist, gibt er die Baseline zurück; während eines
Durchlaufs richtet der Dienst denselben *Code* auf einen Kandidaten aus, sodass du den Code zum Ausprobieren nicht bearbeiten musst.

### Welcher Agententyp?

In der Learn-Übersicht steht, dass **Prompt-Agenten** im Foundry-Portal optimiert werden (über die Registerkarte **Optimize**
und) gehostete Agenten **über die Azure Developer CLI. Diese Lektion verwendet die CLI, daher ist das Ziel** ein kleiner
gehosteter Agent **. Für Prompt-Agenten sind keine Codeänderungen erforderlich, und das Portal zeigt vor dem Absenden eine Kostenschätzung an**. . Das ist ein guter Grund, später das Portal für einen Prompt-Agenten auszuprobieren
Kurzanleitung: Prompt-Agent optimieren
([Kurzanleitung: Prompt-Agent optimieren](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimieren, manuell bearbeiten oder evaluieren?

| Situation | Verwenden |
| --- | --- |
| Du weißt noch nicht, ob der Agent gut ist | Zuerst eine [Evaluierung aus Lektion 3](../lesson-3-agent-evals/README.md) . Ohne eine vertrauenswürdige Baseline zu optimieren, ist Geldverschwendung. |
| Ein eindeutiger Fehler (falscher Ton, eine fehlende Regel) | Bearbeite die Anweisungen selbst. Das geht schneller und ist kostenlos. |
| Viele kleine Schwächen bei verschiedenen Aufgaben oder du möchtest mehrere Neufassungen und Modelle fair ausprobieren | Den Optimizer: Er testet jeden Kandidaten mit demselben Datensatz. |
| Die Schwäche liegt im Toolcode, in den Daten oder beim Abruf | Korrigiere den Code oder die Daten. Der Optimizer ändert nur, was das Modell liest. |
| Der Agent erzielt bereits eine sehr hohe Bewertung | Es gibt nichts zu gewinnen: Laut Learn sind Zuwächse unter 0.03 „Rauschen“. |

---

## 2. Das Beispiel: ein absichtlich schwacher Onboarding-Agent

`onboarding-agent/` ist ein kleiner gehosteter Agent für ein fiktives Unternehmen (Contoso). Er verfügt über drei
schreibgeschützte Tools (Kollegen finden, einen Lernpfad finden, eine Checkliste abrufen). Seine Baseline ist absichtlich schwach,
damit der Optimizer etwas zu verbessern hat:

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

Da die Baseline-Anweisungen „zehn Wörter oder weniger“ vorgeben, kann der Agent keine Checkliste auflisten oder
funktionierenden Code zurückgeben. Daher fällt die Vollständigkeit bezüglich der jeweiligen Aufgaben `ground_truth` niedrig aus. Diese Lücke schließt der Optimizer.

### Der Datensatz

Ein Datensatz besteht aus **JSONL**: mit einer Aufgabe pro Zeile und einer eindeutigen `name`, einer `query`und optionalen Kriterien auf Aufgabenebene
`criteria` (jeweils ein `name` sowie einem konkreten, überprüfbaren `instruction`). Die ausgewählten Evaluatoren werden für jede
Aufgabe ausgeführt; die Kriterien ergänzen Prüfungen pro Aufgabe.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Beschränke dich beim Lernen auf 3 bis 10 Aufgaben. Nimm auch Grenzfälle auf, (etwa ein unbekanntes Thema oder eine Anfrage außerhalb des Geltungsbereichs,
denn bei solchen Aufgaben versagen schwache Anweisungen.)– genau dort versagen schwache Anweisungen.

---

## 3. Praxisübung

Führe alles von `lesson-9-agent-optimizer`aus. Verwende einen **neuen, eindeutigen Agentennamen**. Foundry-Agenten
haben innerhalb eines Projekts eindeutige Namen. Wenn du einen Namen wiederverwendest, wird daher eine neue Version dieses Agenten erstellt.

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

> Wenn `init` meldet, dass du nicht angemeldet bist, oder versucht, eine Vorlage von GitHub zu klonen, führe den Befehl in
> einem Git-Repository aus (deinem Klon dieses Kurses) und versuche es erneut; mit `--debug` hat es bei uns funktioniert, obwohl
> der einfache Aufruf nicht funktionierte. In unserer Umgebung war die Anmeldung unzuverlässig; dies ist kein dokumentiertes Verhalten.

### Schritt 2. Führe den Optimizer aus

Bei der einfachsten Form gibst du den Datensatz und die Evaluatoren direkt an. `builtin.task_adherence` bewertet,
ob der Agent die Aufgabe erfüllt hat; `builtin.response_completeness` vergleicht jede Antwort mit den
der jeweiligen Zeile, `ground_truth`wodurch eine zu knappe Baseline erkennbar wird.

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
| `--goal` | `improve_quality` (Standard) oder `reduce_cost`. |
| `--max-candidates` | Anzahl der zu generierenden Kandidaten. Laut Learn dauern 2 etwa 5 bis 10 Minuten; der Standardwert ist 5. |
| `--target-model` | Andere Bereitstellungen, die als Bereitstellungsmodell durchsucht werden sollen. Zusammen mit `--goal reduce_cost`verwenden. Ein Modell, das dem aktuellen Agentenmodell entspricht, wird entfernt. |
| `--no-wait` | Absenden und die Vorgangs-ID zurückgeben, statt zu warten. |

> `azd` 1.40.2 mit `azure.ai.agents` 1.3.1 **lehnt das veraltete Agentenformat ab `eval.yaml`**. Falls deine
> älteren Notizen es erwähnen, erstelle eine Evaluierung mit `azd ai eval init` (siehe
> [Einen Evaluierungsdatensatz und Evaluatoren erstellen](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> und übergib `--eval <name>`, oder verwende `--config` mit einer Optimierungsanforderungsdatei.

### Schritt 3. Verfolge den Durchlauf

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Ein Durchlauf mit 2 Kandidaten und 8 Aufgaben dauert ungefähr 8 bis 16 Minuten. Ein Kandidat kann `-`
anzeigen, wenn die Suche vor Abschluss der Validierung ins Stocken gerät; der Durchlauf ist trotzdem erfolgreich.

### Schritt 4. Überprüfe einen Kandidaten

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Schritt 5. Wende den Gewinner an, überprüfe den Diff und stelle ihn erneut bereit

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` schreibt den Kandidaten nach `.agent_configs/<candidate-id>/` und `azd deploy` stellt ihn bereit.
`azd ai agent optimize deploy --candidate <candidate-id>` erstellt die Version direkt über die
API, ohne deine Dateien anzufassen. Learn empfiehlt `apply` danach `deploy` für alles, was über einen schnellen
Test hinausgeht, da die Änderung dann überprüft und in der Quellcodeverwaltung versioniert werden kann.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Schritt 6. Vergleiche Baseline und optimierte Version

Rufe dieselbe Frage erneut auf und vergleiche das Ergebnis mit Schritt 1.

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

- Der Score ist ein zusammengesetzter Wert von 0,0 bis 1,0. Learn behandelt Zugewinne unter 0,03 als Rauschen. Dieser Zugewinn
  (+0.28) ist groß, beruht aber auf **8 Aufgaben**, und ist daher als Signal, nicht als Beweis zu werten.
- **Kosten pro Aufgabe** sind wichtig. Der Gewinner kostet pro Aufgabe etwa 2,7-mal so viel wie die Baseline.
- **Prüfe den Diff, bevor du den Agenten bereitstellst.** Die Anweisungen des Gewinners wuchsen von einer Zeile auf etwa 66 Zeilen an
  und enthielten zitierte Namen und Antworten aus dem Datensatz. Das ist **Überanpassung an deinen Testsatz**.
  Teste den angewendeten Agenten erneut mit Aufgaben, die der Optimierer nie gesehen hat (einer zurückgehaltenen Datei oder einer Bewertung aus Lektion 3
  Bewertung) bevor du ihn bereitstellst.
- Wenn jeder Kandidat schlechter abschneidet als die Baseline, stelle ihn nicht bereit. Das ist ein valides Ergebnis.
- Wenn die Baseline bereits 1,0 erreicht, wird der Auftrag vorzeitig beendet („alle Kandidaten erreichen bereits
  perfekte Scores“). Zwei Validierungsläufe haben dies gezeigt: Eine Baseline, die den Prüfer bereits zufriedenstellt,
  lässt dem Optimierer nichts zu verbessern. Mache den Datensatz daher schwieriger oder verzichte auf die Optimierung.

Praktische Erkenntnisse aus der Validierung:

- `builtin.task_adherence` allein erzielte bei einer knappen Baseline 1,0, weil der Agent tatsächlich seiner
  eigenen Anweisung folgte. Durch das Hinzufügen von `builtin.response_completeness` plus einem `ground_truth` pro Zeile wurde die Schwäche
  offengelegt. Wähle Evaluatoren, die genau das messen, was du verbessern möchtest.
- In den heruntergeladenen Ergebnissen pro Aufgabe verwiesen die Begründungen des Prüfers nicht auf die Aufgabenebene
  `criteria`; verlasse dich also nicht allein darauf, sondern verwende `ground_truth` und Evaluatoren.
- Der Kandidat, der nur Tools enthielt, erzielte in einem Lauf einen niedrigeren Score als die Baseline. Kandidaten können schlechter sein.
- `apply` schreibt `.agent_configs/<candidate>/`, einen `baseline_opt_<job>` Sicherungsordner und legt
  `OPTIMIZATION_CANDIDATE_ID` unter dem Dienst `env` in `azure.yaml`an. So
  `load_config()` wählt den Kandidaten nach `azd deploy <service-name>`.
- Die CLI schreibt `metadata.yaml` mit dem Schlüssel `tool_file` (im Singular).
- `azd ai agent init` hat deinen Projektendpunkt in `azure.yaml`geschrieben; nimm diese Datei aus der Versionsverwaltung heraus.

---

## Bereinigen

Optimierungsläufe hinterlassen Ressourcen in deinem Projekt. Lösche sie, wenn du fertig bist:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Führe den Befehl im azd-Projektordner aus. `<service-name>` ist der Schlüssel unter `services:` in `azure.yaml`,
das sich vom bereitgestellten Agenten unterscheiden kann `name:`. azd lehnt einen Agentennamen ab, der nicht auch ein Dienstname ist. Behalte
bei `--force` sobald der Agent aufgerufen wurde: Ohne diesen Befehl kann der Dienst mit HTTP 409 antworten, weil Sitzungen die Löschung verhindern.
HTTP 409, weil Sitzungen die Löschung verhindern.

Der Agent ist nicht das Einzige, was erstellt wird. Jeder Auftrag registriert außerdem eine **Auswertung**
(`agent_optimization_eval_...`), einen `opt-inline-...` **Datensatz**, und einen `eval-data-<timestamp>`
Datensatz für jeden Auswertungslauf. Bei der Validierung für diese Lektion hinterließen drei Aufträge 3 Auswertungen und
43 Datensätze (40 Auswertungsläufe). Die Auswertungsbefehle stammen aus der `azure.ai.evaluations`
Erweiterung und die Datensatzbefehle aus einer separaten `azure.ai.dataset` Erweiterung. Beide sind
**Beta**, und das `microsoft.foundry` Paket enthält keine davon. Installiere sie und lösche dann die
übrig gebliebenen Ressourcen aus dem azd-Projektordner:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Beim Löschen einer Auswertung werden deren Läufe, nicht aber deren Datensätze gelöscht. Lösche daher beides. Das `eval-data-`
Präfix wird auch für Datensätze verwendet, die andere `azd ai eval` Workflows hinterlassen, zum Beispiel in
[Lektion 13](../lesson-13-agent-cicd/README.md). Öffne daher einen Datensatz und überprüfe seine Zeilen und den Erstellungszeitpunkt
bevor du nach Präfix löschst. In Version 1.3.1 gibt es keinen `optimize delete` Befehl, daher bleiben Aufträge im
`optimize list` Verlauf.

---

## Problembehandlung

| Symptom | Wahrscheinliche Ursache | Lösung |
| --- | --- | --- |
| `optimize` gibt HTTP 400 zurück | Abonnement für die Vorschau nicht zugelassen | Bitte deinen Microsoft-Ansprechpartner um Zugriff (Learn). |
| `legacy optimization/eval configuration is not supported` | Ein Legacy-Agent `eval.yaml` oder eine `--config` Datei mit einem `agent` Schlüssel auf oberster Ebene | Verwende Flags, `--eval`oder eine aktuelle Optimierungsanforderungsdatei. |
| `a dataset is required` / `at least one evaluator is required` | Fehlt `--dataset` oder `--evaluator` | Übergib beides. |
| `optimization_model ... required` | Kein `--optimize-model` | Übergib ein bereitgestelltes `gpt-5.1` Modell. |
| Beim Start wurde keine Konfiguration gefunden | `.agent_configs/baseline` ist nicht bereitgestellt | Lege den Ordner neben `main.py` und nicht in `.agentignore`. |
| Auftrag hängt fest | Dienstproblem | `azd ai agent optimize cancel <operation-id>` und versuche es erneut. |
| HTTP 429 | Gemeinsames Modellkontingent | Warte und versuche es erneut; verwende weniger Zeilen und Kandidaten. |

---

## Quellen

- [Was ist der Agent-Optimierer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Mache deinen Agenten bereit für den Optimierer](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimiere Agentenanweisungen, Skills, Tools und Modelle](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Erstelle einen Evaluierungsdatensatz und Evaluatoren](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Kosten und Tokenverbrauch des Agent-Optimierers](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Schnellstart: Einen gehosteten Agenten optimieren](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Nächste Schritte

- Zurück zu [Lektion 3: Agentenauswertungen](../lesson-3-agent-evals/README.md) um bessere Evaluatoren zu erstellen.
- Weiter zu [Lektion 12: Produktionsüberwachung](../lesson-12-production-monitoring/README.md) um den optimierten Agenten in der Produktion zu beobachten.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->