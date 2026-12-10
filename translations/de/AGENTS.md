# AGENTS.md

Leitfaden für KI-Coding-Agenten (und menschliche Mitwirkende) die an diesem Repository arbeiten. Wenn Sie ein
automatisierter Agent sind, der hier Änderungen vornimmt, lesen Sie diese Datei zuerst und befolgen Sie sie.

## Was dieses Repository ist

**Building AI Agents from Zero to Production** ist ein Microsoft-Lernkurs. Er vermittelt Entwicklern,
KI-Agenten zu entwerfen, zu erstellen, zu bewerten, bereitzustellen und zu betreiben auf **Microsoft Foundry** mit dem
**Microsoft Agent Framework (MAF)**. Die Inhalte sind als Abfolge von Lektionen organisiert, die jeweils ein
`README.md` und ausführbare Python-Beispiele enthalten.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Dokumentation im Stammverzeichnis: `README.md` (hier beginnen), `MIGRATION-GUIDE.md` (Details zur SDK-Migration), `CHANGELOG.md`.

## Grundregeln

1. **Committen Sie niemals Geheimnisse.** Nur `*.env.example` Dateien werden versioniert; echte `.env` Dateien werden
   von Git ignoriert. Hinterlegen Sie Endpunkte, Schlüssel, Tokens oder Verbindungszeichenfolgen niemals fest in Beispielen oder Dokumentation.
2. **Ändern Sie weder `translations/` noch `translated_images/`.** Diese werden automatisch von einer
   GitHub-Übersetzungsaktion generiert. Bearbeiten Sie sie niemals von Hand; nehmen Sie Änderungen an den Quelldateien nur in den Lektionen im Stammverzeichnis vor
   Dateien vor.
3. **Keine veralteten Modelle.** Verwenden Sie **`gpt-5.1`** für Chat/für Evaluierungen und **`gpt-5-codex`** fürs Programmieren.
   Führen Sie **keine** ein `gpt-4o`, `gpt-4.1`, oder ein anderes eingestelltes Modell ein und verwenden Sie nicht *GitHub Models*
   (wird am 30. Juli 2026 eingestellt) — alle Modelle werden über Microsoft Foundry bereitgestellt.
4. **Verwenden Sie die aktuelle SDK-Oberfläche.** Die Beispiele verwenden `agent-framework` (festgelegt in `requirements.txt`)
   mit `FoundryChatClient` und der **Responses API**. Führen Sie die älteren
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` Muster nicht wieder ein.
5. **Verwenden Sie aktuelle Terminologie**: *Microsoft Foundry* (nicht „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Einrichtung

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Voraussetzungen: **Python 3.12+**, die **Azure CLI**, sowie Zugriff auf ein **Microsoft Foundry** Projekt
mit einem bereitgestellten Modell der GPT-5-Reihe. Die README-Datei jeder Lektion führt ihre eigenen Voraussetzungen und die Umgebungsvariablen auf,
die sie benötigt (siehe die jeweilige Lektion `.env.example` sofern vorhanden).

## Beispiele ausführen

Die meisten Beispiele aus Lektion 2 starten lokal eine **DevUI** auf einem dedizierten Port (beispielsweise 8090–8096); der A2A
Server in Lektion 7 lauscht auf Port 9000. Prüfen Sie den Docstring jedes Beispiels/und die README-Datei auf den genauen Befehl
und Port. Da die Beispiele Live-Endpunkte von Foundry aufrufen, benötigen sie eine gültige `.env` sowie eine `az login`.

## Änderungen validieren

Es gibt keine Unit-Test-Suite; die Validierung erfolgt statisch und live:

- **Statische Prüfung (muss vor dem Commit erfolgreich sein):** Kompilieren Sie jedes Beispiel mit byte-compile.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  In Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-Links:** der CI- `static` Job führt aus `markdown-link-check`
  (Konfiguration: `.github/workflows/markdown-link-check-config.json`). Überprüfen Sie, ob alle neuen externen Links
  erreichbar sind (HTTP 200).
- **Smoke-Test:** `.github/workflows/smoke-test-hosted-agent.yml` führt die Aktion AI Smoke Test aus
  für einen bereitgestellten gehosteten Agenten (`workflow_dispatch`, OIDC). Live-Ausführungen von Agenten erfordern Azure-Zugriff.

Der (`static` CI-Job) erkennt automatisch `.py` Dateien, sodass neue Beispiele erfasst werden, ohne den
Workflow zu bearbeiten. Committen Sie keinen Code, der `py_compile`.

## Commit-Konventionen

- Erstellen Sie fokussierte Commits mit klaren, imperativ formulierten Nachrichten.
- Fügen Sie bei agentengestützten Commits den Co-Author-Trailer hinzu:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Committen Sie keine generierten Caches, virtuellen Umgebungen oder `.env` Dateien (die alle von Git ignoriert werden).

## Wo bestimmte Änderungen vorzunehmen sind

| Änderung | Ort |
|--------|----------|
| Kursinhalte / Lektionstext | `lesson-*/README.md` (nur die Quelldatei – niemals `translations/`) |
| Ausführbarer Code | `lesson-*/**.py`, `setup_vector_store.py` |
| Abhängigkeiten | `requirements.txt` (Versionen fest pinnen) |
| Dokumentation der Umgebungsvariablen | `.env.example`, auf Lektionsebene `.env.example` |
| CI / statische Prüfung | `.github/workflows/` |
| Kurs-Skills für KI-Assistenten | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->