# Creare agenti IA da zero alla produzione

![Creare agenti IA da zero alla produzione](../../translated_images/it/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Supporto multilingue

#### Traduzioni curate con [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabo](../ar/README.md) | [Bengalese](../bn/README.md) | [Bulgaro](../bg/README.md) | [Birmano (Myanmar)](../my/README.md) | [Cinese (Semplificato)](../zh-CN/README.md) | [Cinese (Tradizionale, Hong Kong)](../zh-HK/README.md) | [Cinese (Tradizionale, Macao)](../zh-MO/README.md) | [Cinese (Tradizionale, Taiwan)](../zh-TW/README.md) | [Croato](../hr/README.md) | [Ceco](../cs/README.md) | [Danese](../da/README.md) | [Olandese](../nl/README.md) | [Estone](../et/README.md) | [Finlandese](../fi/README.md) | [Francese](../fr/README.md) | [Tedesco](../de/README.md) | [Greco](../el/README.md) | [Ebraico](../he/README.md) | [Hindi](../hi/README.md) | [Ungherese](../hu/README.md) | [Indonesiano](../id/README.md) | [Italiano](./README.md) | [Giapponese](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Coreano](../ko/README.md) | [Lituano](../lt/README.md) | [Malese](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalese](../ne/README.md) | [Pidgin nigeriano](../pcm/README.md) | [Norvegese](../no/README.md) | [Persiano (Farsi)](../fa/README.md) | [Polacco](../pl/README.md) | [Portoghese (Brasile)](../pt-BR/README.md) | [Portoghese (Portogallo)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumeno](../ro/README.md) | [Russo](../ru/README.md) | [Serbo (Cirillico)](../sr/README.md) | [Slovacco](../sk/README.md) | [Sloveno](../sl/README.md) | [Spagnolo](../es/README.md) | [Swahili](../sw/README.md) | [Svedese](../sv/README.md) | [Tagalog (Filippino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Turco](../tr/README.md) | [Ucraino](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamita](../vi/README.md)

> **Preferisci clonare in locale?**
>
> Questo repository include oltre 50 traduzioni, che aumentano notevolmente le dimensioni del download. Per clonarlo senza traduzioni, usa lo sparse checkout:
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
> In questo modo otterrai tutto ciò che serve per completare il corso, con un download molto più rapido.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Un corso che insegna i fondamenti del ciclo di vita dello sviluppo di agenti IA

[![Licenza GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![Collaboratori GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problemi GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Richieste pull GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Le richieste pull sono benvenute](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Discord di Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Per iniziare

Questo corso comprende lezioni sui fondamenti della creazione e della distribuzione di agenti IA.

Ogni lezione si basa sulla precedente, quindi consigliamo di iniziare dall'inizio e proseguire fino alla fine.

Se vuoi approfondire gli argomenti relativi agli agenti IA, puoi consultare il [Corso sugli agenti IA per principianti](https://aka.ms/ai-agents-beginners).

### Incontra altri studenti e ottieni risposte alle tue domande

Se hai difficoltà o domande sulla creazione di agenti IA, unisciti al nostro canale Discord dedicato su [Discord di Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Requisiti

Ogni lezione include un esempio di codice che puoi eseguire in locale. Puoi [creare un fork di questo repository](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) per crearne una copia personale.

Attualmente, questo corso usa:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — un progetto con un modello **della serie GPT-5** distribuito (ad esempio `gpt-5.1`). Non **usare** i modelli GPT-4o ritirati / e GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — accedi con `az login` prima di eseguire qualsiasi esempio
- **Python 3.12 o versione successiva**

Prima di iniziare, assicurati di poter accedere a questi servizi.

> **💰 Costi e pulizia.** Le lezioni pratiche creano risorse Azure reali: un progetto Microsoft Foundry
> e, nelle lezioni 4–6, una distribuzione di modello, un archivio vettoriale, (nelle lezioni 4–6) agenti e toolbox ospitati.
> Queste risorse possono comportare dei costi finché esistono. Al termine di una lezione o del corso, elimina le
> risorse che non ti servono più. Il modo più semplice è inserire tutto in un gruppo di risorse dedicato
> ed eliminare l'intero gruppo al termine:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Puoi anche eliminare singoli agenti, archivi vettoriali e toolbox dal portale Foundry.

> **Nota sui modelli.** Questo corso usa Microsoft Foundry per tutti i modelli **Microsoft Foundry**. e non **usa**
> GitHub Models *GitHub Models*, che verrà ritirato il **30 luglio 2026** — Microsoft Foundry è il percorso di migrazione
> ufficiale. Se hai codice meno recente che usa GitHub Models, indirizzalo a una distribuzione di modello
> in Foundry.

Presto saranno disponibili altre opzioni per l'hosting di modelli e servizi. 

## 🗃️ Lezioni

| **Lezione**         | **Descrizione**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Progettazione degli agenti](./lesson-1-agent-design/README.md)       | Introduzione al caso d'uso dell'agente "Inserimento degli sviluppatori" e alla progettazione di agenti efficaci  |
| [Sviluppo degli agenti](./lesson-2-agent-development/README.md)  | Usando Microsoft Agent Framework (MAF), crea un insieme di agenti specializzati per aiutare i nuovi sviluppatori a iniziare.       |
| [Valutazione degli agenti](./lesson-3-agent-evals/README.md)  | Usando Microsoft Foundry, scopri come stanno funzionando i nostri agenti IA e come migliorarli. |
| [Distribuzione degli agenti](./lesson-4-agentdeployment/README.md)   | Usando gli agenti ospitati di Microsoft Foundry e OpenAI ChatKit, scopri come distribuire un agente IA in produzione.       |
| [Agenti ospitati in produzione](./lesson-5-hosted-agents-production/README.md)   | Porta un agente ospitato in produzione aziendale: Hosted Agents e Capability Hosts, storage personalizzato, memoria e governance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definisci gli strumenti una sola volta e gestiscili centralmente: crea un toolbox, usalo da un agente tramite un unico endpoint MCP e gestisci in sicurezza le versioni degli strumenti.       |
| [Multi-agente e A2A](./lesson-7-multi-agent-a2a/README.md)   | Componi gli agenti come servizi in rete: esponi un agente tramite il protocollo aperto Agent-to-Agent (A2A) e usa un agente remoto come peer.       |


## 🎒 Altri corsi

Il nostro team realizza altri corsi! Scopri:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j per principianti](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js per principianti](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain per principianti](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenti
[![AZD per principianti](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI per principianti](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP per principianti](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agenti IA per principianti](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serie sull'IA generativa
[![IA generativa per principianti](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA generativa (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![IA generativa (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![IA generativa (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Apprendimento fondamentale
[![Apprendimento automatico per principianti](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Data Science per principianti](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![IA per principianti](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Sicurezza informatica per principianti](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Sviluppo web per principianti](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT per principianti](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Sviluppo XR per principianti](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serie Copilot
[![Copilot per la programmazione in coppia con l'IA](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot per C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Avventura Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Contribuire

Questo progetto accoglie contributi e suggerimenti. Per la maggior parte dei contributi è necessario accettare un
Accordo di licenza per i collaboratori (CLA) dichiarando di avere il diritto di concederci, e di concederci effettivamente,
i diritti di utilizzare il tuo contributo. Per i dettagli, visita <https://cla.opensource.microsoft.com>.

Quando invii una richiesta pull, un bot CLA determinerà automaticamente se devi fornire
un CLA e aggiornerà la richiesta pull di conseguenza (ad esempio con un controllo di stato o un commento). Segui semplicemente le istruzioni
fornite dal bot. Dovrai farlo una sola volta per tutti i repository che usano il nostro CLA.

Questo progetto ha adottato il [Codice di condotta Open Source di Microsoft](https://opensource.microsoft.com/codeofconduct/).
Per ulteriori informazioni, consulta le [domande frequenti sul Codice di condotta](https://opensource.microsoft.com/codeofconduct/faq/) oppure
contatta [opencode@microsoft.com](mailto:opencode@microsoft.com) per qualsiasi altra domanda o commento.

## Marchi

Questo progetto può contenere marchi o loghi relativi a progetti, prodotti o servizi. L'uso autorizzato dei marchi
o dei loghi Microsoft è soggetto alle
[Linee guida sui marchi e sul brand di Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
L’uso di marchi o loghi Microsoft in versioni modificate di questo progetto non deve creare confusione né suggerire una sponsorizzazione da parte di Microsoft.
Qualsiasi uso di marchi o loghi di terze parti è soggetto alle politiche di tali terze parti.

## Come ricevere assistenza

Se hai difficoltà o domande sulla creazione di app di IA, unisciti a:

[![Discord di Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Se vuoi inviare feedback sul prodotto o segnalare errori durante la creazione, visita:

[![Forum per sviluppatori di Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->