# Leçon 8 : Agents hébergés sur votre propre cluster AKS (Aperçu)

Dans [Leçon 4](../lesson-4-agentdeployment/README.md) vous avez déployé un agent hébergé et Microsoft
Foundry l’a exécuté pour vous. Dans [Leçon 5](../lesson-5-hosted-agents-production/README.md) vous avez
appris à le gouverner. Pour de nombreuses équipes, c’est le bon moment pour s’arrêter.

Certaines organisations ont une exigence supplémentaire : **les charges de travail des agents doivent s’exécuter à l’intérieur de la
limite Kubernetes qu’elles exploitent déjà**, avec leur propre réseau, leurs politiques, leur supervision et leur
planification des capacités. La fonctionnalité **d’agent hébergé sur votre propre cluster AKS** de Foundry, également appelée
**apportez votre propre AKS (BYO AKS)**, est conçue pour ce cas. Votre agent s’exécute sur un cluster
Azure Kubernetes Service (AKS) qui vous appartient, et **Foundry Agent Service reste l’endroit où
vous le déployez, le versionnez et l’invoquez**.

> **Aperçu.** La fonctionnalité d’agent hébergé sur votre propre cluster AKS est en **préversion publique**. Les
> [Conditions d’utilisation supplémentaires des préversions Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> s’appliquent, l’ensemble des fonctionnalités peut changer, et l’exemple de Microsoft lui-même est décrit comme *pas* un modèle
> prêt pour la production. Elle nécessite également un abonnement et une région activés pour la
> préversion. Les nœuds AKS, le déploiement du modèle, le registre de conteneurs, le stockage et la télémétrie entraînent tous
> **des frais Azure**.

> **Ce qui est validé dans ce dépôt.** L’outil de vérification préalable, l’agent exemple, le
> manifeste et les tests de cette leçon sont couverts par des vérifications CI hors ligne, sans compte Azure.
> L’image du conteneur a été créée localement : `/readiness` a renvoyé HTTP 200 et la vérification d’intégrité Docker
> a réussi. Le workflow hébergé par GitHub n’a pas encore été exécuté. Les étapes de
> provisionnement, de déploiement et de vérification du cluster suivent Microsoft Learn et l’
> exemple officiel, mais ce cours ne les a **pas exécutées de bout en bout**: elles nécessitent un
> abonnement activé pour la préversion et des nœuds AKS facturables. En particulier, le `gpt-5.1` déploiement avec
> `FoundryChatClient` est le choix de ce cours ; l’exemple officiel utilise `gpt-oss-120b`. Consultez l’
> [article sur la disponibilité des fonctionnalités](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> pour connaître l’état actuel avant de planifier en fonction d’une fonctionnalité.

## Objectifs d’apprentissage

À la fin de cette leçon, vous serez capable de :

- Décider quand héberger un agent sur **votre propre cluster AKS** plutôt que sur l’hébergement géré par Foundry.
- Expliquer **qui exploite quoi** (Foundry, vous et Azure) et quelles **identités** sont impliquées.
- Énumérer les **limitations** de la préversion qui influent sur votre conception avant de commencer.
- **Vérifier un cluster AKS** par rapport aux exigences documentées à l’aide d’un outil de vérification préalable exécutable.
- Lire un `azure.yaml` qui relie un projet Foundry à un cluster et déploie un agent **conteneurisé**
  hébergé.
- Déployer, invoquer et superviser l’agent, et savoir quelles parties vous devez superviser vous-même.

---

## Prérequis

1. Vous avez terminé [la leçon 4](../lesson-4-agentdeployment/README.md) (vous savez ce qu’est un agent hébergé)
   et vous avez lu [la leçon 5](../lesson-5-hosted-agents-production/README.md).
2. Un abonnement et une région Azure **activés pour la préversion BYO AKS**. Pour permettre à Foundry de créer
   ses identités de prise en charge et ses attributions de rôles, votre compte doit disposer du rôle **Propriétaire**, ou
   **Contributeur** ainsi que du rôle **Administrateur du contrôle d’accès en fonction du rôle**, sur l’abonnement.
   Un administrateur peut les préprovisionner ; consultez la section sur la
   [préparation manuelle des ressources](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota pour un déploiement `gpt-5.1` Global Standard et pour le pool de nœuds d’agent AKS.
4. Outils locaux : Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ou version ultérieure**, Python 3.13,
   `kubectl` et Azure `kubelogin`.
5. Les extensions utilisées par la préversion :

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Pour les parties hors ligne de cette leçon (l’outil de vérification préalable et les tests) vous avez seulement besoin des
dépendances du cours à partir de la racine du dépôt (`python -m pip install -r requirements.txt`).

---

## 1. Pourquoi héberger des agents sur votre propre cluster AKS ?

Considérez cela comme un choix de **l’emplacement du calcul**. Le code de l’agent, le protocole Responses et
la manière dont vous appelez l’agent restent les mêmes. Seules les machines sous-jacentes changent de propriétaire.

| Choisissez… | Quand |
|---|---|
| **Hébergement géré par Foundry** (Leçons 4 et 5) | Vous souhaitez réduire au minimum le travail opérationnel. Microsoft exécute l’infrastructure d’hébergement. C’est l’option par défaut et celle qui offre le plus de fonctionnalités. |
| **Votre propre cluster AKS** (cette leçon) | La politique exige que les charges de travail s’exécutent dans votre limite Kubernetes ; vous disposez déjà de pratiques de gouvernance AKS, de réseau, de supervision et de gestion des capacités ; ou vous avez besoin d’un réseau, d’identités, d’un stockage et d’un registre gérés par le client pour le calcul des agents. |

La responsabilité est **partagée**:

| Microsoft gère | Vous gérez |
|---|---|
| Foundry Agent Service et ses API | Le cluster AKS, les pools de nœuds, les versions Kubernetes et les images des nœuds |
| Le déploiement et la mise à jour des composants Foundry installés dans votre cluster | Les réseaux virtuels, le DNS, les routes, les pare-feu et les points de terminaison privés |
| L’orchestration des agents et le routage authentifié des appels | Les identités managées, les attributions de rôles, le stockage et Azure Container Registry |
| L’intégrité du service Foundry | Le code de l’agent, les images de conteneur, la capacité du cluster et votre propre supervision |

> **Point essentiel:** BYO AKS vous transfère les **opérations** à votre charge. Si personne dans votre équipe ne souhaite appliquer les correctifs aux images des nœuds
> et dimensionner les pools de nœuds, optez pour l’hébergement géré par Foundry.

---

## 2. Fonctionnement

Foundry reste le **point d’entrée du service**. L’agent s’exécute comme une charge de travail Kubernetes dans un
pool de nœuds dédié et isolé de votre cluster. Les composants installés par Foundry (une extension AKS)
traduisent les déploiements d’agents en ressources Kubernetes et leur acheminent les requêtes.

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

Cinq identités permettent de séparer les responsabilités. Savoir les distinguer vous évitera des heures de
débogage :

| Identité | Rôle |
|---|---|
| **Vous (l’opérateur)** | Crée la configuration d’hébergement et déploie les agents. Elle n’est pas utilisée par l’agent en cours d’exécution. |
| **Identité managée d’hébergement** | Foundry l’utilise pour installer et gérer les composants Foundry dans votre cluster. |
| **Identité managée de charge de travail** | Utilisée par les charges de travail des agents pour accéder au stockage des instantanés de session. |
| **Identité kubelet AKS** | Authentifie le nœud lorsqu’il récupère votre image d’agent depuis Azure Container Registry. Le conteneur de l’agent ne récupère pas lui-même son image. |
| **Identité de l’instance de l’agent** | Identité de l’agent déployé lui-même. Elle doit avoir accès à votre **modèle**. |

Les sessions d’agent sont suspendues puis reprises en archivant le répertoire personnel de chaque session dans un
compte de stockage **qui vous appartient**. Microsoft en gère le contenu, qui peut être modifié ou supprimé
sans préavis. Considérez-le comme un état de la plateforme, et non comme un espace pour vos propres données.

Consultez l’ [article complet sur l’architecture](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
pour en savoir plus sur les flux réseau, TLS interne et la gestion des certificats.

---

## 3. Vérifier les limites avant de commencer

De nombreuses fonctionnalités des agents hébergés fonctionnent de la même façon avec les deux options d’hébergement, mais pas toutes. Tenez compte
de ces différences (de l’état de la préversion en décembre 2026 ; vérifiez toujours à nouveau l’
[article sur la disponibilité des fonctionnalités](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Non pris en charge dans la préversion:**

- **Déployer à partir du code source.** La fonctionnalité de la leçon 4 `azure.yaml` utilise `codeConfiguration`. Sur AKS, vous
  devez fournir une **image de conteneur** à la place, raison pour laquelle cette leçon possède son propre
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publication directe dans Microsoft 365 Copilot et Teams.
- Commandes de calcul de session et ports de session exposés.
- Gouvernance Azure Policy pour les sorties réseau, les instantanés mémoire au démarrage et le catalogue privé de compétences.
- Le **runtime Microsoft Copilot**. est un environnement d’exécution pour les agents à invite (consultez
  [la leçon 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  il ne s’applique donc pas ici.

**Disponible, avec des différences:**

- Le nombre de sessions simultanées dépend de la **capacité de votre pool de nœuds**, et non d’une limite fixe de la plateforme.
- La stratégie de sortie réseau est disponible, à l’exception des en-têtes alimentés par des secrets.
- Terraform fonctionne en tant que **Terraform autonome** mais pas par l’intermédiaire de `azd`.
- Les registres tiers (JFrog, Harbor) fonctionnent au moyen d’un fournisseur d’informations d’identification Kubernetes que vous
  installez sur les nœuds.

**Problème connu:** au Japon Ouest, en Pologne Centre, en Suisse Ouest, au Royaume-Uni Ouest et aux États-Unis Centre-Ouest,
le trafic de Foundry vers votre cluster utilise le **réseau** public, même avec un réseau virtuel
personnalisé.

---

## 4. Étape 1 : Vérifier votre cluster

Un cluster presque conforme échoue tardivement et lentement. La préversion exige des paramètres précis, alors
vérifiez-les d’abord. Cette leçon inclut [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), un petit outil qui
lit la sortie de `az aks show` et indique chaque exigence documentée comme **RÉUSSITE**, **ÉCHEC**
ou **AVERTISSEMENT**.

| Domaine | Exigence |
|---|---|
| Cluster | AKS **Standard** (et non Automatic), Kubernetes **1.31 ou version ultérieure**, identité managée (et non un principal de service) |
| Réseau | **Azure CNI Overlay** ou **Azure CNI Pod Subnet**, avec une **stratégie réseau** activée (kubenet et Azure CNI Node Subnet ne sont pas conformes) |
| Identité | **Émetteur OIDC** et **Workload Identity** activés |
| Pool d’agents | Un pool **Utilisateur** dédié sur **Azure Linux** avec **`KataVmIsolation`**, au moins un nœud, une image de nœud `AKSAzureLinux-V3katagen2-202608.14.0` ou version ultérieure, et l’étiquette `agents.ai.azure.com/sandbox-node=true` |
| État | Le cluster **et** le pool d’agents indiquent tous deux `Succeeded` |
| Région | Le cluster se trouve dans la **même région** que le compte Foundry et dans le même abonnement |

Exécutez-le sur votre cluster (en lecture seule, il effectue uniquement des appels `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Vous pouvez aussi l’exécuter sur des résultats enregistrés, sans aucun accès à Azure :

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Voici à quoi ressemble un cluster comportant quelques erreurs (il s’agit d’un exemple synthétique):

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

Le code de sortie est `0` quand rien n’échoue, `1` quand une exigence échoue et `2` quand le cluster
ne peut pas être lu ; vous pouvez donc l’utiliser dans un pipeline. Il n’affiche jamais les ID d’abonnement ou de ressource.

> **Un résultat positif est nécessaire, mais ne suffit pas.** L’outil ne vérifie pas le réseau ni les
> règles de pare-feu, les autorisations, le quota ou l’activation de la préversion.

Vous n’avez pas de cluster compatible ? Le dépôt officiel d’exemples,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
comprend un `provision_aks` script qui en crée un (Azure CNI Overlay, OIDC, Workload Identity
et un pool sandbox Kata). Exécutez-le une fois sans `-Apply` pour examiner d’abord le plan, puis exécutez
la vérification préalable sur le résultat.

---

## 5. Étape 2 : Planifier le réseau et les autorisations

Foundry doit pouvoir accéder à votre cluster et vos agents doivent pouvoir accéder à leurs dépendances. Examinez les
[règles réseau et de pare-feu](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**avant** de procéder au provisionnement. Les points les plus souvent importants sont les suivants :

- **Entrant.** Foundry accède au `foundry-router` service dans le cluster. Avec un réseau
  privé, autorisez TCP 443 depuis le sous-réseau délégué de Foundry (un `/27` sous-réseau ou un sous-réseau plus grand
  délégué à `Microsoft.App/environments`) son équilibreur de charge interne. Si votre compte Foundry
  n’utilise pas l’injection de réseau virtuel privé (et dans les régions concernées par le problème connu ci-dessous,),
  Foundry utilise un équilibreur de charge **public** à la place : autorisez TCP 443 vers son adresse IP depuis l’
  `AzureMachineLearning` étiquette de service (`AzureCloud` dans Est des États-Unis 2 et Centre de la Suède), et ne
  placez pas devant lui un proxy ou un pare-feu d’applications Web qui termine TLS.
- **Sortant.** Autorisez l’extension AKS, Microsoft Container Registry, Microsoft Entra ID,
  votre registre, le stockage des instantanés de session, la télémétrie et vos points de terminaison Foundry. N’appliquez pas
  d’inspection TLS au plan de contrôle AKS, à Microsoft Container Registry ou à la connexion Entra.
- **Le blocage de ces points de terminaison peut provoquer l’expiration du délai de provisionnement ou de mise à jour de l’extension**, un
  blocage `azd provision` est donc souvent dû à un problème de pare-feu.

---

## 6. Étape 3 : Examiner l’agent et le manifeste

L’exemple est volontairement succinct afin que l’ **hébergement** soit le sujet de la leçon, et non l’agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** est un agent Microsoft Agent Framework classique, servi par
`ResponsesHostServer`, exactement comme dans la leçon 4. Le seul ajout est un outil,
`describe_runtime`, qui indique des informations sur le processus qui répond : (nom d’hôte, version de Python
et présence ou non de variables de service Kubernetes). Les instructions demandent au modèle de rendre compte
uniquement ce que l’outil renvoie, de sorte que l’agent ne *prétend* s’exécuter sur AKS sans preuve.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** construit l’image. Une image d’agent hébergé doit écouter
sur le port **8088** et répondre `/readiness`, comme celle de la leçon 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** c’est là que BYO AKS entre en jeu. Trois éléments comptent :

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

- `agentHosting.clusterResourceId` indique `azd` à quel cluster associer le projet Foundry.
  Sans cela, `azd` ne crée pas cette connexion. (Si vous créez la ressource Foundry dans le
  portail Azure et choisissez **Cluster AKS connecté**, le portail établit la connexion et vous pouvez
  supprimer ce bloc.)
- `docker` avec `remoteBuild: true` déploie un **conteneur**. Il n’y a pas de `codeConfiguration`,
  car le déploiement à partir des sources n’est pas pris en charge sur AKS.
- Le déploiement du modèle est `gpt-5.1`, la norme du cours. L’exemple officiel de Microsoft utilise
  `gpt-oss-120b` et change de bibliothèques clientes pour cela ; cet exemple conserve le même
  `FoundryChatClient` que le reste du cours.

> **Remarque.** Le compte Foundry et le cluster AKS doivent se trouver dans la **même région** et le même
> abonnement. Définissez `AZURE_LOCATION` sur la région du cluster.

---

## 7. Étape 4 : approvisionner et déployer

Exécutez ces commandes depuis `lesson-8-hosted-agents-on-aks`. Elles créent des ressources facturables. Remplacez les
espaces réservés par vos propres valeurs et **ne les validez jamais dans le dépôt**; `azd` stocke les valeurs d’environnement dans un
répertoire ignoré par Git `.azure/` .

**1. Activez la préversion dans le shell qui exécute `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Créez un environnement et associez-le à votre cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Approvisionnez Foundry (compte, projet, modèle et connexion AKS), puis déployez l’agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Continuez lorsque le JSON contient `instance_identity.principal_id`. Il s’agit de l’ **instance de l’agent
identité** de l’étape 2.

**4. Accordez à l’agent l’accès au modèle.** L’extension n’attribue pas ce rôle à votre place. Utilisez
le **principal de l’** instance de l’agent
et attribuez-lui une portée correspondant au compte Foundry hébergeant le déploiement du modèle :

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Vérifiez que l’agent est prêt et échangez avec lui:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

La deuxième réponse doit inclure `ORCHID`, ce qui montre que la session Foundry a conservé la
conversation. `azd ai agent doctor` ne teste pas les appels au modèle ; l’invocation constitue donc le véritable test.
La propagation des attributions de rôle peut prendre quelques minutes ; si le premier appel échoue avec une
erreur d’autorisation, patientez puis réessayez.

---

## 8. Étape 5 : vérifier et exploiter

Utilisez des commandes **en lecture seule** pour voir comment Foundry a déployé votre agent. Foundry gère ces
ressources : consultez-les, mais ne les modifiez pas.

Les trois outils Kubernetes (`az aks get-credentials`, `kubelogin` et `kubectl`) doivent tous utiliser
le **même fichier kubeconfig**. . Cette leçon utilise un fichier dédié afin que les commandes ne puissent pas modifier vos
autres contextes de cluster, et définit `KUBECONFIG` pour que chaque outil le trouve. Une variable d’environnement
n’est valable que pour le shell en cours ; exécutez donc toutes ces commandes dans la même session.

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

Dans la liste des espaces de noms, recherchez `foundry-system` et l’espace de noms de votre projet. Le
`foundry-router` service doit avoir une adresse IP d’équilibreur de charge (et non `<pending>`) et son pod doit être
en `Ready`. Le `.azure/` répertoire est ignoré par Git ; le kubeconfig ne sera donc jamais inclus dans une validation.

Consultez les propres journaux de l’agent dans Foundry, à l’aide de l’ID de session affiché par `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Sur AKS, l’observabilité comporte deux couches. Foundry enregistre les **traces d’invocation côté service** dans la ressource
Application Insights associée à votre projet. **Vous** êtes responsable de l’état des nœuds, de
Kubernetes, du réseau, du registre et du stockage, ainsi que de tout collecteur OpenTelemetry que vous exécutez.

**Dépannage**

| Symptôme | Vérification |
|---|---|
| `azd provision` ou l’installation de l’extension expire | Les règles de sortie pour l’extension AKS et les points de terminaison de Microsoft Container Registry |
| `azd provision` échoue avec une erreur d’autorisation | Vous devez disposer du rôle Owner, ou des rôles Contributor et Role Based Access Control Administrator. Sinon, demandez à un administrateur de [préparer les ressources manuellement](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| L’invocation échoue avec une erreur d’autorisation du modèle | Le rôle est attribué au **principal de l’instance de l’agent** et sa portée correspond au **compte hébergeant le modèle**; Patientez le temps de la propagation |
| Aucun `instance_identity.principal_id` pour l’instant | Le déploiement n’est pas terminé. Patientez, puis relancez `azd ai agent show --output json` et `azd ai agent doctor` |
| Foundry ne parvient pas à joindre le cluster | `foundry-router` possède une adresse IP d’équilibreur de charge, la règle entrante correspond à cette adresse et la région ne figure pas dans la liste des problèmes connus |
| Le paramètre AKS n’est pas reconnu par `azd` | Vous avez défini `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` dans **ce** shell, et votre `microsoft.foundry` extension prend en charge BYO AKS (l’exemple officiel indique que l’offre standard peut ne pas encore inclure une fonctionnalité en préversion) |
| `kubectl` affiche le mauvais cluster ou vous demande de vous connecter | `KUBECONFIG` pointe vers le fichier de la leçon **dans ce shell**. Exécutez `kubectl config current-context`, puis exécutez `kubelogin convert-kubeconfig -l azurecli` à nouveau |

Consultez le
[guide officiel de dépannage](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
pour obtenir des diagnostics plus approfondis.

Pour les contrôles d’évaluation des demandes de tirage, les tests de fumée et la promotion progressive des versions d’agents, consultez
[Leçon 13 : CI/CD pour les agents](../lesson-13-agent-cicd/README.md).

Pour les contrôles d’évaluation des demandes de tirage, les tests de fumée et la promotion progressive des versions d’agents, consultez
[Leçon 13 : CI/CD pour les agents](../lesson-13-agent-cicd/README.md).

---

## 9. Nettoyage

Les nœuds AKS, le registre, le stockage et le déploiement du modèle continuent d’engendrer des frais jusqu’à leur suppression.
Lorsque vous avez terminé, suivez la procédure approuvée de votre organisation, par exemple en supprimant le
groupe de ressources qui contient les ressources Foundry :

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Supprimez séparément le cluster AKS si vous l’avez créé pour cette leçon, puis supprimez le fichier local
kubeconfig afin qu’aucun identifiant de cluster ne subsiste. Ne supprimez pas les ressources dont vous n’êtes pas propriétaire.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Tester les éléments hors ligne

Depuis la racine du dépôt :

```bash
python -m unittest -v tests.test_aks_hosting
```

Les tests vérifient chaque exigence préalable (et vérifient que chacune peut échouer), les noms des propriétés Azure CLI et
ARM REST, l’absence d’ID de ressources dans le rapport, les invariants du manifeste
(connexion à AKS, déploiement d’un conteneur, absence de `codeConfiguration`)et démarrage de l’agent avec réponse
`/readiness` en processus. La CI exécute également `azd ai agent doctor --local-only` sur le manifeste.

---

## Exercices pratiques

1. **Repérer l’erreur.** Enregistrez la sortie de `az aks show` pour un cluster de test et exécutez la vérification préalable.
   Corrigez chaque vérification en échec, ou expliquez pourquoi vous ne pouvez pas modifier un cluster existant.
2. **Choisir un hébergement.** Pour (a) une démonstration lors d’un hackathon, (b) une banque dont la politique exige que tous les calculs s’exécutent dans
   Kubernetes de son propre abonnement, et (c) une équipe sans expertise Kubernetes, choisissez entre
   l’hébergement géré par Foundry et votre propre cluster AKS, et justifiez votre choix.
3. **Lire le manifeste.** Dans `azure.yaml`, trouvez la ligne qui détermine où l’agent s’exécute. Que
   devient le même `azure.yaml` si vous la supprimez ?
4. **Cartographier les identités.** Pour chaque étape (extraction de l’image, instantané de session, appel au modèle, installation de l’extension
   Foundry), indiquez l’identité qui l’effectue.
5. **Convertir un agent de la leçon 4.** Que devez-vous modifier dans le fichier `azure.yaml` de la leçon 4 pour déployer
   son agent sur AKS, et quelles fonctionnalités de la leçon 4 perdriez-vous ?

---

## Ressources

- [Agent hébergé sur votre propre cluster AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Démarrage rapide : déployer un agent hébergé sur AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prérequis et exigences AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architecture et ressources (préversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Disponibilité et limites des fonctionnalités (préversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configurer le réseau et les règles de pare-feu pour BYO-AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Préparer manuellement les ressources pour des agents hébergés sur votre cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Résoudre les problèmes des agents hébergés sur votre propre cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Exemple officiel : foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agents hébergés dans Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentation Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->