# Leçon 8 : Agents hébergés sur votre propre cluster AKS (Aperçu)

Dans [Leçon 4](../lesson-4-agentdeployment/README.md) vous avez déployé un agent hébergé et Microsoft
Foundry l’a exécuté pour vous. Dans [Leçon 5](../lesson-5-hosted-agents-production/README.md) vous
avez appris à le gouverner. Pour de nombreuses équipes, il est judicieux de s’arrêter là.

Certaines organisations ont une exigence supplémentaire : **les charges de travail des agents doivent s’exécuter dans la
limite Kubernetes qu’elles exploitent déjà**, avec leur propre réseau, leurs stratégies, leur surveillance et leur
planification de la capacité. La fonctionnalité de Foundry **agent hébergé sur votre propre cluster AKS** également appelée
**apportez votre propre AKS (BYO AKS)**, est conçue pour répondre à ce besoin. Votre agent s’exécute sur un cluster Azure
Kubernetes Service (AKS) que vous possédez, et **Foundry Agent Service reste l’endroit où
vous le déployez, le versionnez et l’invoquez**.

> **Aperçu.** La fonctionnalité d’agent hébergé sur votre propre cluster AKS est en **préversion publique**. Les
> [Conditions d’utilisation supplémentaires des préversions de Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> s’appliquent, l’ensemble des fonctionnalités peut changer, et l’exemple de Microsoft lui-même est présenté comme *n’étant pas* un modèle
> prêt pour la production. Elle nécessite également un abonnement et une région compatibles avec la
> préversion. Les nœuds AKS, le déploiement du modèle, le registre de conteneurs, le stockage et la télémétrie entraînent tous
> **des frais Azure**.

> **Éléments validés dans ce dépôt.** L’outil de vérification préalable, l’agent d’exemple, le
> manifeste et les tests de cette leçon sont couverts par des vérifications CI hors ligne, sans compte Azure.
> L’image conteneur a été générée localement : `/readiness` a renvoyé HTTP 200 et la vérification d’état Docker
> a réussi. Le workflow hébergé sur GitHub n’a pas encore été exécuté. Les étapes de
> provisionnement, de déploiement et de vérification du cluster suivent Microsoft Learn et l’
> exemple officiel, mais ce cours ne les a **pas exécutées de bout en bout**: elles nécessitent un abonnement compatible avec la
> préversion ainsi que des nœuds AKS facturables. En particulier, le `gpt-5.1` déploiement avec
> `FoundryChatClient` est le choix de ce cours ; l’exemple officiel utilise `gpt-oss-120b`. Consultez l’
> [article sur la disponibilité des fonctionnalités](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> pour connaître l’état actuel avant de planifier en fonction d’une fonctionnalité.

## Objectifs pédagogiques

À la fin de cette leçon, vous serez en mesure de :

- Décider quand héberger un agent sur **votre propre cluster AKS** plutôt que sur l’infrastructure d’hébergement gérée par Foundry.
- Expliquer **qui exploite quoi** (Foundry, vous et Azure) et quelles **identités** sont impliquées.
- Énumérer les **limites de la préversion** qui influent sur votre conception avant sa mise en œuvre.
- **Vérifier qu’un cluster AKS** respecte les exigences documentées à l’aide d’un outil de vérification préalable exécutable.
- Lire un `azure.yaml` qui relie un projet Foundry à un cluster et y déploie un **conteneur**
  d’agent hébergé.
- Déployer, invoquer et surveiller l’agent, et savoir quels éléments vous devez surveiller vous-même.

---

## Prérequis

1. Vous avez terminé [la leçon 4](../lesson-4-agentdeployment/README.md) (et savez ce qu’est un agent hébergé)
   et lu [la leçon 5](../lesson-5-hosted-agents-production/README.md).
2. Un abonnement et une région Azure **compatibles avec la préversion BYO AKS**. Pour permettre à Foundry de créer
   ses identités et affectations de rôles de soutien, votre compte doit disposer du rôle **Owner**, ou
   **Contributor** ainsi que de **Role Based Access Control Administrator**, sur l’abonnement.
   Un administrateur peut les préprovisionner ; consultez
   [la préparation manuelle des ressources](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Un quota pour un déploiement `gpt-5.1` Global Standard et pour le pool de nœuds d’agent AKS.
4. Outils locaux : Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ou version ultérieure**, Python 3.13,
   `kubectl` et Azure `kubelogin`.
5. Les extensions utilisées par la préversion :

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Pour les parties hors ligne de cette leçon (l’outil de vérification préalable et les tests) vous n’avez besoin que des
dépendances du cours depuis la racine du dépôt (`python -m pip install -r requirements.txt`).

---

## 1. Pourquoi héberger des agents sur votre propre cluster AKS ?

Voyez cela comme le choix de **l’emplacement du calcul**. Le code de l’agent, le protocole Responses et
la manière dont vous appelez l’agent restent les mêmes. Seul le propriétaire des machines sous-jacentes change.

| Choisissez… | Quand |
|---|---|
| **Hébergement géré par Foundry** (Leçons 4 et 5) | Vous souhaitez réduire au minimum les tâches opérationnelles. Microsoft gère l’infrastructure d’hébergement. C’est l’option par défaut, qui offre le plus de fonctionnalités. |
| **Votre propre cluster AKS** (cette leçon) | Une stratégie exige que les charges de travail s’exécutent dans votre limite Kubernetes ; vous disposez déjà de pratiques de gouvernance AKS, de réseau, de surveillance et de gestion de la capacité ; ou vous avez besoin d’un réseau, d’identités, d’un stockage et d’un registre gérés par le client pour le calcul des agents. |

La responsabilité est **partagée**:

| Microsoft gère | Vous gérez |
|---|---|
| Foundry Agent Service et ses API | Le cluster AKS, les pools de nœuds, les versions de Kubernetes et les images des nœuds |
| Le déploiement et la mise à jour des composants Foundry installés dans votre cluster | Les réseaux virtuels, le DNS, les routes, les pare-feu et les points de terminaison privés |
| L’orchestration des agents et le routage authentifié des invocations | Les identités managées, les affectations de rôles, le stockage et Azure Container Registry |
| L’état du service Foundry | Le code de l’agent, les images de conteneur, la capacité du cluster et votre propre surveillance |

> **Point essentiel:** BYO AKS vous transfère les **opérations** à votre équipe. Si personne dans votre équipe ne souhaite appliquer des correctifs aux images des nœuds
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

Cinq identités séparent les responsabilités. Savoir les distinguer vous évite des heures de
débogage :

| Identité | Rôle |
|---|---|
| **Vous (l’opérateur)** | Créez la configuration d’hébergement et déployez les agents. Cette identité n’est pas utilisée par l’agent en cours d’exécution. |
| **Identité managée d’hébergement** | Foundry l’utilise pour installer et gérer les composants Foundry dans votre cluster. |
| **Identité managée de charge de travail** | Utilisée par les charges de travail des agents pour accéder au stockage des instantanés de session. |
| **Identité kubelet AKS** | Authentifie le nœud lorsqu’il récupère votre image d’agent depuis Azure Container Registry. Le conteneur de l’agent ne récupère pas lui-même son image. |
| **Identité de l’instance de l’agent** | Identité de l’agent déployé lui-même. Elle doit avoir accès à votre **modèle**. |

Les sessions d’agent sont suspendues et reprises en archivant le répertoire personnel de chaque session dans un
compte de stockage **qui vous appartient**. Microsoft gère son contenu, qui peut être modifié ou supprimé
sans préavis. Considérez-le comme un état de la plateforme, et non comme un emplacement pour vos propres données.

Consultez l’ [article complet sur l’architecture](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
pour en savoir plus sur les flux réseau, le TLS interne et la gestion des certificats.

---

## 3. Vérifiez les limites avant de commencer

De nombreuses fonctionnalités des agents hébergés fonctionnent de la même façon avec les deux options d’hébergement, mais pas toutes. Tenez compte
de ces différences (état de la préversion en décembre 2026 ; vérifiez toujours à nouveau l’
[article sur la disponibilité des fonctionnalités](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Non pris en charge dans la préversion:**

- **Déployer à partir du code source.** La fonctionnalité de la leçon 4 `azure.yaml` utilise `codeConfiguration`. Sur AKS, vous
  devez fournir une **image de conteneur** à la place ; c’est pourquoi cette leçon dispose de son propre
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publication directe dans Microsoft 365 Copilot et Teams.
- Commandes de calcul de session et ports de session exposés.
- Gouvernance Azure Policy pour la sortie réseau, instantanés mémoire au démarrage et catalogue de compétences privé.
- Le **Microsoft Copilot harness**. est un environnement d’exécution pour les agents à invites (consultez
  [la leçon 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  il ne s’applique donc pas ici.

**Disponible, avec des différences:**

- Le nombre de sessions simultanées dépend de la **capacité de votre pool de nœuds**, et non d’une limite fixe de la plateforme.
- La stratégie de sortie réseau est disponible, à l’exception des en-têtes adossés à des secrets.
- Terraform fonctionne comme **Terraform autonome** mais pas via `azd`.
- Les registres tiers (JFrog, Harbor) fonctionnent par l’intermédiaire d’un fournisseur d’informations d’identification Kubernetes que vous
  installez sur les nœuds.

**Problème connu:** dans les régions Japon Ouest, Pologne Centre, Suisse Ouest, Royaume-Uni Ouest et États-Unis Centre Ouest,
le trafic de Foundry vers votre cluster utilise le **réseau** public, même avec un réseau virtuel personnalisé.
virtuel.

---

## 4. Étape 1 : Vérifiez votre cluster

Un cluster presque conforme échoue tardivement et lentement. La préversion exige des paramètres précis ;
vérifiez-les d’abord. Cette leçon comprend [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), un petit outil qui
lit la sortie de `az aks show` et indique chaque exigence documentée comme **RÉUSSIE**, **ÉCHEC**
ou **AVERTISSEMENT**.

| Domaine | Exigence |
|---|---|
| Cluster | AKS **Standard** (et non Automatic), Kubernetes **1.31 ou version ultérieure**, identité managée (et non un principal de service) |
| Réseau | **Azure CNI Overlay** ou **Azure CNI Pod Subnet**, avec une **stratégie réseau** activée (kubenet et Azure CNI Node Subnet ne sont pas conformes) |
| Identité | **Émetteur OIDC** et **Workload Identity** activés |
| Pool d’agents | Un pool **User** dédié sur **Azure Linux** avec **`KataVmIsolation`**, au moins un nœud, une image de nœud `AKSAzureLinux-V3katagen2-202608.14.0` ou version ultérieure, et l’étiquette `agents.ai.azure.com/sandbox-node=true` |
| État | Le cluster **et** le pool d’agents indiquent tous deux `Succeeded` |
| Région | Le cluster se trouve dans la **même région** que le compte Foundry, dans le même abonnement |

Exécutez l’outil sur votre cluster (en lecture seule ; il n’effectue que des appels `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Vous pouvez également l’exécuter sur une sortie enregistrée, sans aucun accès à Azure :

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Voici à quoi ressemble un cluster avec quelques erreurs (il s’agit d’un exemple synthétique):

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

Le code de sortie est `0` lorsqu’aucune vérification n’échoue, `1` lorsqu’une exigence échoue et `2` lorsque le cluster
ne peut pas être lu ; vous pouvez donc l’utiliser dans un pipeline. Il n’affiche jamais les ID d’abonnement ou de ressource.

> **Un résultat positif est nécessaire, mais pas suffisant.** L’outil ne vérifie pas le réseau ni les
> règles de pare-feu, les autorisations, le quota ou l’activation de la préversion.

Vous n’avez pas de cluster compatible ? Le dépôt officiel d’exemples
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
comprend un `provision_aks` script qui en crée un (Azure CNI Overlay, OIDC, Workload Identity
et un pool sandbox Kata). Exécutez-le une première fois sans `-Apply` pour examiner le plan, puis exécutez
la vérification préalable sur le résultat.

---

## 5. Étape 2 : Planifiez le réseau et les autorisations

Foundry doit pouvoir accéder à votre cluster et vos agents doivent accéder à leurs dépendances. Passez en revue les
[règles de réseau et de pare-feu](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**avant** le provisionnement. Voici les points qui comptent le plus souvent :

- **Entrant.** Foundry accède au `foundry-router` service dans le cluster. Avec un réseau
  privé, autorisez TCP 443 depuis le sous-réseau délégué Foundry (d’ `/27` un sous-réseau égal ou supérieur
  délégué à `Microsoft.App/environments`) son équilibreur de charge interne. Si votre compte Foundry
  n’utilise pas l’injection de réseau virtuel privé (et dans les régions concernées par le problème connu ci-dessous,),
  Foundry utilise plutôt un équilibreur de charge **public** : autorisez TCP 443 vers son adresse IP depuis la
  `AzureMachineLearning` étiquette de service (`AzureCloud` dans les régions États-Unis Est 2 et Suède Centre), et ne placez pas
  de proxy ni de pare-feu d’applications Web qui termine le TLS devant lui.
- **Sortant.** Autorisez l’extension AKS, Microsoft Container Registry, Microsoft Entra ID,
  votre registre, le stockage des instantanés de session, la télémétrie et vos points de terminaison Foundry. N’appliquez pas d’
  inspection TLS au plan de contrôle AKS, à Microsoft Container Registry ou à la connexion Entra.
- **Le blocage de ces points de terminaison peut provoquer des délais d’attente du provisionnement ou des mises à jour d’extension ;**, un
  blocage `azd provision` est souvent dû à un problème de pare-feu.

---

## 6. Étape 3 : Examinez l’agent et le manifeste

L’exemple est volontairement minimal afin que **l’hébergement** soit le sujet de la leçon, et non l’agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** est un agent Microsoft Agent Framework classique, servi par
`ResponsesHostServer`, exactement comme dans la leçon 4. Le seul ajout est un outil,
`describe_runtime`, qui fournit des informations sur le processus qui répond : (nom d’hôte, version de Python
et présence ou non de variables de service Kubernetes). Les instructions demandent au modèle de fournir
uniquement ce que renvoie l’outil, donc l’agent ne prétend jamais *prétend* fonctionner sur AKS sans preuve.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** construit l’image. Une image d’agent hébergé doit écouter
sur le port **8088** et répondre `/readiness`, comme celle de la leçon 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** est l’endroit où apparaît BYO AKS. Trois éléments comptent :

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

- `agentHosting.clusterResourceId` indique `azd` à quel cluster connecter le projet Foundry.
  Sans cela, `azd` ne crée pas cette connexion. (Si vous créez la ressource Foundry dans le
  portail Azure et choisissez **Cluster AKS connecté**, le portail établit la connexion et vous
  supprimez ce bloc.)
- `docker` avec `remoteBuild: true` déploie un **conteneur**. Il n’y a pas de `codeConfiguration`,
  car le déploiement à partir du code source n’est pas pris en charge sur AKS.
- Le déploiement du modèle est `gpt-5.1`, la norme du cours. L’exemple officiel de Microsoft utilise
  `gpt-oss-120b` et change de bibliothèques clientes pour cela ; cet exemple conserve le même
  `FoundryChatClient` que le reste du cours.

> **Remarque.** Le compte Foundry et le cluster AKS doivent se trouver dans la **même région** et le même
> abonnement. Définissez `AZURE_LOCATION` sur la région du cluster.

---

## 7. Étape 4 : approvisionner et déployer

Exécutez ces commandes depuis `lesson-8-hosted-agents-on-aks`. Elles créent des ressources facturables. Remplacez les
espaces réservés par vos propres valeurs et **ne les validez jamais dans le dépôt**; `azd` stocke les valeurs d’environnement dans un
dossier ignoré par git `.azure/` .

**1. Activez la fonctionnalité en préversion dans le shell qui exécute `azd provision`:**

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

**4. Accordez à l’agent l’accès au modèle.** L’extension ne vous attribue pas ce rôle. Utilisez
le **instance de l’agent** principal, et non l’identité d’hébergement ou de charge de travail, et définissez la portée sur le
compte Foundry qui héberge le déploiement du modèle :

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Vérifiez l’état de préparation et échangez avec l’agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

La deuxième réponse doit inclure `ORCHID`, ce qui montre que la session Foundry a conservé la
conversation. `azd ai agent doctor` ne teste pas les appels au modèle ; l’invocation constitue donc le véritable test.
La propagation des attributions de rôles peut prendre quelques minutes ; si le premier appel échoue avec une
erreur d’autorisation, attendez puis réessayez.

---

## 8. Étape 5 : vérifier et exploiter

Utilisez des commandes **en lecture seule** pour voir comment Foundry a déployé votre agent. Foundry gère ces
ressources ; consultez-les sans les modifier.

Les trois outils Kubernetes (`az aks get-credentials`, `kubelogin` et `kubectl`) doivent tous utiliser
le **même fichier kubeconfig**. Cette leçon utilise un fichier dédié afin que les commandes ne puissent pas modifier les contextes de vos
autres clusters, et définit `KUBECONFIG` pour que chaque outil le trouve. Une variable d’environnement
ne reste définie que dans le shell en cours ; exécutez donc toutes ces commandes dans la même session.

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
`foundry-router` service doit avoir une adresse IP d’équilibreur de charge (et non `<pending>`) et son pod doit
être à l’état `Ready`. Le dossier `.azure/` est ignoré par git ; le fichier kubeconfig ne sera donc jamais inclus dans un commit.

Consultez les propres journaux de l’agent par l’intermédiaire de Foundry, à l’aide de l’ID de session affiché par `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Sur AKS, l’observabilité comporte deux niveaux. Foundry enregistre les **traces d’invocation côté service** dans la ressource
Application Insights associée à votre projet. **Vous** êtes responsable de l’état des nœuds, de
Kubernetes, du réseau, du registre et du stockage, ainsi que de tout collecteur OpenTelemetry que vous exécutez.

**Dépannage**

| Symptôme | Vérification |
|---|---|
| `azd provision` ou l’installation de l’extension expire | Règles de sortie pour l’extension AKS et les points de terminaison Microsoft Container Registry |
| `azd provision` échoue avec une erreur d’autorisation | Vous devez avoir le rôle Owner ou le rôle Contributor associé à Role Based Access Control Administrator. Sinon, demandez à un administrateur de [préparer les ressources manuellement](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| L’invocation échoue avec une erreur d’autorisation du modèle | Le rôle est attribué au **instance de l’agent** principal et sa portée est définie sur le **compte qui héberge le modèle**; attendez la propagation |
| Aucun `instance_identity.principal_id` pour le moment | Le déploiement n’est pas terminé. Attendez, puis réexécutez `azd ai agent show --output json` et `azd ai agent doctor` |
| Foundry ne parvient pas à joindre le cluster | `foundry-router` dispose d’une adresse IP d’équilibreur de charge, la règle entrante lui correspond et la région ne figure pas dans la liste des problèmes connus |
| Le paramètre AKS n’est pas reconnu par `azd` | Vous avez défini `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` dans **ce** shell, et votre `microsoft.foundry` extension prend en charge BYO AKS (la remarque de l’exemple officiel indique que l’ensemble standard ne comprend peut-être pas encore une fonctionnalité en préversion) |
| `kubectl` affiche le mauvais cluster ou vous demande de vous connecter | `KUBECONFIG` pointe vers le fichier de la leçon **dans ce shell**. Exécutez `kubectl config current-context`, puis exécutez `kubelogin convert-kubeconfig -l azurecli` à nouveau |

Consultez le
[guide de dépannage](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
officiel pour obtenir des diagnostics plus approfondis.

Pour les contrôles d’évaluation des demandes de tirage, les tests de fumée et la promotion progressive des versions d’agent, consultez
[Leçon 13 : CI/CD pour les agents](../lesson-13-agent-cicd/README.md).

Pour les contrôles d’évaluation des demandes de tirage, les tests de fumée et la promotion progressive des versions d’agent, consultez
[Leçon 13 : CI/CD pour les agents](../lesson-13-agent-cicd/README.md).

---

## 9. Nettoyage

Les nœuds AKS, le registre, le stockage et le déploiement du modèle continuent d’occasionner des frais tant que vous ne les supprimez pas
tous. Lorsque vous avez terminé, suivez la procédure approuvée de votre organisation, par exemple en supprimant le
groupe de ressources qui contient les ressources Foundry :

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Supprimez séparément le cluster AKS si vous l’avez créé pour cette leçon, et supprimez le fichier
kubeconfig local afin qu’aucun identifiant de cluster ne soit conservé. Ne supprimez pas les ressources qui ne vous appartiennent pas.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Tester les parties hors ligne

Depuis la racine du dépôt :

```bash
python -m unittest -v tests.test_aks_hosting
```

Les tests vérifient chaque condition préalable (et que chacune peut échouer), les graphies des propriétés de l’interface de ligne de commande Azure et de
l’API REST ARM, le fait que le rapport n’affiche jamais d’identifiants de ressources, les invariants du manifeste
(connecte AKS, déploie un conteneur, sans `codeConfiguration`), et le fait que l’agent démarre et réponde
`/readiness` en processus. L’intégration continue exécute également `azd ai agent doctor --local-only` sur le manifeste.

---

## Exercices pratiques

1. **Repérer l’erreur.** Enregistrez la sortie de `az aks show` pour un cluster de test et exécutez la vérification préalable.
   Corrigez chaque vérification en échec ou expliquez pourquoi vous ne pouvez pas modifier un cluster existant.
2. **Choisir un hôte.** Pour (a) une démonstration lors d’un hackathon, (b) une banque dont la politique exige que toutes les ressources de calcul se trouvent dans
   Kubernetes de son propre abonnement, et (c) une équipe sans expertise Kubernetes, choisissez entre
   l’hébergement géré par Foundry et votre propre cluster AKS, et justifiez votre choix.
3. **Lire le manifeste.** Dans `azure.yaml`, trouvez la ligne qui détermine où l’agent s’exécute. Qu’
   advient-il du même `azure.yaml` si vous le supprimez ?
4. **Cartographier les identités.** Pour chaque étape (extraction de l’image, instantané de session, appel au modèle, installation de l’extension
   Foundry), indiquez l’identité qui l’effectue.
5. **Convertir un agent de la leçon 4.** Que devez-vous modifier dans le `azure.yaml` de la leçon 4 pour déployer
   son agent sur AKS, et quelles fonctionnalités de la leçon 4 perdriez-vous ?

---

## Ressources

- [Agent hébergé sur votre propre cluster AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Démarrage rapide : déployer un agent hébergé sur AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prérequis et exigences AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architecture et ressources (préversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Disponibilité et limites des fonctionnalités (préversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configurer le réseau et les règles de pare-feu pour BYO-AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Préparer manuellement les ressources pour les agents hébergés sur votre cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Résoudre les problèmes des agents hébergés sur votre propre cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Exemple officiel : foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agents hébergés dans Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentation Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->