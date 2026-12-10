# KI-Agenten von Grund auf bis zur Produktion entwickeln

![KI-Agenten von Grund auf bis zur Produktion](../../translated_images/de/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Mehrsprachige Unterstützung

#### Übersetzungen, gepflegt mit [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabisch](../ar/README.md) | [Bengalisch](../bn/README.md) | [Bulgarisch](../bg/README.md) | [Birmanisch (Myanmar)](../my/README.md) | [Chinesisch (vereinfacht)](../zh-CN/README.md) | [Chinesisch (traditionell, Hongkong)](../zh-HK/README.md) | [Chinesisch (traditionell, Macau)](../zh-MO/README.md) | [Chinesisch (traditionell, Taiwan)](../zh-TW/README.md) | [Kroatisch](../hr/README.md) | [Tschechisch](../cs/README.md) | [Dänisch](../da/README.md) | [Niederländisch](../nl/README.md) | [Estnisch](../et/README.md) | [Finnisch](../fi/README.md) | [Französisch](../fr/README.md) | [Deutsch](./README.md) | [Griechisch](../el/README.md) | [Hebräisch](../he/README.md) | [Hindi](../hi/README.md) | [Ungarisch](../hu/README.md) | [Indonesisch](../id/README.md) | [Italienisch](../it/README.md) | [Japanisch](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreanisch](../ko/README.md) | [Litauisch](../lt/README.md) | [Malaiisch](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalesisch](../ne/README.md) | [Nigerianisches Pidgin](../pcm/README.md) | [Norwegisch](../no/README.md) | [Persisch (Farsi)](../fa/README.md) | [Polnisch](../pl/README.md) | [Portugiesisch (Brasilien)](../pt-BR/README.md) | [Portugiesisch (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumänisch](../ro/README.md) | [Russisch](../ru/README.md) | [Serbisch (Kyrillisch)](../sr/README.md) | [Slowakisch](../sk/README.md) | [Slowenisch](../sl/README.md) | [Spanisch](../es/README.md) | [Swahili](../sw/README.md) | [Schwedisch](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thailändisch](../th/README.md) | [Türkisch](../tr/README.md) | [Ukrainisch](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamesisch](../vi/README.md)

> **Möchtest du lieber lokal klonen?**
>
> Dieses Repository enthält Übersetzungen in über 50 Sprachen, wodurch sich die Downloadgröße deutlich erhöht. Um ohne Übersetzungen zu klonen, verwende Sparse Checkout:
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
> Damit erhältst du alles, was du für den Kurs benötigst, und der Download ist deutlich schneller.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Ein Kurs, der dir die Grundlagen des Entwicklungszyklus von KI-Agenten vermittelt

[![GitHub-Lizenz](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub-Mitwirkende](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-Issues](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-Pull Requests](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PRs willkommen](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Erste Schritte

Dieser Kurs umfasst Lektionen zu den Grundlagen der Entwicklung und Bereitstellung von KI-Agenten.

Jede Lektion baut auf der vorherigen auf. Deshalb empfehlen wir, am Anfang zu beginnen und den Kurs bis zum Ende durchzuarbeiten.

Wenn du mehr über KI-Agenten erfahren möchtest, kannst du dir den [Kurs „KI-Agenten für Einsteiger“](https://aka.ms/ai-agents-beginners) ansehen.

### Triff andere Lernende und erhalte Antworten auf deine Fragen

Wenn du nicht weiterkommst oder Fragen zur Entwicklung von KI-Agenten hast, besuche unseren speziellen Discord-Kanal auf dem [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Was du benötigst

Zu jeder Lektion gehört ein eigenes Codebeispiel, das du lokal ausführen kannst. Du kannst dieses Repository [forken](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork), um eine eigene Kopie zu erstellen.

Dieser Kurs verwendet derzeit Folgendes:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — ein Projekt mit einem bereitgestellten Modell der **GPT-5-Serie** (zum Beispiel `gpt-5.1`). Verwende **nicht** die ausgemusterten Modelle GPT-4o / GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — melde dich mit `az login` an, bevor du ein Beispiel ausführst
- **Python 3.12 oder höher**

Stelle sicher, dass du Zugriff auf diese Dienste hast, bevor du beginnst.

> **💰 Kosten und Bereinigung.** In den praktischen Lektionen werden echte Azure-Ressourcen erstellt — ein Microsoft Foundry
>-Projekt, eine Modellbereitstellung, ein Vektorspeicher sowie (in den Lektionen 4–6) gehostete Agenten und Toolboxes.
> Während ihrer Laufzeit können dadurch Kosten entstehen. Wenn du eine Lektion — oder den Kurs — abschließt, lösche die
> Ressourcen, die du nicht mehr benötigst. Am einfachsten legst du alles in einer dedizierten Ressourcengruppe ab
> und löschst die gesamte Gruppe, wenn du fertig bist:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Du kannst einzelne Agenten, Vektorspeicher und Toolboxes auch über das Foundry-Portal löschen.

> **Hinweis zu Modellen.** Dieser Kurs stellt alle Modelle über **Microsoft Foundry** bereit. Er verwendet **nicht**
> *GitHub Models*, dessen Einstellung für den **30. Juli 2026** vorgesehen ist — Microsoft Foundry ist der
> offizielle Migrationspfad. Wenn du älteren Code hast, der GitHub Models aufruft, richte ihn stattdessen auf eine Foundry-
> Modellbereitstellung aus.

Weitere Optionen für das Hosten von Modellen und Dienste folgen in Kürze. 

## 🗃️ Lektionen

| **Lektion**         | **Beschreibung**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentendesign](./lesson-1-agent-design/README.md)       | Einführung in unseren Anwendungsfall „Onboarding für Entwickler“ und in die Gestaltung effektiver Agenten  |
| [Agentenentwicklung](./lesson-2-agent-development/README.md)  | Entwickle mithilfe des Microsoft Agent Framework (MAF) eine Gruppe spezialisierter Agenten, die neuen Entwicklern beim Onboarding helfen.       |
| [Agentenbewertungen](./lesson-3-agent-evals/README.md)  | Ermittle mithilfe von Microsoft Foundry, wie gut unsere KI-Agenten funktionieren und wie sie verbessert werden können. |
| [Agentenbereitstellung](./lesson-4-agentdeployment/README.md)   | Erfahre mithilfe gehosteter Agenten von Microsoft Foundry und OpenAI ChatKit, wie du einen KI-Agenten in einer Produktionsumgebung bereitstellst.       |
| [Gehostete Agenten in der Produktion](./lesson-5-hosted-agents-production/README.md)   | Überführe einen gehosteten Agenten in den Unternehmenseinsatz: gehostete Agenten im Vergleich zu Capability Hosts, eigener Speicher, Arbeitsspeicher und Governance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definiere Tools einmal und verwalte sie zentral: Erstelle eine Toolbox, nutze sie über einen MCP-Endpunkt in einem Agenten und versioniere Tools sicher.       |
| [Multi-Agenten und A2A](./lesson-7-multi-agent-a2a/README.md)   | Stelle Agenten als vernetzte Dienste zusammen: Mache einen Agenten über das offene Agent-to-Agent-Protokoll (A2A) verfügbar und nutze einen entfernten Agenten als Peer.       |


## 🎒 Weitere Kurse

Unser Team erstellt weitere Kurse! Sieh sie dir an:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j für Einsteiger](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js für Einsteiger](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain für Einsteiger](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenten
[![AZD für Einsteiger](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge-KI für Einsteiger](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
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
[![ML für Einsteiger](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Datenwissenschaft für Einsteiger](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![KI für Einsteiger](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersicherheit für Einsteiger](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webentwicklung für Einsteiger](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT für Einsteiger](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-Entwicklung für Einsteiger](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-Reihe
[![Copilot für KI-gestütztes Programmieren](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot für C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-Abenteuer](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Mitwirken

Dieses Projekt freut sich über Beiträge und Vorschläge. Für die meisten Beiträge musst du einer
Contributor License Agreement (CLA) zustimmen, in dem du erklärst, dass du berechtigt bist, uns die Rechte zur Nutzung deines Beitrags zu gewähren, und dies auch tatsächlich tust.
Einzelheiten findest du unter <https://cla.opensource.microsoft.com>.

Wenn du einen Pull Request einreichst, stellt ein CLA-Bot automatisch fest, ob du ein
CLA bereitstellen musst, und versieht den PR entsprechend (z. B. mit einer Statusprüfung oder einem Kommentar). Folge einfach den Anweisungen
des Bots. Dies musst du nur einmal für alle Repositories tun, die unser CLA verwenden.

Dieses Projekt hat den [Verhaltenskodex für Open Source von Microsoft](https://opensource.microsoft.com/codeofconduct/) übernommen.
Weitere Informationen findest du in den [FAQ zum Verhaltenskodex](https://opensource.microsoft.com/codeofconduct/faq/) oder
wende dich bei weiteren Fragen oder Kommentaren an [opencode@microsoft.com](mailto:opencode@microsoft.com).

## Marken

Dieses Projekt kann Marken oder Logos für Projekte, Produkte oder Dienste enthalten. Die autorisierte Verwendung von Microsoft-
Marken oder -Logos unterliegt den
[Marken- und Markenrichtlinien von Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general) und muss diese befolgen.
Die Verwendung von Marken oder Logos von Microsoft in modifizierten Versionen dieses Projekts darf keine Verwirrung stiften oder eine Unterstützung durch Microsoft suggerieren.
Jede Verwendung von Marken oder Logos Dritter unterliegt den Richtlinien der jeweiligen Dritten.

## Hilfe erhalten

Wenn du nicht weiterkommst oder Fragen zum Erstellen von KI-Apps hast, tritt bei:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Wenn du Feedback zum Produkt hast oder beim Erstellen auf Fehler stößt, besuche:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->