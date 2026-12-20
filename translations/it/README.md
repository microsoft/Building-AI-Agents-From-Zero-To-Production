# Creare agenti IA da zero alla produzione

![Creare agenti IA da zero alla produzione](../../translated_images/it/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Supporto multilingue

#### Traduzioni curate da [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabo](../ar/README.md) | [Bengalese](../bn/README.md) | [Bulgaro](../bg/README.md) | [Birmano (Myanmar)](../my/README.md) | [Cinese (Semplificato)](../zh-CN/README.md) | [Cinese (Tradizionale, Hong Kong)](../zh-HK/README.md) | [Cinese (Tradizionale, Macao)](../zh-MO/README.md) | [Cinese (Tradizionale, Taiwan)](../zh-TW/README.md) | [Croato](../hr/README.md) | [Ceco](../cs/README.md) | [Danese](../da/README.md) | [Olandese](../nl/README.md) | [Estone](../et/README.md) | [Finlandese](../fi/README.md) | [Francese](../fr/README.md) | [Tedesco](../de/README.md) | [Greco](../el/README.md) | [Ebraico](../he/README.md) | [Hindi](../hi/README.md) | [Ungherese](../hu/README.md) | [Indonesiano](../id/README.md) | [Italiano](./README.md) | [Giapponese](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Coreano](../ko/README.md) | [Lituano](../lt/README.md) | [Malese](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalese](../ne/README.md) | [Pidgin nigeriano](../pcm/README.md) | [Norvegese](../no/README.md) | [Persiano (Farsi)](../fa/README.md) | [Polacco](../pl/README.md) | [Portoghese (Brasile)](../pt-BR/README.md) | [Portoghese (Portogallo)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumeno](../ro/README.md) | [Russo](../ru/README.md) | [Serbo (Cirillico)](../sr/README.md) | [Slovacco](../sk/README.md) | [Sloveno](../sl/README.md) | [Spagnolo](../es/README.md) | [Swahili](../sw/README.md) | [Svedese](../sv/README.md) | [Tagalog (Filippino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thailandese](../th/README.md) | [Turco](../tr/README.md) | [Ucraino](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamita](../vi/README.md)

> **Preferisci clonare in locale?**
>
> Questo repository include traduzioni in oltre 50 lingue, che aumentano notevolmente le dimensioni del download. Per clonarlo senza le traduzioni, usa lo sparse checkout:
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
> In questo modo avrai tutto ciò che serve per completare il corso, con un download molto più rapido.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Un corso che insegna i fondamenti del ciclo di vita dello sviluppo degli agenti IA

[![Licenza GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Collaboratori GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Issue GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Pull request GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR benvenute](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord di Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Per iniziare

Questo corso comprende lezioni sui fondamenti della creazione e della distribuzione di agenti IA.

Ogni lezione si basa sulla precedente, quindi ti consigliamo di iniziare dall'inizio e di proseguire fino alla fine.

Se vuoi approfondire gli argomenti relativi agli agenti IA, puoi consultare il [corso Agenti IA per principianti](https://aka.ms/ai-agents-beginners).

### Incontra altri studenti e trova risposte alle tue domande

Se hai difficoltà o domande sulla creazione di agenti IA, unisciti al canale Discord dedicato nel [Discord di Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Requisiti

Le lezioni 1 e 5 si concentrano sulle decisioni di progettazione e produzione. Le altre lezioni includono esempi eseguibili. Puoi [creare un fork di questo repository](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) per crearne una copia personale.

Al momento, questo corso usa:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — un progetto con un modello **serie GPT-5** distribuito (ad esempio `gpt-5.1`). Non **usare** i modelli GPT-4o ritirati / e GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — accedi con `az login` prima di eseguire qualsiasi esempio
- **Python 3.12 o versioni successive**

Prima di iniziare, assicurati di avere accesso a questi servizi.

**Ciclo di vita dei modelli:** I modelli Foundry vengono ritirati secondo un calendario pubblicato. Al 10 dicembre 2026, Microsoft Learn indica che `gpt-5-codex` (il modello dell'agente di programmazione) verrà ritirato il **17 marzo 2027** e `gpt-5.1` il **13 luglio 2027**; i modelli più recenti GPT-5 e GPT-6 sono generalmente disponibili. La maggior parte degli esempi di agenti testuali legge il nome della distribuzione da una variabile d'ambiente, ad esempio `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` oppure `MODEL_DEPLOYMENT`; alcuni la richiedono, mentre altri ne prevedono un valore predefinito. Per passare a un modello più recente, distribuiscilo e modifica la variabile dell'esempio o la configurazione dell'agente salvata. Alcuni manifest specificano direttamente un modello, incluso quello della lezione 8: `azure.yaml`. Consulta il [calendario di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) prima di iniziare. Un controllo CI settimanale avvisa quando un modello menzionato in questo corso si avvicina al ritiro.

### Sviluppare in un container

La [configurazione devcontainer](../../.devcontainer/devcontainer.json) usa l'immagine pubblica
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` e include Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI ed estensioni per Python e Bicep
per VS Code. Funziona anche con GitHub Codespaces. Il prefisso `3-` fissa la versione principale dell'immagine
; `3.12` fissa Python alla versione usata dalla CI del corso.
La configurazione del container non richiede un registro privato né l'accesso ad Azure.

1. Per lo sviluppo in locale, installa Docker Desktop (o un altro runtime compatibile con Docker) e l'estensione VS Code **Dev Containers** , quindi avvia Docker.
2. Apri questo repository in VS Code ed esegui **Dev Containers: Reopen in Container** dal Command Palette, oppure crea un Codespace per il repository.
3. Attendi che la configurazione installi i requisiti Python nella directory radice in `/home/vscode/.venvs/course`, selezionato automaticamente per Python e i nuovi terminali. Non attivare un ambiente virtuale creato nel sistema operativo host.
4. Crea un file `.env` nella directory radice a partire da [`.env.example`](../../.env.example), mantenendo i valori esistenti, e inserisci le impostazioni del progetto Microsoft Foundry e del modello.
5. Nel terminale del container, accedi con `az login --use-device-code`. Per le lezioni sulla distribuzione, esegui anche `azd auth login --use-device-code`.

Segui le istruzioni della lezione per eseguire gli esempi. Le porte DevUI **8090-8096**, e quella del server A2A
la porta del server **9000**, e le porte di ChatKit **3000** e **8001** vengono inoltrate automaticamente.
Durante la configurazione del container non vengono avviati agenti né create risorse Azure.

La lezione 4 richiede dipendenze aggiuntive per il backend, l'agente ospitato e il frontend. Segui le relative
[istruzioni di configurazione](./lesson-4-agentdeployment/README.md), usando ambienti virtuali separati
per i componenti Python, così che ognuno usi i propri requisiti.
Installa i pacchetti frontend con `npm ci`
dalla relativa directory frontend.

Python 3.12 del container di sviluppo può eseguire gli esempi del corso e ChatKit. Per il
runtime ospitato vero e proprio, usa il Dockerfile con Python 3.13 oppure la distribuzione della lezione basata sul `azd` codice sorgente
; entrambi selezionano il runtime indipendentemente dal container di sviluppo.

Quando usi GitHub Codespaces nel browser, avvia il frontend da quella directory
consentendo esplicitamente l'hostname inoltrato, eseguendo
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Il container può accedere al daemon Docker dell'host per creare le immagini della lezione 4. Apri solo repository
attendibili al suo interno, perché l'accesso a Docker consente di controllare il daemon dell'host.
Le credenziali Azure non vengono montate dall'host; accedi nuovamente all'interno del container
dopo averlo ricreato. I file `.env` esistenti non vengono mai sovrascritti durante la configurazione del container.

> **💰 Costi e pulizia.** Le lezioni pratiche creano risorse Azure reali: un progetto Microsoft Foundry
> una distribuzione di modello, un archivio vettoriale e (nelle lezioni 4–6) agenti ospitati e toolbox.
> Queste risorse possono generare costi finché esistono. Al termine di una lezione, o del corso, elimina le
> risorse che non ti servono più. Il metodo più semplice è inserire tutto in un gruppo di risorse dedicato
> ed eliminare l'intero gruppo al termine:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Puoi anche eliminare singoli agenti, archivi vettoriali e toolbox dal portale Foundry.

> **Nota sui modelli.** Questo corso usa **Microsoft Foundry**. per distribuire tutti i modelli. Non **utilizza**
> il servizio *GitHub Models*, che è stato ritirato il **30 luglio 2026** — Microsoft Foundry è il percorso di migrazione
> ufficiale. Se hai codice precedente che usa GitHub Models, indirizzalo invece a una distribuzione di modello Foundry.
> invece.

Inizia da [Scegliere un tipo di agente](./lesson-1-agent-design/README.md#choosing-an-agent-type)
per confrontare gli agenti prompt e ospitati di Foundry, l'harness Microsoft Copilot **(in anteprima)** in
Foundry e gli agenti Microsoft 365 Copilot. Il corso mantiene la logica del Developer Onboarding Agent
nel tuo codice, mentre Foundry ne gestisce l'hosting in produzione.

Per vedere la differenza nel codice, esegui il laboratorio [dell'agente prompt salvato e dell'harness gestito](./lesson-2-agent-development/saved-agents/README.md). L'agente prompt predefinito restituisce una checklist di onboarding. L'esempio con harness la salva in uno spazio di lavoro della conversazione e la recupera al turno successivo. Usa [la lezione 4](./lesson-4-agentdeployment/README.md) quando invece vuoi che Foundry esegua il tuo processo Python. Consulta la [tabella di disponibilità di Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) prima di scegliere un modello, uno strumento o un runtime in anteprima.

## 🗃️ Lezioni

| **Lezione**         | **Descrizione**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Progettazione degli agenti](./lesson-1-agent-design/README.md)       | Introduzione al caso d'uso dell'agente «Developer Onboarding» e alla progettazione di agenti efficaci  |
| [Sviluppo degli agenti](./lesson-2-agent-development/README.md)  | Usando Microsoft Agent Framework (MAF), crea un insieme di agenti specializzati per aiutare i nuovi sviluppatori a iniziare.       |
| [Valutazione degli agenti](./lesson-3-agent-evals/README.md)  | Usando Microsoft Foundry, scopri quanto rendono i nostri agenti IA e come migliorarli. |
| [Distribuzione degli agenti](./lesson-4-agentdeployment/README.md)   | Usando gli agenti ospitati di Microsoft Foundry e OpenAI ChatKit, scopri come portare un agente IA in produzione.       |
| [Agenti ospitati in produzione](./lesson-5-hosted-agents-production/README.md)   | Porta un agente ospitato in produzione aziendale: agenti ospitati e Capability Host, spazio di archiviazione personale, memoria e governance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definisci gli strumenti una sola volta e gestiscili centralmente: crea una cassetta degli attrezzi, usala da un agente tramite un unico endpoint MCP e gestisci le versioni degli strumenti in modo sicuro.       |
| [Multi-agente e A2A](./lesson-7-multi-agent-a2a/README.md)   | Componi gli agenti come servizi in rete: esponi un agente tramite il protocollo aperto Agent-to-Agent (A2A) e usa un agente remoto come peer.       |
| [Agenti ospitati sul tuo AKS (Anteprima)](./lesson-8-hosted-agents-on-aks/README.md)   | Esegui un agente ospitato su un cluster Kubernetes gestito da te: usa il tuo AKS, il modello operativo condiviso, un controllo preliminare del cluster e una guida alla distribuzione.       |
| [Agent Optimizer (Anteprima)](./lesson-9-agent-optimizer/README.md)   | Migliora un agente con un ciclo guidato dalle valutazioni: assegna un punteggio a una baseline, lascia che Agent Optimizer proponga candidati, quindi esamina e applica quello migliore.       |
| [Routine (Anteprima)](./lesson-10-routines/README.md)   | Esegui un agente secondo una pianificazione o in risposta a un evento, consulta la cronologia delle esecuzioni ed elimina le routine per interrompere il consumo di token.       |
| [Agenti vocali](./lesson-11-voice-agents/README.md)   | Dai voce a un agente: crea un agente vocale gestito, interagisci con esso da Python senza microfono e approfondisci il flusso degli eventi, la latenza e la sicurezza.       |
| [Monitoraggio in produzione](./lesson-12-production-monitoring/README.md)   | Gestisci un agente dopo il lancio: invia le tracce ad Application Insights, eseguine query con KQL e assegna punteggi al traffico live con la valutazione continua (anteprima).       |
| [CI/CD per agenti](./lesson-13-agent-cicd/README.md)   | Impedisci agli agenti di regredire: esegui valutazioni e test di base in GitHub Actions e promuovi in produzione una versione verificata.       |
| [Memoria e competenze (Anteprima)](./lesson-14-memory-and-skills/README.md)   | Fornisci a un agente memoria a lungo termine tra le conversazioni e crea competenze riutilizzabili con versioni da associare agli agenti.       |


## Convalida gli esempi

Il [flusso di lavoro di convalida del corso](../../.github/workflows/smoke-test-hosted-agent.yml) viene eseguito nelle pull request, nei push a `main`, e ogni settimana. L'esecuzione settimanale rileva le modifiche esterne a questo repository, incluse le dipendenze, le nuove versioni delle estensioni azd o Foundry e la documentazione spostata. Questi processi richiedono l'accesso alla rete per installare i pacchetti, ma **non richiedono un account Azure, la distribuzione di un modello, un PAT o un `.env`**.

| Verifica | Riproduzione locale |
| --- | --- |
| Comportamento degli esempi Python e compatibilità dell'SDK | Usa un **ambiente virtuale separato** nella radice del repository (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, in linea con il runtime)e `lesson-4-agentdeployment/chatkit-server` (3.12). In ciascuno, esegui `python -m pip install -r requirements.txt`, `python -m pip check`, quindi `python -m unittest discover -v -s tests`. |
| Container di sviluppo | CI crea l'intera `.devcontainer` configurazione, incluse le sue funzionalità e `postCreateCommand`, quindi esegue `python -m pip check` e la suite di test radice come `vscode` nell'ambiente virtuale del corso. Per riprodurre i controlli, ricrea il container di sviluppo in VS Code o Codespaces ed eseguili nel relativo terminale. Anche i test dei contratti del repository richiedono che la versione Python corrisponda alla matrice CI del corso. |
| Contratti del repository | Parte della suite radice (`tests/test_repository_contracts.py`). Ha esito negativo se una definizione azd punta a un punto di ingresso, un Dockerfile o una cartella di progetto mancante, legge una variabile non documentata oppure ha una suite di test che CI non esegue. Inoltre, analizza il codice sorgente alla ricerca di modelli ritirati, client legacy e identificatori o segreti attivi. |
| Frontend ChatKit | Da `lesson-4-agentdeployment/chatkit-server/frontend`, esegui `npm ci` e `npm run build` con Node.js 22. |
| Pacchettizzazione della distribuzione | CI compila il Bicep del registro facoltativo, crea le immagini Docker dell'agente ospitato della lezione 4 e dell'agente AKS della lezione 8 dai requisiti bloccati e verifica `/readiness` su ciascuno. Esegue `azd ai agent doctor --local-only` con un endpoint di test non instradabile in ogni `azure.yaml` nel (gestito ospitato e [ospitato su AKS](./lesson-8-hosted-agents-on-aks/README.md) oggi). Le pull request usano versioni bloccate di azd e delle estensioni (`.github/azd-extensions.txt`); l'esecuzione settimanale installa anche le versioni più recenti con `azd ext install microsoft.foundry`. Non distribuisce un agente. |
| Sintassi dei flussi di lavoro | CI esegue actionlint sul flusso di lavoro del corso e sui modelli di distribuzione e valutazione della lezione 13. In locale, esegui `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Comandi azd documentati | `python .github/scripts/check_azd_docs.py` controlla gli esempi Markdown e i blocchi di GitHub Actions `run:` e segnala un errore quando un `azd` comando, sottocomando o flag non è presente nella CLI installata. Eseguilo dopo aver installato le estensioni elencate in `.github/azd-extensions.txt`; non è necessario accedere. |
| Ciclo di vita dei modelli | Nell'esecuzione settimanale, `python .github/scripts/check_model_lifecycle.py` confronta ogni modello menzionato nel codice sorgente con [la pianificazione del ritiro di Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Avvisa 180 giorni prima del ritiro e segnala un errore 60 giorni prima. |
| Documentazione e sintassi | CI compila i file Python tracciati e verifica i percorsi locali, le ancore e i link pubblici nel Markdown sorgente. Le traduzioni generate non vengono modificate. |

**Cosa richiede Azure:** i controlli locali non possono stabilire se un modello è disponibile nella tua area, se un'identità può leggere i tuoi dati o se un agente fornisce una risposta utile. Per eseguire un test di base su una distribuzione **esistente** esegui **Convalida del corso Foundry → Esegui flusso di lavoro** su `main`. Scegli `hosted`, `prompt`, oppure `harness` e fornisci il nome dell'agente corrispondente. Il prompt/verifica dell'handler controlla il runtime salvato, invia un prompt tramite l'endpoint Responses associato all'agente, richiede testo non vuoto con stato completato e pulisce la conversazione. Il controllo dell'agente ospitato usa i [casi di test di base della lezione 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Nessuno dei due processi distribuisce un agente.

Configura la variabile del repository `FOUNDRY_PROJECT_ENDPOINT`, e i segreti `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` e `AZURE_SUBSCRIPTION_ID` per un'identità GitHub federata tramite OIDC [con](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) accesso Foundry User **al progetto di test. Le chiamate a modelli e strumenti possono comportare costi. Usa** la lezione 3 [per la valutazione della qualità; il superamento di un test di base non equivale a un punteggio di qualità.](./lesson-3-agent-evals/README.md) 🎒 Altri corsi

## Il nostro team crea altri corsi

Dai un'occhiata:! LangChain

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain4j per principianti
[![LangChain.js per principianti](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain per principianti](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![Azure](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Edge / MCP / Agenti / AZD per principianti
[![AI Edge per principianti](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP per principianti](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agenti AI per principianti](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Serie sull'IA generativa](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### IA generativa per principianti
[![IA generativa](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![.NET (IA generativa)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Java (IA generativa)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![JavaScript (Apprendimento fondamentale)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### ML per principianti
[![Data Science per principianti](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![IA per principianti](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersecurity per principianti](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Sviluppo Web per principianti](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![IoT per principianti](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Sviluppo XR per principianti](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Serie Copilot](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot per la programmazione assistita dall'IA
[![Copilot per C](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![.NET#/Avventura con Copilot](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Contribuire](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Questo progetto accoglie contributi e suggerimenti. La maggior parte dei contributi richiede di accettare un

Contratto di licenza per i contributi
CLA (in cui dichiari di avere il diritto di concederci, e di concederci effettivamente,) i diritti di utilizzare il tuo contributo. Per ulteriori informazioni, visita
Quando invii una pull request, un bot CLA determinerà automaticamente se devi fornire <https://cla.opensource.microsoft.com>.

un CLA e contrassegnerà la PR di conseguenza
ad esempio, con un controllo di stato o un commento (. Segui semplicemente le istruzioni)fornite dal bot. Dovrai farlo una sola volta per tutti i repository che usano il nostro CLA.
Questo progetto ha adottato il

Codice di condotta open source di Microsoft [Per ulteriori informazioni, consulta le](https://opensource.microsoft.com/codeofconduct/).
FAQ sul Codice di condotta [oppure](https://opensource.microsoft.com/codeofconduct/faq/) contatta
opencode@microsoft.com [per altre domande o commenti.](mailto:opencode@microsoft.com) Marchi

## Questo progetto può contenere marchi o loghi di progetti, prodotti o servizi. L'uso autorizzato dei marchi o dei loghi Microsoft

è soggetto alle
Linee guida sui marchi e sul brand di Microsoft
[e deve rispettarle. L'uso dei marchi o dei loghi Microsoft nelle versioni modificate di questo progetto non deve creare confusione né suggerire una sponsorizzazione da parte di Microsoft.](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Qualsiasi uso di marchi o loghi di terze parti è soggetto alle politiche delle rispettive terze parti.
Come ottenere assistenza

## Se hai difficoltà o domande sulla creazione di app di IA, unisciti a:

Discord di Microsoft Foundry

[Se vuoi fornire un feedback sul prodotto o segnalare errori durante lo sviluppo, visita:](https://discord.gg/Kuaw3ktsu6)

Forum per sviluppatori di Microsoft Foundry

[![Forum per sviluppatori di Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->