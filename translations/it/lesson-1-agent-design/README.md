# Lezione 1&#58; Progettazione di agenti IA

In questa lezione progetterai un assistente per la prima settimana di lavoro di uno sviluppatore&#46; Sceglierai il tipo di agente, deciderai chi gestisce l&#39;instradamento tra gli specialisti e abbinerai ogni attività di onboarding agli strumenti e ai dati necessari&#46;

> **Prima di iniziare il corso.** Questa prima lezione è teorica&#58; non c&#39;è codice da eseguire&#46;
> Dalla [Lezione 2](../lesson-2-agent-development/README.md) in poi ti serviranno&#58; una sottoscrizione **Azure
> con accesso a** Microsoft Foundry **un**, modello **`gpt-5.1` distribuito**
> (`gpt-5-codex` per le attività di programmazione), **Python 3.12+**, e **Azure CLI**
> (`az login`)&#46; Consulta [Cosa ti serve](../README.md#what-you-need) nel README del corso per l&#39;elenco completo
> e i relativi link&#46;

## Cosa sono gli agenti IA?

![Cosa sono gli agenti IA?](../../../translated_images/it/what-are-ai-agents.47a544a1d03481ab.webp)

Un agente usa un modello e istruzioni per decidere come svolgere un&#39;attività&#46; Per esempio, quando un nuovo assunto chiede «Chi gestisce il mio team?», l&#39;agente per i dipendenti dovrebbe cercare la risposta, non tirare a indovinare&#46;

- **Modello e istruzioni:** Il modello interpreta la richiesta; le sue istruzioni spiegano qual è il suo compito e quando consultare l&#39;elenco dei dipendenti&#46;
- **Strumenti:** Uno strumento consente all&#39;agente di fare qualcosa al di fuori del modello, per esempio cercare in un file o chiedere a un&#39;API quali problemi sono aperti&#46;
- **Stato della conversazione:** Lo stato conserva il contesto tra un turno e l&#39;altro&#46; Ricordare qualcosa tra conversazioni separate richiede una progettazione esplicita della memorizzazione e del recupero; non avviene automaticamente&#46;

## Scegliere un tipo di agente

Prima di scegliere gli strumenti, decidi quanto dell&#39;agente vuoi gestire direttamente&#46; Microsoft descrive i
tipi di agente all&#39;interno di ciascuna piattaforma, quindi un agente prompt di Foundry e un agente dichiarativo di Microsoft 365
non sono nomi intercambiabili&#46; Parti da questa domanda di produzione&#58; **chi gestisce l&#39;orchestrazione
e il runtime&#58; Microsoft o tu?** L&#39;orchestrazione è la logica che sceglie la chiamata successiva al modello,
lo strumento, lo specialista o il passaggio di approvazione&#46; L&#39;hosting gestito non significa necessariamente che Microsoft gestisca tale
logica&#58; un agente ospitato esegue il tuo codice su un&#39;infrastruttura gestita da Foundry&#46;

### Parti dalla piattaforma e dai confini di responsabilità

Usa questa panoramica per abbinare il livello di controllo al tuo scenario di onboarding, invece di
scegliere per impostazione predefinita l&#39;opzione più flessibile&#46;

| Piattaforma e opzione | Cosa fornisci | Chi gestisce l&#39;orchestrazione e l&#39;esecuzione? | Sceglila quando |
|---|---|---|---|
| **Foundry Agent Service&#58; agente prompt** | Un modello, istruzioni e strumenti supportati, salvati come configurazione con versioni | Foundry esegue l&#39;agente e coordina il modello e gli strumenti; tu lo richiami tramite l&#39;API Responses | Le istruzioni e gli strumenti supportati bastano per l&#39;attività, senza codice runtime personalizzato |
| **Foundry Agent Service&#58; agente prompt basato sulla voce** | La configurazione dell&#39;agente vocale | Foundry gestisce l&#39;orchestrazione; i client si connettono tramite Voice Live | Hai bisogno di interazioni vocali in tempo reale senza ospitare l&#39;orchestrazione vocale |
| **Foundry Agent Service&#58; agente ospitato** | Il tuo codice e il tuo framework, distribuiti in un container | Gestisci la logica applicativa; Foundry fornisce l&#39;endpoint, l&#39;identità, la scalabilità, le sessioni e l&#39;osservabilità | Hai bisogno di orchestrazione, middleware, stato, ramificazioni, approvazioni umane o flussi multiagente personalizzati |
| **Microsoft 365 Copilot&#58; agente dichiarativo** | Istruzioni, conoscenze e azioni | Copilot fornisce l&#39;orchestratore e i modelli, senza hosting di un motore aggiuntivo | Vuoi estendere Copilot nell&#39;ambito della sua orchestrazione e dei controlli di Microsoft 365 esistenti |
| **Microsoft 365 Copilot&#58; agente con motore personalizzato** | I tuoi modelli e la tua orchestrazione | Gestisci il motore e organizzi l&#39;hosting al di fuori di Microsoft 365 | Hai bisogno di flussi di lavoro complessi o autonomi, oppure di collaborazione tra agenti |

Questo corso usa **Microsoft Foundry**. Un agente ospitato può usare Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK o un altro framework; il container è il confine di distribuzione,
non un obbligo di usare una specifica libreria di orchestrazione&#46; La resilienza per gli agenti ospitati di lunga durata è diventata disponibile a livello generale il
28 ottobre 2026 **La disponibilità non rende automaticamente resiliente ogni**. applicazione&#58; includi nella progettazione il ripristino e la gestione delle azioni duplicate&#46;
Chiamare direttamente l&#39;API

Responses **è un&#39;altra opzione quando la tua applicazione gestisce la** definizione e non ha bisogno di una risorsa agente salvata&#46; Non confondere questo schema con la distribuzione di un
agente prompt con versioni o di un&#39;applicazione ospitata&#46; I flussi di lavoro dichiarativi di Foundry
in anteprima (sono stati ritirati) il
1° dicembre 2026 **Per i nuovi flussi di lavoro personalizzati, usa un&#39;orchestrazione basata sul codice con Microsoft**; Agent Framework in un agente ospitato&#46;
Considera l&#39;harness Microsoft Copilot una scelta di runtime

### L&#39;

harness Microsoft Copilot **fornisce un ciclo agente gestito da Microsoft&#46; Sceglie i passaggi man mano che** il lavoro procede, richiama strumenti, applica competenze riutilizzabili, lavora con file in una sandbox e
delega attività circoscritte a subagenti integrati&#46; Non è un quarto tipo di agente Foundry&#46;
In Foundry, l&#39;harness è entrato in

anteprima pubblica il 28 ottobre 2026 **Sceglilo per un agente**. prompt
**che deve svolgere attività in più passaggi con strumenti, competenze, file o comandi senza che il tuo** team debba gestire il ciclo&#46; La risorsa resta un agente prompt, richiamato tramite il suo endpoint
Responses API specifico per l&#39;agente&#46; Le sue funzionalità includono strumenti per il file system, la shell, il recupero web e i subagenti,
competenze incluse in
cartelle e strumenti MCP compatibili&#46; Ogni conversazione dispone di un&#39;area di lavoro `SKILL.md` sandbox separata&#46;
Punto chiave

> **In Foundry, seleziona l&#39;harness Microsoft Copilot in:** anteprima **(solo quando)** crei l&#39;agente; non è supportato passare a esso da un agente esistente&#46; Questo runtime non supporta l&#39;uso di modelli propri&#46;
> Microsoft sconsiglia l&#39;anteprima per i carichi di lavoro di produzione&#46;
> Confronta i due runtime nel

laboratorio degli agenti salvati [chiedi prima a un agente prompt predefinito di creare una lista di controllo, poi chiedi all&#39;harness di salvarne una e leggerla al turno successivo&#46;](../lesson-2-agent-development/saved-agents/README.md):
Copilot Studio offre anche l&#39;harness Microsoft Copilot insieme al suo harness standard&#46;

La creazione in linguaggio naturale
in anteprima **(sostituisce la creazione esplicita di argomenti; le competenze sostituiscono)** gli strumenti prompt e gli hook sostituiscono gli argomenti per la gestione del ciclo di vita&#46; Include Code
Interpreter nativo e memoria
in anteprima **(con fatturazione basata sull&#39;utilizzo in)**, Copilot Credits **L&#39;anteprima di aggiornamento di Studio**.
può creare un nuovo agente harness a partire da un agente standard; non **(presumere che i limiti di selezione di Foundry si applichino nello stesso modo a tutte le piattaforme&#46;)** Tieni separate le decisioni di produzione
Scegli un ciclo gestito da Microsoft quando le funzionalità supportate sono sufficienti&#46; Scegli un agente ospitato

### quando devi gestire il framework, l&#39;orchestrazione, il middleware, le dipendenze o il modello di processo&#46;

In entrambi i casi, verifica identità, autorizzazioni degli strumenti, confini delle approvazioni, tracciamento e costi prima della
distribuzione&#46; Un runtime gestito non elimina la responsabilità per ciò che fanno i tuoi strumenti&#46;
Per gli utenti di Microsoft 365, gli agenti dichiarativi ereditano i controlli di sicurezza, conformità e
IA responsabile di Microsoft 365&#46; Gli agenti con motore personalizzato ti danno il controllo, ma la responsabilità della sicurezza

e della conformità del motore resta a tuo carico&#46; Gli agenti Foundry possono anche essere pubblicati in Microsoft
Teams e Microsoft 365 Copilot&#58; il luogo in cui gli utenti incontrano un agente non determina chi gestisce il suo motore&#46;
Punto chiave
Vuoi che Microsoft gestisca il ciclo decisionale? Scegli un agente dichiarativo o un

> **agente prompt di Foundry; valuta l&#39;harness Copilot in:** anteprima
> in Foundry solo dopo aver accettato le relative **(condizioni di anteprima&#46; Devi gestire tu il ciclo? Scegli un agente con motore personalizzato o un agente ospitato di Foundry&#46;)** Perché questo corso usa un agente ospitato
> Il tuo agente per l&#39;onboarding degli sviluppatori copre le responsabilità di

### Employee Search

Task Recommendation **e**, **Code Assistant&#46; Microsoft Agent Framework ti consente di gestirne l&#39;instradamento,** i passaggi di consegne e l&#39;orchestrazione multiagente, invece di dipendere da un ciclo gestito fisso&#46;
**Ecco** perché la Lezione 4 distribuisce un agente ospitato&#46;
Quella distribuzione parte volutamente da un solo agente che usa strumenti per occuparsi della ricerca dei dipendenti, dell&#39;apprendimento e della programmazione, non dall&#39;intero flusso di lavoro specializzato; le Lezioni 2–3 **insegnano i passaggi di consegne e la Lezione 7 aggiunge peer in rete&#46; Un agente ospitato mantiene aperta la strada verso un&#39;orchestrazione
personalizzata senza richiederti di gestire direttamente l&#39;infrastruttura di hosting&#46;.** Il nostro caso d&#39;uso per un agente IA
Cosa stiamo creando?
In questo corso creeremo un&#39;applicazione basata su un agente IA che aiuta i nuovi sviluppatori a entrare a far parte del nostro team di sviluppo di agenti IA&#46;
Prima di iniziare lo sviluppo, il primo passo per creare un&#39;applicazione basata su un agente IA efficace è definire scenari chiari che descrivano come prevediamo che gli utenti interagiscano con i nostri agenti IA&#46;

## Per questa applicazione, lavoreremo con questi scenari&#58;

![Scenario 1](../../../translated_images/it/what-are-we-building.1ff3b9a752eb8570.webp)

Un nuovo dipendente entra a far parte della nostra organizzazione e vuole saperne di più sul team a cui si è unito e su come mettersi in contatto con i suoi membri&#46;!

Scenario 2

Un nuovo dipendente vuole sapere qual è la migliore prima attività da iniziare&#46;

**Scenario 3**:  Un nuovo dipendente vuole raccogliere risorse di apprendimento ed esempi di codice che lo aiutino a iniziare a svolgere questa attività&#46;

**Individuare strumenti e servizi:** Ora che abbiamo definito questi scenari, il passo successivo è associarli agli strumenti e ai servizi necessari ai nostri agenti IA per portare a termine queste attività&#46;

**Questo processo rientra nell&#39;ingegneria del contesto, poiché ci concentreremo sull&#39;assicurare che i nostri agenti IA abbiano il contesto giusto al momento giusto per completare le attività&#46;:** Esaminiamo ogni scenario e applichiamo buone pratiche di progettazione degli agenti, elencando l&#39;attività, gli strumenti e i risultati desiderati per ciascun agente&#46;

## Progettazione degli agenti

Scenario 1 &#45; Agente per la ricerca dei dipendenti

Attività

&#45;   Rispondere a domande sui dipendenti dell&#39;organizzazione, come la data di assunzione, il team attuale, la sede e l&#39;ultima posizione ricoperta&#46;

![Strumenti](../../../translated_images/it/agent-design.07edb7ae37f47803.webp)

### &#45; Archivio dati dell&#39;elenco aggiornato dei dipendenti e dell&#39;organigramma

**Risultati** &#45; In grado di recuperare informazioni dall&#39;archivio dati per rispondere a domande generali sull&#39;organizzazione e a domande specifiche sui dipendenti&#46;

**Scenario 2 &#45; Agente per la raccomandazione delle attività** Attività

**&#45; In base all&#39;esperienza dello sviluppatore neoassunto, proporre da 1 a 3 problemi su cui possa lavorare&#46;** Strumenti

### &#45; Server GitHub MCP per recuperare i problemi aperti e creare un profilo dello sviluppatore

**Risultati** &#45; Abbinare i commit recenti visibili di uno sviluppatore ai problemi aperti in un repository specificato&#46; Se la cronologia disponibile è troppo breve per formulare una raccomandazione, spiegare quali informazioni mancano&#46;

**Scenario 3 &#45; Agente assistente di programmazione** Attività

**&#45; In base ai problemi aperti consigliati dall&#39;agente «Task Recommendation», cercare informazioni e fornire risorse e frammenti di codice per aiutare il dipendente&#46;** Strumenti

### &#45; Microsoft Learn MCP per trovare risorse; un modello di programmazione per generare frammenti di codice personalizzati&#46;

**Risultati** &#45; Se chiedi ulteriore assistenza nella programmazione, il flusso di lavoro usa Microsoft Learn MCP per

**trovare risorse, poi passa il compito all&#39;agente di programmazione affinché generi frammenti con relative spiegazioni&#46;** L&#39;esempio di programmazione fornito genera codice con il modello; non esegue quel codice in Code

**Interpreter&#46;** Progettare l&#39;architettura della nostra applicazione agente
Ora che abbiamo definito ciascuno dei nostri agenti, creiamo un diagramma dell&#39;architettura che ci aiuti a capire come ogni agente collaborerà con gli altri o lavorerà autonomamente, a seconda dell&#39;attività&#58;
Architettura dell&#39;agente
Nella Lezione 2, il sistema che consiglia attività GitHub viene eseguito separatamente&#46; Se vuoi assistenza per analizzare o programmare un problema consigliato, copialo nel flusso di lavoro di onboarding&#46; Il flusso di lavoro stesso instrada le richieste tra gli specialisti dei dipendenti, dell&#39;apprendimento e della programmazione&#46;

## Prossimi passi

Ora che abbiamo progettato ciascun agente e il nostro sistema agentico, passiamo alla lezione successiva, in cui svilupperemo ciascuno di questi agenti&#46;

![Risorse](../../../translated_images/it/agent-architecture.4fd5efa371e77a3c.webp)

Panoramica di Foundry Agent Service

## Agenti prompt in Foundry Agent Service

Usare l&#39;harness Microsoft Copilot con gli agenti prompt!

## anteprima

- [Annuncio dell&#39;harness Microsoft Copilot e resilienza degli agenti ospitati](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti basati sull&#39;harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Confronto tra agenti dichiarativi e agenti con motore personalizzato per Microsoft 365 Copilot (Integrazione di Microsoft Agent Framework con Foundry Agent Service)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ritiro dei flussi di lavoro dichiarativi di Foundry e migrazione](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Resilienza per gli agenti ospitati di lunga durata](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Successivo](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Lezione 2 — Sviluppo di agenti](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Lezione 2 — Sviluppo di agenti](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Lezione 2 — Sviluppo di agenti](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Successivo:** [Lezione 2 — Sviluppo di agenti](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->