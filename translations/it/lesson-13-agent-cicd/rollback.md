# Ripristinare una versione precedente di un agente ospitato

Una versione di un agente ospitato è immutabile e i numeri di versione non vengono mai riutilizzati. Un ripristino è quindi una **modifica dell'instradamento**: che indirizza l'endpoint dell'agente all'ultima versione funzionante. Non viene ricompilato né ridistribuito nulla e la versione difettosa resta disponibile per la diagnosi.

> **Stato:** verificato il 10 dicembre 2026 con azd 1.40.2 e l' `azure.ai.agents` estensione 1.3.1. Alcune parti delle indicazioni Learn per la CI/CD sono contrassegnate come **(anteprima)**, quindi i comandi e l'output possono cambiare. Questa guida operativa fa parte della [Lezione 13](README.md).

## Prima di iniziare

Servono tre cose:

- Il **nome dell'agente** (il `name` del servizio in `azure.yaml`) e il **nome del servizio** (la chiave in `services:`). Nella lezione sono `dev-onboarding` per entrambi. I `azd ai agent` comandi richiedono il nome del servizio. azd si arresta con `no azure.ai.agent service named '<agent-name>' found in azure.yaml` se gli si fornisce un nome di agente diverso da quello del servizio. Gli URL delle richieste qui sotto usano il nome dell'agente.
- Il **numero dell'ultima versione funzionante**. Il riepilogo del job dell'esecuzione non riuscita lo indica come `Previous version`. Puoi anche leggerlo nel portale Foundry.
- L'ambiente azd per la fase che stai correggendo, creato con `azd env new` o selezionato con `azd env select <environment>`, e le credenziali di accesso al progetto.

## 1. Fissa l'endpoint sulla versione funzionante

L'endpoint serve la versione più recente, a meno che non venga specificato un selettore di versione. Aggiungi un selettore al servizio in `azure.yaml`. Usa un numero di versione letterale, una singola regola e il 100 percento del traffico. azd non espande i `${VAR}` riferimenti all'interno di questo blocco.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Applica la modifica. Questa operazione non crea una nuova versione:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Il passaggio della pipeline **Ripristina la versione precedente** fa automaticamente la stessa cosa se un passaggio successivo alla promozione non riesce e genera un avviso. Questo passaggio ripristina solo la versione precedente. Non elimina mai la versione candidata.

## 2. Verifica cosa serve l'endpoint

Leggi di nuovo il selettore. L'output deve mostrare una sola regola, per la versione funzionante, al 100 percento:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Poi verifica con una richiesta effettiva. Invia una **senza** una sessione, perché una sessione fissata a una versione continua a usare quella versione mentre il relativo calcolo è in esecuzione. La risposta indica in `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Infine, ripeti i test rapidi allo stesso modo della pipeline ([Passaggio 2 della lezione](README.md#step-2-replay-the-smoke-cases)). Non inviano alcuna versione, quindi verificano l'instradamento usato dai client.

## 3. Scopri chi sta ancora usando la versione difettosa

- **Le nuove richieste** seguono l'endpoint, quindi raggiungono la versione funzionante non appena l'aggiornamento riesce.
- **Le sessioni fissate a una versione** continuano a usarla. Dopo il timeout di inattività (15 minuti per impostazione predefinita) una sessione di questo tipo riprende a usare la versione dell'endpoint.

## 4. Risolvi il problema definitivamente

Fissare di nuovo la versione è una soluzione temporanea. Una volta individuata la causa, distribuisci la correzione tramite la pipeline:

1. Ripristina o correggi la modifica in `main`. La pipeline distribuirà quindi una **nuova** versione, fisserà la produzione alla versione attualmente attiva, eseguirà i test rapidi sulla candidata e la promuoverà dopo l'approvazione.
2. Non eseguire di nuovo il workflow di un'esecuzione relativa a un commit precedente. Il primo passaggio si interrompe intenzionalmente quando `main` è presente un commit più recente, così un'esecuzione obsoleta non può mai sovrascrivere una versione più recente.
3. Annota il numero di versione e il motivo nel record della release (la pull request o un problema). Un nuovo fissaggio manuale non viene salvato in git, perché la pipeline modifica `azure.yaml` solo la copia nel runner.

## Elimina una versione difettosa solo come operazione di pulizia

Eliminare una versione non equivale a ripristinarla, perché non cambia la versione servita dall'endpoint. Una volta fissato l'endpoint in modo sicuro e quando la versione non serve più, elimina soltanto quella versione:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Senza `--version`, il comando elimina l'intero agente e tutte le sue versioni. `--force` termina le sessioni attive ed è necessario come consenso quando lo esegui con `--no-prompt`.

## Quando l'instradamento non cambia

| Sintomo | Causa probabile | Cosa fare |
| --- | --- | --- |
| `endpoint update` chiede di confermare una modifica | azd chiede il consenso per una modifica incompatibile. `--force` salta la richiesta di conferma. | Leggi il messaggio, quindi passa `--force` se la modifica è quella che intendi apportare. |
| `endpoint show` mostra ancora la versione difettosa | La regola non è stata salvata nel `azure.yaml` letto da azd. | Verifica di trovarti nella cartella dell'agente e che il nome del servizio corrisponda, quindi aggiorna di nuovo. |
| Le richieste continuano a provenire dalla versione difettosa | Il chiamante sta usando una sessione fissata a quella versione. | Avvia una nuova sessione oppure attendi il timeout di inattività. |
| `azd ai agent show` non riesce | Legge i valori che `azd deploy` scrive nell'ambiente azd, ma questo ambiente non ne contiene ancora. | Usa `azd ai agent endpoint show`. Funziona anche con un ambiente nuovo. |
| La pipeline non ha ripristinato la versione | L'errore si è verificato prima della promozione, quindi la produzione non è mai stata spostata. | Non devi fare nulla. Controlla l'endpoint per sicurezza. |

## Vedi anche

- [Lezione 13: distribuisci agenti con CI/CD](README.md)
- [Gestire gli agenti ospitati](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promuovere gli agenti ospitati in produzione con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->