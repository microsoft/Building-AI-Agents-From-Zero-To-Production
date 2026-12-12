# Lezione 13: Distribuire agenti con CI/CD

Nelle lezioni 4 e 5 hai distribuito manualmente l’agente Developer Onboarding con `azd deploy`. Funziona per una prima release. Non funziona alla decima: nessuno ricorda quale versione è attiva, nessuno riesegue i controlli e una modifica errata al prompt raggiunge gli utenti prima che qualcuno la esamini.

In questa lezione aggiungi una pipeline allo stesso agente. Ogni pull request viene valutata. Ogni merge viene compilato, testato, distribuito in staging, sottoposto a smoke test e promosso in produzione solo dopo l’approvazione di una persona. Avrai due workflow GitHub Actions pronti da copiare, un file di smoke test che puoi rieseguire sul tuo portatile, una piccola valutazione e una procedura operativa per il rollback.

> **Stato:** verificato il 10 dicembre 2026. Il `azd ai eval` comando (estensione `azure.ai.evaluations` 1.0.0-beta.2) e la `microsoft/ai-agent-evals` GitHub Action sono in **beta**, e alcune parti delle indicazioni Learn su CI/CD per gli agenti ospitati sono contrassegnate come **(anteprima)**. I comandi e il relativo output possono cambiare. Le pagine Learn sono elencate in [Fonti](#sources).

> **Elementi convalidati:** i test offline in `tests/test_agent_cicd.py` e `actionlint` verificano entrambi i modelli di workflow. I comandi eseguiti dai workflow sono stati riprodotti manualmente con un progetto Microsoft Foundry temporaneo, azd 1.40.2 e `azure.ai.agents` 1.3.1. **Non è stata eseguita alcuna run di workflow ospitata da GitHub e `azd pipeline config` non è stato eseguito.** L’elenco completo si trova in [Elementi convalidati](#what-is-validated).

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Spiegare in che modo la distribuzione di un agente differisce da quella di una normale app.
- Configurare l’accesso senza password da GitHub ad Azure tramite (OIDC)e sapere esattamente cosa `azd pipeline config` crea.
- Bloccare le pull request se la percentuale di superamento della valutazione è insufficiente, usando `azd ai eval`.
- Distribuire in staging, eseguire uno smoke test e promuovere in produzione previa approvazione, senza inviare traffico a una versione non testata.
- Eseguire il rollback indirizzando l’endpoint a una versione nota e funzionante.
- Mantenere la pipeline economica, sicura per le pull request provenienti da fork e protetta dagli attacchi alla supply chain.

## Prerequisiti

| Ti serve | Perché |
| --- | --- |
| L’agente ospitato della lezione 4, distribuito almeno una volta | La pipeline distribuisce `lesson-4-agentdeployment/hosted-agent`. |
| [Lezione 3](../lesson-3-agent-evals/README.md) (valutazioni) | Il gate riutilizza il concetto dei valutatori con punteggio assegnato da un giudice. |
| Un repository GitHub che puoi amministrare, con ambienti | Gli ambienti contengono le approvazioni e le variabili specifiche di ogni fase. Con il piano GitHub Free, gli ambienti sono disponibili solo per i repository pubblici. |
| Azure Developer CLI (`azd`) 1.40.2 o versione successiva | I modelli fissano la versione 1.40.2. |
| L’ `azure.ai.agents` estensione (1.3.1) | Installala con `azd extension install azure.ai.agents --version 1.3.1`. |
| L’ `azure.ai.evaluations` estensione (**beta**, 1.0.0-beta.2) | Installala con `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Il pacchetto dell’ `microsoft.foundry` estensione non la include, quindi installala esplicitamente. |
| Python 3.13 | I test dell’agente della lezione 4 vengono eseguiti con la versione 3.13 in CI. |
| GitHub CLI (`gh`) | Imposta le variabili e verifica i pin delle action. |
| `jq` e `yq` (facoltativo) | Riproduci i passaggi del workflow sul tuo computer. I modelli usano le copie già presenti nei runner ospitati da GitHub. |
| Autorizzazione a creare una registrazione di app Microsoft Entra e ad assegnare ruoli nel progetto Foundry | OIDC richiede un’identità per la pipeline. Se non puoi crearla, chiedi a un amministratore. |

I modelli leggono il nome della distribuzione del modello dalla variabile `MODEL_DEPLOYMENT` e il corso usa `gpt-5.1` per la chat e per il modello giudice della valutazione. I modelli vengono ritirati secondo un calendario pubblicato, quindi consulta il [calendario di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) prima di scegliere una distribuzione per una pipeline che verrà eseguita per mesi.

## In che modo la distribuzione di agenti differisce da quella di app

Una pipeline per agenti ha le stesse fasi di qualsiasi altra: compilazione, test, distribuzione e rilascio. Cambia ciò che ciascuna fase può garantire.

| Aspetto | Pipeline per app tradizionali | Pipeline per agenti |
| --- | --- | --- |
| Cosa significa superare un test | Stesso input, stesso output. Verifichi che siano uguali. | Lo stesso prompt produce ogni volta una formulazione diversa. **Casi di smoke test** usano asserzioni permissive, senza distinzione tra maiuscole e minuscole, su sottostringhe per dimostrare che l’agente è operativo e resta nel proprio ambito. Una **valutazione** assegna un punteggio alla qualità: un modello giudice valuta le risposte su un dataset e il gate si basa sulla percentuale di superamento, non sul fatto che «sia tutto verde». |
| Cosa cambia senza un commit | Quasi nulla: le dipendenze sono bloccate. | Le versioni della (distribuzione del modello vengono ritirate, le quote cambiano), così come gli endpoint degli strumenti e i contenuti del vector store. Lo stesso commit può comportarsi diversamente la settimana successiva, quindi esegui anche controlli periodici ([Lezione 12](../lesson-12-production-monitoring/README.md)). |
| Distribuzione e rilascio | La distribuzione coincide con il rilascio. | `azd deploy` crea una nuova versione immutabile dell’agente **versione**. L’endpoint dell’agente serve la versione più recente, a meno che tu non ne specifichi una. Il rilascio consiste in una modifica dell’instradamento, quindi prima blocca la versione di produzione. |
| Rollback | Ridistribuisci la build precedente. | Indirizza l’endpoint a una versione precedente. Le versioni restano disponibili finché non le elimini e i numeri di versione non vengono mai riutilizzati. |
| Identità | Un’identità di distribuzione. | L’identità della pipeline esegue la distribuzione. L’identità di ciascun agente chiama i modelli e gli strumenti durante l’esecuzione. Assegna a ciascuna solo i ruoli necessari. |
| Ambienti | Spesso un’unica app con più slot. | Learn consiglia un progetto Foundry distinto per ogni ambiente. |
| Costo di un’esecuzione dei test | Minuti di CPU. | Anche token del modello. Una valutazione su cinque righe ha usato circa 10.000-12.000 token del giudice e, nella riproduzione di questa lezione, è durata circa un minuto. |

## Contenuto di questa lezione

| Percorso | Descrizione |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push su `main`: compilazione e test, distribuzione in staging, smoke test e poi promozione in produzione previa approvazione. |
| `workflows/evaluate-agent.yml` | Gate per le pull request: controlli offline per tutti, valutazione live per le pull request provenienti dallo stesso repository. |
| `smoke-cases.json` | Cinque casi di smoke test riproducibili, nel formato usato dal workflow di smoke test del corso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | La definizione della valutazione e il suo dataset di cinque righe. |
| `evals/evidence.jq` | Crea l’artefatto di evidenza a partire da una lista consentita, così le risposte dell’agente non escono mai dall’esecuzione. |
| `rollback.md` | La procedura operativa per il rollback. |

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

| Gate | Dove | La pipeline si arresta quando |
| --- | --- | --- |
| Test unitari | `build-test`, `offline-checks` | Un test dell’agente non supera il controllo oppure l’agente non ha test. |
| `azd ai agent doctor --local-only` | `build-test` | La definizione del progetto o i file di packaging non sono validi. Non è necessario accedere ad Azure. |
| Casi di smoke test | `deploy-staging`, `promote-production` | Una versione distribuita non risponde oppure esce dal proprio ambito. |
| Percentuale di superamento della valutazione | `live-eval` | Meno dell’80% delle righe supera il controllo. |
| Approvazione dell’ambiente | `evaluation`, `production` | Un revisore obbligatorio non ha ancora approvato. |
| Verifica della versione servita | `promote-production` | L’endpoint non serve la versione appena promossa. |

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

Poi esegui il controllo offline del progetto. Non serve accedere: al posto del progetto Foundry vengono usati valori segnaposto.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Il comando restituisce 0 se almeno un controllo è superato e nessuno fallisce, 1 se un qualsiasi controllo fallisce e 2 se tutti i controlli vengono ignorati. `azd env new` rende il nuovo ambiente quello predefinito; quindi, al termine, elimina la cartella `.azure/offline` ed esegui `azd env select <your-environment>` per ripristinare il tuo ambiente.

## Passaggio 2: riproduci i casi di smoke test

`smoke-cases.json` ha lo stesso formato del file usato dal workflow di smoke test del corso. Ogni caso invia un prompt all’endpoint Responses dell’agente e verifica la risposta:

| Asserzione | Significato |
| --- | --- |
| `status` | Il codice di stato HTTP deve corrispondere. |
| `contains_any` | Deve comparire almeno una delle parole indicate. |
| `contains_all` | Devono comparire tutte le parole indicate. |
| `contains_none` | Non deve comparire nessuna delle parole indicate. |

La corrispondenza non distingue tra maiuscole e minuscole, quindi tollera le riformulazioni dell’agente. `save_response_id_as` e `use_previous_response_id` concatenano due turni, come fa `threading-turn-2` per verificare che l’agente ricordi ciò che hai detto.

Mantieni i casi di smoke test pochi e poco costosi. Dimostrano che l’agente è operativo e resta nel proprio ambito. La valutazione misura la qualità.

La pipeline esegue questi casi con l’action `JFolberth/ai-smoketest` . Puoi eseguire lo stesso script runner, bloccato sullo stesso commit, dal tuo portatile. Prima distribuisci l’agente e leggi la versione creata:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

L’ `show` output include gli ID, quindi leggi solo i campi che ti servono: `name`, `version` e `status`.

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

Sostituisci `--agent-version 1` con la versione `show` indicata. Ometti il flag per testare la versione servita dall’endpoint. Imposta `FOUNDRY_PROJECT_ENDPOINT` su `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Elimina `smoke-tests.py` al termine. È una copia scaricata, non fa parte della lezione.

## Passaggio 3: consenti a GitHub di accedere ad Azure senza un segreto

OpenID Connect (OIDC) consente a un workflow di scambiare un token GitHub di breve durata con un token Azure. Non memorizzi alcuna password. Azure si fida di una **credenziale federata** che specifica che i token provenienti da questo repository e con questo subject possono agire come questa app. L’action `azure/login` effettua lo scambio. `azd config set auth.useAzCliAuth true` poi fa sì che azd riutilizzi la sessione di Azure CLI.

Puoi creare l’identità in due modi:

| | `azd pipeline config` | Manuale (portale o `az`) |
| --- | --- | --- |
| Impegno richiesto | Un comando interattivo. | Più passaggi. |
| Ruoli | Assegna per impostazione predefinita Contributor e User Access Administrator. `--principal-role` modifica i ruoli. | Assegni i ruoli indicati da Learn: **Foundry User** e **Contributor** nel progetto Foundry. |
| Credenziali federate | Solo subject di branch e pull request. | Una per ogni subject usato, inclusi gli ambienti. |
| Variabili | Scrive le variabili del repository. | Le scrivi tu. |
| Ideale per | Imparare in una sottoscrizione sandbox. | Sottoscrizioni condivise e di produzione. |

### Cosa `azd pipeline config` fa

`azd pipeline config` è interattivo. Non può essere eseguito con `--no-prompt`, anche quando azd attiva autonomamente la modalità senza prompt in CI. Poiché modifica il tuo tenant, questa lezione **non** lo ha eseguito. La descrizione seguente si basa sulla guida del comando e sul codice sorgente di azd 1.40.2.

```bash
azd pipeline config
```

Il comando:

1. Crea o riutilizza (`--principal-id`, `--principal-name`), una registrazione di app e un’entità servizio Microsoft Entra.
2. Le assegna dei ruoli. Per impostazione predefinita assegna Contributor e User Access Administrator alla sottoscrizione, molto più di quanto serva a una pipeline di distribuzione.
3. Aggiunge credenziali federate con l’issuer `https://token.actions.githubusercontent.com` e l’audience `api://AzureADTokenExchange`. I subject sono `repo:<owner>/<repo>:pull_request`, il branch corrente e `main`.
4. Imposta le **variabili**, del repository, non i segreti: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` e `AZURE_CLIENT_ID`. Questi ID non sono credenziali. I segreti provengono solo da `pipeline.secrets` in `azure.yaml`.
5. Aggiunge un `.github/workflows/azure-dev.yml` iniziale quando il repository non ne contiene uno. Non è bloccato a una versione specifica e ha un `id-token: write`al livello principale, quindi usa invece i modelli di questa lezione.

Non **crea** credenziali federate per gli ambienti GitHub. Se hai usato una versione precedente di azd e i parametri Bicep o Terraform contengono virgolette, barre rovesciate o nuove righe, eseguilo di nuovo dopo aver aggiornato azd alla versione 1.40.2, perché questa release ha modificato il modo in cui vengono archiviati questi valori (consulta le note di rilascio in [Sources](#sources)).

Non usare `--auth-type client-credentials` per questa pipeline. Crea un segreto di lunga durata, proprio ciò che OIDC evita.

### Aggiungi le credenziali dell’ambiente

Un job che dichiara `environment:` ottiene il subject OIDC `repo:<owner>/<repo>:environment:<name>`. Ognuno dei tre ambienti nei template ha bisogno della propria credenziale federata:

| Job | Ambiente | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Salvalo come `credential-production.json`, quindi ripeti l’operazione per gli altri due, usando il nome e il subject specifici. Questo passaggio non è stato eseguito per la lezione:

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

Quindi assegna all’identità i ruoli che Learn elenca per la distribuzione del codice: **Foundry User** e **Contributor**, nel progetto Foundry di destinazione. Assegna il ruolo al progetto, non alla sottoscrizione. Le distribuzioni dei container richiedono ruoli aggiuntivi di Azure Container Registry. Usa un progetto Foundry separato e, idealmente, un’identità separata per la produzione.

## Passaggio 4: crea gli ambienti e le variabili

Crea gli ambienti in **Impostazioni** > **Ambienti**:

| Ambiente | Usato da | Protezione |
| --- | --- | --- |
| `evaluation` | La valutazione in tempo reale della pull request | Revisori obbligatori. Una pull request proveniente dallo stesso repository può modificare il file del workflow, quindi questa approvazione impedisce al codice non revisionato di accedere ad Azure. |
| `staging` | Distribuzione in staging | Rami di distribuzione: `main` solo. |
| `production` | Promozione in produzione | Revisori obbligatori (fino a sei), **Impedisci l’autorevisione**, rami di distribuzione: `main` solo. |

La proprietà `environment:` di un job determina da quale ambiente legge variabili e segreti; i segreti dell’ambiente sono disponibili al job solo dopo aver superato le approvazioni. Ecco perché i template leggono i valori di Foundry da ciascun ambiente. L’unica eccezione è `AGENT_EVAL_ENABLED`: il `live-eval` del job `if:` viene valutato prima che si conosca l’ambiente, quindi deve essere una variabile del **repository** .

Aggiungi queste variabili a **ciascun** ambiente, usando i valori specifici di quell’ambiente. Usa `gh variable set` oppure la pagina delle impostazioni:

| Nome | Valore |
| --- | --- |
| `AZURE_CLIENT_ID` | L’ID applicazione della registrazione dell’app (client) . |
| `AZURE_TENANT_ID` | L’ID del tenant Entra. |
| `AZURE_SUBSCRIPTION_ID` | La sottoscrizione che contiene il progetto Foundry. |
| `AZURE_LOCATION` | L’area geografica del progetto, ad esempio `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | L’ID risorsa di Azure del progetto, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Il nome della distribuzione del modello in quel progetto, ad esempio `gpt-5.1`. |
| `VECTOR_STORE_ID` | Il vector store in cui l’agente della lezione 4 esegue le ricerche. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Quindi attiva la valutazione in tempo reale. Rimane disattivata finché non imposti questa variabile del repository:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Segreti o variabili?

| Valore | Memorizzalo come | Motivo |
| --- | --- | --- |
| ID client, tenant e sottoscrizione | Variabile (oppure come segreto dell’ambiente, se la tua organizzazione lo preferisce) | Identificano l’identità. Non sono credenziali: è il subject della credenziale federata a determinare chi può accedere. I template leggono `secrets.X || vars.X`, quindi vanno bene entrambe le opzioni. |
| Endpoint Foundry, ID progetto, nome del modello | Variabile | Configurazione. |
| Password, chiavi, segreti client | Da nessuna parte. | OIDC li elimina. Se ne aggiungi uno, archiviarlo come segreto dell’ambiente e non stamparlo mai. |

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

Modifica questi valori prima del push:

| Posizione | Cosa |
| --- | --- |
| `env:` all’inizio di ciascun file | `AGENT_DIR`, `SERVICE` (il nome del servizio in `azure.yaml`), `SMOKE_CASES`, e le versioni bloccate. |
| `paths:` I filtri | I filtri non possono leggere `env`, quindi modifica anche i percorsi letterali. |
| `PASS_RATE`, `MAX_ROWS` | La soglia del gate e il limite alle dimensioni del dataset in `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` e il tuo dataset. |

Tutte le azioni nei template sono bloccate a un SHA di commit completo, con la versione in un commento finale. Verifica tu ogni pin. Il comando stampa il commit a cui punta il tag:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Per `actions/checkout` a `v7.0.1` stampa `3d3c42e5aac5ba805825da76410c181273ba90b1`, il valore presente nei template.

## Come funziona il workflow di distribuzione

`deploy-hosted-agent.yml` viene eseguito a ogni push che modifica l’agente, i casi di smoke test o il workflow, e su richiesta. I valori di `main` al livello superiore sono vuoti. Ogni job richiede solo ciò di cui ha bisogno e solo i due job di distribuzione ottengono `permissions` . `id-token: write`.

### Build e test

`build-test` non ha accesso ad Azure. Installa le dipendenze dell’agente ed esegue i suoi test unitari (e fallisce se non ce ne sono, perché una pipeline senza test non verifica nulla), convalida `smoke-cases.json` con `jq`e poi esegue `azd ai agent doctor --local-only` con valori segnaposto.

### Distribuzione in staging

`deploy-staging` viene eseguito nell’ `staging` ambiente, uno alla volta (`cancel-in-progress: false`, così una nuova esecuzione attende invece di interrompere una distribuzione a metà). Accede con OIDC, quindi:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` viene eseguito su un runner nuovo, quindi il workflow imposta tutti i valori richiesti da `azure.yaml` dell’agente: tenant, endpoint e ID del progetto, distribuzione del modello e vector store. Il workflow scrive l’output di `show` in un file in `$RUNNER_TEMP` e stampa solo la versione e lo stato. Lo stato deve essere `active`. Quindi i casi di smoke test vengono eseguiti esattamente su quella versione.

Prima di distribuire, il workflow verifica che `azure.yaml` sia elencato nel `.agentignore`dell’agente. azd inserisce i pacchetti `azure.yaml` insieme al codice, a meno che tu non lo escluda, e il job di produzione modifica `azure.yaml` nell’area di lavoro del runner. Senza l’esclusione, una modifica di routing cambierebbe il pacchetto e creerebbe una nuova versione.

### Promozione in produzione

`promote-production` attende l’approvazione di un revisore. Un revisore può approvare anche ore dopo il push, quindi il job inizia con un controllo: se `main` ha un commit più recente di quello creato da questa esecuzione, si interrompe. Approva invece l’esecuzione più recente. Poi:

1. **Individua la versione attualmente servita in produzione.** Un runner nuovo non ha lo stato azd dell’agente, quindi il job chiede all’API REST di Foundry quale versione viene servita dall’endpoint. Un 404 indica che si tratta della prima release.
2. **Blocca la versione corrente per la produzione.** L’endpoint usa la versione più recente, a meno che non venga specificato un selettore di versione, e `azd deploy` applica il selettore in `azure.yaml`. Quindi il job scrive in `azure.yaml`una regola al 100% per la versione corrente, poi esegue `azd ai agent endpoint update "$SERVICE" --force --no-prompt` e controlla il risultato con `azd ai agent endpoint show "$SERVICE" -o json`. Non viene creata alcuna nuova versione.
3. **Distribuisci la versione candidata.** `azd deploy --no-prompt` crea la nuova versione. La produzione continua a servire quella bloccata.
4. **Esegui lo smoke test della versione candidata** tramite una sessione bloccata su una versione. Una sessione bloccata rimane sulla versione candidata mentre ne è in esecuzione il calcolo. Dopo il timeout di inattività (15 minuti per impostazione predefinita) riprende a usare la versione dell’endpoint.
5. **Promuovi.** Scrivi una regola al 100% per la versione candidata ed esegui di nuovo `endpoint update` .
6. **Verifica.** Una nuova richiesta senza sessione deve essere servita dalla versione promossa. La risposta indica la versione in `agent_reference.version`.
7. **Esegui di nuovo lo smoke test come farebbero i client**, senza specificare una versione.
8. **Annulla la promozione in caso di errore.** Se un passaggio successivo alla promozione non riesce, il job blocca di nuovo la versione precedente. Non elimina mai la versione candidata. Vedi [rollback.md](rollback.md).

Ci sono tre dettagli importanti, e la riproduzione per questa lezione li ha verificati tutti:

- Il selettore è un valore letterale. azd non espande `${VAR}` all’interno di `agentEndpoint`, quindi il job modifica il file nell’area di lavoro del runner. La modifica non viene mai salvata con un commit.
- Il selettore accetta una sola regola al 100%. Una suddivisione in due regole è stata rifiutata con HTTP 400, quindi i template instradano tutto il traffico verso un’unica versione.
- La prima release non può essere sottoposta a gate. Non c’è nulla da bloccare e il selettore predefinito serve la versione più recente. L’approvazione e lo smoke test in staging la proteggono comunque.

## Passaggio 6: applica un gate alle pull request basato su una valutazione

`evaluate-agent.yml` ha due job.

**`offline-checks`** viene eseguito per ogni pull request, comprese quelle provenienti da fork. Esegue i test dell’agente, convalida i casi di smoke test, controlla che la definizione della valutazione abbia un solo target agente e almeno un valutatore, e fallisce se il dataset è vuoto, contiene una riga senza `query`o ha più di `MAX_ROWS` righe. Non consuma token.

**`live-eval`** viene eseguito solo quando sono vere tutte le condizioni seguenti: la variabile del repository `AGENT_EVAL_ENABLED` è `true`, la pull request proviene dallo stesso repository, non è una bozza e l’autore non è Dependabot. Le pull request provenienti da fork e Dependabot non ricevono segreti né un token OIDC, quindi non arrivano mai a questo job. Il job:

1. Distribuisce il codice della pull request come **agente temporaneo** denominato `<agent>-pr<number>-<run id>`, assegnando al servizio un nuovo nome nella copia di `azure.yaml`del runner. Ogni pull request verifica il proprio codice e non tocca mai l’agente reale.
2. Esegue smoke test sull’agente temporaneo. Cinque richieste a basso costo dimostrano che la distribuzione funziona prima che la valutazione consumi token dei valutatori.
3. Registra la valutazione con un nome univoco per l’esecuzione, la avvia e ne attende il completamento:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Crea un artefatto di **evidenza** con `evals/evidence.jq`, scrive una tabella riepilogativa nel job e fa fallire il controllo se il gate non è stato superato.
5. Sempre, anche in caso di errore o annullamento, elimina la valutazione e l’agente temporaneo:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Come funziona la percentuale di superamento

`--fail-on "pass-rate=0.8"` divide le righe superate per il numero totale di righe. Le righe non superate, in errore o ignorate vengono tutte conteggiate contro l’esecuzione, quindi una riga interrotta penalizza quanto una risposta errata.

La definizione in `evals/azure.eval.yaml` usa il valutatore integrato `builtin.relevance` , che assegna a ogni risposta un punteggio da 1 a 5. Una riga viene superata quando il punteggio raggiunge la soglia del valutatore, che è 3 a meno che tu non imposti `initializationParameters.threshold`. La riproduzione ha confermato che la soglia specifica del valutatore viene rispettata. Il modello giudice è indicato in `MODEL_DEPLOYMENT`, quindi l’esecuzione non richiede altre distribuzioni.

Due dettagli hanno richiesto tempo durante la riproduzione:

- **Mappa la risposta su `{{sample.output_text}}`.** La mappatura predefinita invia `sample.output_items`, che genera un errore nelle righe in cui l’agente ha chiamato lo strumento MCP ospitato. Le righe in errore riducono la percentuale di superamento.
- **Per la prima esecuzione, usa il nome della valutazione, non il suo ID.** `azd ai eval run start` richiede `--eval <name>` e `--path`. Il comando `create` di un runner nuovo crea sempre un nuovo gruppo di valutazione, ed è per questo che ogni esecuzione usa un nome proprio ed elimina il gruppo.

### Codici di uscita

Learn indica che il comando restituisce 1 sia per una violazione della qualità sia per un errore operativo. Nella riproduzione, azd 1.40.2 con `azure.ai.evaluations` 1.0.0-beta.2 ha restituito **2** per una violazione della qualità e **1** per un errore operativo. Il workflow considera un errore qualsiasi codice di uscita diverso da zero, quindi non dipende dalla differenza. Anche i tuoi script dovrebbero fare lo stesso.

### Contenuto delle evidenze

L'esportazione grezza contiene le risposte complete dell'agente, un link al report e un nome utente, quindi il workflow non la carica mai. `evals/evidence.jq` copia solo una lista consentita: le impostazioni del gate, lo stato e il conteggio delle esecuzioni, l'utilizzo dei token e, per ogni riga, la query, la versione dell'agente, il valutatore, il punteggio, la soglia, l'etichetta e una motivazione del giudice limitata a 300 caratteri. La motivazione può citare alcune parole della risposta, quindi tratta l'artefatto come sensibile. Viene conservato per 14 giorni. I file grezzi vengono eliminati durante la fase di pulizia.

### Esegui il gate tu stesso

Prima di fidarti di CI, esegui il gate sull'agente distribuito. `evals/azure.eval.yaml` destinazioni `dev-onboarding`.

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

Prendi `<run-id>` dall'output di `run start` . Passa il codice di uscita del gate a `--arg gate_exit`. `export.json` contiene le risposte complete e un link al report, quindi è escluso da git. Eliminalo al termine. In PowerShell, sostituisci `"$FOUNDRY_PROJECT_ENDPOINT"` con `$env:FOUNDRY_PROJECT_ENDPOINT` e usa `cd lesson-13-agent-cicd\evals`.

### Alternative (Beta)

Learn descrive anche la `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), che accetta gli ID degli agenti come `name:version`. È in **Beta**, è un tag mobile e questa lezione non l'ha eseguita. Se decidi di adottarla, fissala a un commit verificato, come tutte le altre action qui.

### Nota sull'API Evals

L'SDK Python di OpenAI mostra un avviso secondo cui l'API Evals della piattaforma OpenAI è deprecata, con data di dismissione fissata al 30 novembre 2026. Le valutazioni eseguite per questa lezione sono comunque riuscite il 10 dicembre 2026 e le pagine Learn per `azd ai eval` e per GitHub Action, verificate quel giorno, non menzionano la deprecazione. Questa lezione usa `azd ai eval`, il percorso che Learn documenta per le pipeline. Rileggi le pagine Learn in [Fonti](#sources) prima di basarti su di esso e fai attenzione a eventuali modifiche.

## Protezione dei branch

Proteggi `main` in **Impostazioni** > **Branch** (o un ruleset):

- Richiedi una pull request prima del merge e l'approvazione dei Code Owners. Aggiungi una voce `CODEOWNERS` per `.github/workflows/` in modo che le modifiche ai workflow richiedano la revisione delle persone responsabili della pipeline.
- Richiedi i controlli di stato **Controlli offline** e **Valuta l'agente della pull request**.
- Richiedi che i branch siano aggiornati prima del merge.
- Blocca i force push e le eliminazioni.

Un job obbligatorio che viene **saltato** segnala `Success` e non blocca il merge. È così che le pull request provenienti da fork, le pull request in bozza e quelle con un `AGENT_EVAL_ENABLED` non impostato superano il gate live. Per i contributi da fork, esamina la modifica, quindi invia il branch al tuo repository, così la pull request proviene dallo stesso repository e il gate viene eseguito. Considera un `AGENT_EVAL_ENABLED` mancante come un gate disattivato, non come un gate superato.

## Controllo dei costi

| Misura | Come viene usata nei template |
| --- | --- |
| Filtri dei percorsi | Entrambi i workflow vengono eseguiti solo quando cambiano l'agente, la valutazione, i casi di smoke test o il file del workflow. |
| Concorrenza | La valutazione annulla un'esecuzione precedente della stessa pull request. I job di distribuzione vengono invece messi in coda, così una distribuzione non viene mai interrotta a metà. |
| Regole di esclusione | Le pull request in bozza, quelle provenienti da fork e quelle di Dependabot non avviano mai il job live. |
| Un interruttore | Il job live rimane disattivato finché `AGENT_EVAL_ENABLED` non è `true`. |
| Un limite di righe | `MAX_ROWS` (25) fa fallire il job offline prima di spendere token. |
| Dataset ridotti | Una valutazione con cinque righe ha usato circa 10-12 mila token del giudice e ha richiesto da 50 a 75 secondi. |

Le chiamate al giudice consumano la quota di token al minuto della distribuzione, quindi due pull request valutate contemporaneamente possono generare un HTTP 429 su una distribuzione ridotta. Se succede, usa una distribuzione separata per CI. Se un runner si arresta prima della fase di pulizia, l'agente temporaneo e la valutazione rimangono. Ogni tanto elimina gli elementi residui: gli agenti si chiamano `<agent>-pr<number>-<run id>`, le valutazioni `pr<number>-<run id>-<attempt>`. L'eliminazione di una valutazione non elimina il dataset letto: dopo aver ripetuto i comandi di questa lezione, i dataset denominati `eval-data-<timestamp>` che corrispondevano a `evals/dataset.jsonl` erano ancora nel progetto, quindi elimina anche quelli (consulta [Pulizia](#clean-up)). Non rieseguire periodicamente i gate delle pull request. La valutazione continua della produzione è [Lezione 12](../lesson-12-production-monitoring/README.md).

## Esegui il rollback

`rollback.md` è il runbook. In breve: un rollback è una modifica di routing, non una nuova distribuzione. Fissa l'endpoint all'ultima versione funzionante con `azd ai agent endpoint update`, poi verifica quale versione risponde. Non eliminare in fretta la versione difettosa. Learn specifica chiaramente che l'eliminazione non è un rollback.

## Rafforza la pipeline

| Pratica | Perché |
| --- | --- |
| Fissa ogni action a un SHA di commit completo, indicando la versione in un commento finale | I tag possono cambiare. Un tag compromesso viene eseguito nella tua pipeline con i tuoi permessi. |
| Consenti a Dependabot di aggiornare i riferimenti fissati | Vedi lo snippet qui sotto. Aggiorna insieme lo SHA e il commento. |
| Attiva la policy del repository che richiede SHA di commit completi per le action | La piattaforma rifiuta quindi le action non fissate, invece di affidarsi alla revisione. |
| `permissions: {}` all'inizio, poi per ogni job | Un job non riceve nulla che non abbia richiesto. `id-token: write` compare solo nei job che accedono ad Azure. |
| `persist-credentials: false` al checkout | Il token del job non rimane nel repository estratto. |
| Non usare mai `pull_request_target` con codice proveniente dalla pull request | Viene eseguito con i segreti. Questi template usano `pull_request`. |
| Non inserire mai testo `${{ github.event.* }}` all'interno di `run:` | I titoli non attendibili e i nomi dei branch possono diventare codice shell. Passali tramite `env:`. |
| Non stampare `azd env get-values` né `azd ai agent show` output grezzi | Includono ID ed endpoint. Stampa solo i due campi necessari. |
| Tieni gli ID fuori dai blocchi `env:` che non puoi nascondere | GitHub stampa i valori `env:` di un passaggio all'inizio del log, quindi i template passano gli ID delle esecuzioni tramite file in `$RUNNER_TEMP`. |
| Esamina le modifiche a `.github/workflows/` tramite Code Owners | Una pull request proveniente dallo stesso repository può modificare il workflow a cui viene concesso l'accesso ad Azure. L'approvazione dell' `evaluation` ambiente è la seconda misura di controllo. |

Dependabot legge solo i workflow contenuti in `.github/workflows/`, quindi copia prima i template. Salva questo contenuto come `.github/dependabot.yml`:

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
| `azure/login` fallisce con `AADSTS70021`, nessun record di identità federata corrispondente | Il subject OIDC del job non ha credenziali federate. I job con `environment:` usano un subject dell'ambiente e `azd pipeline config` non le crea. | Aggiungi una credenziale per `repo:<owner>/<repo>:environment:<name>` ([passaggio 3](#add-the-environment-credentials)). |
| `azure/login` non riesce a ottenere un ID token | Al job manca `id-token: write`. | Aggiungi il permesso solo a quel job. |
| `azd deploy` o `azd ai agent delete` fallisce con un errore di autorizzazione (in genere HTTP 403) | L'identità non dispone del ruolo Foundry User o Contributor sul progetto. | Assegna entrambi i ruoli a livello di progetto. |
| `azd ai agent show` non riesce in un ambiente azd appena creato | `show` legge valori che `azd deploy` scrive nell'ambiente azd, che un runner nuovo non ha ancora. | Esegui `show` dopo `azd deploy` nello stesso job. `azd ai agent endpoint show` funziona in un ambiente appena creato. |
| `azd ai agent doctor` (senza `--local-only`) non riesce su **Gli agenti ospitati sono attivi** | L'agente non è ancora stato distribuito in quel progetto. | Esegui `azd deploy`. La pipeline usa solo `--local-only` prima della distribuzione. |
| "Interrompi se è stato inviato un commit più recente" | Hai approvato o rieseguito un'esecuzione precedente. | Approva l'esecuzione più recente. Un rollback consiste nel fissare di nuovo una versione, non nel rieseguire ([rollback.md](rollback.md)). |
| Un caso di smoke test non supera `contains_any` | C'è una regressione reale oppure la formulazione è cambiata. | Leggi la risposta nel log del job, esegui lo stesso caso dal tuo computer ([passaggio 2](#step-2-replay-the-smoke-cases))e poi correggi le istruzioni o amplia le parole accettate. |
| La valutazione contiene `errored` righe | La mappatura predefinita delle risposte genera errori per le righe con chiamate agli strumenti. | Mappa `response` a `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` non riesce | La prima esecuzione richiede il nome della valutazione e `--path`. | Passa il nome, come fa il workflow. |
| Il passaggio del gate termina con codice 2 | Una violazione della qualità (consulta [Codici di uscita](#exit-codes)). | Leggi la tabella riepilogativa del job, quindi correggi l'agente o la soglia. |
| `azd ai eval` avvisa che non è stato possibile leggere lo stato dell'estensione | `delete` è stato eseguito al di fuori di un progetto azd. L'avviso è innocuo. | Ignoralo. Verifica che la valutazione sia stata eliminata. |
| La valutazione raggiunge HTTP 429 | La quota della distribuzione del giudice è esaurita. | Attendi e riesegui, aumenta la quota oppure usa una distribuzione separata per CI. |
| Errore "Nessun test/test_*.py" | L'agente non ha test unitari. | Aggiungi dei test. Una pipeline senza test non verifica nulla. |
| Agenti residui denominati `<agent>-pr<number>-<run id>` | La fase di pulizia non è stata eseguita. | Eliminali dal portale Foundry. |

## Pulizia

Se hai creato una pipeline reale per fare pratica, rimuovi ciò che hai creato:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Il primo comando elimina l'agente descritto dal servizio `dev-onboarding` in `azure.yaml` , insieme a tutte le sue versioni. Eseguilo nella cartella dell'agente: azd cerca il nome del servizio in `azure.yaml`, quindi rifiuta un nome dell'agente diverso da quello del servizio. Aggiungi `--version <number>` per eliminare una singola versione. `azd ai eval delete` rimuove la valutazione e le sue esecuzioni, ma non il dataset letto. I dataset denominati `eval-data-<timestamp>` le cui righe corrispondono a `evals/dataset.jsonl` rimangono nel progetto, quindi elencali ed eliminali anche. I comandi per i dataset provengono dall'estensione separata Beta `azure.ai.dataset` e [Lezione 9](../lesson-9-agent-optimizer/README.md#clean-up) mostra come installarla, quali comandi usare e perché controllare le righe di un dataset prima di eliminarlo in base al prefisso. Poi elimina gli ambienti in **Impostazioni** > **Ambienti** e la variabile `AGENT_EVAL_ENABLED` , quindi rimuovi i workflow copiati. Eliminando la registrazione dell'app vengono rimosse le sue credenziali federate.

## Cosa è stato verificato

Verificato il 10 dicembre 2026 con azd 1.40.2, `azure.ai.agents` 1.3.1 e `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Esecuzione live** su un progetto Microsoft Foundry usa e getta, eseguendo manualmente i comandi dei workflow con un'identità sviluppatore:

- Adozione di Lesson 4 `azure.yaml` in una cartella temporanea con `azd ai agent init --template`, quindi `azd deploy --no-prompt`.
- I cinque casi di smoke test (5 su 5 superati), sia tramite lo script runner in [Passaggio 2](#step-2-replay-the-smoke-cases) sia come richiesta semplice in [`rollback.md`](rollback.md), con bash e PowerShell.
- Fissare l'endpoint a una versione, distribuire una nuova versione, promuoverla, verificare la versione servita tramite `agent_reference.version`, eseguire il rollback e `azd ai agent delete --version`.
- La `.agentignore` modifica: il pacchetto di codice include `.agentignore`, `azd package` proprio `azure.yaml` escluso, modificare il selettore di versione ed eseguire di nuovo `azure.yaml` non ha creato una nuova versione. `azd deploy --no-prompt` Il gate di valutazione:
- , e `create`, `run start`, `run show --wait --fail-on`, `run output export`, inclusi il filtro delle prove, una soglia per valutatore e i codici di uscita. `delete`Il flusso con un agente temporaneo per ogni pull request, con pulizia.
- 7 superati, 0 non superati, 8 ignorati
- `azd ai agent doctor --local-only` (7 superati, 0 non superati, 8 ignorati).

**Verificato offline:** `tests/test_agent_cicd.py` analizza entrambi i workflow e verifica i pin, le autorizzazioni, i trigger, i test di smoke, i file delle valutazioni, il filtro delle evidenze e i comandi e i flag in questo README. `actionlint` La versione 1.7.12 non ha segnalato problemi per nessuno dei due template con ShellCheck.

**Non eseguito:**

- Un'esecuzione del workflow ospitato da GitHub, quindi non sono stati testati le approvazioni dell'ambiente, l'accesso OIDC da un runner, il comportamento della concorrenza mentre un job attende l'approvazione e il caricamento degli artefatti.
- `azd pipeline config` e `az ad app federated-credential create`. Le descrizioni derivano dal testo della guida e dal codice sorgente di azd.
- L' `microsoft/ai-agent-evals` .
- Il set minimo di ruoli di Azure. La prova di riproduzione ha usato un'identità sviluppatore.
- Se l'eliminazione di un agente rimuova anche la sua identità agente di Entra.
- Progetti di staging e produzione separati. La prova di riproduzione ha usato un unico progetto per entrambe le fasi.

## Fonti

- [Configurare CI/CD per agenti ospitati con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (anteprima)
- [Configurare CI/CD per un agente ospitato](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Come eseguire una valutazione in GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (anteprima)
- [Eseguire valutazioni degli agenti con la CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (anteprima)
- [Panoramica dell'estensione per le valutazioni di Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promuovere gli agenti ospitati all'ambiente di produzione con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gestire gli agenti ospitati](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclo di vita dello sviluppo degli agenti in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agenti ospitati in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Programma di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Eseguire l'autenticazione ad Azure da GitHub Actions tramite OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Esplorare il supporto di Azure Developer CLI per CI/pipeline CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Note sulla versione 1.40.2 di azd](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informazioni sul rafforzamento della sicurezza con OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gestire gli ambienti per la distribuzione](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Riferimento per l'uso sicuro](https://docs.github.com/en/actions/reference/security/secure-use)
- [Mantenere aggiornate le proprie action con Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Usare condizioni per controllare l'esecuzione dei job](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) e [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Passaggi successivi

- Monitorare l'agente dopo il rilascio: [Lezione 12: monitoraggio in produzione](../lesson-12-production-monitoring/README.md).
- Migliorare l'agente a partire dalle sue tracce prima del rilascio successivo: [Lezione 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Eseguire attività pianificate sul proprio agente: [Lezione 10: routine](../lesson-10-routines/README.md).
- Fornire all'agente memoria e competenze: [Lezione 14: memoria e competenze](../lesson-14-memory-and-skills/README.md).
- Rivedere la distribuzione stessa: [Lezione 4](../lesson-4-agentdeployment/README.md) e [Lezione 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->