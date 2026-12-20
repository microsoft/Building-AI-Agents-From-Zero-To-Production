# KI-Agenten von Grund auf bis zur Produktion entwickeln

![KI-Agenten von Grund auf bis zur Produktion entwickeln](../../translated_images/de/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Mehrsprachige Unterstützung

#### Übersetzungen gepflegt mit [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabisch](../ar/README.md) | [Bengalisch](../bn/README.md) | [Bulgarisch](../bg/README.md) | [Birmanisch (Myanmar)](../my/README.md) | [Chinesisch (Vereinfacht)](../zh-CN/README.md) | [Chinesisch (Traditionell, Hongkong)](../zh-HK/README.md) | [Chinesisch (Traditionell, Macau)](../zh-MO/README.md) | [Chinesisch (Traditionell, Taiwan)](../zh-TW/README.md) | [Kroatisch](../hr/README.md) | [Tschechisch](../cs/README.md) | [Dänisch](../da/README.md) | [Niederländisch](../nl/README.md) | [Estnisch](../et/README.md) | [Finnisch](../fi/README.md) | [Französisch](../fr/README.md) | [Deutsch](./README.md) | [Griechisch](../el/README.md) | [Hebräisch](../he/README.md) | [Hindi](../hi/README.md) | [Ungarisch](../hu/README.md) | [Indonesisch](../id/README.md) | [Italienisch](../it/README.md) | [Japanisch](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreanisch](../ko/README.md) | [Litauisch](../lt/README.md) | [Malaiisch](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalesisch](../ne/README.md) | [Nigerianisches Pidgin](../pcm/README.md) | [Norwegisch](../no/README.md) | [Persisch (Farsi)](../fa/README.md) | [Polnisch](../pl/README.md) | [Portugiesisch (Brasilien)](../pt-BR/README.md) | [Portugiesisch (Portugal)](../pt-PT/README.md) | [Panjabi (Gurmukhi)](../pa/README.md) | [Rumänisch](../ro/README.md) | [Russisch](../ru/README.md) | [Serbisch (Kyrillisch)](../sr/README.md) | [Slowakisch](../sk/README.md) | [Slowenisch](../sl/README.md) | [Spanisch](../es/README.md) | [Suaheli](../sw/README.md) | [Schwedisch](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thailändisch](../th/README.md) | [Türkisch](../tr/README.md) | [Ukrainisch](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamesisch](../vi/README.md)

> **Lieber lokal klonen??**
>
> Dieses Repository enthält Übersetzungen in über 50 Sprachen, wodurch der Download erheblich größer wird. Klone es ohne Übersetzungen mithilfe eines Sparse-Checkouts:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Damit erhältst du alles, was du für den Kurs brauchst, und der Download ist deutlich schneller.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Ein Kurs zu den Grundlagen des Entwicklungslebenszyklus von KI-Agenten

[![GitHub-Lizenz](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub-Mitwirkende](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-Issues](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-Pull-Requests](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Pull Requests willkommen](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Erste Schritte

Dieser Kurs umfasst Lektionen zu den Grundlagen der Entwicklung und Bereitstellung von KI-Agenten.

Jede Lektion baut auf der vorherigen auf. Wir empfehlen daher, am Anfang zu beginnen und den Kurs bis zum Ende durchzuarbeiten.

Wenn du mehr über Themen rund um KI-Agenten erfahren möchtest, sieh dir den [Kurs „KI-Agenten für Einsteiger“](https://aka.ms/ai-agents-beginners).

### Lerne andere Teilnehmende kennen und erhalte Antworten auf deine Fragen

Wenn du nicht weiterkommst oder Fragen zur Entwicklung von KI-Agenten hast, tritt unserem dafür vorgesehenen Discord-Kanal im [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Was du benötigst

Die Lektionen 1 und 5 befassen sich mit Design- und Produktionsentscheidungen. Die übrigen Lektionen enthalten ausführbare Beispiele. Du kannst dieses Repository [forken](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) und so eine eigene Kopie erstellen.

Dieser Kurs verwendet derzeit Folgendes:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — ein Projekt mit einem bereitgestellten **Modell der GPT-5-Serie** Modell (zum Beispiel `gpt-5.1`). Verwende **nicht** die eingestellten Modelle GPT-4o / und GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — melde dich mit `az login` an, bevor du ein Beispiel ausführst
- **Python 3.12 oder höher**

Vergewissere dich vor dem Start, dass du Zugriff auf diese Dienste hast.

**Modelllebenszyklus:** Die Einstellung von Foundry-Modellen erfolgt nach einem veröffentlichten Zeitplan. Am 10. Dezember 2026 führt Microsoft Learn für `gpt-5-codex` (das Modell des Coding-Agenten) als Einstellungsdatum den **17. März 2027** und für `gpt-5.1` den **13. Juli 2027**; auf. Neuere Modelle der Reihen GPT-5 und GPT-6 sind allgemein verfügbar. Die meisten Text-Agent-Beispiele lesen den Bereitstellungsnamen aus einer Umgebungsvariablen wie `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` oder `MODEL_DEPLOYMENT`; einige erfordern diese Variable, während andere einen Standardwert verwenden. Um zu einem neueren Modell zu wechseln, stelle es bereit und ändere die Variable des Beispiels oder die gespeicherte Agentenkonfiguration. Einige Manifeste legen ein Modell direkt fest, darunter das Manifest aus Lektion 8: `azure.yaml`. Prüfe den [Zeitplan zur Einstellung von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) vor dem Start. Eine wöchentliche CI-Prüfung warnt, wenn ein in diesem Kurs genanntes Modell kurz vor der Einstellung steht.

### In einem Container entwickeln

Die [devcontainer-Konfiguration](../../.devcontainer/devcontainer.json) verwendet das öffentliche Image
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` und stellt Python 3.12,
Node.js 22, Azure CLI und Azure Developer CLI (`azd`), Docker CLI sowie Python- und Bicep-Erweiterungen
für VS Code bereit. Sie funktioniert auch in GitHub Codespaces. Das `3-` Präfix legt die Hauptversion des
Images fest; `3.12` legt die Python-Version fest, die von der CI des Kurses verwendet wird.
Für die Container-Einrichtung sind weder eine private Registry noch eine Azure-Anmeldung erforderlich.

1. Installiere für die lokale Entwicklung Docker Desktop (oder eine andere Docker-kompatible Laufzeitumgebung) und die VS-Code-Erweiterung **Dev Containers** , und starte anschließend Docker.
2. Öffne dieses Repository in VS Code und führe **Dev Containers: Im Container erneut öffnen** über die Befehlspalette aus oder erstelle einen Codespace für das Repository.
3. Warte, bis die Einrichtung die Python-Anforderungen im Stammverzeichnis installiert hat, und verwende `/home/vscode/.venvs/course`, das automatisch für Python und neue Terminals ausgewählt wird. Aktiviere keine virtuelle Umgebung, die auf deinem Hostbetriebssystem erstellt wurde.
4. Erstelle eine `.env` im Stammverzeichnis auf Basis von [`.env.example`](../../.env.example), behalte dabei alle vorhandenen Werte bei und trage die Einstellungen für dein Microsoft-Foundry-Projekt und -Modell ein.
5. Melde dich im Containerterminal mit `az login --use-device-code`an. Führe für Bereitstellungslektionen außerdem `azd auth login --use-device-code`.

aus. Befolge die Anweisungen der Lektion, um Beispiele auszuführen. Die DevUI-Ports **8090-8096**, der A2A-
Server-Port **9000**, und die ChatKit-Ports **3000** sowie **8001** werden automatisch weitergeleitet.
Während der Container-Einrichtung werden keine Agenten gestartet und keine Azure-Ressourcen bereitgestellt.

Für Lektion 4 werden zusätzliche Abhängigkeiten für Backend, gehosteten Agenten und Frontend benötigt. Befolge die
[Einrichtungsanweisungen](./lesson-4-agentdeployment/README.md)und verwende separate
virtuelle Umgebungen für die Python-Komponenten, damit jede ihre eigenen Anforderungen nutzt.
Installiere Frontend-Pakete mit `npm ci`
im Frontend-Verzeichnis.

Mit Python 3.12 im Dev-Container lassen sich die Kursbeispiele und ChatKit ausführen. Für die
gehostete Laufzeit selbst verwendest du die Dockerfile mit Python 3.13 oder die `azd` Quell-
Bereitstellung der Lektion; beide wählen die Laufzeit unabhängig vom Dev-Container aus.

Wenn du GitHub Codespaces im Browser verwendest, starte das Frontend aus diesem Verzeichnis
und erlaube explizit den weitergeleiteten Hostnamen, indem du
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Der Container kann auf den Docker-Daemon des Hosts zugreifen, um Images für Lektion 4 zu erstellen. Öffne darin nur
vertrauenswürdige Repositorys, da der Docker-Zugriff die Kontrolle über den Docker-Daemon des Hosts ermöglicht.
Azure-Anmeldedaten werden nicht von deinem Host eingebunden. Melde dich nach dem Neuerstellen des Containers erneut darin an.
Vorhandene `.env` Dateien werden bei der Container-Einrichtung niemals überschrieben.

> **💰 Kosten und Bereinigung.** In den praktischen Lektionen werden echte Azure-Ressourcen erstellt – ein Microsoft-Foundry-
> Projekt, eine Modellbereitstellung, ein Vektorspeicher sowie (in den Lektionen 4–6) gehostete Agenten und Toolboxes.
> Solange diese Ressourcen vorhanden sind, können Kosten entstehen. Lösche nach einer Lektion – oder nach dem Kurs – die
> Ressourcen, die du nicht mehr benötigst. Am einfachsten ist es, alles in eine dedizierte Ressourcengruppe zu legen
> und nach Abschluss die gesamte Gruppe zu löschen:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Du kannst einzelne Agenten, Vektorspeicher und Toolboxes auch über das Foundry-Portal löschen.

> **Hinweis zu Modellen.** Dieser Kurs stellt alle Modelle über **Microsoft Foundry**. bereit. Er **verwendet**
> nicht *GitHub Models,*, dessen Dienst am **30. Juli 2026** eingestellt wurde – Microsoft Foundry ist der offizielle Migrationspfad. Wenn du älteren Code hast, der GitHub Models aufruft, verweise ihn stattdessen auf eine Modellbereitstellung in Foundry.
> Wenn dein älterer Code GitHub Models aufruft, verweise ihn stattdessen auf eine Foundry-
> Modellbereitstellung.

Beginne mit [Agententyp auswählen](./lesson-1-agent-design/README.md#choosing-an-agent-type)
, um Foundry-Prompt- und gehostete Agenten, das Microsoft-Copilot-Harness **(in der Vorschau)** in
Foundry und Microsoft-365-Copilot-Agenten miteinander zu vergleichen. Im Kurs verbleibt die
Logik des Developer Onboarding Agent in deinem Code, während Foundry dessen Hosting in der Produktion übernimmt.

Um den Unterschied im Code zu sehen, führe das [Labor zu gespeicherten Prompt-Agenten und verwalteten Harnesses](./lesson-2-agent-development/saved-agents/README.md)aus. Der standardmäßige Prompt-Agent gibt eine Onboarding-Checkliste zurück. Das Harness-Beispiel speichert sie in einem Konversationsarbeitsbereich und liest sie im nächsten Schritt wieder aus. Verwende stattdessen [Lektion 4,](./lesson-4-agentdeployment/README.md) wenn Foundry deinen eigenen Python-Prozess ausführen soll. Prüfe die [Verfügbarkeitstabelle von Foundry,](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) bevor du ein Modell, ein Tool oder eine Laufzeitumgebung in der Vorschau auswählst.

## 🗃️ Lektionen

| **Lektion**         | **Beschreibung**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentendesign](./lesson-1-agent-design/README.md)       | Eine Einführung in unseren Anwendungsfall „Developer Onboarding Agent“ und die Entwicklung effektiver Agenten  |
| [Agentenentwicklung](./lesson-2-agent-development/README.md)  | Mit dem Microsoft Agent Framework (MAF)eine Gruppe spezialisierter Agenten erstellen, die neuen Entwicklerinnen und Entwicklern den Einstieg erleichtern.       |
| [Agentenbewertungen](./lesson-3-agent-evals/README.md)  | Mit Microsoft Foundry herausfinden, wie gut unsere KI-Agenten funktionieren und wie sie verbessert werden können. |
| [Agentenbereitstellung](./lesson-4-agentdeployment/README.md)   | Mit gehosteten Agenten von Microsoft Foundry und OpenAI ChatKit erfahren, wie ein KI-Agent in der Produktion bereitgestellt wird.       |
| [Gehostete Agenten in der Produktion](./lesson-5-hosted-agents-production/README.md)   | Einen gehosteten Agenten produktionsreif für Unternehmen machen: gehostete Agenten im Vergleich zu Capability Hosts, eigener Speicher, Arbeitsspeicher und Governance.       |
| [Microsoft-Toolbox](./lesson-6-toolbox/README.md)   | Definiere Tools einmal und verwalte sie zentral: Erstelle eine Toolbox, nutze sie über einen einzigen MCP-Endpunkt von einem Agenten aus und versioniere Tools sicher.       |
| [Multi-Agent & A2A](./lesson-7-multi-agent-a2a/README.md)   | Stelle Agenten als vernetzte Dienste zusammen: Stelle einen Agenten über das offene Agent-to-Agent (A2A) -Protokoll bereit und nutze einen Remote-Agenten als Peer.       |
| [Gehostete Agenten auf deinem eigenen AKS (Vorschau)](./lesson-8-hosted-agents-on-aks/README.md)   | Führe einen gehosteten Agenten auf einem Kubernetes-Cluster aus, den du betreibst: eigenes AKS, gemeinsames Betriebsmodell, Cluster-Vorabprüfung und Bereitstellungsanleitung.       |
| [Agent Optimizer (Vorschau)](./lesson-9-agent-optimizer/README.md)   | Verbessere einen Agenten mit einem evaluierungsbasierten Prozess: Bewerte eine Baseline, lass den Agent Optimizer Kandidaten vorschlagen und prüfe und übernimm anschließend den besten.       |
| [Routinen (Vorschau)](./lesson-10-routines/README.md)   | Führe einen Agenten nach einem Zeitplan oder als Reaktion auf ein Ereignis aus, lies den Ausführungsverlauf und lösche Routinen, damit sie keine Tokens mehr verbrauchen.       |
| [Sprachagenten](./lesson-11-voice-agents/README.md)   | Gib einem Agenten eine Stimme: Erstelle einen verwalteten Sprachagenten, sprich ohne Mikrofon über Python mit ihm und behandle den Ereignisablauf, die Latenz und die Sicherheit.       |
| [Produktionsüberwachung](./lesson-12-production-monitoring/README.md)   | Betreibe einen Agenten nach dem Start: Sende Traces an Application Insights, frage sie mit KQL ab und bewerte Live-Traffic mit kontinuierlicher Evaluierung (Vorschau).       |
| [CI/CD für Agenten](./lesson-13-agent-cicd/README.md)   | Verhindere Rückschritte bei Agenten: Führe Evaluierungen und Smoke-Tests in GitHub Actions aus und überführe eine getestete Version in die Produktion.       |
| [Speicher und Skills (Vorschau)](./lesson-14-memory-and-skills/README.md)   | Gib einem Agenten ein Langzeitgedächtnis über mehrere Unterhaltungen hinweg und erstelle wiederverwendbare, versionierte Skills, die du Agenten zuordnest.       |


## Beispiele überprüfen

Der [Kursvalidierungsworkflow](../../.github/workflows/smoke-test-hosted-agent.yml) wird bei Pull Requests, Pushes an `main`und wöchentlich ausgeführt. Der wöchentliche Lauf erkennt Änderungen außerhalb dieses Repositorys, darunter Abhängigkeiten, neue Versionen der azd- oder Foundry-Erweiterungen und verschobene Dokumentation. Diese Jobs benötigen Netzwerkzugriff, um Pakete zu installieren, aber **kein Azure-Konto, keine Modellbereitstellung, kein PAT und kein echtes `.env`**.

| Prüfung | Lokal reproduzieren |
| --- | --- |
| Verhalten der Python-Beispiele und SDK-Kompatibilität | Verwende eine **separate virtuelle Umgebung** im Stammverzeichnis des Repositorys (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, passend zur Laufzeit)und `lesson-4-agentdeployment/chatkit-server` (3.12). Führe in jeder Umgebung `python -m pip install -r requirements.txt`, `python -m pip check`und anschließend `python -m unittest discover -v -s tests`. |
| Dev-Container | CI erstellt die vollständige `.devcontainer` Konfiguration einschließlich ihrer Features und `postCreateCommand`und führt anschließend `python -m pip check` sowie die Root-Testsuite als `vscode` in der virtuellen Kursumgebung aus. Um dies zu reproduzieren, erstelle den Dev-Container in VS Code oder Codespaces neu und führe diese Prüfungen in seinem Terminal aus. Die Vertragstests des Repositorys erfordern außerdem, dass die Python-Version mit der CI-Matrix des Kurses übereinstimmt. |
| Repository-Verträge | Teil der Root-Suite (`tests/test_repository_contracts.py`). Der Test schlägt fehl, wenn eine azd-Definition auf einen fehlenden Einstiegspunkt, eine fehlende Dockerfile oder einen fehlenden Projektordner verweist, eine undokumentierte Variable ausliest oder eine Testsuite enthält, die CI nicht ausführt. Außerdem durchsucht er die Quellen nach veralteten Modellen, Legacy-Clients sowie aktiven Kennungen oder Geheimnissen. |
| ChatKit-Frontend | Führe `lesson-4-agentdeployment/chatkit-server/frontend`aus und dann `npm ci` sowie `npm run build` mit Node.js 22. |
| Bereitstellungspaketierung | CI kompiliert das optionale Registry-Bicep, erstellt die Docker-Images des gehosteten Agenten aus Lektion 4 und des AKS-Agenten aus Lektion 8 anhand ihrer fixierten Anforderungen und prüft `/readiness` bei jedem. Es führt `azd ai agent doctor --local-only` mit einem nicht routbaren Testendpunkt bei jedem `azure.yaml` im Kurs (gehosteten, verwalteten Harness und [auf AKS gehosteten](./lesson-8-hosted-agents-on-aks/README.md) heute)aus. Pull Requests verwenden fixierte azd- und Erweiterungsversionen (`.github/azd-extensions.txt`); beim wöchentlichen Lauf werden außerdem die neuesten Versionen mit `azd ext install microsoft.foundry`installiert. Es wird kein Agent bereitgestellt. |
| Workflow-Syntax | CI führt actionlint für den Kursworkflow sowie die Bereitstellungs- und Evaluierungsvorlagen aus Lektion 13 aus. Führe lokal `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentierte azd-Befehle | `python .github/scripts/check_azd_docs.py` prüft Markdown-Beispiele und GitHub-Actions `run:` -Blöcke und schlägt fehl, wenn ein `azd` Befehl, Unterbefehl oder Flag in der installierten CLI nicht vorhanden ist. Führe es nach der Installation der unter `.github/azd-extensions.txt`aufgeführten Erweiterungen aus; eine Anmeldung ist nicht erforderlich. |
| Modelllebenszyklus | Beim wöchentlichen Lauf `python .github/scripts/check_model_lifecycle.py` werden alle in den Quellen genannten Modelle mit [dem Zeitplan für die Außerbetriebnahme in Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)verglichen. Es warnt 180 Tage vor der Außerbetriebnahme und schlägt 60 Tage vorher fehl. |
| Dokumentation und Syntax | CI kompiliert nachverfolgte Python-Dateien und überprüft lokale Pfade, Anker und öffentliche Links im Markdown der Quellen. Generierte Übersetzungen werden nicht bearbeitet. |

**Was Azure erfordert:** Lokale Prüfungen können nicht feststellen, ob ein Modell in deiner Region verfügbar ist, eine Identität deine Daten lesen kann oder ein Agent eine hilfreiche Antwort gibt. Um eine **bestehende** Bereitstellung mit einem Smoke-Test zu prüfen, führe **Foundry-Kursvalidierung → Workflow ausführen** unter `main`aus. Wähle `hosted`, `prompt`oder `harness` und gib den entsprechenden Agentennamen an. Die Eingabeaufforderung/Der Harness-Test überprüft die gespeicherte Laufzeitumgebung, sendet eine Eingabeaufforderung über den agentenbezogenen Responses-Endpunkt, verlangt einen abgeschlossenen Durchlauf mit nicht leerem Text und bereinigt die Unterhaltung. Beim gehosteten Test werden die [Smoke-Testfälle aus Lektion 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)verwendet. Keiner der beiden Jobs stellt einen Agenten bereit.

Konfiguriere die Repository-Variable `FOUNDRY_PROJECT_ENDPOINT`und die Geheimnisse `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` und `AZURE_SUBSCRIPTION_ID` für eine [mit OIDC föderierte GitHub-Identität](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) mit **Foundry User** -Zugriff auf das Testprojekt. Modell- und Toolaufrufe können Kosten verursachen. Verwende [Lektion 3](./lesson-3-agent-evals/README.md) für die Qualitätsbewertung; ein erfolgreicher Smoke-Test ist keine Qualitätsbewertung.

## 🎒 Weitere Kurse

Unser Team erstellt weitere Kurse! Sieh dir Folgendes an:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j für Einsteiger](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js für Einsteiger](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain für Einsteiger](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenten
[![AZD für Einsteiger](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI für Einsteiger](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP für Einsteiger](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![KI-Agenten für Einsteiger](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generative-KI-Reihe
[![Generative KI für Einsteiger](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative KI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative KI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative KI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Grundlagen
[![Maschinelles Lernen für Einsteiger](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Data Science für Einsteiger](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![KI für Einsteiger](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersicherheit für Einsteiger](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webentwicklung für Einsteiger](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT für Einsteiger](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-Entwicklung für Einsteiger](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-Reihe
[![Copilot für KI-gestütztes Pair Programming](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot-Abenteuer für C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-Abenteuer](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Mitwirken

Dieses Projekt freut sich über Beiträge und Vorschläge. Für die meisten Beiträge musst du einer
Contributor License Agreement ((CLA)) zustimmen, in dem du erklärst, dass du das Recht hast und tatsächlich gewährst, uns
die Rechte zur Nutzung deines Beitrags einzuräumen. Weitere Informationen findest du unter <https://cla.opensource.microsoft.com>.

Wenn du einen Pull Request einreichst, stellt ein CLA-Bot automatisch fest, ob du
ein CLA bereitstellen musst, und kennzeichnet den PR entsprechend ((z. B. mit einer Statusprüfung oder einem Kommentar)). Folge einfach den Anweisungen
des Bots. Dies musst du nur einmal für alle Repositorys erledigen, die unser CLA verwenden.

Dieses Projekt hat den [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
übernommen. Weitere Informationen findest du in den [FAQ zum Code of Conduct](https://opensource.microsoft.com/codeofconduct/faq/) oder
wende dich mit weiteren Fragen oder Anmerkungen an [opencode@microsoft.com](mailto:opencode@microsoft.com) .

## Marken

Dieses Projekt kann Marken oder Logos für Projekte, Produkte oder Dienste enthalten. Die autorisierte Verwendung von Microsoft-
Marken oder -Logos unterliegt den
[Richtlinien zu Marken und Markenauftritt von Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
und muss diesen entsprechen. Die Verwendung von Microsoft-Marken oder -Logos in modifizierten Versionen dieses Projekts darf keine Verwirrung stiften und keine Unterstützung durch Microsoft suggerieren.
Jede Verwendung von Marken oder Logos Dritter unterliegt den Richtlinien der jeweiligen Dritten.

## Hilfe erhalten

Wenn du nicht weiterkommst oder Fragen zur Entwicklung von KI-Apps hast, tritt bei:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Wenn du Produktfeedback hast oder beim Entwickeln auf Fehler stößt, besuche:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->