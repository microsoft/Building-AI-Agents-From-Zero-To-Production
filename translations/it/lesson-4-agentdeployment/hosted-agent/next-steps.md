# Dopo la distribuzione

Verifica che la versione del tuo agente sia **attiva** nel portale Foundry prima di avviare il
[backend ChatKit della lezione 4](../README.md#3-start-the-chatkit-backend). La creazione di una versione avvia
il provisioning; non esiste un `start` comando.

Il percorso consigliato `azd` distribuisce il codice in un **preesistente** progetto. I facoltativi `infra/`
I file Bicep effettuano il provisioning solo di un registro e di un gruppo di risorse, ma **non** creano un progetto Foundry
progetto, assegnare le autorizzazioni del registro o distribuire il codice dell'agente. Non vengono utilizzati da `azure.yaml`.

Al termine, rimuovi le versioni dell'agente di training e tutte le immagini che hai creato. Elimina un gruppo di risorse
solo se era dedicato a questo esercizio. Non eliminare un progetto Foundry condiviso, un modello
deployment o un archivio vettoriale dei dipendenti.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->