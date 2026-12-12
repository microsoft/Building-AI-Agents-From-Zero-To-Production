# Lezione 8: Agenti ospitati nel proprio cluster AKS (Anteprima)

Nella [Lezione 4](../lesson-4-agentdeployment/README.md) hai distribuito un agente ospitato e Microsoft
Foundry lo ha eseguito per te. Nella [Lezione 5](../lesson-5-hosted-agents-production/README.md) hai
imparato a gestirlo. Per molti team, fermarsi qui è la scelta giusta.

Alcune organizzazioni hanno un ulteriore requisito: **i carichi di lavoro degli agenti devono essere eseguiti entro il
perimetro Kubernetes che gestiscono già**, con la propria rete, le proprie policy, il monitoraggio e la
pianificazione della capacità. La funzionalità di Foundry **agente ospitato nel proprio cluster AKS** chiamata anche
**bring your own AKS (BYO AKS)**, è pensata per questo scenario. L'agente viene eseguito in un cluster di Azure
Kubernetes Service (AKS) di tua proprietà e **Foundry Agent Service resta il luogo in cui
distribuirlo, assegnargli una versione e richiamarlo**.

> **Anteprima.** La funzionalità di agente ospitato nel proprio cluster AKS è in **anteprima pubblica**. Si applicano le
> [Condizioni supplementari d'uso per le anteprime di Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; le funzionalità possono cambiare e l'esempio di Microsoft è descritto come *non* un
> modello pronto per la produzione. È inoltre necessario un abbonamento e un'area abilitati per l'
> anteprima. I nodi AKS, la distribuzione del modello, il registro dei container, l'archiviazione e la telemetria
> **comportano costi di Azure**.

> **Cosa è stato convalidato in questo repository.** Lo strumento di preflight, l'agente di esempio, il
> manifesto e i test di questa lezione sono coperti da controlli CI offline senza un account Azure.
> L'immagine del container è stata creata localmente: `/readiness` ha restituito HTTP 200 e il controllo di integrità di Docker
> è stato superato. Il workflow ospitato su GitHub non è ancora stato eseguito. I passaggi di
> provisioning, distribuzione e verifica del cluster seguono Microsoft Learn e l'
> esempio ufficiale, ma questo corso non li ha **eseguiti dall'inizio alla fine**: richiedono un abbonamento abilitato per l'anteprima e
> nodi AKS a pagamento. In particolare, la `gpt-5.1` distribuzione con
> `FoundryChatClient` è la scelta di questo corso; l'esempio ufficiale usa `gpt-oss-120b`. Prima di pianificare in base a una funzionalità, consulta l'
> [articolo sulla disponibilità delle funzionalità](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> per verificarne lo stato aggiornato.

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Decidere quando ospitare un agente nel **proprio cluster AKS** anziché usare l'hosting gestito da Foundry.
- Spiegare **chi gestisce cosa** (Foundry, tu e Azure) e quali **identità** sono coinvolte.
- Elencare le **limitazioni dell'anteprima** che influiscono sulla progettazione, prima di iniziare a sviluppare.
- **Verificare un cluster AKS** rispetto ai requisiti documentati con uno strumento di preflight eseguibile.
- Esaminare un `azure.yaml` che collega un progetto Foundry a un cluster e distribuisce un **container**
  per l'agente ospitato.
- Distribuire, richiamare e monitorare l'agente, sapendo quali componenti devi monitorare autonomamente.

---

## Prerequisiti

1. Hai completato la [Lezione 4](../lesson-4-agentdeployment/README.md) (e sai cos'è un agente ospitato)
   e hai letto la [Lezione 5](../lesson-5-hosted-agents-production/README.md).
2. Un abbonamento e un'area di Azure **abilitati per l'anteprima BYO AKS**. Per consentire a Foundry di creare
   le identità di supporto e le assegnazioni di ruolo, il tuo account deve avere il ruolo **Owner**, o
   **Contributor** oltre a **Role Based Access Control Administrator**, nell'abbonamento.
   Un amministratore può predisporre queste risorse in anticipo; consulta
   [preparazione manuale delle risorse](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota per una distribuzione `gpt-5.1` Global Standard e per il pool di nodi dell'agente AKS.
4. Strumenti locali: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 o successiva**, Python 3.13,
   `kubectl` e Azure `kubelogin`.
5. Le estensioni usate dall'anteprima:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Per le parti offline di questa lezione (lo strumento di preflight e i test) ti servono solo le
dipendenze del corso dalla radice del repository (`python -m pip install -r requirements.txt`).

---

## 1. Perché ospitare gli agenti nel proprio cluster AKS?

Consideralo una scelta su **dove risiedono le risorse di calcolo**. Il codice dell'agente, il protocollo Responses e
il modo in cui richiami l'agente restano invariati. Cambia solo chi è proprietario delle macchine sottostanti.

| Scegli... | Quando |
|---|---|
| **Hosting gestito da Foundry** (Lezioni 4 e 5) | Vuoi ridurre al minimo il lavoro operativo. Microsoft gestisce l'infrastruttura di hosting. È l'opzione predefinita e offre il maggior numero di funzionalità. |
| **Il tuo cluster AKS** (questa lezione) | Le policy richiedono che i carichi di lavoro vengano eseguiti entro il tuo perimetro Kubernetes; hai già pratiche di governance AKS, rete, monitoraggio e gestione della capacità; oppure hai bisogno che la rete, le identità, l'archiviazione e il registro per le risorse di calcolo degli agenti siano gestiti dal cliente. |

La responsabilità è **condivisa**:

| Microsoft gestisce | Tu gestisci |
|---|---|
| Foundry Agent Service e le relative API | Il cluster AKS, i pool di nodi, le versioni di Kubernetes e le immagini dei nodi |
| La distribuzione e l'aggiornamento dei componenti Foundry installati nel cluster | Reti virtuali, DNS, route, firewall ed endpoint privati |
| L'orchestrazione degli agenti e l'instradamento autenticato delle richieste | Identità gestite, assegnazioni di ruolo, archiviazione e Azure Container Registry |
| L'integrità del servizio Foundry | Il codice degli agenti, le immagini dei container, la capacità del cluster e il monitoraggio personalizzato |

> **Punto fondamentale:** BYO AKS trasferisce le **operazioni** a te. Se nel tuo team nessuno vuole applicare patch alle
> immagini dei nodi e dimensionare i pool di nodi, continua a usare l'hosting gestito da Foundry.

---

## 2. Come funziona

Foundry resta il **punto d'ingresso del servizio**. L'agente viene eseguito come carico di lavoro Kubernetes in un pool di nodi
dedicato e isolato del cluster. I componenti installati da Foundry (un'estensione AKS)
traducono le distribuzioni degli agenti in risorse Kubernetes e vi instradano le richieste.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Cinque identità mantengono separate le responsabilità. Sapere quale sia quale evita ore di
debug:

| Identità | Scopo |
|---|---|
| **Tu (l'operatore)** | Crea la configurazione di hosting e distribuisce gli agenti. Non viene usata dall'agente in esecuzione. |
| **Identità gestita dell'hosting** | Foundry la usa per installare e gestire i componenti Foundry nel cluster. |
| **Identità gestita del carico di lavoro** | Usata dai carichi di lavoro degli agenti per accedere all'archiviazione degli snapshot delle sessioni. |
| **Identità kubelet di AKS** | Autentica il nodo quando recupera l'immagine dell'agente da Azure Container Registry. Il container dell'agente non recupera autonomamente la propria immagine. |
| **Identità dell'istanza dell'agente** | L'identità dell'agente distribuito. Deve poter accedere al tuo **modello**. |

Le sessioni degli agenti vengono sospese e riprese archiviando la directory home di ciascuna sessione in un
account di archiviazione **di tua proprietà**. Microsoft ne gestisce i contenuti, che possono essere modificati o eliminati
senza preavviso. Consideralo uno stato della piattaforma, non un luogo in cui conservare i tuoi dati.

Leggi l'articolo completo sull' [architettura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
per informazioni sui flussi di rete, TLS interno e gestione dei certificati.

---

## 3. Verifica i limiti prima di iniziare

Molte funzionalità degli agenti ospitati funzionano allo stesso modo con entrambe le opzioni di hosting, ma non tutte. Pianifica
tenendo conto di queste differenze (stato aggiornato all'anteprima di dicembre 2026; ricontrolla sempre l'
[articolo sulla disponibilità delle funzionalità](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Non supportato nell'anteprima:**

- **Distribuzione dal codice sorgente.** La `azure.yaml` della Lezione 4 `codeConfiguration`usa
  Devi fornire **un'immagine del container** invece; per questo questa lezione ha una propria
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Pubblicazione diretta in Microsoft 365 Copilot e Teams.
- Comandi di calcolo delle sessioni e porte di sessione esposte.
- Governance di Azure Policy per l'uscita dalla rete, snapshot della memoria all'avvio e catalogo privato delle competenze.
- Il **runtime Microsoft Copilot**. È un runtime per agenti basati su prompt (consulta la
  [Lezione 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  e quindi non è pertinente in questo caso.

**Disponibile, con differenze:**

- Le sessioni simultanee dipendono dalla **capacità del pool di nodi**, e non da un limite fisso della piattaforma.
- La policy di uscita dalla rete è disponibile, tranne che per le intestazioni basate su segreti.
- Terraform è disponibile come **standalone** Terraform, ma non tramite `azd`.
- Registri di terze parti (JFrog, Harbor) funzionano tramite un provider di credenziali Kubernetes che
  installi sui nodi.

**Problema noto:** in Japan West, Poland Central, Switzerland West, UK West e West Central US,
il traffico da Foundry al tuo cluster usa la rete **pubblica** anche con una rete virtuale
personalizzata.

---

## 4. Passaggio 1: verifica il cluster

Un cluster quasi conforme può fallire tardi e lentamente. L'anteprima richiede impostazioni specifiche, quindi
verificale prima. Questa lezione include [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)uno strumento piccolo che
legge l'output di `az aks show` e segnala ogni requisito documentato come **PASS**, **FAIL**
oppure **WARN**.

| Area | Requisito |
|---|---|
| Cluster | AKS **Standard** (non Automatic), Kubernetes **1.31 o successiva**, identità gestita (non un'entità servizio) |
| Rete | **Azure CNI Overlay** oppure **Azure CNI Pod Subnet**, con **policy di rete** abilitata (kubenet e Azure CNI Node Subnet non sono supportati) |
| Identità | **Autorità emittente OIDC** e **Workload Identity** abilitate |
| Pool di agenti | Un pool **User** dedicato su **Azure Linux** con **`KataVmIsolation`**, almeno un nodo, immagine del nodo `AKSAzureLinux-V3katagen2-202608.14.0` o successiva e l'etichetta `agents.ai.azure.com/sandbox-node=true` |
| Stato | Il cluster **e** il pool di agenti risultano entrambi `Succeeded` |
| Area | Il cluster si trova nella **stessa area** dell'account Foundry e nello stesso abbonamento |

Eseguilo sul cluster (è di sola lettura e chiama solo `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Oppure eseguilo su un output salvato, senza alcun accesso ad Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Ecco l'aspetto di un cluster con alcuni errori (questo è un esempio sintetico):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

Il codice di uscita è `0` se non ci sono errori, `1` se un requisito non è soddisfatto e `2` se non è possibile leggere il cluster
; puoi quindi usarlo in una pipeline. Non stampa mai gli ID di abbonamenti o risorse.

> **Un risultato positivo è necessario, ma non sufficiente.** Lo strumento non verifica la rete e le
> regole del firewall, le autorizzazioni, la quota o l'abilitazione dell'anteprima.

Non hai un cluster compatibile? Il repository ufficiale di esempio
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
include uno `provision_aks` script che ne crea uno (Azure CNI Overlay, OIDC, Workload Identity
e un pool sandbox Kata). Eseguilo una volta senza `-Apply` per esaminare prima il piano, quindi esegui
il preflight sul risultato.

---

## 5. Passaggio 2: pianifica rete e autorizzazioni

Foundry deve poter raggiungere il cluster e gli agenti devono poter raggiungere le proprie dipendenze. Esamina le
[regole di rete e del firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**prima di** eseguire il provisioning. Gli aspetti più spesso rilevanti sono:

- **In ingresso.** Foundry raggiunge il `foundry-router` servizio nel cluster. Con la rete
  privata, consenti TCP 443 dalla subnet delegata di Foundry (di `/27` dimensione pari o superiore
  delegata a `Microsoft.App/environments`) al suo bilanciatore del carico interno. Se il tuo account Foundry
  non usa l'iniezione in una rete virtuale privata (e nelle aree interessate dal problema noto elencate di seguito,),
  Foundry usa invece un bilanciatore del carico **pubblico** : consenti TCP 443 verso il suo IP dal
  `AzureMachineLearning` tag del servizio (`AzureCloud` in East US 2 e Sweden Central)e non
  posizionare davanti un proxy o un firewall per applicazioni Web che termini TLS.
- **In uscita.** Consenti l'estensione AKS, Microsoft Container Registry, Microsoft Entra ID,
  il tuo registro, l'archiviazione degli snapshot delle sessioni, la telemetria e gli endpoint Foundry. Non applicare
  l'ispezione TLS al piano di controllo AKS, a Microsoft Container Registry o all'accesso Entra.
- **Il blocco di questi endpoint può causare timeout durante il provisioning o gli aggiornamenti dell'estensione**, quindi un
  blocco `azd provision` è spesso dovuto a un problema del firewall.

---

## 6. Passaggio 3: esamina l'agente e il manifest

L'esempio è volutamente semplice, così che l' **hosting** sia il tema della lezione, non l'agente.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** è un normale agente Microsoft Agent Framework esposto tramite
`ResponsesHostServer`, esattamente come nella Lezione 4. L'unica aggiunta è uno strumento,
`describe_runtime`, che fornisce informazioni sul processo che risponde: (nome host, versione di Python
e presenza delle variabili di servizio Kubernetes). Le istruzioni chiedono al modello di riferire
solo ciò che restituisce lo strumento, così l'agente non *sostiene* di essere in esecuzione su AKS senza prove.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** compila l'immagine. L'immagine di un agente ospitato deve essere in ascolto
sulla porta **8088** e rispondere `/readiness`, come fa quella della Lezione 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** è il punto in cui compare BYO AKS. Contano tre parti:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` indica `azd` a quale cluster connettere il progetto Foundry.
  Senza di esso, `azd` non crea quella connessione. (Se crei la risorsa Foundry nel
  portale di Azure e scegli **Connected AKS cluster**, il portale effettua la connessione e tu
  rimuovi questo blocco.)
- `docker` con `remoteBuild: true` distribuisce un **container**. Non c'è `codeConfiguration`,
  perché la distribuzione del codice sorgente non è supportata su AKS.
- La distribuzione del modello è `gpt-5.1`, lo standard del corso. L'esempio ufficiale Microsoft usa
  `gpt-oss-120b` e adotta librerie client diverse per questo; questo esempio mantiene lo stesso
  `FoundryChatClient` del resto del corso.

> **Nota.** L'account Foundry e il cluster AKS devono trovarsi nella **stessa area** e nella stessa
> sottoscrizione. Imposta `AZURE_LOCATION` sull'area del cluster.

---

## 7. Passaggio 4: provisioning e distribuzione

Esegui questi comandi da `lesson-8-hosted-agents-on-aks`. Creano risorse a pagamento. Sostituisci i
segnaposto con valori tuoi e **non inserirli mai nel repository**; `azd` memorizza i valori dell'ambiente in una
cartella ignorata da git `.azure/` cartella.

**1. Abilita l'anteprima nella shell in cui viene eseguito `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Crea un ambiente e indirizzalo al tuo cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Effettua il provisioning di Foundry (account, progetto, modello e connessione AKS), quindi distribuisci l'agente:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continua quando il JSON contiene `instance_identity.principal_id`. Quella è l' **istanza dell'agente
identità** del Passaggio 2.

**4. Concedi all'agente l'accesso al modello.** L'estensione non assegna questo ruolo per te. Usa
l' **istanza dell'agente** entità, non l'identità di hosting o del carico di lavoro, e applica l'ambito all'
account Foundry che ospita la distribuzione del modello:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Verifica la disponibilità e interagisci con l'agente:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

La seconda risposta dovrebbe includere `ORCHID`, a indicare che la sessione Foundry ha mantenuto la
conversazione. `azd ai agent doctor` non verifica le chiamate al modello, quindi l'invocazione è il test effettivo.
La propagazione delle assegnazioni di ruolo può richiedere alcuni minuti; se la prima chiamata non riesce con un
errore di autorizzazione, attendi e riprova.

---

## 8. Passaggio 5: verifica e gestione

Usa i comandi di **sola lettura** per vedere come Foundry ha configurato l'agente. Foundry gestisce queste
risorse, quindi limitati a esaminarle, senza modificarle.

I tre strumenti Kubernetes (`az aks get-credentials`, `kubelogin` e `kubectl`) devono usare tutti
lo **stesso file kubeconfig**. Questa lezione usa un file dedicato, così i comandi non possono modificare i
contesti degli altri cluster e imposta `KUBECONFIG` in modo che ogni strumento possa trovarlo. Una variabile d'ambiente
rimane impostata solo per la shell corrente, quindi esegui tutti questi comandi nella stessa sessione.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

Nell'elenco degli spazi dei nomi, cerca `foundry-system` e lo spazio dei nomi del tuo progetto. Il servizio
`foundry-router` dovrebbe avere un IP del servizio di bilanciamento del carico (e non `<pending>`) e il relativo pod dovrebbe
essere `Ready`. La `.azure/` cartella è ignorata da git, quindi il file kubeconfig non finirà mai in un commit.

Leggi i log dell'agente stesso tramite Foundry, usando l'ID di sessione stampato da `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Su AKS, l'osservabilità ha due livelli. Foundry registra le **tracce delle invocazioni lato servizio** nella risorsa
Application Insights connessa al tuo progetto. **Sei** responsabile dello stato dei nodi,
di Kubernetes, della rete, del registro e dello spazio di archiviazione, nonché di qualsiasi collector OpenTelemetry che esegui.

**Risoluzione dei problemi**

| Sintomo | Verifica |
|---|---|
| `azd provision` oppure l'installazione dell'estensione va in timeout | Regole in uscita per l'estensione AKS e gli endpoint di Microsoft Container Registry |
| `azd provision` non riesce con un errore di autorizzazione | Serve il ruolo Owner oppure Contributor più Role Based Access Control Administrator. In caso contrario, chiedi a un amministratore di [preparare manualmente le risorse](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| L'invocazione non riesce a causa di un errore di autorizzazione del modello | Il ruolo è assegnato all' **istanza dell'agente** entità ed è applicato all'ambito dell'account che ospita il **modello**; attendi la propagazione |
| Nessun `instance_identity.principal_id` ancora | La distribuzione non è terminata. Attendi, poi esegui di nuovo `azd ai agent show --output json` e `azd ai agent doctor` |
| Foundry non riesce a raggiungere il cluster | `foundry-router` ha un IP del servizio di bilanciamento del carico, la regola in ingresso corrisponde a tale IP e l'area non è nell'elenco dei problemi noti |
| L'impostazione AKS non viene riconosciuta da `azd` | Hai impostato `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` nella **shell** e la tua `microsoft.foundry` estensione supporta BYO AKS (l'esempio ufficiale segnala che il bundle standard potrebbe non includere ancora una funzionalità di anteprima) |
| `kubectl` mostra il cluster sbagliato o chiede di accedere | `KUBECONFIG` fa riferimento al file della lezione **in questa shell**. Esegui `kubectl config current-context`, poi esegui di nuovo `kubelogin convert-kubeconfig -l azurecli` ancora |

Consulta la
[guida alla risoluzione dei problemi](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
ufficiale per una diagnostica più approfondita.

Per i controlli di valutazione delle pull request, i test di verifica e la promozione graduale delle versioni degli agenti, consulta
[Lezione 13: CI/CD per gli agenti](../lesson-13-agent-cicd/README.md).

Per i controlli di valutazione delle pull request, i test di verifica e la promozione graduale delle versioni degli agenti, consulta
[Lezione 13: CI/CD per gli agenti](../lesson-13-agent-cicd/README.md).

---

## 9. Pulizia

I nodi AKS, il registro, lo spazio di archiviazione e la distribuzione del modello continuano a generare costi finché non li elimini. Quando hai finito, segui la procedura approvata dalla tua organizzazione, ad esempio eliminando il
gruppo di risorse che contiene le risorse Foundry:
gruppo di risorse che contiene le risorse Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Elimina separatamente il cluster AKS se lo hai creato per questa lezione e rimuovi il file
kubeconfig locale, così non rimarranno credenziali del cluster. Non eliminare risorse che non ti appartengono.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Verifica le parti offline

Dalla radice del repository:

```bash
python -m unittest -v tests.test_aks_hosting
```

I test verificano ogni requisito di preflight (e che ciascuno possa fallire), sia i nomi delle proprietà di Azure CLI che quelli di
ARM REST, che il rapporto non stampi gli ID delle risorse, gli invarianti del manifest
(connette AKS, distribuisce un container, nessun `codeConfiguration`)e che l'agente si avvii e risponda
`/readiness` in-process. CI esegue anche `azd ai agent doctor --local-only` sul manifest.

---

## Esercizi pratici

1. **Individua l'errore.** Salva l'output di `az aks show` per un cluster di test ed esegui il preflight.
   Correggi ogni controllo non superato oppure spiega perché non puoi modificarlo in un cluster esistente.
2. **Scegli un ambiente di hosting.** Per (a) una demo di un hackathon, (b) una banca la cui policy impone che tutte le risorse di calcolo siano all'interno della
   sua sottoscrizione Kubernetes, e (c) un team senza competenze Kubernetes, scegli tra
   hosting gestito da Foundry e un tuo cluster AKS e motiva la scelta.
3. **Esamina il manifest.** In `azure.yaml`trova la riga che determina dove viene eseguito l'agente. Che cosa
   succede allo stesso `azure.yaml` se la elimini?
4. **Mappa le identità.** Per ogni passaggio (pull dell'immagine, snapshot della sessione, chiamata al modello, installazione dell'estensione
   Foundry)indica l'identità che lo esegue.
5. **Converti un agente della Lezione 4.** Che cosa devi modificare nel `azure.yaml` per distribuire
   il suo agente su AKS e quali funzionalità della Lezione 4 perderesti?

---

## Risorse

- [Agente ospitato sul tuo cluster AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Guida introduttiva: distribuisci un agente ospitato su AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prerequisiti e requisiti di AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architettura e risorse (anteprima)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Disponibilità e limitazioni delle funzionalità (anteprima)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configura le regole di rete e firewall per BYO-AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Prepara manualmente le risorse per gli agenti ospitati sul tuo cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Risolvi i problemi degli agenti ospitati sul tuo cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Esempio ufficiale: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agenti ospitati in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentazione di Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->