# Lezione 13: Distribuire agenti con CI/CD/CD

Nelle lezioni 4 e 5 hai distribuito manualmente l'agente Developer Onboarding con `azd deploy`. Funziona per una prima release. Non funziona alla decima: nessuno ricorda quale versione è attiva, nessuno ripete i controlli e una modifica errata al prompt raggiunge gli utenti prima che qualcuno la legga.

In questa lezione aggiungi una pipeline allo stesso agente. Ogni pull request viene valutata. Ogni merge viene compilato, testato, distribuito in staging, sottoposto a smoke test e promosso in produzione solo dopo l'approvazione di una persona. Avrai due workflow GitHub Actions pronti da copiare, un file di smoke test che puoi rieseguire sul tuo portatile, una piccola valutazione e una procedura di rollback.

> **Stato:** verificato il 10 dicembre 2026. Il `azd ai eval` comando (estensione `azure.ai.evaluations` 1.0.0-beta.2) e la `microsoft/ai-agent-evals` GitHub Action sono in **beta**, e parti delle indicazioni Learn su CI/CD per agenti ospitati sono contrassegnate come **(anteprima)**. I comandi e i risultati possono cambiare. Le pagine Learn sono elencate in [Fonti](#sources).

> **Cosa è stato convalidato:** i test offline in `tests/test_agent_cicd.py` e `actionlint` verificano entrambi i modelli di workflow. I comandi eseguiti dai workflow sono stati provati manualmente con un progetto Microsoft Foundry temporaneo, usando azd 1.40.2 e `azure.ai.agents` 1.3.1. **Non è stata eseguita alcuna workflow su GitHub-hosted runner e `azd pipeline config` non è stato eseguito.** L'elenco completo è in [Cosa è stato convalidato](#what-is-validated).

## Obiettivi di apprendimento

Al termine di questa lezione saprai:

- Spiegare in che modo la distribuzione di un agente differisce da quella di una normale app.
- Configurare l'accesso senza password da GitHub ad Azure (OIDC), e sapere esattamente cosa `azd pipeline config` crea.
- Impedire il merge delle pull request se la percentuale di superamento della valutazione non è sufficiente, usando `azd ai eval`.
- Distribuire in staging, eseguire uno smoke test e promuovere in produzione previa approvazione, senza inviare traffico a una versione non testata.
- Eseguire il rollback indirizzando l'endpoint a una versione notoriamente funzionante.
- Mantenere la pipeline economica, sicura per le pull request provenienti da fork e protetta dagli attacchi alla supply chain.

## Prerequisiti

| Ti servono | Perché |
| --- | --- |
| L'agente ospitato della lezione 4, distribuito almeno una volta | La pipeline distribuisce `lesson-4-agentdeployment/hosted-agent`. |
| [Lezione 3](../lesson-3-agent-evals/README.md) (valutazioni) | Il gate riutilizza l'idea dei valutatori con punteggio assegnato da un giudice. |
| Un repository GitHub che puoi amministrare, con gli ambienti | Gli ambienti contengono le approvazioni e le variabili per ogni fase. Con il piano GitHub Free, gli ambienti sono disponibili solo per i repository pubblici. |
| Azure Developer CLI (`azd`) 1.40.2 o versione successiva | I modelli fissano la versione 1.40.2. |
| L' `azure.ai.agents` estensione (1.3.1) | Installala con `azd extension install azure.ai.agents --version 1.3.1`. |
| L' `azure.ai.evaluations` estensione (**beta**, 1.0.0-beta.2) | Installala con `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Il pacchetto dell' `microsoft.foundry` estensione non la include, quindi installala esplicitamente. |
| Python 3.13 | I test dell'agente della lezione 4 vengono eseguiti con la versione 3.13 in CI. |
| GitHub CLI (`gh`) | Imposta le variabili e verifica i pin delle action. |
| `jq` e `yq` (facoltativo) | Ripeti i passaggi del workflow sul tuo computer. I modelli usano le copie già presenti sui runner ospitati da GitHub. |
| Autorizzazione a creare una registrazione dell'app Microsoft Entra e ad assegnare ruoli nel progetto Foundry | OIDC richiede un'identità per la pipeline. Se non puoi crearla, chiedi a un amministratore. |

I modelli leggono il nome della distribuzione del modello dalla variabile `MODEL_DEPLOYMENT` e il corso usa `gpt-5.1` per la chat e per il giudice della valutazione. I modelli vengono ritirati secondo un calendario pubblicato, quindi consulta il [calendario di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) prima di scegliere una distribuzione per una pipeline che verrà eseguita per mesi.

## In che modo la distribuzione di agenti differisce da quella di app

Una pipeline per agenti ha le stesse fasi di qualsiasi altra: compilazione, test, distribuzione, rilascio. Ciò che cambia è quello che ogni fase può garantire.

| Aspetto | Pipeline di una normale app | Pipeline di un agente |
| --- | --- | --- |
| Cosa significa superare un test | Stesso input, stesso output. Verifichi l'uguaglianza. | Lo stesso prompt produce ogni volta una formulazione diversa. **I casi di smoke test** verificano sottostringhe approssimative, senza distinzione tra maiuscole e minuscole, per dimostrare che l'agente è attivo e opera nel proprio ambito. Una **valutazione** misura la qualità: un modello giudice assegna un punteggio alle risposte su un dataset e il gate verifica una percentuale di superamento, non che «sia tutto verde». |
| Cosa cambia senza un commit | Quasi nulla: le dipendenze sono bloccate. | La distribuzione del modello (le versioni vengono ritirate, le quote cambiano), così come gli endpoint degli strumenti e i contenuti del vector store. Lo stesso commit può comportarsi diversamente la settimana successiva, quindi esegui controlli anche secondo una pianificazione ([Lezione 12](../lesson-12-production-monitoring/README.md)). |
| Distribuzione e rilascio | La distribuzione coincide con il rilascio. | `azd deploy` crea una nuova versione immutabile dell'agente **versione**. L'endpoint dell'agente fornisce la versione più recente, a meno che tu non ne specifichi una. Il rilascio consiste in una modifica dell'instradamento, quindi prima fissa la versione di produzione. |
| Rollback | Ridistribuisci la build precedente. | Indirizza l'endpoint a una versione precedente. Le versioni restano disponibili finché non le elimini e i numeri di versione non vengono mai riutilizzati. |
| Identità | Un'identità di distribuzione. | L'identità della pipeline esegue la distribuzione. L'identità di ciascun agente chiama modelli e strumenti durante l'esecuzione. Assegna a ciascuna solo i ruoli necessari. |
| Ambienti | Spesso un'app con più slot. | Learn consiglia un progetto Foundry per ogni ambiente. |
| Costo di un'esecuzione di test | Minuti di CPU. | Anche token del modello. Una valutazione su cinque righe ha usato circa 10-12 mila token del giudice e nella prova di questa lezione è durata circa un minuto. |

## Contenuti della lezione

| Percorso | Descrizione |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push su `main`: compilazione e test, distribuzione in staging, smoke test e quindi promozione in produzione dopo un'approvazione. |
| `workflows/evaluate-agent.yml` | Gate per le pull request: controlli offline per tutti e una valutazione dal vivo per le pull request provenienti dallo stesso repository. |
| `smoke-cases.json` | Cinque casi di smoke test ripetibili, nel formato usato dal workflow di smoke test del corso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | La definizione della valutazione e il suo dataset di cinque righe. |
| `evals/evidence.jq` | Crea l'artefatto con le prove a partire da un elenco di elementi consentiti, in modo che le risposte dell'agente non escano mai dall'esecuzione. |
| `rollback.md` | La procedura di rollback. |

I workflow si trovano in questa cartella, non in `.github/workflows/`, quindi non vengono mai eseguiti nel repository del corso. Copiali nel tuo repository per usarli ([passaggio 5](#step-5-copy-and-adapt-the-templates)).

## Panoramica della pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Dove | La pipeline si interrompe quando |
| --- | --- | --- |
| Test unitari | `build-test`, `offline-checks` | Un test dell'agente non viene superato oppure l'agente non ha test. |
| `azd ai agent doctor --local-only` | `build-test` | La definizione del progetto o i file di packaging non sono corretti. Non è necessario accedere ad Azure. |
| Casi di smoke test | `deploy-staging`, `promote-production` | Una versione distribuita non risponde o esce dal proprio ambito. |
| Percentuale di superamento della valutazione | `live-eval` | Viene superato meno dell'80% delle righe. |
| Approvazione dell'ambiente | `evaluation`, `production` | Un revisore obbligatorio non ha approvato. |
| Controllo della versione servita | `promote-production` | L'endpoint non serve la versione appena promossa. |

## Passaggio 1: esegui i controlli sul tuo computer

Esegui ciò che esegue il job `build-test` , così una pipeline in errore non ti coglierà di sorpresa.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Quindi esegui il controllo offline del progetto. Non richiede l'accesso: i valori segnaposto sostituiscono il progetto Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Il comando termina con 0 se almeno un controllo è stato superato e nessuno è fallito, con 1 se un controllo è fallito e con 2 se tutti i controlli sono stati ignorati. `azd env new` imposta il nuovo ambiente come predefinito, quindi al termine elimina la cartella `.azure/offline` ed esegui `azd env select <your-environment>` per tornare al tuo ambiente.

## Passaggio 2: ripeti i casi di smoke test

`smoke-cases.json` ha lo stesso formato del file usato dal workflow di smoke test del corso. Ogni caso invia un prompt all'endpoint Responses dell'agente e controlla la risposta:

| Verifica | Significato |
| --- | --- |
| `status` | Il codice di stato HTTP deve corrispondere. |
| `contains_any` | Deve comparire almeno una delle parole. |
| `contains_all` | Devono comparire tutte le parole. |
| `contains_none` | Non deve comparire nessuna delle parole. |

La corrispondenza non distingue tra maiuscole e minuscole, quindi tollera le riformulazioni dell'agente. `save_response_id_as` e `use_previous_response_id` concatenano due turni, proprio come fa `threading-turn-2` per verificare che l'agente ricordi ciò che hai detto.

Limita i casi di smoke test a pochi e mantienili economici. Dimostrano che l'agente è attivo e opera nel proprio ambito. La valutazione giudica la qualità.

La pipeline esegue questi casi con l'action `JFolberth/ai-smoketest` . Puoi eseguire lo stesso script del runner, fissato allo stesso commit, dal tuo portatile. Per prima cosa distribuisci l'agente e leggi la versione che ha creato:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

L' `show` output include gli ID, quindi leggi solo i campi che ti servono: `name`, `version` e `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Sostituisci `--agent-version 1` con la versione `show` indicata. Ometti il flag per testare la versione servita dall'endpoint. Imposta `FOUNDRY_PROJECT_ENDPOINT` su `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Elimina `smoke-tests.py` quando hai finito. È una copia scaricata, non fa parte della lezione.

## Passaggio 3: consenti a GitHub di accedere ad Azure senza un segreto

OpenID Connect (OIDC) consente a un workflow di scambiare un token GitHub di breve durata con un token Azure. Non memorizzi alcuna password. Azure si fida di una **credenziale federata** che specifica che i token provenienti da questo repository e con questo subject possono agire come questa app. L' `azure/login` action esegue lo scambio. `azd config set auth.useAzCliAuth true` poi fa in modo che azd riutilizzi la sessione di Azure CLI.

Puoi creare l'identità in due modi:

| | `azd pipeline config` | Manuale (portale o `az`) |
| --- | --- | --- |
| Impegno richiesto | Un comando interattivo. | Più passaggi. |
| Ruoli | Assegna Contributor e User Access Administrator per impostazione predefinita. `--principal-role` modifica i ruoli. | Assegni i ruoli indicati da Learn: **Foundry User** e **Contributor** nel progetto Foundry. |
| Credenziali federate | Solo subject di branch e pull request. | Una per ogni subject usato, inclusi gli ambienti. |
| Variabili | Scrive le variabili del repository. | Le scrivi tu. |
| Ideale per | Imparare con una sottoscrizione sandbox. | Sottoscrizioni condivise e di produzione. |

### Cosa `azd pipeline config` fa

`azd pipeline config` è interattivo. Non può essere eseguito con `--no-prompt`, nemmeno quando azd attiva automaticamente la modalità senza prompt in CI. Poiché modifica il tenant, questa lezione **non** lo ha eseguito. La descrizione qui sotto proviene dalla guida del comando e dal codice sorgente di azd 1.40.2.

```bash
azd pipeline config
```

Il comando:

1. Crea o riutilizza (`--principal-id`, `--principal-name`), una registrazione dell'app Microsoft Entra e un service principal.
2. Assegna i ruoli. Per impostazione predefinita assegna Contributor e User Access Administrator nella sottoscrizione: molto più di quanto serva a una pipeline di distribuzione.
3. Aggiunge credenziali federate con l'issuer `https://token.actions.githubusercontent.com` e l'audience `api://AzureADTokenExchange`. I subject sono `repo:<owner>/<repo>:pull_request`, il branch corrente e `main`.
4. Imposta le **variabili**, del repository, non i segreti: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` e `AZURE_CLIENT_ID`. Questi ID non sono credenziali. I segreti provengono solo da `pipeline.secrets` in `azure.yaml`.
5. Aggiunge uno `.github/workflows/azure-dev.yml` starter quando il repository non ne ha uno. Non è fissato a una versione e ha un `id-token: write`a livello principale, quindi usa invece i modelli di questa lezione.

In realtà **non** crea credenziali federate per gli ambienti GitHub. Se hai usato una versione meno recente di azd e i tuoi parametri Bicep o Terraform contengono virgolette, barre rovesciate o nuove righe, eseguilo di nuovo dopo aver aggiornato azd alla versione 1.40.2, perché questa release ha cambiato il modo in cui vengono memorizzati questi valori (consulta le note di rilascio in [Fonti](#sources)).

Non usare `--auth-type client-credentials` per questa pipeline. Crea un segreto di lunga durata, proprio ciò che OIDC evita.

### Aggiungi le credenziali dell'ambiente

Un job che dichiara `environment:` ottiene il subject OIDC `repo:<owner>/<repo>:environment:<name>`. Ciascuno dei tre ambienti nei template richiede una propria credenziale federata:

| Job | Ambiente | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Salva questo file come `credential-production.json`, poi ripeti l'operazione per gli altri due, usando per ciascuno il proprio nome e subject. Questo passaggio non è stato eseguito durante la lezione:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Quindi assegna all'identità i ruoli che Learn indica per la distribuzione del codice, **Foundry User** e **Contributor**, nel progetto Foundry di destinazione. Assegna il ruolo al progetto, non alla sottoscrizione. Le distribuzioni dei container richiedono ruoli aggiuntivi di Azure Container Registry. Usa un progetto Foundry distinto e, idealmente, un'identità distinta per la produzione.

## Passaggio 4: crea gli ambienti e le variabili

Crea gli ambienti in **Impostazioni** > **Ambienti**:

| Ambiente | Usato da | Protezione |
| --- | --- | --- |
| `evaluation` | La valutazione live della pull request | Revisori obbligatori. Una pull request proveniente dallo stesso repository può modificare il file del workflow, quindi questa approvazione impedisce al codice non revisionato di accedere ad Azure. |
| `staging` | Distribuzione in staging | Rami di distribuzione: `main` solo. |
| `production` | Promozione in produzione | Revisori obbligatori (fino a sei), **Impedisci l'auto-revisione**, rami di distribuzione: `main` solo. |

Il valore di `environment:` di un job determina le variabili e i segreti dell'ambiente che legge; i segreti dell'ambiente sono disponibili a un job solo dopo il superamento delle approvazioni. Ecco perché i template leggono i valori di Foundry da ciascun ambiente. L'unica eccezione è `AGENT_EVAL_ENABLED`: il `live-eval` del job `if:` viene valutato prima che l'ambiente sia noto, quindi questa opzione deve essere una variabile del **repository** .

Aggiungi queste variabili a **ciascun** ambiente, usando i valori specifici di quell'ambiente. Usa `gh variable set` oppure la pagina delle impostazioni:

| Nome | Valore |
| --- | --- |
| `AZURE_CLIENT_ID` | L'ID applicazione della registrazione dell'app (client) . |
| `AZURE_TENANT_ID` | L'ID del tenant Entra. |
| `AZURE_SUBSCRIPTION_ID` | La sottoscrizione che contiene il progetto Foundry. |
| `AZURE_LOCATION` | L'area del progetto, ad esempio `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | L'ID risorsa Azure del progetto, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Il nome della distribuzione del modello in quel progetto, ad esempio `gpt-5.1`. |
| `VECTOR_STORE_ID` | Il vector store in cui l'agente della Lezione 4 effettua ricerche. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Quindi attiva la valutazione live. Rimane disattivata finché non imposti questa variabile del repository:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Segreti o variabili?

| Valore | Memorizzalo come | Motivo |
| --- | --- | --- |
| ID client, tenant e sottoscrizione | Variabile (o come segreto dell'ambiente, se la tua organizzazione lo preferisce) | Identificano l'identità. Non sono credenziali: è il subject della credenziale federata a determinare chi può accedere. I template leggono `secrets.X || vars.X`, quindi vanno bene entrambe le opzioni. |
| Endpoint Foundry, ID progetto, nome modello | Variabile | Configurazione. |
| Password, chiavi, segreti client | Da nessuna parte. | OIDC li elimina. Se ne aggiungi uno, memorizzalo come segreto dell'ambiente e non stamparlo mai. |

## Passaggio 5: copia e adatta i template

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Modifica questi valori prima di eseguire il push:

| Posizione | Cosa |
| --- | --- |
| `env:` all'inizio di ciascun file | `AGENT_DIR`, `SERVICE` (il nome del servizio in `azure.yaml`), `SMOKE_CASES`e le versioni bloccate. |
| `paths:` I filtri | I filtri non possono leggere `env`, quindi modifica anche i percorsi letterali. |
| `PASS_RATE`, `MAX_ROWS` | La soglia del gate e il limite massimo di dimensione del dataset in `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` e il tuo dataset. |

Ogni azione nei template è bloccata a un SHA di commit completo, con la versione in un commento finale. Verifica personalmente ogni pin. Il comando stampa il commit a cui punta il tag:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Per `actions/checkout` in `v7.0.1` stampa `3d3c42e5aac5ba805825da76410c181273ba90b1`, il valore presente nei template.

## Come funziona il workflow di distribuzione

`deploy-hosted-agent.yml` viene eseguito quando un push modifica `main` l'agente, i casi di smoke test o il workflow, e su richiesta. I valori `permissions` a livello superiore sono vuoti. Ogni job richiede solo le autorizzazioni necessarie e solo i due job di distribuzione ottengono `id-token: write`.

### Compilazione e test

`build-test` non ha accesso ad Azure. Installa le dipendenze dell'agente, esegue i test unitari (e fallisce se non ce ne sono, perché una pipeline senza test non verifica nulla), convalida `smoke-cases.json` con `jq`e poi esegue `azd ai agent doctor --local-only` con valori segnaposto.

### Distribuzione in staging

`deploy-staging` viene eseguito nell'ambiente `staging` , un'esecuzione alla volta (`cancel-in-progress: false`, così un'esecuzione più recente attende invece di interrompere una distribuzione a metà). Accede quindi con OIDC e poi:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` viene eseguito su un runner nuovo, quindi il workflow imposta tutti i valori richiesti da `azure.yaml` dell'agente: il tenant, l'endpoint e l'ID del progetto, la distribuzione del modello e il vector store. Il workflow scrive l'output di `show` in un file sotto `$RUNNER_TEMP` e stampa solo la versione e lo stato. Lo stato deve essere `active`. I casi di smoke test vengono quindi eseguiti esattamente su quella versione.

Prima della distribuzione, il workflow verifica che `azure.yaml` sia elencato nel file `.agentignore`dell'agente. azd include i pacchetti `azure.yaml` insieme al codice, a meno che tu non li escluda, e il job di produzione modifica `azure.yaml` nell'area di lavoro del runner. Senza l'esclusione, una modifica del routing cambierebbe il pacchetto e creerebbe una nuova versione.

### Promozione in produzione

`promote-production` attende l'approvazione di un revisore. Un revisore può approvare anche ore dopo il push, quindi il job inizia con un controllo: se `main` contiene un commit più recente di quello compilato da questa esecuzione, si interrompe. Approva invece l'esecuzione più recente. Poi:

1. **Individua la versione attualmente servita in produzione.** Un runner nuovo non ha lo stato di azd per l'agente, quindi il job chiede all'API REST di Foundry quale versione serve l'endpoint. Un 404 indica che si tratta della prima release.
2. **Blocca la produzione su quella versione.** L'endpoint segue la versione più recente, a meno che un selettore di versione non indichi diversamente, e `azd deploy` applica il selettore in `azure.yaml`. Quindi il job scrive in `azure.yaml`una regola al 100% per la versione corrente, poi esegue `azd ai agent endpoint update "$SERVICE" --force --no-prompt` e controlla il risultato con `azd ai agent endpoint show "$SERVICE" -o json`. Non viene creata alcuna nuova versione.
3. **Distribuisci la versione candidata.** `azd deploy --no-prompt` crea la nuova versione. La produzione continua a servire quella bloccata.
4. **Esegui lo smoke test della versione candidata** tramite una sessione bloccata su una versione. La sessione rimane sulla versione candidata mentre il relativo calcolo è in corso. Dopo il timeout di inattività (15 minuti per impostazione predefinita) riprende a usare la versione dell'endpoint.
5. **Promuovi.** Scrivi una regola al 100% per la versione candidata ed esegui di nuovo `endpoint update` .
6. **Verifica.** Una nuova richiesta senza sessione deve essere servita dalla versione promossa. La risposta la indica in `agent_reference.version`.
7. **Esegui di nuovo lo smoke test come farebbero i client**, senza specificare una versione.
8. **Annulla la promozione in caso di errore.** Se un passaggio successivo alla promozione fallisce, il job ripristina il pin sulla versione precedente. Non elimina mai la versione candidata. Consulta [rollback.md](rollback.md).

Tre dettagli sono importanti e la ripetizione della lezione li ha verificati tutti:

- Il selettore è un valore letterale. azd non espande `${VAR}` all'interno di `agentEndpoint`, quindi il job modifica il file nell'area di lavoro del runner. La modifica non viene mai confermata con un commit.
- Il selettore accetta una sola regola al 100%. Una suddivisione in due regole è stata rifiutata con HTTP 400, quindi i template indirizzano tutto il traffico a una sola versione.
- La prima release non può essere protetta da un gate. Non c'è nulla da bloccare e il selettore predefinito serve la versione più recente. L'approvazione e lo smoke test in staging continuano comunque a proteggerla.

## Passaggio 6: applica un gate alle pull request basato su una valutazione

`evaluate-agent.yml` ha due job.

**`offline-checks`** viene eseguito per ogni pull request, incluse quelle provenienti da fork. Esegue i test dell'agente, convalida i casi di smoke test, verifica che la definizione della valutazione abbia un target agente e almeno un valutatore e fallisce se il dataset è vuoto, contiene una riga senza `query`o ha più di `MAX_ROWS` righe. Non consuma token.

**`live-eval`** viene eseguito solo se sono vere tutte le condizioni seguenti: la variabile del repository `AGENT_EVAL_ENABLED` è `true`, la pull request proviene dallo stesso repository, non è una bozza e l'autore non è Dependabot. Le pull request provenienti da fork e quelle di Dependabot non ricevono segreti né un token OIDC, quindi non possono raggiungerlo. Il job:

1. Distribuisce il codice della pull request come **agente temporaneo** denominato `<agent>-pr<number>-<run id>`, assegnando al servizio un nuovo nome nella copia di `azure.yaml`del runner. Ogni pull request verifica il proprio codice senza mai toccare l'agente reale.
2. Esegue gli smoke test sull'agente temporaneo. Cinque richieste a basso costo verificano che la distribuzione funzioni prima che la valutazione consumi token del valutatore.
3. Registra la valutazione con un nome univoco per l'esecuzione, la avvia e ne attende il completamento:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Crea un artefatto di **evidenza** con `evals/evidence.jq`, scrive una tabella riepilogativa nel job e fa fallire il controllo se il gate non è stato superato.
5. In ogni caso, anche in caso di errore o annullamento, elimina la valutazione e l'agente temporaneo:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Come funziona la percentuale di superamento

`--fail-on "pass-rate=0.8"` divide il numero di righe superate per il numero totale di righe. Le righe non superate, in errore e ignorate vengono tutte conteggiate, quindi una riga non funzionante incide quanto una risposta errata.

La definizione in `evals/azure.eval.yaml` usa il valutatore `builtin.relevance` integrato, che assegna a ogni risposta un punteggio da 1 a 5. Una riga viene superata quando il punteggio raggiunge la soglia del valutatore, che è 3 a meno che tu non imposti `initializationParameters.threshold`. La ripetizione ha confermato che viene rispettata una soglia specifica per valutatore. Il modello giudice proviene da `MODEL_DEPLOYMENT`, quindi l'esecuzione non richiede altre distribuzioni.

Durante la ripetizione, due dettagli hanno richiesto tempo:

- **Mappa la risposta su `{{sample.output_text}}`.** La mappatura predefinita invia `sample.output_items`, che genera un errore nelle righe in cui l'agente ha chiamato lo strumento MCP ospitato. Le righe in errore incidono sulla percentuale di superamento.
- **Per la prima esecuzione, usa il nome della valutazione, non il suo ID.** `azd ai eval run start` richiede `--eval <name>` e `--path`. Il comando `create` di un runner nuovo crea sempre un nuovo gruppo di valutazioni, perciò ogni esecuzione usa un nome distinto e lo elimina.

### Codici di uscita

Learn indica che il comando restituisce 1 sia per una violazione della qualità sia per un errore operativo. Nella ripetizione, azd 1.40.2 con `azure.ai.evaluations` 1.0.0-beta.2 restituiva **2** in caso di violazione della qualità e **1** in caso di errore operativo. Il workflow considera un errore qualsiasi codice di uscita diverso da zero, quindi non dipende da questa differenza. Anche i tuoi script dovrebbero fare lo stesso.

### Contenuto delle evidenze

L'esportazione grezza contiene tutte le risposte dell'agente, un link al report e un nome utente, quindi il workflow non la carica. `evals/evidence.jq` copia solo una lista consentita: le impostazioni del gate, lo stato e il numero di esecuzioni, l'utilizzo dei token e, per ogni riga, la query, la versione dell'agente, il valutatore, il punteggio, la soglia, l'etichetta e una motivazione del giudice limitata a 300 caratteri. La motivazione può citare alcune parole della risposta, quindi considera sensibile l'artefatto. Viene conservato per 14 giorni. I file grezzi vengono eliminati nella fase di pulizia.

### Esegui il gate in autonomia

Prima di fidarti della CI, esegui il gate sul tuo agente distribuito. `evals/azure.eval.yaml` destinazioni `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Prendi `<run-id>` dall'output di `run start` Passa il codice di uscita del gate a `--arg gate_exit`. `export.json` contiene le risposte complete e un link al report, quindi è escluso da Git. Eliminalo quando hai finito. In PowerShell, sostituisci `"$FOUNDRY_PROJECT_ENDPOINT"` con `$env:FOUNDRY_PROJECT_ENDPOINT` e usa `cd lesson-13-agent-cicd\evals`.

### Alternative (Beta)

Learn descrive anche la `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)che accetta gli ID degli agenti come `name:version`. È **Beta**, è un tag mobile e questa lezione non l'ha eseguita. Se decidi di adottarla, fissala a un commit verificato, come qualsiasi altra action qui.

### Una nota sull'API Evals

L'SDK Python di OpenAI mostra un avviso secondo cui l'API Evals della piattaforma OpenAI è deprecata e verrà dismessa il 30 novembre 2026. Le esecuzioni di valutazione di questa lezione sono comunque riuscite il 10 dicembre 2026 e le pagine Learn per `azd ai eval` e la GitHub Action, verificate quel giorno, non menzionano la deprecazione. Questa lezione usa `azd ai eval`, il percorso documentato da Learn per le pipeline. Rileggi le pagine Learn in [Fonti](#sources) prima di basarti su di esso e fai attenzione a eventuali modifiche.

## Protezione dei branch

Proteggi `main` in **Impostazioni** > **Branch** (o un ruleset):

- Richiedi una pull request prima dell'unione e l'approvazione dei Code Owners. Aggiungi una `CODEOWNERS` voce per `.github/workflows/` in modo che le modifiche al workflow siano verificate dai responsabili della pipeline.
- Richiedi i controlli di stato **Controlli offline** e **Valuta l'agente della pull request**.
- Richiedi che i branch siano aggiornati prima dell'unione.
- Blocca i force push e le eliminazioni.

Un job obbligatorio che viene **saltato** risulta `Success` e non blocca l'unione. È così che le pull request da fork, le pull request in bozza e quelle senza un `AGENT_EVAL_ENABLED` impostato superano il gate live. Per i contributi da fork, verifica la modifica, quindi esegui il push del branch nel tuo repository, così la pull request proviene dallo stesso repository e avvia il gate. Considera un `AGENT_EVAL_ENABLED` mancante come un gate disattivato, non come un gate superato.

## Controllo dei costi

| Misura | Come viene usata nei modelli |
| --- | --- |
| Filtri sui percorsi | Entrambi i workflow vengono eseguiti solo quando cambiano l'agente, la valutazione, i casi di smoke test o il file del workflow. |
| Concorrenza | La valutazione annulla un'esecuzione precedente della stessa pull request. I job di distribuzione vengono invece messi in coda, così una distribuzione non viene mai interrotta a metà. |
| Regole di esclusione | Le pull request in bozza, quelle da fork e quelle di Dependabot non avviano mai il job live. |
| Un interruttore | Il job live rimane disattivato finché `AGENT_EVAL_ENABLED` non è `true`. |
| Un limite di righe | `MAX_ROWS` (25) fa fallire il job offline prima che venga speso alcun token. |
| Dataset piccoli | Una valutazione di cinque righe ha utilizzato circa 10-12 mila token del giudice e ha richiesto da 50 a 75 secondi. |

Le chiamate al giudice rientrano nella quota di token al minuto della distribuzione, quindi due pull request valutate contemporaneamente possono ricevere un HTTP 429 su una distribuzione di piccole dimensioni. Se succede, usa una distribuzione separata per la CI. Se un runner si interrompe prima della fase di pulizia, l'agente temporaneo e la valutazione rimangono. Elimina periodicamente gli elementi residui: gli agenti si chiamano `<agent>-pr<number>-<run id>`, le valutazioni `pr<number>-<run id>-<attempt>`. Eliminare una valutazione non elimina il dataset da cui ha letto: dopo aver rieseguito i comandi di questa lezione, nel progetto erano ancora presenti dataset chiamati `eval-data-<timestamp>` che corrispondevano a `evals/dataset.jsonl` , quindi elimina anche quelli (consulta [Pulizia](#clean-up)). Non rieseguire i gate delle pull request secondo una pianificazione. La valutazione continua della produzione è [Lezione 12](../lesson-12-production-monitoring/README.md).

## Rollback

`rollback.md` è il runbook. In breve: un rollback è una modifica del routing, non una nuova distribuzione. Fissa l'endpoint all'ultima versione funzionante con `azd ai agent endpoint update`, quindi verifica quale versione risponde. Non eliminare frettolosamente la versione difettosa. Learn specifica chiaramente che l'eliminazione non è un rollback.

## Rendi la pipeline più sicura

| Pratica | Perché |
| --- | --- |
| Fissa ogni action a un SHA completo del commit, con la versione in un commento finale | I tag possono cambiare. Un tag compromesso viene eseguito nella pipeline con i tuoi permessi. |
| Consenti a Dependabot di aggiornare i riferimenti fissati | Vedi lo snippet qui sotto. Aggiorna insieme lo SHA e il commento. |
| Attiva la policy del repository che richiede SHA completi per i commit delle action | La piattaforma rifiuta così le action non fissate, invece di affidarsi alla revisione. |
| `permissions: {}` all'inizio, poi per ogni job | Un job non riceve nulla che non abbia richiesto. `id-token: write` compare solo nei job che accedono ad Azure. |
| `persist-credentials: false` al checkout | Il token del job non rimane nel repository estratto. |
| Non usare mai `pull_request_target` con codice proveniente dalla pull request | Viene eseguito con i segreti. Questi modelli usano `pull_request`. |
| Non inserire mai `${{ github.event.* }}` testo all'interno di `run:` | Titoli non attendibili e nomi di branch possono diventare codice shell. Passali tramite `env:`. |
| Non stampare `azd env get-values` grezzi `azd ai agent show` output | Includono ID ed endpoint. Stampa solo i due campi che ti servono. |
| Tieni gli ID fuori dai blocchi `env:` dei passaggi che non puoi nascondere | GitHub stampa i valori `env:` di un passaggio all'inizio del log, quindi i modelli passano gli ID delle esecuzioni tramite file in `$RUNNER_TEMP`. |
| Rivedi le modifiche a `.github/workflows/` tramite Code Owners | Una pull request proveniente dallo stesso repository può modificare il workflow che ottiene l'accesso ad Azure. L'approvazione dell' `evaluation` ambiente è il secondo controllo. |

Dependabot legge i workflow solo da `.github/workflows/`, quindi copia prima i modelli. Salva questo file come `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Risoluzione dei problemi

| Sintomo | Causa | Soluzione |
| --- | --- | --- |
| `azure/login` fallisce con `AADSTS70021`, nessun record di identità federata corrispondente | Il soggetto OIDC del job non ha credenziali federate. I job con `environment:` usano un soggetto di ambiente e `azd pipeline config` non le crea. | Aggiungi una credenziale per `repo:<owner>/<repo>:environment:<name>` ([il passaggio 3](#add-the-environment-credentials)). |
| `azure/login` non riesce a ottenere un token ID | Il job non dispone di `id-token: write`. | Aggiungi l'autorizzazione solo a quel job. |
| `azd deploy` oppure `azd ai agent delete` fallisce con un errore di autorizzazione (in genere HTTP 403) | L'identità non ha il ruolo Foundry User o Contributor nel progetto. | Assegna entrambi i ruoli a livello di progetto. |
| `azd ai agent show` fallisce in un ambiente azd appena creato | `show` legge valori che `azd deploy` scrive nell'ambiente azd, ma un runner appena creato non li ha ancora. | Esegui `show` dopo `azd deploy` nello stesso job. `azd ai agent endpoint show` funziona in un ambiente appena creato. |
| `azd ai agent doctor` (senza `--local-only`) fallisce su **Gli agenti ospitati sono attivi** | L'agente non è ancora stato distribuito in quel progetto. | Esegui `azd deploy`. La pipeline usa solo `--local-only` prima della distribuzione. |
| «Interrompi se è arrivato un commit più recente» | Hai approvato o rieseguito un'esecuzione precedente. | Approva l'esecuzione più recente. Un rollback consiste nel fissare di nuovo la versione, non nel rieseguire ([rollback.md](rollback.md)). |
| Un caso di smoke test non supera `contains_any` | È possibile che ci sia una regressione reale o che la formulazione sia cambiata. | Leggi la risposta nel log del job, esegui lo stesso caso dal tuo computer ([passaggio 2](#step-2-replay-the-smoke-cases)), poi correggi le istruzioni o amplia le parole accettate. |
| La valutazione ha `errored` righe | La mappatura delle risposte predefinita genera errori sulle righe con chiamate agli strumenti. | Mappa `response` su `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` fallisce | La prima esecuzione richiede il nome della valutazione e `--path`. | Passa il nome, come fa il workflow. |
| Il passaggio del gate termina con il codice 2 | Una violazione della qualità (consulta [Codici di uscita](#exit-codes)). | Leggi la tabella riepilogativa del job, poi correggi l'agente o la soglia. |
| `azd ai eval` avvisa che non è stato possibile leggere lo stato dell'estensione | `delete` è stato eseguito al di fuori di un progetto azd. L'avviso è innocuo. | Ignoralo. Verifica che la valutazione sia stata eliminata. |
| La valutazione riceve un HTTP 429 | La quota della distribuzione del giudice è esaurita. | Attendi e riesegui, aumenta la quota oppure usa una distribuzione separata per la CI. |
| Errore «Nessun test/test_*.py» | L'agente non ha test unitari. | Aggiungi dei test. Una pipeline senza test non verifica nulla. |
| Agenti residui chiamati `<agent>-pr<number>-<run id>` | La fase di pulizia non è stata eseguita. | Eliminali dal portale Foundry. |

## Pulizia

Se hai creato una pipeline reale per esercitarti, rimuovi ciò che hai creato:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Il primo comando elimina l'agente descritto dal servizio `dev-onboarding` in `azure.yaml` , con tutte le sue versioni. Eseguilo nella cartella dell'agente: azd cerca il nome del servizio in `azure.yaml`, quindi rifiuta un nome agente diverso dal nome del servizio. Aggiungi `--version <number>` per eliminare una versione specifica. `azd ai eval delete` rimuove la valutazione e le sue esecuzioni, ma non il dataset da cui ha letto. I dataset chiamati `eval-data-<timestamp>` le cui righe corrispondono a `evals/dataset.jsonl` rimangono nel progetto, quindi elencali ed eliminali anche loro. I comandi per i dataset provengono dall'estensione Beta separata `azure.ai.dataset` e [la Lezione 9](../lesson-9-agent-optimizer/README.md#clean-up) spiega come installarla, quali sono i comandi e perché controllare le righe di un dataset prima di eliminarlo in base al prefisso. Poi elimina gli ambienti in **Impostazioni** > **Ambienti** e la variabile `AGENT_EVAL_ENABLED` , quindi rimuovi i workflow copiati. Eliminando la registrazione dell'app vengono eliminate anche le sue credenziali federate.

## Cosa è stato verificato

Verificato il 10 dicembre 2026 con azd 1.40.2, `azure.ai.agents` 1.3.1 e `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Esegui dal vivo** su un progetto Microsoft Foundry temporaneo, eseguendo a mano i comandi usati dai workflow con un'identità sviluppatore:

- Adozione di `azure.yaml` della Lezione 4 in una cartella temporanea con `azd ai agent init --template`, quindi `azd deploy --no-prompt`.
- I cinque casi di smoke test (5 su 5 superati), sia tramite lo script runner in [Passaggio 2](#step-2-replay-the-smoke-cases) sia come richiesta semplice in [`rollback.md`](rollback.md), in bash e in PowerShell.
- Fissaggio dell'endpoint a una versione, distribuzione di una nuova versione, promozione, verifica della versione servita tramite `agent_reference.version`, rollback e `azd ai agent delete --version`.
- La `.agentignore` modifica: il `.agentignore`, `azd package` della Lezione 4 `azure.yaml` inserisce `azure.yaml` nel pacchetto del codice. Escludendo `azd deploy --no-prompt` , la modifica del selettore di versione e una nuova esecuzione non hanno creato alcuna versione.
- Il gate della valutazione: `create`, `run start`, `run show --wait --fail-on`, `run output export`, e `delete`, inclusi il filtro delle prove, una soglia per valutatore e i codici di uscita.
- Il flusso con un agente temporaneo per ogni pull request, con pulizia.
- `azd ai agent doctor --local-only` (7 superati, 0 non superati, 8 ignorati).

**Verificato offline:** `tests/test_agent_cicd.py` analizza entrambi i workflow e controlla i pin, le autorizzazioni, i trigger, i casi di smoke test, i file di valutazione, il filtro delle evidenze e i comandi e i flag in questo README. `actionlint` La versione 1.7.12 non ha segnalato problemi per nessuno dei due template con ShellCheck.

**Non eseguito:**

- Un'esecuzione del workflow ospitata su GitHub, quindi non sono stati testati le approvazioni dell'ambiente, l'accesso tramite OIDC da un runner, il comportamento della concorrenza mentre un job attende l'approvazione e il caricamento degli artefatti.
- `azd pipeline config` e `az ad app federated-credential create`. Le relative descrizioni provengono dal testo della guida e dal codice sorgente di azd.
- L' `microsoft/ai-agent-evals` azione.
- L'insieme minimo di ruoli di Azure. La simulazione ha usato un'identità sviluppatore.
- Se l'eliminazione di un agente rimuove anche la relativa identità agente di Entra.
- Progetti di staging e produzione separati. La simulazione ha usato un unico progetto per entrambe le fasi.

## Fonti

- [Configurare CI/CD per agenti ospitati con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (anteprima)
- [Configurare CI/CD per un agente ospitato](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Come eseguire una valutazione in GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (anteprima)
- [Eseguire valutazioni degli agenti con la CLI di azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (anteprima)
- [Panoramica dell'estensione per le valutazioni di Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promuovere gli agenti ospitati alla produzione con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gestire gli agenti ospitati](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclo di vita dello sviluppo degli agenti in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agenti ospitati in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Programma di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Eseguire l'autenticazione ad Azure da GitHub Actions tramite OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Esplorare il supporto di Azure Developer CLI per CI/pipeline CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Note sulla versione azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informazioni sul rafforzamento della sicurezza con OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gestire gli ambienti per la distribuzione](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Riferimento per l'uso sicuro](https://docs.github.com/en/actions/reference/security/secure-use)
- [Mantenere aggiornate le proprie actions con Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Usare le condizioni per controllare l'esecuzione dei job](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) e [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Passaggi successivi

- Monitora l'agente dopo il rilascio: [Lezione 12: monitoraggio in produzione](../lesson-12-production-monitoring/README.md).
- Migliora l'agente a partire dalle sue tracce prima del prossimo rilascio: [Lezione 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Esegui attività pianificate sul tuo agente: [Lezione 10: routine](../lesson-10-routines/README.md).
- Fornisci memoria e competenze all'agente: [Lezione 14: memoria e competenze](../lesson-14-memory-and-skills/README.md).
- Rivedi la distribuzione stessa: [Lezione 4](../lesson-4-agentdeployment/README.md) e [Lezione 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->