# Änderungsprotokoll

Alle wesentlichen Änderungen an **Building AI Agents from Zero to Production** werden hier dokumentiert.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dieser Kurs ist ein laufend weiterentwickelter Lehrplan und kein versioniertes Softwarepaket. Daher werden Einträge
nach dem Datum der Änderungen und nicht nach einer semantischen Versionsnummer gruppiert.

## 13. Juli 2026

### Hinzugefügt
- **Repository-Hygiene für die öffentliche Freigabe** – `.gitignore` durch einen eigenen Abschnitt für
  Python / Notebooks / Geheimnisse / Betriebssysteme abgesichert (Umgebungsdatei-Varianten, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), wobei jede `*.env.example`
  weiterhin nachverfolgt wird. Hinzugefügt wurden diese `CHANGELOG.md`, ein `AGENTS.md` Leitfaden für Mitwirkende/Agenten sowie Kurs-Skill-
  Dateien.

### Geändert
- Das Repository für die öffentliche Freigabe vorbereitet: persönliche und Live-Umgebungskennungen
  (Konto-, Projekt-, Ressourcengruppen- und Identitätsnamen) aus veröffentlichten Dokumenten entfernt und den internen
  Modernisierungs-/Lückenanalysebericht aus dem Repository verschoben (seine Zusammenfassung für Lernende steht in diesem
  Änderungsprotokoll).

## [2026 Foundry modernisation]

Eine vollständige technische, terminologische und didaktische Überarbeitung, die den Kurs an die
**Microsoft Foundry 2026** -Plattform anpasst. Siehe `MIGRATION-GUIDE.md` für Einzelheiten zur Migration auf Codeebene.

### Hinzugefügt
- **Lektion 5 – Production Hosted Agents** (`lesson-5-hosted-agents-production/`): Hosted Agents im Vergleich zu
  Capability Hosts, selbst bereitgestelltes Cosmos DB / Storage / AI Search, Speicher- und Thread-Persistenz,
  Hosted-MCP-Genehmigungsworkflows und eine Governance-Checkliste.
- **Lektion 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): Tools einmal definieren und
  zentral verwalten, plus ein ausführbares Beispiel zur Nutzung (`toolbox_agent.py`) das über einen einzelnen MCP-Endpunkt auf eine
  Toolbox zugreift.
- **Lektion 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): einen Agenten über das offene
  Agent-to-Agent (A2A) -Protokoll (`a2a_server.py`) bereitstellen und einen Remote-Agenten als gleichrangigen Partner nutzen
  (`a2a_client.py`). Live Ende zu Ende validiert.
- **Task Recommendation Agent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementiert Szenario 2 aus Lektion 1 und nutzt den GitHub-Remote-MCP-Server als Tool.
- **Einrichtungsskript für den Vektorspeicher** (`setup_vector_store.py`): erstellt und befüllt den Vektorspeicher,
  von dem der Agent für die Mitarbeitersuche abhängt (zuvor erwähnt, aber nicht vorhanden).
- **CI-Smoke-Test und statische Prüfung** (`.github/workflows/smoke-test-hosted-agent.yml`): Ein `static` -Job führt
  `py_compile` und markdown-link-check bei jedem PR/Push aus; ein `smoke` -Job führt die AI Smoke Test
  -Action gegen einen bereitgestellten Hosted Agent aus (OIDC, `workflow_dispatch`).
- **Voraussetzungen und Einrichtungsanleitung** zu jeder Lektion und zur README im Stammverzeichnis hinzugefügt
  (Python 3.12+, `az login`, Modellhinweise, Kosten und Bereinigung).
- **Neues Hauptdokument**: `MIGRATION-GUIDE.md`.

### Geändert
- **Umbenennung**: *Azure AI Foundry* → **Microsoft Foundry** im gesamten Kurs.
- **SDK-Migration** auf die aktuelle Microsoft Agent Framework-Schnittstelle – Beispiele verwenden jetzt
  `agent-framework` `1.2.0` mit `FoundryChatClient` und der **Responses API**, anstelle der
  bisherigen `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` Muster.
- **Festgelegte Abhängigkeiten**: `requirements.txt` legt jetzt `agent-framework`, `agent-framework-foundry`
  und zugehörige Pakete fest, statt Vorabversionen ohne Versionsbindung zu installieren, und macht Beispiele so reproduzierbar.
- **Umgebungsvariablen** zwischen `deploy.py`, `agent.yaml`, `main.py` und den
  `.env.example` -Dateien vereinheitlicht.
- README-Architekturdiagramme und der Agenten-/Szenarienkatalog wurden an den ausgelieferten Code angepasst.

### Behoben
- Den fehlerhaften Link in der README im Stammverzeichnis zu Lektion 4 korrigiert (`lesson-4-agentdeployment`).
- Die zuvor leere README für Lektion 3 verfasst (Evaluierungen und Beobachtbarkeit).
- Das veraltete `asyncio.get_event_loop().run_until_complete` -Muster im
  Agenten für Lernempfehlungen ersetzt.

### Veraltet / Entfernt
- Jegliche Verwendung der eingestellten Modelle **GPT-4o / GPT-4.1** entfernt. Chat- und Evaluierungsbeispiele verwenden jetzt
  **gpt-5.1**; Coding-Beispiele verwenden **gpt-5-codex**.
- Dokumentiert, dass **GitHub Models** eingestellt wird (30. Juli 2026); der Kurs stellt alle Modelle
  über Microsoft Foundry bereit und ist nicht von GitHub Models abhängig.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->