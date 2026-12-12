# Änderungsprotokoll

Alle bemerkenswerten Änderungen an **Building AI Agents from Zero to Production** sind hier dokumentiert.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dieser Kurs ist ein fortlaufender Lehrplan und kein versioniertes Softwarepaket. Daher werden Einträge nach dem Datum gruppiert,
an dem eine Reihe von Änderungen eingeführt wurde, statt nach einer semantischen Versionsnummer.

## 10. Dezember 2026

- Hinzugefügt [Lektion 8: Gehostete Agents auf Ihrem eigenen AKS-Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  für die **Vorschau-** Option, bei der Sie Ihr eigenes AKS verwenden. Behandelt wird, wann sie sinnvoll ist, das gemeinsame Betriebsmodell
  und die Identitäten, die Einschränkungen der Vorschau (einschließlich der fehlenden Bereitstellung von Quellcode, weshalb ein
  Containerimage erforderlich ist), außerdem Netzwerke und Berechtigungen sowie ein Durchgang durch Bereitstellung, Aufruf und Überwachung
  Anleitung. Enthalten ist ein containerbasierter Beispiel-Agent mit einem `azure.yaml` der
  `agentHosting`verwendet, sowie ein Offline- `aks_preflight.py` Tool, das einen AKS-Cluster anhand der
  dokumentierten Anforderungen überprüft. Ebenfalls enthalten sind ein neues `aks-hosted-agents` Skill und Offline-Tests. Der
  Beispiel-Agent und sein Containerimage wurden auf einer Live- `gpt-5.1` Bereitstellung außerhalb von AKS ausgeführt.
  Die Clusterbereitstellung, die Bereitstellung auf AKS und die Überwachung orientieren sich an Microsoft Learn und dem offiziellen
  Beispiel und wurden nicht vollständig durchgehend ausgeführt, da dafür ein Abonnement mit aktivierter Vorschau und
  kostenpflichtige Kata-Knoten erforderlich sind.
- Hinzugefügt wurde ein [Lab zu gespeicherten Prompt-Agents und dem Microsoft-Copilot-Harness](./lesson-2-agent-development/saved-agents/README.md).
  Lernende können eine versionierte Promptdefinition, ein Vorschau-Harness mit einem dateibasierten Arbeitsbereich pro Unterhaltung und die vorhandene gehostete Python-Laufzeitumgebung vergleichen. Das Harness-Beispiel ermöglicht das Lesen von Dateien
  und das Schreiben/von Dateien
  , ohne Shell-Befehle, Webabrufe oder Subagents zu aktivieren.
- Die ausführbaren Beispiele wurden auf kompatible, festgelegte SDK-Komponenten aktualisiert. Die DevUI-Registrierung, die Vektorspeicherindizierung, Evaluierungseingaben, gehostete Bereitstellung, ChatKit-Unterhaltungswiedergabe,
  authentifizierte Toolbox-Erkennung und die Verarbeitung von A2A-Anfrage-
  und Antwort/en wurden korrigiert.
- Erweitert [Kurs-CI](./README.md#validate-the-samples) von Byte-Kompilierung und Links in geänderten Dokumenten
  auf Laufzeit-Vertragstests, Frontend-Prüfungen, Container-Builds, die die gehosteten Agents aus Lektion 4
  und Lektion 8 für AKS starten, azd-Definitionsprüfungen und alle gepflegten Markdown-Dateien.
  Für Pull Requests und wöchentliche Ausführungen sind keine Azure-Anmeldedaten erforderlich. Ein separater manueller Rauchtest kann auf eine vorhandene gehostete Bereitstellung, eine Standard-Prompt-Bereitstellung oder eine verwaltete Harness-Bereitstellung
  abzielen. GitHub-Actions-Workflows werden mit actionlint geprüft, einschließlich der Bereitstellungs- und Evaluierungsvorlagen für Lektion 13.
  Der erste von GitHub gehostete Lauf fand zwei Fehler, die bei lokalen Läufen nicht auftraten: lychee 0.24 packte
  sein Archiv neu, weshalb die Linkprüfung auf
  2.9.0 umgestellt wurde, und die Containerprüfungen `lychee-action` wiederholen jetzt jeden Verbindungsfehler, da Docker unter Linux eine Verbindung zu einem veröffentlichten Port zurücksetzt,
  bis der Server im Container lauscht.
  Dependabot wurde über GitHub Actions hinaus auf die sieben festgelegten Python-Anforderungssätze, das ChatKit-
- Frontend und die Container-Basisimages erweitert. Aktualisierungen werden nach einer
  Karenzzeit von sieben Tagen in wöchentlichen Pull Requests gebündelt, damit der Kursvalidierungsworkflow sie vor dem Zusammenführen testet.
  Die validierte Toolchain wurde auf
- azd 1.40.2 **und die** Foundry agents-Erweiterung 1.3.1 **aktualisiert, zuvor**
  (. Pull Requests testen diese festgelegten Versionen. Der wöchentliche Lauf testet außerdem die `1.0.0-beta.22`)neueste azd-Version und
  , den Installationsweg, den die Lektionen `azd ext install microsoft.foundry`vermitteln, sodass eine neue Upstream-Version dort sichtbar wird, bevor sie Lernende erreicht. Das
  Bundle enthält nicht die Beta-Evaluierungserweiterung
  `microsoft.foundry` , die von
  (`azure.ai.evaluations`verwendet wird, oder die Beta-Datensatzerweiterung `azd ai eval`) , die von
  (`azure.ai.dataset`verwendet wird `azd ai dataset`); Lektionen, die diese Erweiterungen benötigen, installieren sie ausdrücklich.
  Ein Lauf mit einer sauberen Installation zeigte, dass die Dataset-Befehle in der Bereinigung von Lektion 9 die Dokumentationsprüfung nicht bestanden, bis diese Erweiterung festgelegt wurde.
  Die Dokumentationsprüfung schlug fehl, solange die Erweiterung nicht festgelegt war.
- Offline-Vertragstests für das Repository hinzugefügt (`tests/test_repository_contracts.py`). Bei der Ausführung der CI-
  Prüfung mit einem absichtlich fehlerhaften Manifest zeigte sich, dass `azd ai agent doctor --local-only` nicht
  prüft, ob ein Einstiegspunkt für die Codebereitstellung vorhanden ist. Daher überprüfen die Tests für jede azd-Definition den Projektordner, den Einstiegspunkt, das Dockerfile und die dokumentierten Variablen. Sie schlagen außerdem fehl, wenn eine Testsuite nicht in CI eingebunden ist, und durchsuchen Quelltexte nach ausgemusterten Modellen, älteren Clients sowie echten Kennungen oder Geheimnissen.
  Sie schlagen ebenfalls fehl, wenn eine Testsuite nicht in CI eingebunden ist.
  Jede Regel wurde so überprüft, dass sie bei einem vorbereiteten Verstoß fehlschlägt, ohne den übereinstimmenden Wert auszugeben.
  Die Regeln wurden einzeln mit absichtlich eingefügten Verstößen getestet, ohne den gefundenen Wert auszugeben.
- Eine Dokumentationsprüfung hinzugefügt, `.github/scripts/check_azd_docs.py`, die `azd` Befehle in
  Markdown-Beispielen und GitHub-Actions- `run:` Blöcken anhand der installierten CLI- `--help`auflöst und
  bei unbekannten Unterbefehlen oder Flags fehlschlägt. Sie wird in CI mit den festgelegten Erweiterungsversionen in
  `.github/azd-extensions.txt`und wöchentlich mit der neuesten Version ausgeführt, sodass ein umbenanntes Flag erkannt wird,
  bevor Lernende darauf stoßen. Der letzte lokale Lauf prüfte in einer sauberen azd-Konfiguration, die nur die festgelegten Erweiterungen enthielt, 337 Befehle,
  64 unterschiedliche (ohne veraltete Befehle. Bei einer früheren Prüfung eines) Dokuments
  mit sechs eingebauten Fehlern wurden alle sechs gemeldet.
- Der Modelllebenszyklus wurde dokumentiert und eine wöchentliche Schutzprüfung hinzugefügt. Microsoft Learn führt `gpt-5-codex` als eingestellt
  ab dem 17. März 2027 und `gpt-5.1` ab dem 13. Juli 2027 auf. Daher weisen die README-Datei im Stammverzeichnis und `AGENTS.md` nun darauf hin und
  erläutern, wie auf ein neueres Modell umgestellt werden kann. `.github/scripts/check_model_lifecycle.py` liest den
  Einstellungsplan von Learn, sucht alle in den Quellen genannten Modelle und warnt 180 Tage vor ihrer Einstellung; 60 Tage davor schlägt die Prüfung fehl.
  Sie läuft nach dem Wochenplan und nicht bei Pull Requests. Die Kursmodelle
  selbst bleiben unverändert; vor diesen Terminen muss weiterhin eine Entscheidung getroffen werden.
- Die Lektionen 1–7 wurden mit einem Live-Microsoft-Foundry-Projekt ausgeführt (`gpt-5.1`) und die dabei gefundenen Probleme wurden behoben.
  Der Client in Lektion 7 liest jetzt die A2A-Agent-Karte, bevor er den Server aufruft, und der Server wiederholt die abschließende Antwort nicht mehr.
  Beim ersten Live-Rauchtest antwortete der gehostete Agent aus Lektion 4 auf eine themenfremde Anfrage; daher sind seine Anweisungen zur Eingrenzung strenger und die vollständige Rauchtest-Suite besteht jetzt. Ein
  Beispiel aus Lektion 2, für das ein persönliches GitHub-Token erforderlich ist, wurde nicht ausgeführt. Auch die Schritte für benutzereigenen Speicher und den Capability Host in Lektion 5 wurden nicht live ausgeführt.
  Ein Beispiel aus Lektion 2, für das ein persönliches GitHub-Token erforderlich ist, wurde nicht ausgeführt; auch die Schritte für benutzereigenen
  Speicher und den Capability Host in Lektion 5 wurden nicht live ausgeführt.
- Hinzugefügt [Lektion 9: Agent-Optimierer](./lesson-9-agent-optimizer/README.md) (Vorschau), mit einer
  evaluierungsbasierten Optimierungs- und Kandidatenprüfungsschleife. Der Live-Gewinner verbesserte den gemessenen
  Wert, passte sich aber zu stark an den kleinen Datensatz an. Deshalb verlangt die Lektion vor der Verwendung eine Evaluierung mit zurückgehaltenen Daten.
- Hinzugefügt [Lektion 10: Routinen](./lesson-10-routines/README.md) (Vorschau), mit geplanten und
  ereignisgesteuerten Agent-Ausführungen, Ausführungsverlauf, Lebenszyklusverwaltung und Bereinigung. Einmalige und fünfminütige
  Cron-Routinen wurden live getestet; ereignisgesteuerte Abläufe sind dokumentiert, aber nicht verifiziert.
- Hinzugefügt [Lektion 11: Sprach-Agents](./lesson-11-voice-agents/README.md), mit dem allgemein verfügbaren verwalteten Sprachpfad
  und den Vorschaugrenzen für Echtzeit, Telefonie und verwandte Funktionen. Clients für eingegebenen Text und WAV-Dateien wurden live getestet; ein sauberer
  Client und die Mikrofoneingabe bleiben unverifiziert. `azd deploy` Die Mikrofoneingabe bleibt unverifiziert.
- Hinzugefügt [Lektion 12: Produktionsüberwachung](./lesson-12-production-monitoring/README.md), mit
  Application-Insights-Traces, KQL und kontinuierlicher Evaluierung. Die abschließenden gefilterten Abfragen zu Ausführungen, Volumen und
  Fehlern wurden live erneut ausgeführt und zählen serverseitige Agent-Spans jeweils einmal.
- Hinzugefügt [Lektion 13: CI/CD für Agents](./lesson-13-agent-cicd/README.md), mit GitHub-Actions-Vorlagen
  für Offline-Prüfungen von Pull Requests, Rauchtests in der Staging-Umgebung, Evaluierungsschranken, Hochstufung und Rollback.
  Die Befehle wurden anhand eines Wegwerfprojekts erneut ausgeführt; weder ein von GitHub gehosteter Lauf noch
  `azd pipeline config` wurde ausgeführt.
- Hinzugefügt [Lektion 14: Memory und Skills](./lesson-14-memory-and-skills/README.md) (Vorschau), mit
  konversationsübergreifendem Memory, Benutzerisolierung, Löschen von Memory und versionierten, wiederverwendbaren Skills. Die
  SDK-Workflows wurden live getestet; `azd ai skill` CLI-Vorgänge bleiben unverifiziert.

## 2. Dezember 2026

### Hinzugefügt
- **Auswahl eines Agent-Typs** in Lektion 1: Foundry-Prompt-, sprachbasierte Prompt- und gehostete Agents;
  direkte Responses-API-Aufrufe; deklarative und Custom-Engine-Agents für Microsoft 365 Copilot; sowie
  das Microsoft-Copilot-Harness als Laufzeitoption und nicht als weiterer Agent-Typ.
- Kurze Verbindungen in den Lektionen 4–7 erläutern, warum der Developer Onboarding Agent einen gehosteten
  Agent verwendet, wie Toolboxes verschiedene Agent-Typen umfassen und wie sich integrierte Subagents von vernetzten A2A-Peers unterscheiden.
- Ein Produktionsvergleich, ein Punkt zur Laufzeit-Governance-Checkliste und eine Übung zur Szenario-Klassifizierung
  in Lektion 5 sowie aktuelle Quellenlinks in jeder Lektion.

### Geändert
- Die Aktualisierung wurde anhand der Microsoft-Dokumentation vom **2. Dezember 2026**. überprüft. Das Microsoft-
  Copilot-Harness in Foundry bleibt **(eine Vorschau)**, mit Auswahl nur bei der Erstellung, ohne Unterstützung für
  benutzereigene Modelle und ohne Produktionsempfehlung.
- Das Upgrade von Copilot Studio wurde von der **(Vorschau)**, abgegrenzt, bei dem ein neuer Harness-Agent aus einem
  Standard-Agent erstellt wird, und von Foundrys Laufzeitoption, die nur bei der Erstellung ausgewählt werden kann.
- Veraltete Anleitungen korrigiert: **Azure AI User → Foundry User**, kostenloses/Always-on-Tracing →
  explizit konfigurierte Telemetrie mit möglichen Kosten; „Migration läuft“ → das bereits
  migrierte Beispiel; und Behauptungen zu Code Interpreter → das ausgelieferte reine Modellierungsbeispiel.
- Privates Networking wurde von der grundlegenden Auswahl/des Standardspeichers getrennt: BYO-Virtual-Networking
  unterstützt beides. Die Unterscheidung zwischen Hosted Agent und Capability Host wurde beibehalten.
- Frühere Auszüge aus dem Toolbox-SDK wurden als historisch oder beispielhaft gekennzeichnet und mit aktuellen Verwaltungsanleitungen verknüpft, ohne Codebeispiele oder festgelegte Abhängigkeiten zu ändern. Außerdem wurde klargestellt, dass der Migrationsleitfaden
  die SDK-Signaturen vom Juli dokumentiert und nicht die aktuellen Abhängigkeitsversionen.
  Die README-Datei im Stammverzeichnis wurde aktualisiert: Der Platzhalter für künftige Hosting-Optionen wurde durch eine Übersicht der Agent-Typen ersetzt und die Anleitung zur Einstellung von GitHub Models in die Vergangenheitsform gesetzt.
- Verschobene ChatKit- und A2A-Ressourcenlinks wurden repariert, die Learn-MCP-Dokumentation statt ihres programmgesteuerten Endpunkts verlinkt und ein nicht vorhandener Eintrag zum Implementierungsplan aus Lektion 4 entfernt.
  Die README-Datei im Stammverzeichnis wurde aktualisiert und die Anleitung zur Einstellung von GitHub Models in die Vergangenheitsform gesetzt.
- Verschobene ChatKit- und A2A-Ressourcenlinks wurden repariert, die Learn-MCP-Dokumentation statt ihres
  programmgesteuerten Endpunkts verlinkt und ein nicht vorhandener Eintrag zum Implementierungsplan aus Lektion 4 entfernt.

### Veraltet / Entfernt
- **Deklarative Foundry-Workflows (Vorschau) wurden am 1. Dezember 2026 eingestellt.** Verwenden Sie codebasierte
  Orchestrierung mit Microsoft Agent Framework in einem gehosteten Agent. Dadurch werden Agent-
  Framework-Workflows nicht eingestellt. Siehe die [Migrationsanleitung für den Dienst](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` bleibt eine SDK-Referenz vom Juli 2026 und ist keine Anleitung zu einer Dienständerung.

## 13. Juli 2026

### Hinzugefügt
- **Repository-Hygiene für die öffentliche Freigabe** – gehärtet `.gitignore` mit einem eigenen Abschnitt für
  Python- / Notebooks, / Geheimnisse und / Betriebssysteme (sowie Varianten von Umgebungsdateien, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)wobei alle `*.env.example`
  Dateien unter Versionskontrolle blieben. Hinzugefügt wurden dieses `CHANGELOG.md`Protokoll, ein `AGENTS.md` Leitfaden für Mitwirkende,/Agent-Leitfaden und Skills des Kurses
  Dateien.

### Geändert
- Das Repository wurde für die öffentliche Freigabe vorbereitet: persönliche Kennungen und Kennungen aus Live-Umgebungen wurden aus veröffentlichten Dokumenten entfernt, darunter Namen von
  (Konten, Projekten, Ressourcengruppen und Identitäten) ; außerdem wurde der interne Bericht zur
  Modernisierung/und Lückenanalyse aus dem Repository entfernt (und seine für Lernende bestimmte Zusammenfassung in dieses
  Änderungsprotokoll verschoben.).

## [2026 Foundry modernisation]

Eine vollständige technische, terminologische und curriculare Überarbeitung, die den Kurs an die
**Microsoft Foundry 2026** Plattform anpasst. Siehe `MIGRATION-GUIDE.md` die Details zur Migration auf Codeebene.

### Hinzugefügt
- **Lektion 5 – Gehostete Agents in der Produktion** (`lesson-5-hosted-agents-production/`): Hosted Agents und
  Capability Hosts, benutzereigene Cosmos-DB- / Speicherung, / AI Search, Memory und Thread-Persistenz,
  Genehmigungsworkflows für gehostetes MCP und eine Governance-Checkliste.
- **Lektion 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): Tools einmal definieren und zentral verwalten,
  sowie ein ausführbares Beispiel zur Verwendung (`toolbox_agent.py`) einer Toolbox über einen
  einzigen MCP-Endpunkt.
- **Lektion 7 – Multi-Agent und A2A** (`lesson-7-multi-agent-a2a/`): einen Agent über das offene
  Agent-to-Agent- (A2A-) Protokoll bereitstellen (`a2a_server.py`) und einen Remote-Agent als Peer verwenden
  (`a2a_client.py`). Live vollständig durchgehend validiert.
- **Task Recommendation Agent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  setzt Szenario 2 aus Lektion 1 mit dem Remote-MCP-Server von GitHub als Tool um.
- **Einrichtungsskript für den Vektorspeicher** (`setup_vector_store.py`): erstellt und füllt den Vektorspeicher,
  von dem der Agent für die Mitarbeitersuche abhängt (und auf den zuvor verwiesen wurde, der aber fehlte.).
- **CI-Smoke-Test + statisches Gate** (`.github/workflows/smoke-test-hosted-agent.yml`): Ein `static` Job läuft
  `py_compile` und markdown-link-check bei jedem PR/Push; ein `smoke` Job führt den AI Smoke Test aus
  Aktion für einen bereitgestellten gehosteten Agenten (OIDC, `workflow_dispatch`).
- **Voraussetzungen und Einrichtungsanleitung** zu jeder Lektion und zur README im Stammverzeichnis hinzugefügt
  (Python 3.12+, `az login`, Modellhinweise, Kosten und Bereinigung).
- **Neues Vorzeigedokument**: `MIGRATION-GUIDE.md`.

### Geändert
- **Umbenennung**: *Azure AI Foundry* → **Microsoft Foundry** im gesamten Kurs.
- **SDK-Migration** auf die aktuelle Oberfläche des Microsoft Agent Framework umgestellt – die Beispiele verwenden jetzt
  `agent-framework` `1.2.0` mit `FoundryChatClient` und der **Responses API**, und ersetzen damit die
  früheren `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` Muster.
- **Fixierte Abhängigkeiten**: `requirements.txt` fixiert jetzt `agent-framework`, `agent-framework-foundry`
  und verwandte Pakete, statt nicht fixierte Vorabversionen zu installieren, wodurch die Beispiele reproduzierbar werden.
- **Umgebungsvariablen** angeglichen in `deploy.py`, `agent.yaml`, `main.py` und den
  `.env.example` Dateien.
- README-Architekturdiagramme und der Agenten/Szenariokatalog wurden an den ausgelieferten Code angepasst.

### Behoben
- Den defekten Link in der README im Stammverzeichnis zu Lektion 4 korrigiert (`lesson-4-agentdeployment`).
- Die zuvor leere README für Lektion 3 verfasst (Evaluierungen + Observability).
- Das veraltete `asyncio.get_event_loop().run_until_complete` Muster im
  Agenten für Lernempfehlungen ersetzt.

### Veraltet / Entfernt
- Jegliche Verwendung der eingestellten **GPT-4o / GPT-4.1** Modelle. Chat- und Evaluierungsbeispiele verwenden jetzt
  **gpt-5.1**; Programmierbeispiele verwenden **gpt-5-codex**.
- Dokumentiert, dass **GitHub Models** eingestellt wird (30. Juli 2026); der Kurs stellt alle Modelle
  über Microsoft Foundry bereit und ist nicht von GitHub Models abhängig.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->