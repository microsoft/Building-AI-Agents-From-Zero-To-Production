# Lezione 1: Progettazione di agenti IA

Benvenuti alla prima lezione del corso «Creare un agente IA da zero alla produzione»!

In questa lezione tratteremo:

- Definire cosa sono gli agenti IA
  
- Presentare l'applicazione con agenti IA che stiamo realizzando  

- Individuare gli strumenti e i servizi necessari per ciascun agente
  
- Progettare l'architettura della nostra applicazione con agenti
  
Iniziamo definendo cosa sono gli agenti e perché li useremmo in un'applicazione.

> **Prima di iniziare il corso.** Questa prima lezione è teorica: non c'è codice da eseguire.
> A partire dalla [Lezione 2](../lesson-2-agent-development/README.md) in poi ti serviranno: un abbonamento a **Azure
> con accesso a** Microsoft Foundry **un**, modello della **serie GPT-5** (per
> esempio `gpt-5.1` — evita GPT-4o, ormai ritirato / GPT-4.1), **Python 3.12+**, e **Azure CLI**
> (`az login`). Consulta [Cosa serve](../README.md#what-you-need) nel README del corso per l'elenco completo
> e i link.

## Cosa sono gli agenti IA?

![Cosa sono gli agenti IA?](../../../translated_images/it/what-are-ai-agents.47a544a1d03481ab.webp)

Se è la prima volta che esplori come creare un agente IA, potresti chiederti come definire esattamente cosa sia un agente IA.

Per definire in modo semplice un agente IA, possiamo partire dai componenti che lo costituiscono:

**Modello linguistico di grandi dimensioni** - LLM permette sia di elaborare il linguaggio naturale dell'utente e interpretare l'attività che vuole completare, sia di interpretare le descrizioni degli strumenti disponibili per portarla a termine.

**Strumenti** - Possono essere funzioni, API, archivi di dati e altri servizi che l'LLM può scegliere di utilizzare per completare le attività richieste dall'utente.

**Memoria** - È il sistema con cui archiviamo le interazioni a breve e lungo termine tra l'agente IA e l'utente. Memorizzare e recuperare queste informazioni è importante per apportare miglioramenti e salvare nel tempo le preferenze degli utenti.

## Il caso d'uso del nostro agente IA

![Cosa stiamo creando?](../../../translated_images/it/what-are-we-building.1ff3b9a752eb8570.webp)

In questo corso realizzeremo un'applicazione con un agente IA che aiuta i nuovi sviluppatori a inserirsi nel nostro team di sviluppo di agenti IA!

Prima di iniziare lo sviluppo, il primo passo per creare un'applicazione con agente IA di successo è definire scenari chiari che descrivano come ci aspettiamo che gli utenti interagiscano con i nostri agenti IA.

Per questa applicazione, lavoreremo sui seguenti scenari:

**Scenario 1**:  Un nuovo dipendente entra a far parte della nostra organizzazione e vuole saperne di più sul team a cui si è unito e su come mettersi in contatto con i suoi membri.

**Scenario 2:** Un nuovo dipendente vuole sapere qual è la migliore prima attività su cui iniziare a lavorare.

**Scenario 3:** Un nuovo dipendente vuole raccogliere risorse di apprendimento ed esempi di codice per iniziare a svolgere questa attività.

## Individuare gli strumenti e i servizi

Ora che abbiamo definito questi scenari, il passo successivo è associarli agli strumenti e ai servizi di cui avranno bisogno i nostri agenti IA per completare queste attività.

Questo processo rientra nell'ambito della progettazione del contesto, poiché ci concentreremo sull'assicurare che i nostri agenti IA dispongano del contesto giusto al momento giusto per completare le attività.

Procediamo scenario per scenario e applichiamo una buona progettazione degli agenti elencando l'attività, gli strumenti e i risultati desiderati di ciascun agente.

![Progettazione degli agenti](../../../translated_images/it/agent-design.07edb7ae37f47803.webp)

### Scenario 1 - Agente per la ricerca dei dipendenti

**Attività** - Rispondere a domande sui dipendenti dell'organizzazione, ad esempio sulla data di assunzione, sul team attuale, sulla sede e sull'ultima posizione ricoperta.

**Strumenti** - Archivio dati con l'elenco dei dipendenti attuali e l'organigramma

**Risultati** - Essere in grado di recuperare informazioni dall'archivio dati per rispondere a domande generali sull'organizzazione e a domande specifiche sui dipendenti.

### Scenario 2 - Agente per la raccomandazione delle attività

**Attività** - In base all'esperienza di sviluppo del nuovo dipendente, individuare da 1 a 3 problemi su cui potrebbe lavorare.

**Strumenti** - Server GitHub MCP per recuperare i problemi aperti e creare un profilo dello sviluppatore

**Risultati** - Essere in grado di leggere gli ultimi 5 commit di un profilo GitHub e i problemi aperti di un progetto GitHub, quindi formulare raccomandazioni in base alla corrispondenza.

### Scenario 3 - Agente assistente alla programmazione

**Attività** - Sulla base dei problemi aperti consigliati dall'agente «Raccomandazione delle attività», effettuare ricerche, fornire risorse e generare frammenti di codice per aiutare il dipendente.

**Strumenti** - Microsoft Learn MCP per trovare risorse e Code Interpreter per generare frammenti di codice personalizzati.

**Risultati** - Se l'utente richiede ulteriore aiuto, il flusso di lavoro dovrebbe usare il server Learn MCP per fornire link e riferimenti a risorse, quindi passare il controllo all'agente Code Interpreter per generare piccoli frammenti di codice corredati di spiegazioni.

## Progettare l'architettura della nostra applicazione con agenti

Ora che abbiamo definito ciascuno dei nostri agenti, creiamo un diagramma architetturale che ci aiuti a capire come collaboreranno tra loro e come opereranno separatamente, a seconda dell'attività:

![Architettura degli agenti](../../../translated_images/it/agent-architecture.4fd5efa371e77a3c.webp)

## Prossimi passi

Ora che abbiamo progettato ciascun agente e il nostro sistema di agenti, passiamo alla lezione successiva, in cui svilupperemo ciascuno di questi agenti!

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->