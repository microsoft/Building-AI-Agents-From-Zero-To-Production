# Esegui la stessa attività di onboarding con due runtime di prompt Foundry

Un [agente di prompt salvato](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ha un nome e una versione nel tuo progetto Foundry. Foundry ne esegue le istruzioni. È diverso da un esempio DevUI della Lezione 2, in cui Python orchestra le chiamate al modello, e da [l'agente ospitato della Lezione 4](../../lesson-4-agentdeployment/README.md), in cui Foundry esegue **il tuo codice**.

| Prova | Cosa osservare |
| --- | --- |
| [Runtime di prompt predefinito](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Un agente con versione risponde a una domanda su una checklist. Nessun container, orchestrazione personalizzata o strumento harness. |
| [Harness Microsoft Copilot (anteprima)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | È sempre un agente di prompt. Può scrivere la checklist nella sua area di lavoro gestita e leggerla al turno successivo. Non serve alcuna immagine Docker né un harness locale da eseguire. |

## 1. Crea un agente di prompt predefinito

Installa i [requisiti nella directory radice](../../../../requirements.txt), accedi con `az login`, e copia [`.env.example`](../../../../.env.example) in `.env` nella directory radice del repository. Imposta `FOUNDRY_PROJECT_ENDPOINT` e `FOUNDRY_MODEL` sul tuo **progetto** endpoint e **nome del deployment**. La tua identità deve avere accesso **Foundry User** a quel progetto.

Dalla directory radice del repository:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Cerca `Created onboarding-…, version …` seguito da una checklist non vuota. Lo script crea un agente con un nome univoco, avvia una conversazione, chiama l'endpoint Responses dell'agente ed elimina la conversazione e l'agente di esempio all'uscita. L'SDK `allow_preview=True` abilita il **client con ambito agente**; ma non abilita l'harness Copilot. Questa chiamata comporta un consumo del modello. Se interrompi il processo prima della pulizia, elimina in Foundry solo l'agente di esempio indicato.

## 2. Prova l'harness Copilot gestito (anteprima pubblica)

Usa un **nuovo nome per l'agente**: durante questa anteprima non puoi aggiungere o rimuovere l'harness modificando una versione esistente dell'agente. Controlla prima le [aree e i modelli supportati](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Il deployment deve supportare il ragionamento e le chiamate agli strumenti; i deployment con modello personalizzato non sono supportati. Questa anteprima non prevede uno SLA di produzione.

Usa un **progetto di apprendimento esistente** e il deployment del modello. Installa [azd e le estensioni Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), accedi con `azd auth login`, e apri `managed-harness` in un terminale. Abilita l'anteprima per quella shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

In Bash, usa `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Imposta esplicitamente l'ambiente azd: è separato dall'ambiente Python del repository `.env`. Sostituisci i segnaposto qui sotto con i tuoi valori esistenti. Se `onboarding-checklist` è già in uso, modifica il `name` del servizio in `azure.yaml` con un nuovo nome prima del deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Controlla la versione pubblicata: la sua definizione dovrebbe includere `kind: prompt`, `harness.type: microsoft_copilot_preview`, e solo la lettura dei file/e la scrittura abilitate nel set di strumenti dell'harness. L'esempio non ha bisogno di shell, accesso al Web, subagenti o connessioni a strumenti.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Cerca le operazioni sui file nella traccia della risposta, non solo un'affermazione che è stato scritto un file. Nell'output dell'SDK sono `function_call` elementi come `create` e `view`, ciascuno seguito da `function_call_output`. Il secondo turno deve usare la **stessa conversazione**. Una nuova conversazione ha un'area di lavoro separata e non può vedere il file; non si tratta di un archivio permanente di documenti. Nel codice dell'SDK usa l'endpoint Responses dell' **agente** e una conversazione esplicita in ogni richiesta. In questo caso, l'endpoint Responses a livello di progetto non è intercambiabile.

Rileggere la checklist come testo è diverso dal restituire un file scaricabile. Per restituire file generati o usare un Toolbox, anche l' **identità dell'agente** deve avere il ruolo Foundry User nel progetto; assegnarlo solo allo sviluppatore non basta. Questo laboratorio non richiede nessuna di queste funzionalità.

Al termine, esegui `azd ai agent delete` nella directory di questo esempio. Controlla il nome di destinazione nella richiesta di conferma; **non** eliminare il progetto condiviso o il gruppo di risorse. In uno script, `--no-prompt` è inoltre necessario specificare `--force` come consenso esplicito. Consulta [Usare l'harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) per informazioni aggiornate sui limiti relativi a strumenti, file, identità e anteprima.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->