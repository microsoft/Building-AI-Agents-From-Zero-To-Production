# AGENTS.md

Anleitung für KI-Coding-Agenten (und menschliche Mitwirkende) die
Wenn Sie ein automatisierter Agent sind, der hier Änderungen vornimmt, lesen Sie diese Datei zuerst und befolgen Sie sie.

## Was dieses Repository ist

**KI-Agenten von Grund auf bis zur Produktionsreife entwickeln** ist ein Microsoft-Lernkurs. Er vermittelt Entwicklern,
KI-Agenten zu entwerfen, zu erstellen, zu evaluieren, bereitzustellen und zu betreiben auf **Microsoft Foundry** unter Verwendung des
**Microsoft Agent Framework (MAF)**. Die Inhalte sind als Abfolge von Lektionen organisiert, jede mit einem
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

Stammdokumentation: `README.md` (hier beginnen), `MIGRATION-GUIDE.md` (Details zur SDK-Migration), `CHANGELOG.md`.

## Grundregeln

1. **Niemals Geheimnisse committen.** Nur `*.env.example` Dateien werden nachverfolgt; echte `.env` Dateien sind
   werden von Git ignoriert. Endpunkte, Schlüssel, Token oder Verbindungszeichenfolgen dürfen in Beispielen oder Dokumentation nicht fest codiert werden.
2. **Nicht bearbeiten `translations/` oder `translated_images/`.** Diese werden automatisch von einer
   Übersetzungs-GitHub-Aktion generiert. Bearbeiten Sie sie niemals von Hand, sondern nehmen Sie Änderungen nur an den Quelldateien der Lektionen auf der obersten Ebene vor.
   Dateien.
3. **Keine veralteten Modelle.** Verwenden Sie **`gpt-5.1`** für Chats/für Evaluierungen und **`gpt-5-codex`** fürs Coding.
   Führen Sie **keine** ein `gpt-4o`, `gpt-4.1`, und verwenden Sie auch keine anderen eingestellten Modelle oder GitHub Models. *GitHub Models*
   (am 30. Juli 2026 eingestellt) — alle Modelle werden über Microsoft Foundry bereitgestellt. Modelle werden nach dem
   [von Microsoft Learn veröffentlichten Zeitplan](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   mit Stand vom 10. Dezember 2026 `gpt-5-codex` am 17. März 2027 eingestellt und `gpt-5.1` am 13. Juli 2027. Der wöchentliche
   `check_model_lifecycle.py` Durchlauf warnt 180 Tage im Voraus und schlägt 60 Tage vorher fehl. Aktualisieren Sie in diesem Fall die Bereitstellung auf den
   Ersatz, ändern Sie die Standardwerte, `.env.example` Dateien `azure.yaml` und Dokumentation gemeinsam und wiederholen Sie die
   Live-Prüfungen der Lektionen, bevor Sie die Änderungen zusammenführen.
4. **Verwenden Sie die aktuelle SDK-Schnittstelle.** Die Beispiele zielen auf die Agent-Framework-Komponentenpakete ab, die in `requirements.txt`
   mit `FoundryChatClient` und der **Responses API**. älteren
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` Muster. Führen Sie diese nicht wieder ein.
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
mit einem bereitgestellten Modell der GPT-5-Reihe. Die README-Datei jeder Lektion führt ihre eigenen Voraussetzungen und Umgebungsvariablen auf,
die benötigt werden (siehe die Anleitung auf Lektionsebene `.env.example` sofern vorhanden).

## Beispiele ausführen

Die meisten Beispiele aus Lektion 2 starten eine lokale **DevUI** an einem eigens dafür vorgesehenen Port (zum Beispiel 8090–8096); der A2A
Server in Lektion 7 lauscht an Port 9000. Prüfen Sie den Docstring des jeweiligen Beispiels/und die README-Datei auf den genauen Befehl
und Port. Da die Beispiele Live-Endpunkte von Foundry aufrufen, benötigen sie eine gültige `.env` und `az login`.

## Änderungen validieren

Verwenden Sie die [Validierungsbefehle in der README-Datei](./README.md#validate-the-samples).
Führen Sie jede Python-Vertragstestsuite in der jeweils eigenen Umgebung aus `requirements.txt`.

- **Statische Prüfung (muss vor dem Commit erfolgreich sein):** alle Beispiele bytekompilieren.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Unter Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-Links:** CI prüft den gesamten Markdown-Quelltext mit lychee. Prüfen Sie lokale Anker offline
  und öffentliche Links mit `.github/lychee.toml`.
- **Offline-Vertragstests:** `tests/test_repository_contracts.py` lässt den Build fehlschlagen, wenn ein azd
  `azure.yaml` auf ein fehlendes Projekt, einen fehlenden Einstiegspunkt oder eine fehlende Dockerfile verweist, eine Variable liest, die keine README-Datei oder
  `.env.example` dokumentiert, oder wenn eine Testsuite in der CI-Matrix fehlt. Außerdem durchsucht der Test die Quellen nach
  eingestellten Modellen, älteren Clients, GitHub-Models-Endpunkten sowie Live-Bezeichnern oder Geheimnissen. Seine
  Meldungen nennen die Datei und die Regel, niemals den gefundenen Wert.
- **azd-Definitionen und dokumentierte Befehle:** Der `manifests` CI-Auftrag installiert die azd-Erweiterungen, die aufgeführt sind
  in `.github/azd-extensions.txt`, führt `azd ai agent doctor --local-only` bei jedem `azure.yaml` gefundenen Eintrag
  aus und führt `python .github/scripts/check_azd_docs.py`aus, das Markdown-Beispiele und
  GitHub-Actions `run:` auf `azd` Befehle, Unterbefehle und Flags prüft, die in der installierten
  CLI fehlen. Pull Requests verwenden die festgelegten azd- und
  Erweiterungsversionen; der wöchentliche Zeitplan führt außerdem die neueste Version aus, sodass Änderungen von Upstream dort sichtbar werden, bevor sie Lernende erreichen. Fügen Sie (`azd ext install
  microsoft.foundry`)in die Zeile vor einem Codeblock ein, um ein bewusst verwendetes Beispiel eines eingestellten Befehls auszunehmen.
  `docs-check: skip` Installieren Sie lokal dieselben Erweiterungen und führen Sie anschließend das Skript im Stammverzeichnis des Repositorys aus.
  Installieren Sie lokal dieselben Erweiterungen und führen Sie anschließend das Skript im Stammverzeichnis des Repositorys aus.
- **Modelllebenszyklus:** bei den wöchentlichen und manuellen Ausführungen (nicht bei Pull Requests, da der Test
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` liest alle in den
  Quellen verwendeten Modellnamen aus und vergleicht sie mit dem Einstellungszeitplan von Learn. Er warnt 180 Tage vor der Einstellung und schlägt
  60 Tage davor oder nach der Einstellung eines Modells fehl. Für den Kurs verbotene Modelle werden ignoriert.
- **Rauchtest:** `.github/workflows/smoke-test-hosted-agent.yml` kann eine bestehende gehostete,
  Standard-Prompt- oder verwaltete Harness-Bereitstellung aufrufen (`workflow_dispatch` auf `main`, OIDC).
  Für die PR-Prüfungen sind weder Azure-Anmeldedaten noch Bereitstellungen erforderlich. Die Lektion zum AKS-Hosting
  (Lektion 8) wird nur offline geprüft: mit Unit-Tests und `azd ai agent doctor --local-only`.

CI erkennt automatisch `.py` Dateien und `azure.yaml` Definitionen, sodass neue Beispiele abgedeckt sind, ohne dass
der Workflow bearbeitet werden muss. Eine neue Testsuite (in einem `tests/` Ordner neben einer `requirements.txt`) benötigt einen Eintrag in der
`python-samples` Matrix; der Vertragstest schlägt fehl, bis dieser hinzugefügt wurde. Committen Sie keinen Code, bei dem
`py_compile`.

## Commit-Konventionen

- Schreiben Sie gezielte Commits mit klaren, handlungsorientierten Nachrichten.
- Fügen Sie bei agentengestützten Commits den Co-Autor-Trailer hinzu:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
Committen Sie keine generierten Caches, virtuellen Umgebungen oder `.env` Dateien (alles von Git Ignorierte).

## Wo bestimmte Änderungen vorzunehmen sind

| Änderung | Ort |
|--------|----------|
| Kursinhalte / Lektionstext | `lesson-*/README.md` (nur in den Quelldateien — niemals `translations/`) |
| Ausführbarer Code | `lesson-*/**.py`, `setup_vector_store.py` |
| Abhängigkeiten | `requirements.txt` Dateien (Versionen festlegen). Dependabot erstellt wöchentlich gruppierte Updates; führen Sie sie nur dann zusammen, wenn der Kursvalidierungs-Workflow erfolgreich ist |
| Dokumentation zu Umgebungsvariablen | `.env.example`, auf Lektionsebene `.env.example` |
| CI / statische Prüfung | `.github/workflows/` |
| Kurs-Skills für KI-Assistenten | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->