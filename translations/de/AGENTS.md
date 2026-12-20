# AGENTS.md

Anleitung für KI-Coding-Agenten (und menschliche Mitwirkende) die in diesem Repository arbeiten. Wenn Sie ein
automatisierter Agent sind, der hier Änderungen vornimmt, lesen Sie zuerst diese Datei und befolgen Sie sie.

## Was dieses Repository ist

**KI-Agenten von Grund auf bis zur Produktion entwickeln** ist ein Microsoft-Lernkurs. Er vermittelt Entwicklern,
KI-Agenten zu entwerfen, zu erstellen, zu bewerten, bereitzustellen und zu betreiben – auf **Microsoft Foundry** mit dem
**Microsoft Agent Framework (MAF)**. Die Inhalte sind als Abfolge von Lektionen organisiert, jeweils mit einem
`README.md` und ausführbaren Python-Beispielen.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Dokumentation im Stammverzeichnis: `README.md` (hier beginnen), `MIGRATION-GUIDE.md` (Details zur SDK-Migration), `CHANGELOG.md`.

## Grundregeln

1. **Niemals Geheimnisse committen.** Nur `*.env.example` Dateien werden versioniert; echte `.env` Dateien werden
   von Git ignoriert. Endpunkte, Schlüssel, Tokens oder Verbindungszeichenfolgen dürfen in Beispielen oder Dokumentation nicht fest codiert werden.
2. **Nicht bearbeiten: `translations/` oder `translated_images/`.** Diese Dateien werden automatisch durch eine
   GitHub-Aktion zur Übersetzung generiert. Bearbeiten Sie sie niemals von Hand; nehmen Sie Änderungen nur an den Quelldateien der Lektionen im obersten Verzeichnis vor.
   Dateien.
3. **Keine veralteten Modelle.** Verwenden Sie **`gpt-5.1`** für den Chat/für die Auswertung und **`gpt-5-codex`** für die Programmierung.
   Führen Sie **keine** Einführung von `gpt-4o`, `gpt-4.1`, oder anderen eingestellten Modellen, durch und verwenden Sie nicht *GitHub Models*
   (am 30. Juli 2026 eingestellt) – alle Modelle werden über Microsoft Foundry bereitgestellt. Modelle werden gemäß
   [dem von Microsoft Learn veröffentlichten Zeitplan](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   mit Stand vom 10. Dezember 2026, `gpt-5-codex` wird am 17. März 2027 eingestellt und `gpt-5.1` am 13. Juli 2027. Der wöchentliche
   `check_model_lifecycle.py` Lauf warnt 180 Tage im Voraus und schlägt 60 Tage im Voraus fehl. In diesem Fall stellen Sie den
   Ersatz bereit, ändern Sie die Standardwerte, `.env.example` Dateien `azure.yaml` und Dokumentation gemeinsam und wiederholen Sie die
   Live-Prüfungen der Lektionen vor dem Zusammenführen.
4. **Verwenden Sie die aktuelle SDK-Oberfläche.** Die Beispiele zielen auf die in `requirements.txt`
   festgelegten Agent-Framework-Komponentenpakete mit `FoundryChatClient` und der **Responses API**. Führen Sie die älteren
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` Muster nicht wieder ein.
5. **Verwenden Sie aktuelle Terminologie**: *Microsoft Foundry* (nicht „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *gehosteter Agent im eigenen AKS-Cluster (BYO AKS, Vorschau)*.

## Einrichtung

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Voraussetzungen: **Python 3.12+**, die **Azure CLI**, und Zugriff auf ein **Microsoft Foundry** Projekt
mit einem bereitgestellten Modell der GPT-5-Serie. Die README-Datei jeder Lektion führt ihre eigenen Voraussetzungen und die benötigten Umgebungsvariablen auf,
die es benötigt (siehe auf Lektionsebene `.env.example` sofern vorhanden).

## Beispiele ausführen

Die meisten Beispiele aus Lektion 2 starten eine lokale **DevUI** auf einem dedizierten Port (zum Beispiel 8090–8096); der A2A-
Server in Lektion 7 lauscht auf Port 9000. Prüfen Sie den Docstring jedes Beispiels/und die README-Datei auf den genauen Befehl
und Port. Da die Beispiele Live-Endpunkte von Foundry aufrufen, benötigen sie einen gültigen `.env` und `az login`.

## Änderungen überprüfen

Verwenden Sie die [Validierungsbefehle in der README-Datei](./README.md#validate-the-samples).
Führen Sie jede Python-Vertragstestsuite in der dafür vorgesehenen Umgebung aus. `requirements.txt`.

- **Statische Prüfung (muss vor dem Commit erfolgreich sein):** Bytekompilieren Sie jedes Beispiel.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  In Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-Links:** CI prüft alle Markdown-Quelldateien mit lychee. Prüfen Sie lokale Anker offline
  und öffentliche Links mit `.github/lychee.toml`.
- **Offline-Vertragstests:** `tests/test_repository_contracts.py` schlägt der Build fehl, wenn ein azd
  `azure.yaml` auf ein fehlendes Projekt, einen fehlenden Einstiegspunkt oder eine fehlende Dockerfile verweist, eine Variable liest, die weder in einer README-Datei noch in
  `.env.example` dokumentiert ist, oder wenn eine Testsuite in der CI-Matrix fehlt. Außerdem werden Quelldateien auf
  eingestellte Modelle, veraltete Clients, GitHub-Models-Endpunkte sowie echte Kennungen oder Geheimnisse untersucht. Die
  Meldungen nennen die Datei und die Regel, niemals den gefundenen Wert.
- **azd-Definitionen und dokumentierte Befehle:** Der `manifests` CI-Job installiert die aufgeführten azd-Erweiterungen
  in `.github/azd-extensions.txt`, führt `azd ai agent doctor --local-only` bei jedem `azure.yaml` dort gefundenen Eintrag aus und führt
  aus `python .github/scripts/check_azd_docs.py`, das Markdown-Beispiele und
  GitHub-Actions- `run:` Blöcke auf `azd` Befehle, Unterbefehle und Flags prüft, die in der installierten
  CLI fehlen. Pull Requests verwenden die festgelegten azd- und
  Erweiterungsversionen; der wöchentliche Zeitplan führt außerdem die neueste Version aus, (`azd ext install
  microsoft.foundry`)sodass eine Änderung beim Upstream dort sichtbar wird, bevor sie die Lernenden erreicht. Fügen Sie
  `docs-check: skip` in der Zeile vor einem Codeblock ein, um ein bewusstes Beispiel eines veralteten Befehls auszunehmen.
  Installieren Sie lokal dieselben Erweiterungen und führen Sie dann das Skript aus dem Repository-Stammverzeichnis aus.
- **Modelllebenszyklus:** beim wöchentlichen Zeitplan und bei manuellen Ausführungen (nicht bei Pull Requests, da dabei
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` jedes in den
  Quelldateien verwendete Modell ermittelt und mit dem Einstellungszeitplan von Learn abgeglichen. 180 Tage vor der Einstellung wird eine Warnung ausgegeben und 60 Tage vorher oder nach der Einstellung eines Modells schlägt die Prüfung fehl.
  Für den Kurs verbotene Modelle werden ignoriert.
- **Rauchtest:** `.github/workflows/smoke-test-hosted-agent.yml` kann eine vorhandene gehostete
  Standard-Prompt- oder verwaltete Harness-Bereitstellung (`workflow_dispatch` auf `main`mit OIDC aufrufen).
  Für die PR-Prüfungen sind keine Azure-Anmeldedaten oder Bereitstellungen erforderlich. Die Lektion zum AKS-Hosting
  (Lektion 8) wird nur offline abgedeckt: durch Unit-Tests und `azd ai agent doctor --local-only`.

CI erkennt automatisch `.py` Dateien und `azure.yaml` Definitionen, sodass neue Beispiele abgedeckt sind, ohne
den Workflow zu bearbeiten. Eine neue Testsuite (in `tests/` einem Ordner neben einer `requirements.txt`) benötigt einen Eintrag in der
`python-samples` Matrix; der Vertragstest schlägt fehl, bis dieser hinzugefügt wurde. Committen Sie keinen Code, der
`py_compile`.

## Commit-Konventionen

- Schreiben Sie fokussierte Commits mit klaren, befehlsartigen Meldungen.
- Fügen Sie bei mit Agent-Unterstützung erstellten Commits den Co-Author-Trailer hinzu:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
Committen Sie keine generierten Caches, virtuellen Umgebungen oder `.env` Dateien (alle von Git ignoriert).

## Wo bestimmte Änderungen vorgenommen werden

| Änderung | Ort |
|--------|----------|
| Kursinhalte / Lektionstext | `lesson-*/README.md` (nur Quelldateien – niemals `translations/`) |
| Ausführbarer Code | `lesson-*/**.py`, `setup_vector_store.py` |
| Abhängigkeiten | `requirements.txt` Dateien (Versionen festlegen). Dependabot erstellt wöchentliche gruppierte Updates; führen Sie sie nur zusammen, wenn der Kursvalidierungsworkflow erfolgreich ist |
| Dokumentation zu Umgebungsvariablen | `.env.example`auf Lektionsebene `.env.example` |
| CI / statische Prüfung | `.github/workflows/` |
| Kurskompetenzen für KI-Assistenten | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->