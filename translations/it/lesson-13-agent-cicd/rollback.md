# Eseguire il rollback di un agente ospitato

Una versione di un agente ospitato è immutabile e i numeri di versione non vengono mai riutilizzati. Un rollback è quindi una **modifica dell'instradamento**: che punta l'endpoint dell'agente all'ultima versione funzionante. Non viene ricompilato né ridistribuito nulla e la versione difettosa resta disponibile per la diagnosi.

> **Stato:** verificato il 10 dicembre 2026 con azd 1.40.2 e l'estensione `azure.ai.agents` 1.3.1. Alcune parti delle indicazioni Learn per CI/CD degli agenti ospitati sono contrassegnate come **(anteprima)**, perciò i comandi e l'output possono cambiare. Questa procedura fa parte della [Lezione 13](README.md).

## Prima di iniziare

Servono tre cose:

- Il **nome dell'agente** (il `name` del servizio in `azure.yaml`) e il **nome del servizio** (la chiave sotto `services:`). Nella lezione sono `dev-onboarding` per entrambi. I `azd ai agent` comandi richiedono il nome del servizio. azd si interrompe con `no azure.ai.agent service named '<agent-name>' found in azure.yaml` se gli si fornisce un nome agente diverso dal nome del servizio. Gli URL delle richieste qui sotto usano il nome dell'agente.
- Il **numero dell'ultima versione funzionante**. Il riepilogo del processo dell'esecuzione non riuscita lo indica come `Previous version`. Puoi leggerlo anche nel portale Foundry.
- L'ambiente azd per la fase che stai correggendo, creato con `azd env new` o selezionato con `azd env select <environment>`, e le credenziali di accesso al progetto.

## 1. Imposta l'endpoint sulla versione funzionante

L'endpoint serve la versione più recente, a meno che non sia specificato un selettore di versione. Aggiungi un selettore al servizio in `azure.yaml`. Usa un numero di versione letterale, un'unica regola e il 100 percento del traffico. azd non espande i riferimenti `${VAR}` all'interno di questo blocco.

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

Applicalo. Non crea una nuova versione:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Il passaggio della pipeline **Ripristina la versione precedente** fa automaticamente la stessa cosa quando un passaggio successivo alla promozione non riesce e segnala un avviso. Questo passaggio ripristina solo la versione precedente. Non elimina mai la versione candidata.

## 2. Verifica quale versione serve l'endpoint

Rileggi il selettore. L'output deve mostrare una sola regola, per la versione funzionante, al 100 percento:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Poi verifica con una richiesta reale. Inviane una **senza** una sessione, perché una sessione fissata a una versione rimane su quella versione mentre la relativa risorsa di calcolo è attiva. La risposta indica in `agent_reference.version`:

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

Infine, ripeti i casi di smoke test come fa la pipeline ([nel passaggio 2 della lezione](README.md#step-2-replay-the-smoke-cases)). Non specificano una versione, quindi verificano l'instradamento usato dai tuoi client.

## 3. Scopri chi sta ancora usando la versione difettosa

- **Le nuove richieste** seguono l'endpoint e raggiungono quindi la versione funzionante non appena l'aggiornamento riesce.
- **Le sessioni fissate a una versione** continuano a usarla. Al termine del timeout di inattività (di 15 minuti per impostazione predefinita) la sessione riprende usando la versione dell'endpoint.

## 4. Risolvi il problema definitivamente

Reimpostare il puntamento è una soluzione temporanea. Una volta individuata la causa, distribuisci la correzione tramite la pipeline:

1. Annulla o correggi la modifica in `main`. La pipeline distribuisce quindi una **nuova** versione, imposta la produzione sulla versione attualmente attiva, esegue gli smoke test sulla candidata e la promuove dopo l'approvazione.
2. Non rieseguire il workflow relativo a un commit precedente. Il primo passaggio si interrompe intenzionalmente quando `main` è presente un commit più recente, così un'esecuzione obsoleta non può mai sovrascrivere una versione più recente.
3. Annota il numero di versione e il motivo nel registro delle release (nella pull request o in una issue). Una reimpostazione manuale del puntamento non viene salvata in git, perché la pipeline modifica `azure.yaml` solo nella copia del runner.

## Elimina una versione difettosa solo come operazione di pulizia

Eliminare una versione non equivale a un rollback, perché non cambia ciò che serve l'endpoint. Quando l'endpoint è impostato in modo sicuro e la versione non serve più, elimina solo quella versione:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Senza `--version`, il comando elimina l'intero agente e tutte le sue versioni. `--force` termina le sessioni attive ed è necessario come consenso quando esegui il comando con `--no-prompt`.

## Quando l'instradamento non cambia

| Sintomo | Causa probabile | Cosa fare |
| --- | --- | --- |
| `endpoint update` ti chiede di confermare una modifica | azd richiede il consenso per una modifica incompatibile. `--force` salta la richiesta di conferma. | Leggi il messaggio, quindi passa `--force` se la modifica è quella che intendi applicare. |
| `endpoint show` mostra ancora la versione difettosa | La regola non è stata salvata nel `azure.yaml` letto da azd. | Verifica di trovarti nella cartella dell'agente e che il nome del servizio corrisponda, quindi aggiorna di nuovo. |
| Le richieste continuano a provenire dalla versione difettosa | Il chiamante sta usando una sessione fissata a quella versione. | Avvia una nuova sessione o attendi il timeout di inattività. |
| `azd ai agent show` non riesce | Legge valori che `azd deploy` scrive nell'ambiente azd, ma questo ambiente non ne contiene ancora. | Usa `azd ai agent endpoint show`. Funziona con un ambiente appena creato. |
| La pipeline non ha ripristinato la versione | L'errore si è verificato prima della promozione, quindi la produzione non è mai stata spostata. | Non devi fare nulla. Verifica per sicurezza l'endpoint. |

## Vedi anche

- [Lezione 13: Distribuisci agenti con CI/CD](README.md)
- [Gestire gli agenti ospitati](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promuovere gli agenti ospitati in produzione con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->