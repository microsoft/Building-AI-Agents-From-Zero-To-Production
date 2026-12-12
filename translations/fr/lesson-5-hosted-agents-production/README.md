# Leçon 5 : Agents hébergés en production — stockage, mémoire et gouvernance

Dans [la leçon 4](../lesson-4-agentdeployment/README.md) vous avez déployé l’agent d’intégration des développeurs
en tant qu’ **agent hébergé Microsoft Foundry** et vous l’avez doté d’une interface frontale ChatKit. Cette
leçon répondait à la question *"comment mettre un agent en production?"*. Cette leçon répond aux questions qui suivent
en entreprise : **Où les données de mon agent sont-elles stockées ? Qui les contrôle ? Comment répondre aux exigences de conformité,
de réseau et de gouvernance?**

L’idée la plus importante de cette leçon est la différence entre un **agent hébergé** et un
**hôte de capacités** — deux concepts faciles à confondre, mais qui répondent à des besoins complètement différents
.

## Objectifs d’apprentissage

À la fin de cette leçon, vous pourrez :

- Expliquer ce qu’un **agent hébergé** vous apporte (une exécution gérée par Microsoft) et ce qu’il ne **vous**.
- Choisir qui gère l’orchestration : un agent à invites, le mécanisme Microsoft Copilot **(en préversion)** dans
  Foundry, ou votre code d’agent hébergé.
- Expliquer ce qu’est un **hôte de capacités** et préciser quand vous en avez besoin.
- Choisir entre **une configuration d’agent de base** (avec stockage géré par Microsoft) et **une configuration d’agent standard**
  (avec vos propres ressources Azure).
- Comprendre comment **l’historique des conversations, les chargements de fichiers et les banques vectorielles** sont conservés, et comment
  les rediriger vers votre propre Azure Cosmos DB, Azure Storage et Azure AI Search.
- Appliquer les contrôles de gouvernance : souveraineté des données, réseau privé et **approbation des outils MCP hébergés**.

---

## Prérequis

1. Avoir terminé [la leçon 4](../lesson-4-agentdeployment/README.md) — vous avez déployé un agent hébergé.
2. Un projet **Microsoft Foundry** et un compte Azure disposant des autorisations nécessaires pour créer des ressources
   (Cosmos DB, Storage, Azure AI Search) et attribuer des rôles dans l’abonnement/et le groupe de ressources.
3. **Azure CLI** authentifié : `az login` (et `az account set --subscription <id>` si vous avez
   plusieurs abonnements).
4. Si vous suivez la procédure de provisionnement facultative, **Azure CLI avec Bicep** et un quota pour
   le modèle, la référence SKU et la région choisis. Aucun package Python n’est à installer pour cette leçon.

> Cette leçon est principalement conceptuelle et porte sur le plan de contrôle. Vous pouvez la lire dans son intégralité sans
> rien provisionner, puis effectuer les exercices pratiques lorsque vous serez prêt à configurer une
> configuration standard.

---

## 1. Agents hébergés : ce que Foundry gère pour vous

Un **agent hébergé** est un agent dont l’ *environnement d’exécution* est entièrement géré par Microsoft
Foundry Agent Service. Lorsque vous déployez un agent hébergé (comme vous l’avez fait dans la leçon 4), Foundry fournit :

- **Calcul** — l’environnement d’exécution qui exécute le code et les outils de votre agent.
- **Dimensionnement du calcul** — Foundry gère l’allocation des environnements isolés ; les `azure.yaml` requêtes
  de la leçon 4 définissent le processeur et la mémoire de chaque environnement isolé.
- **Identité** — une identité managée pour l’agent, afin qu’il s’authentifie auprès d’Azure sans secrets.
- **Observabilité** — traçage et télémétrie (voir la section sur l’observabilité de la leçon 3).
- **Gestion des sessions** — la plateforme gère les sessions hébergées. Les appelants doivent néanmoins identifier
  la conversation, chaîner les réponses ou envoyer l’historique nécessaire au tour suivant.

> **Point clé:** Vous n’avez **pas** besoin de configurer un hôte de capacités simplement pour *exécuter* un agent
> hébergé. Un agent hébergé fonctionne immédiatement sur l’infrastructure gérée par Microsoft.

> **Option d’hébergement (préversion).** Par défaut, Foundry gère également le calcul. Si votre
> organisation doit exécuter les charges de travail d’agent dans son propre périmètre Kubernetes, Foundry peut héberger
> le même agent conteneurisé sur un **cluster AKS dont vous êtes propriétaire**. La gestion du cluster vous incombe alors
> et certaines fonctionnalités diffèrent. Voir [la leçon 8](../lesson-8-hosted-agents-on-aks/README.md).

### Exploiter un agent hébergé déployé

Depuis le **répertoire de déploiement initialisé** dans la leçon 4, inspectez la version et son point de terminaison
. `show` indique si la version est active ; `endpoint show` indique comment les clients peuvent
y accéder. Aucune de ces commandes n’envoie de requête au modèle.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Utilisez la valeur `agent_session_id` renvoyée par `create` pour `SESSION_ID` ci-dessous (Bash). Cette session est
un environnement isolé dans une machine virtuelle, **pas** une transcription. Normalement, la première invocation en crée une ;
créez-en une explicitement si vous devez y placer un fichier avant la première requête.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` libère les ressources de calcul en cours d’exécution et conserve les fichiers d’une session ordinaire ; `delete` supprime définitivement
la session et ses fichiers. Aucune de ces opérations ne remplace la suppression d’une conversation Responses.
Foundry effectue la mise à l’échelle **par session**, et non par réplique : l’allocation de processeur et de mémoire vive de la leçon 4 est facturée
pour chaque environnement isolé actif, y compris pendant les périodes d’inactivité jusqu’à sa suspension. Vérifiez [la disponibilité régionale des agents hébergés
et les tarifs](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
avant de choisir une région de déploiement. Aucun indicateur de préversion n’est nécessaire pour cet exercice.
Pour invoquer automatiquement l’agent à intervalles réguliers ou lors d’un événement, voir [la leçon 10 : routines](../lesson-10-routines/README.md) (en préversion).
Pour les contrôles d’évaluation des demandes de fusion, les tests de validation, le déploiement par étapes et la promotion, voir
[la leçon 13 : CI/et CD pour les agents](../lesson-13-agent-cicd/README.md).

---

## 2. Agent hébergé, agent à invites ou mécanisme Copilot ?

Dans [la leçon 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), vous avez choisi un type d’agent
avant de choisir les détails du déploiement. Un **agent hébergé** concerne *l’endroit où votre agent s’exécute*, mais
le choix du type et de l’environnement d’exécution détermine également **qui gère l’orchestration**. Hébergement Foundry
votre code ne signifie pas que Foundry définit son flux de contrôle.

| Choix dans Foundry | Qui gère l’orchestration ? | Ce que vous gérez | À choisir lorsque |
|---|---|---|---|
| **Agent à invites** | Foundry coordonne le modèle configuré et les outils pris en charge | Une définition versionnée : modèle, instructions et outils | La configuration suffit pour la tâche |
| **Agent à invites avec mécanisme Microsoft Copilot (en préversion)** | Microsoft gère la boucle, les outils, les compétences, l’espace de travail isolé et la délégation intégrée aux sous-agents | La définition de l’agent à invites ainsi que les outils et compétences examinés | Vous avez besoin d’opérations en plusieurs étapes faisant appel à des outils, compétences, fichiers ou commandes, sans gérer l’environnement d’exécution |
| **Agent hébergé** | Vous gérez le framework et le flux de contrôle de l’application ; Foundry gère l’hébergement | Code, conteneur, dépendances, intergiciel et comportement de récupération | Vous avez besoin d’un état personnalisé, de branchements, d’approbations humaines, de transferts ou d’une orchestration multi-agent |

Le mécanisme est un **choix d’environnement d’exécution pour un agent à invites**, et non un autre type d’agent. Les agents à invites,
avec ou sans mécanisme, sont invoqués par l’intermédiaire de l’API Responses. Choisissez un agent hébergé si
vous devez modifier le framework, les dépendances ou le modèle de processus plutôt que configurer la
boucle gérée. La résilience de longue durée des agents hébergés est devenue généralement disponible le
**28 octobre 2026**; votre application doit toujours gérer les points de contrôle et empêcher les actions en double.
La simple conservation d’une conversation ne l’active pas.

> **Point clé:** Le mécanisme Microsoft Copilot dans Foundry est en **(préversion)**. Sélectionnez-le uniquement lors de la
> création de l’agent ; le changement d’un agent existant n’est pas pris en charge. L’utilisation de votre propre modèle n’est pas
> prise en charge, et Microsoft déconseille cette préversion d’environnement d’exécution pour les charges de travail de production.

Prenez séparément la décision concernant les données. **Les hôtes de capacités** déterminent toujours où résident les données prises en charge par Agent Service,
quel que soit le type d’agent choisi ; ils ne sélectionnent pas le moteur d’orchestration.
L’espace de travail de conversation du mécanisme ne remplace pas le stockage durable des résultats, et un
hôte de capacités ne permet pas de rediriger les fichiers de tous les environnements isolés ni les données des outils externes.
Vérifiez le stockage et les règles d’approbation de chaque service connecté.

Copilot Studio propose également le mécanisme Microsoft Copilot, en complément de son mécanisme standard.
Sa création en langage naturel, ses **(compétences en préversion)**, , ses hooks, son interpréteur de code natif et sa mémoire
**(en préversion)** ont leurs propres conditions de prise en charge et sont facturés en crédits Copilot selon l’utilisation.
La mise à niveau de Studio en **(préversion)** crée un nouvel agent avec mécanisme à partir d’un agent standard, au lieu de
modifier l’agent existant sur place.
Ne transposez pas les contraintes de préversion ni les modalités de facturation de Foundry à une autre plateforme.

---

## 3. Agents hébergés et hôtes de capacités

**Les agents hébergés et les hôtes de capacités répondent à des besoins différents.**

**Les agents hébergés** fournissent l’environnement d’exécution géré par Microsoft, notamment le calcul, la mise à l’échelle,
l’identité, l’observabilité et la gestion des sessions. Vous n’avez **pas** besoin d’hôtes de capacités simplement pour exécuter
un agent hébergé.

**Les hôtes de capacités** ne sont nécessaires que si vous souhaitez qu’Agent Service utilise des ressources **dont vous êtes propriétaire
à la place du stockage géré par Microsoft. Si le stockage, la recherche vectorielle et la persistance des conversations gérés par Microsoft vous conviennent par défaut,** le stockage, la recherche vectorielle et la persistance des conversations gérés par Microsoft
aucune configuration d’ **hôte de capacités
n’est nécessaire.**

Si votre organisation exige la **souveraineté des données, des contrôles de conformité ou le stockage dans vos propres ressources
Azure Cosmos DB, compte Azure Storage et Azure AI Search**, vous devez alors
configurer des hôtes de capacités pour connecter Agent Service à ces ressources.
Choisissez séparément la mise en réseau : le réseau privé est pris en charge avec les configurations de base et standard,
sous réserve des [exigences réseau](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

En une phrase :

> Un **agent hébergé** concerne *l’endroit où votre agent s’exécute*. . Un **hôte de capacités** concerne *l’endroit où résident les données de votre
> agent.*.

| Aspect | Agent hébergé | Hôte de capacités |
|---------|--------------|-----------------|
| Calcul / mise à l’échelle / identité | ✅ Fourni | — |
| Observabilité / traçage | ✅ Fournie | — |
| Gestion des sessions de conversation et de fil | ✅ Fournie | Redirige *vers l’emplacement de stockage* |
| Emplacement de stockage de l’historique des conversations | Géré par Microsoft par défaut | Votre Azure Cosmos DB |
| Emplacement de stockage des fichiers chargés | Géré par Microsoft par défaut | Votre compte Azure Storage |
| Emplacement de stockage des incorporations vectorielles | Géré par Microsoft par défaut | Votre Azure AI Search |
| Nécessaire pour exécuter un agent ? | Uniquement si vous choisissez le type d’agent hébergé | ❌ Non — facultatif |
| Nécessaire pour la souveraineté des données / Utiliser votre propre stockage ? | ❌ Insuffisant à lui seul | ✅ Oui |

---

## 4. Configuration d’agent de base ou standard

Foundry décrit les deux configurations de données comme étant les configurations d’agent **de base** et **standard** .

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Quand conserver la configuration de base (sans hôte de capacités)

- Développement, prototypage et tests.
- Outils internes pour lesquels le stockage géré par Microsoft respecte votre politique de traitement des données.
- Vous souhaitez accéder le plus rapidement possible à un agent fonctionnel, avec un minimum d’infrastructure.

### Quand opter pour la configuration standard (Hôtes de capacités)

- **Souveraineté des données** — les données prises en charge par Agent Service doivent rester dans votre abonnement Azure et votre/région.
- **Contrôle de sécurité** — vous devez utiliser vos propres comptes de stockage, bases de données et services de recherche.
- **Conformité** — vous devez respecter des exigences réglementaires ou organisationnelles concernant l’emplacement des données.

Le réseau privé, à lui seul, n’impose pas une configuration standard. Les configurations de base et standard prennent toutes deux en charge
vos propres réseaux virtuels ; la configuration standard place également les données d’agent prises en charge dans vos ressources.

> **Recommandation de Microsoft:** utilisez des *comptes Foundry* et des projets distincts/pour les configurations standard et
> de base. Les définitions d’agent, fichiers, conversations et banques vectorielles existants **ne sont
> pas migrés** lorsque vous changez de stockage. N’expérimentez pas sur le projet de la leçon 4 que vous utilisez.

---

## 5. Fonctionnement des hôtes de capacités

Un **hôte de capacités** est une sous-ressource que vous configurez à **deux niveaux**: le **compte Foundry**
et le **projet Foundry**. . Il indique à Agent Service où stocker et traiter les données de l’agent :
historique des conversations, chargements de fichiers et banques vectorielles.

Deux règles sont particulièrement importantes :

1. **Le compte avant le projet.** Vous ne pouvez pas créer d’hôte de capacités au niveau du projet si un
   hôte de capacités au niveau du compte n’existe pas déjà.
2. **La configuration n’est pas héritée.** C’est l’hôte de capacités du **projet** qu’Agent Service
   consulte réellement pour déterminer quelles ressources de stockage,/de conversation/et vectorielles utiliser. Les
   connexions au niveau du compte *ne sont pas* automatiquement utilisées par un projet — l’hôte de capacités du projet doit
   y faire explicitement référence.

### Connexions nécessaires à une configuration standard

Les hôtes de capacités référencent des **connexions** (créées dans le compte ou le/projet Foundry) et pointant vers
vos ressources Azure :

| Propriété de l’hôte de capacités | Stockage | Votre ressource Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Définitions d’agent et historique des conversations | Azure Cosmos DB |
| `storageConnections` | Chargements de fichiers / stockage d’objets blob | Compte Azure Storage |
| `vectorStoreConnections` | Incorporations vectorielles pour la recherche d’informations/recherche | Azure AI Search |
| `aiServicesConnections` *(facultatif)* | Vos propres déploiements de modèles | Azure OpenAI |

Chaque connexion doit comporter l’ `authType`, `category`, `target` (URL de point de terminaison du service **du service**, et non l’
ID de ressource), ainsi que l’ `metadata.ResourceId` (ID complet de la ressource Azure) renseigné, sinon Agent Service
ne peut pas résoudre la ressource à l’exécution.

### Configuration des hôtes de capacités (dans le plan de contrôle)

Pour un nouvel environnement de test, utilisez le modèle Bicep de [configuration standard de Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
. Il provisionne ou connecte les services de stockage, configure les connexions et les attributions de rôles,
et crée les hôtes de capacités dans l’ordre requis. Examinez les paramètres du modèle **avant le**
déploiement : sélectionnez la `gpt-5.1` version du modèle et la capacité prises en charge dans votre région au lieu
d’accepter un modèle par défaut, et examinez les ressources de télémétrie facultatives. Cela peut entraîner des frais
même si personne n’invoque l’agent. Utilisez la [configuration de réseau privé](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
plutôt que le modèle de réseau public lorsque cela est nécessaire.

Les requêtes **Azure Resource Manager** suivantes illustrent uniquement les deux ressources de type capability host ;
elles ne **créent pas** les services sous-jacents, les autorisations ou les connexions. Commencez par
créer le capability host du **compte** et attendez la fin de son approvisionnement :

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Créez ensuite le capability host du **projet** qui référence vos connexions :

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Contraintes à retenir:**
> - **Un seul capability host par périmètre.** La création d'un second au même périmètre renvoie `409 Conflict`.
> - **Aucune mise à jour.** Pour modifier la configuration, vous devez **supprimer et recréer** le capability host.
> - **La suppression est destructive.** La suppression d'un capability host prive les agents de l'accès aux fichiers,
>   conversations et magasins vectoriels auxquels il donnait accès.

### Vérifier le fonctionnement

Après la configuration, lancez une conversation de test et vérifiez que :

- Les conversations apparaissent dans **votre Azure Cosmos DB**.
- Les fichiers chargés apparaissent dans **votre compte Azure Storage**.
- Les données vectorielles apparaissent dans **votre index Azure AI Search**.

---

## 6. Gestion de la mémoire et du contexte

La « gestion des sessions » (une fonctionnalité de Hosted Agent) et « l'emplacement de stockage des fils de discussion » (une question relevant de Capability Host
sont deux aspects qui) se combinent pour donner à votre agent une **mémoire**:

- Une **conversation** Foundry contient des éléments de conversation ordonnés. L'API Responses peut aussi
  enchaîner les appels via `previous_response_id`, comme dans les tests de vérification de la leçon 4. Ce n'est pas la
  même chose que de stocker l'état arbitraire d'un processus ou de mémoriser toutes les conversations passées.
- Avec la **configuration de base**, l'état des fils/conversations est stocké dans un espace géré par Microsoft.
- Avec la **configuration standard**, ce même état est conservé dans **votre Azure Cosmos DB** via
  `threadStorageConnections` — ce qui vous donne un historique des conversations durable, interrogeable et souverain.

Le **fil ChatKit** de la leçon 4 est un enregistrement distinct dans la base de données SQLite du backend. Ses
éléments récents sont rejoués lors de la requête suivante. Un Capability Host ne **déplace pas** cette
base de données, les traces, le trafic MCP ou les données des outils externes vers Cosmos DB. Tenez compte de ces copies
séparément lors de la conception des politiques de conservation, d'accès et de suppression.

**Mémoire à long terme (préversion).** Une conversation conserve le souvenir d'un seul échange. Pour mémoriser des informations sur un utilisateur
entre plusieurs conversations distinctes, utilisez un magasin de mémoire Foundry, présenté dans
[la leçon 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Liste de contrôle de gouvernance et de sécurité

Utilisez cette liste lors du passage d'un agent hébergé du prototype à la production :

- [ ] **Documentez le type d'agent et le choix de l'environnement d'exécution;** ne mettez pas en production les environnements d'exécution en préversion tels que le
      harness Microsoft Copilot **(préversion)** dans Foundry.
- [ ] **Choisissez entre la configuration de base et la configuration standard** à l'aide des questions du §4 et documentez votre décision.
- [ ] **Souveraineté des données:** si nécessaire, configurez les Capability Hosts pour que l'historique des conversations
      (Cosmos DB), les fichiers (Storage)et les vecteurs (AI Search) restent dans votre abonnement/région.
- [ ] **Réseau privé:** choisissez une configuration de réseau virtuel BYO prise en charge pour la configuration de base ou
      standard, et examinez les dépendances sortantes plutôt que de supposer que tout le trafic des outils reste
      dans votre réseau.
- [ ] **RBAC:** accordez le minimum de privilèges. La création de capability hosts nécessite le rôle **Contributor** sur le
      compte Foundry ; l'attribution d'accès à vos ressources Azure nécessite le rôle **User Access Administrator**
      ou **Owner**.
- [ ] **Gouvernance des outils MCP hébergés:** examinez chaque serveur MCP que votre agent peut appeler et définissez un
      **mode d'approbation** (voir §8). N'exposez jamais un agent de production à un outil externe non examiné.
- [ ] **Observabilité:** vérifiez que le traçage/la télémétrie est activé (leçon 3) afin de pouvoir auditer les appels aux outils.
- [ ] **Coût:** les ressources BYO (Cosmos DB, AI Search, Storage) sont facturées à *votre* abonnement ;
      dimensionnez-les et surveillez-les. La configuration de base intègre le stockage au service géré.

---

## 8. Outils MCP hébergés et workflows d'approbation

Le Developer Onboarding Agent de la leçon 4 utilise déjà un **outil MCP hébergé** — le
[serveur MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — ajouté avec :

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Le **Model Context Protocol (MCP)** est une norme ouverte qui permet à un agent de découvrir et d'appeler
des outils externes via une interface uniforme. Les **outils MCP hébergés** permettent à Foundry d'appeler un serveur MCP pour le
compte de l'agent. Deux leviers de gouvernance sont importants en production :

- **`approval_mode`** — détermine si une personne/l'appelant doit approuver chaque invocation d'outil.
  - `never_require` est pratique pour un serveur fiable en lecture seule comme Microsoft Learn.
  - Pour les serveurs qui peuvent **écrire** ou accéder à des systèmes sensibles, exigez une approbation afin que l'appel soit
    examiné avant son exécution. C'est votre **workflow d'approbation**.
- **Liste d'autorisation des serveurs** — ne connectez que les serveurs MCP que vous avez examinés et auxquels vous faites confiance. Considérez une
  URL MCP comme toute autre dépendance de production.

> **Exercice de conception:** modifiez la politique sur papier pour utiliser `always_require`. Où afficheriez-vous
> le nom et les arguments de l'outil, comment authentifieriez-vous la personne chargée de l'examen et transmettriez-vous son approbation ou son refus
> à l'agent ? L'adaptateur ChatKit textuel de la leçon 4 **n'implémente pas** cet aller-retour ;
> la modification du seul indicateur ne créera pas d'interface de confirmation.

---

## Ce qui a été validé

Vérifié le 10 décembre 2026 avec `azd` 1.40.2 et `azure.ai.agents` 1.3.1 sur un projet
Microsoft Foundry temporaire, à l'aide de l'agent de la leçon 4.

- **Exécuté en conditions réelles:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` et `delete --force`.
- **Exécuté en conditions réelles via le SDK, et non la CLI:** création, énumération et affichage d'une session. La latence de connexion sur la
  machine de test a provoqué des échecs intermittents des appels équivalents `azd ai agent sessions create`, `list` et `show` de sorte que
  les commandes exactes de [Exploiter un agent hébergé déployé](#operate-a-deployed-hosted-agent) n'ont pas été
  vérifiées en conditions réelles pour ces trois sous-commandes (elles figurent bien dans l'aide de la CLI).
- **Non exécuté:** une configuration standard avec des Capability Hosts (sections 3 à 5), l'utilisation de votre propre stockage et la
  liste de contrôle de gouvernance. Considérez ces sections comme des conseils de conception et vérifiez chaque commande dans la page
  Learn liée avant de l'exécuter dans votre environnement.

---

## Exercices pratiques

1. **Classer un scénario.** Pour chacun des cas suivants, choisissez la configuration *de base* ou *standard* et justifiez votre choix :
   (a) une démonstration de hackathon, (b) un assistant d'intégration dans le secteur de la santé traitant des données personnelles, (c) un bot
   de FAQ interne, (d) un agent bancaire qui doit conserver toutes les données dans la région.
2. **Cartographier le stockage.** Pour l'agent de la leçon 4, indiquez quelle propriété du capability host stockerait
   son (a) historique des conversations, (b) ses fichiers d'employés chargés, (c) ses représentations vectorielles.
3. **Concevoir un workflow d'approbation.** Ajoutez à l'agent un outil MCP hypothétique « créer un ticket Jira ».
   Quelle valeur pour `approval_mode` utiliseriez-vous et pourquoi ?
4. **Compromis de coût.** Rédigez deux ou trois phrases sur les conséquences financières du passage de la configuration de base
   à la configuration standard pour un agent à fort trafic.
5. **Classer un scénario : agent de prompt, agent de prompt avec harness Copilot ou agent hébergé.**
   Choisissez pour (a) une FAQ utilisant des outils de recherche pris en charge, (b) une expérimentation en préversion qui recherche des informations dans des
   fichiers à l'aide de compétences et de commandes shell, et (c) un workflow d'intégration en production avec un
   middleware personnalisé, des approbations et des transferts vers des spécialistes. Expliquez qui est responsable de l'orchestration et pourquoi le
   harness Microsoft Copilot **(préversion)** dans Foundry n'est pas un choix adapté à la production.

---

## Ressources

- [Modèle Bicep et prérequis pour la configuration standard](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuration standard des agents (fonctionnalités d'entreprise intégrées)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Utiliser vos propres ressources](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurer votre environnement d'agent (configuration de base ou standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurer le réseau privé pour Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Ajouter une connexion à votre projet](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Serveur MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Vue d'ensemble de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents de prompt dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harness Microsoft Copilot avec des agents de prompt (préversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harness Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents alimentés par le harness Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework à Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Résilience des agents hébergés de longue durée](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Options réseau pour Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agent hébergé sur votre propre cluster AKS (préversion)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — voir [la leçon 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Passer au harness Microsoft Copilot dans Copilot Studio (préversion)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Nettoyage:** Si vous avez approvisionné un laboratoire dédié, examinez ses ressources et supprimez son
groupe de ressources lorsque vous avez terminé. La suppression du seul agent n'arrête pas la facturation des ressources BYO
de recherche, de base de données, de stockage ou de surveillance. Ne supprimez pas les ressources partagées.

**Précédent:** [Leçon 4 — Déploiement d'un agent](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Suivant:** [Leçon 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->