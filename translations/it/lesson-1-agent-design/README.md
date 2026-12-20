# Lezione 1: Progettazione di agenti IA

In questa lezione progetterai un assistente per la prima settimana di lavoro di uno sviluppatore. Sceglierai il tipo di agente, deciderai chi gestisce l’instradamento tra gli specialisti e assocerai ogni attività di onboarding agli strumenti e ai dati necessari.

> **Prima di iniziare il corso.** Questa prima lezione è concettuale: non c’è codice da eseguire.
> A partire dalla [Lezione 2](../lesson-2-agent-development/README.md) ti serviranno: una sottoscrizione **Azure
> con accesso a** una sottoscrizione **Microsoft Foundry**, e un **`gpt-5.1` modello**
> (`gpt-5-codex` disponibile per le attività di programmazione), **Python 3.12+**, e la **Azure CLI**
> (`az login`). Consulta [Requisiti](../README.md#what-you-need) nel README del corso per l’elenco completo
> e i collegamenti.

## Cosa sono gli agenti IA?

![Cosa sono gli agenti IA?](../../../translated_images/it/what-are-ai-agents.47a544a1d03481ab.webp)

Un agente usa un modello e delle istruzioni per decidere come svolgere un’attività. Per esempio, quando un nuovo dipendente chiede «Chi gestisce il mio team?», l’agente per i dipendenti dovrebbe cercare la risposta, non tirare a indovinare.

- **Modello e istruzioni:** Il modello interpreta la richiesta; le istruzioni spiegano il suo compito e quando consultare l’elenco dei dipendenti.
- **Strumenti:** Uno strumento consente all’agente di fare qualcosa al di fuori del modello, per esempio cercare in un file o chiedere a un’API quali problemi sono aperti.
- **Stato della conversazione:** Lo stato mantiene il contesto tra un turno e l’altro. Per ricordare qualcosa tra conversazioni separate serve una progettazione esplicita dell’archiviazione e del recupero; non avviene automaticamente.

## Scegliere un tipo di agente

Prima di scegliere gli strumenti, decidi quanto dell’agente vuoi gestire direttamente. Microsoft descrive i tipi di agente
all’interno di ciascuna piattaforma, quindi un agente prompt di Foundry e un agente dichiarativo di Microsoft 365
non sono denominazioni intercambiabili. Parti da questa domanda di produzione: **chi gestisce l’orchestrazione
e il runtime: Microsoft o tu?** L’orchestrazione è la logica che sceglie la chiamata successiva al modello, lo
strumento, lo specialista o il passaggio di approvazione. L’hosting gestito non significa necessariamente che Microsoft gestisca questa
logica: un agente ospitato esegue il tuo codice su un’infrastruttura gestita da Foundry.

### Parti dalla piattaforma e dai confini delle responsabilità

Usa questa panoramica per adeguare il livello di controllo al tuo scenario di onboarding, invece di
scegliere per impostazione predefinita l’opzione più flessibile.

| Piattaforma e opzione | Cosa fornisci | Chi gestisce l’orchestrazione e l’esecuzione? | Sceglila quando |
|---|---|---|---|
| **Foundry Agent Service: agente prompt** | Un modello, istruzioni e strumenti supportati, salvati come configurazione con versioni | Foundry esegue l’agente e coordina il modello e gli strumenti; tu lo richiami tramite Responses API | Istruzioni e strumenti supportati sono sufficienti per l’attività, senza codice runtime personalizzato |
| **Foundry Agent Service: agente prompt basato sulla voce** | La configurazione dell’agente vocale | Foundry gestisce l’orchestrazione; i client si connettono tramite Voice Live | Serve un’interazione vocale in tempo reale senza ospitare l’orchestrazione vocale |
| **Foundry Agent Service: agente ospitato** | Il tuo codice e il tuo framework, distribuiti in un contenitore | Gestisci la logica dell’applicazione; Foundry fornisce endpoint, identità, scalabilità, sessioni e osservabilità | Serve un’orchestrazione personalizzata, middleware, stato, diramazioni, approvazioni umane o flussi con più agenti |
| **Microsoft 365 Copilot: agente dichiarativo** | Istruzioni, conoscenze e azioni | Copilot fornisce il proprio orchestratore e i modelli, senza bisogno di ospitare un motore aggiuntivo | Vuoi estendere Copilot mantenendo la sua orchestrazione esistente e i controlli di Microsoft 365 |
| **Microsoft 365 Copilot: agente con motore personalizzato** | I tuoi modelli e la tua orchestrazione | Gestisci il motore e predisponi l’hosting al di fuori di Microsoft 365 | Servono flussi di lavoro complessi o autonomi, oppure la collaborazione tra agenti |

Questo corso usa **Microsoft Foundry**. Un agente ospitato può usare Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK o un altro framework; il contenitore definisce il confine di distribuzione,
non impone l’uso di una specifica libreria di orchestrazione. La resilienza per gli agenti ospitati di lunga durata è diventata generalmente disponibile il
28 ottobre **2026**. Questa disponibilità non rende automaticamente resiliente ogni
applicazione: includi nel progetto il ripristino e la gestione delle azioni duplicate.

Chiamare direttamente la **Responses API** è un’altra opzione quando l’applicazione gestisce la
definizione e non ha bisogno di una risorsa agente salvata. Non confondere questo schema con la distribuzione di un agente prompt con versioni o di un’applicazione ospitata. I flussi di lavoro dichiarativi di Foundry in
anteprima (sono stati ritirati) il
1° dicembre **2026**; per i nuovi flussi di lavoro personalizzati, usa l’orchestrazione basata sul codice con Microsoft
Agent Framework in un agente ospitato.

### Considera l’harness Microsoft Copilot una scelta di runtime

L’ **harness Microsoft Copilot** fornisce un ciclo di agente gestito da Microsoft. Sceglie i passaggi man mano che
il lavoro procede, chiama gli strumenti, applica competenze riutilizzabili, lavora con file in una sandbox e
delega attività circoscritte a sottoagenti integrati. Non è un quarto tipo di agente Foundry.

In Foundry, l’harness è entrato in **anteprima pubblica il 28 ottobre 2026**. Selezionalo per un
**agente prompt** che deve eseguire attività articolate in più passaggi con strumenti, competenze, file o comandi, senza che il tuo
team debba gestire il ciclo. La risorsa resta un agente prompt, richiamato tramite il relativo endpoint
Responses API specifico per l’agente. Le funzionalità includono strumenti per il file system, la shell, il recupero dal Web e i sottoagenti,
competenze distribuite in cartelle e strumenti MCP compatibili. Ogni conversazione ha un’area di lavoro `SKILL.md` sandbox separata.
separata.

> **Punto chiave:** In Foundry, seleziona l’harness Microsoft Copilot in **(anteprima)** solo durante
> la creazione dell’agente; non è supportato passare a questo harness da un agente esistente. L’uso di un modello personale non è
> supportato con questo runtime. Microsoft sconsiglia l’anteprima per i carichi di lavoro di produzione.

Confronta i due runtime nell’ [esercitazione sull’agente salvato](../lesson-2-agent-development/saved-agents/README.md):
prima chiedi a un agente prompt predefinito di preparare una lista di controllo, poi chiedi all’harness di salvarne una e leggerla al turno successivo.

Copilot Studio offre anche l’harness Microsoft Copilot insieme al suo harness standard.
La creazione in linguaggio naturale in **(anteprima)** sostituisce la creazione esplicita di argomenti; le competenze sostituiscono
gli strumenti prompt e gli hook sostituiscono gli argomenti per il comportamento del ciclo di vita. Include Code Interpreter nativo e la
memoria **(in anteprima)**, con fatturazione basata sull’utilizzo in **Copilot Credits**.
L’aggiornamento di **(Studio in anteprima)** può creare un nuovo agente con harness a partire da un agente standard; non
presumere che i limiti di selezione di Foundry si applichino allo stesso modo su tutte le piattaforme.

### Tieni distinte le decisioni di produzione

Scegli un ciclo gestito da Microsoft quando le funzionalità supportate sono sufficienti. Scegli un agente ospitato
quando devi gestire il framework, l’orchestrazione, il middleware, le dipendenze o il modello di processo.
In entrambi i casi, esamina identità, autorizzazioni degli strumenti, limiti di approvazione, tracciamento e costi prima della
distribuzione. Un runtime gestito non elimina la responsabilità per le azioni dei tuoi strumenti.

Per gli utenti di Microsoft 365, gli agenti dichiarativi ereditano i controlli di sicurezza, conformità e IA responsabile di Microsoft 365. Gli
agenti con motore personalizzato ti danno il controllo, ma la responsabilità per la sicurezza e la conformità del motore resta a tuo carico. Gli agenti di Foundry possono anche essere pubblicati in
Teams e Microsoft 365 Copilot: il punto d’accesso degli utenti a un agente non determina chi ne gestisce il motore.
dell’agente non determina chi gestisce il motore.

> **Punto chiave:** Vuoi che Microsoft gestisca il ciclo decisionale? Scegli un agente dichiarativo o un agente prompt di
> Foundry; valuta l’harness Copilot **(in anteprima)** in Foundry solo dopo averne accettato i
> termini di anteprima. Devi gestire tu il ciclo? Scegli un agente con motore personalizzato o un agente ospitato di Foundry.

### Perché questo corso usa un agente ospitato

Il tuo agente per l’onboarding degli sviluppatori comprende le attività di **ricerca dei dipendenti**, **consigli sulle attività** e
**assistenza al codice** . Microsoft Agent Framework ti consente di gestirne l’instradamento, i
passaggi di consegne e l’orchestrazione multiagente, invece di dipendere da un ciclo gestito fisso. **Ecco
perché la Lezione 4 distribuisce un agente ospitato.** La distribuzione parte intenzionalmente da un unico agente che usa strumenti per ricerca dei dipendenti, apprendimento e programmazione, non dal flusso di lavoro completo con specialisti; le Lezioni 2–3
insegnano i passaggi di consegne e la Lezione 7 aggiunge agenti peer collegati in rete. Un agente ospitato mantiene aperta la strada verso un’orchestrazione
personalizzata senza richiederti di gestire autonomamente l’infrastruttura di hosting.
personalizzata senza richiederti di gestire autonomamente l’infrastruttura di hosting.

## Il nostro caso d’uso degli agenti IA

![Cosa stiamo costruendo?](../../../translated_images/it/what-are-we-building.1ff3b9a752eb8570.webp)

In questo corso costruiremo un’applicazione con agenti IA che aiuta i nuovi sviluppatori a integrarsi nel nostro team di sviluppo di agenti IA!

Prima di iniziare lo sviluppo, il primo passo per creare un’applicazione di successo con agenti IA è definire scenari chiari che descrivano come prevediamo che gli utenti interagiscano con i nostri agenti IA.

Per questa applicazione, considereremo questi scenari:

**Scenario 1**:  Un nuovo dipendente entra nella nostra organizzazione e vuole saperne di più sul team a cui si è unito e su come mettersi in contatto con i suoi membri.

**Scenario 2:** Un nuovo dipendente vuole sapere quale sarebbe la migliore attività iniziale su cui lavorare.

**Scenario 3:** Un nuovo dipendente vuole raccogliere risorse per l’apprendimento ed esempi di codice che lo aiutino a iniziare a svolgere questa attività.

## Individuare strumenti e servizi

Ora che abbiamo definito questi scenari, il passaggio successivo consiste nel collegarli agli strumenti e ai servizi di cui avranno bisogno i nostri agenti IA per portare a termine queste attività.

Questo processo rientra nell’ingegneria del contesto, perché ci concentreremo sull’assicurarci che i nostri agenti IA dispongano del contesto giusto al momento giusto per completare le attività.

Esaminiamo gli scenari uno per uno e applichiamo buone pratiche di progettazione degli agenti elencando le attività, gli strumenti e i risultati desiderati per ciascun agente.

![Progettazione degli agenti](../../../translated_images/it/agent-design.07edb7ae37f47803.webp)

### Scenario 1 - Agente per la ricerca dei dipendenti

**Attività** -   Rispondere a domande sui dipendenti dell’organizzazione, per esempio sulla data di assunzione, il team attuale, la sede e l’ultimo ruolo.

**Strumenti** - Archivio dati con l’elenco aggiornato dei dipendenti e l’organigramma

**Risultati** - Recuperare informazioni dall’archivio dati per rispondere a domande generali sull’organizzazione e a domande specifiche sui dipendenti.

### Scenario 2 - Agente per i consigli sulle attività

**Attività** - In base all’esperienza di sviluppo del nuovo dipendente, proporre da 1 a 3 problemi su cui può lavorare.

**Strumenti** - Server MCP di GitHub per recuperare i problemi aperti e creare un profilo dello sviluppatore

**Risultati** - Abbinare i commit recenti e visibili dello sviluppatore ai problemi aperti in un repository specificato. Se la cronologia disponibile è troppo breve per formulare un consiglio, spiegare quali informazioni mancano.

### Scenario 3 - Agente di assistenza al codice

**Attività** - Partendo dai problemi aperti consigliati dall’agente «Consigli sulle attività», svolgere ricerche e fornire risorse e frammenti di codice per aiutare il dipendente.

**Strumenti** - Microsoft Learn MCP per trovare risorse; un modello di programmazione per generare frammenti di codice personalizzati.

**Risultati** - Se chiedi ulteriore aiuto con il codice, il flusso di lavoro usa Microsoft Learn MCP per
trovare risorse, poi passa il compito all’agente di programmazione, che genera frammenti con spiegazioni.
L’esempio distribuito genera codice con il modello; non esegue quel codice in Code
Interpreter.

## Progettare l’architettura della nostra applicazione con agenti

Ora che abbiamo definito ciascuno dei nostri agenti, creiamo un diagramma dell’architettura che ci aiuti a capire come ogni agente collaborerà con gli altri o opererà separatamente, a seconda dell’attività:

![Architettura degli agenti](../../../translated_images/it/agent-architecture.4fd5efa371e77a3c.webp)

Nella Lezione 2, il sistema che consiglia attività di GitHub viene eseguito separatamente. Se vuoi assistenza per esaminare o programmare un problema consigliato, copialo nel flusso di lavoro di onboarding. Il flusso di lavoro stesso instrada le richieste tra gli specialisti di assistenza ai dipendenti, apprendimento e programmazione.

## Prossimi passaggi

Ora che abbiamo progettato ciascun agente e il nostro sistema di agenti, passiamo alla lezione successiva, in cui svilupperemo ciascuno di questi agenti!

## Risorse

- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usare l’harness Microsoft Copilot con gli agenti prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell’harness Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull’harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronto tra agenti dichiarativi e agenti con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ritiro dei flussi di lavoro dichiarativi di Foundry e migrazione](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Resilienza per gli agenti ospitati di lunga durata](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Avanti:** [Lezione 2 — Sviluppo di agenti](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->