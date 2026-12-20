# Leçon 5 : Agents hébergés en production — stockage, mémoire et gouvernance

Dans [la leçon 4](../lesson-4-agentdeployment/README.md) vous avez déployé l’agent d’intégration des développeurs
en tant qu’ **agent hébergé Microsoft Foundry** et l’avez doté d’une interface frontale ChatKit. Cette
leçon répondait à la question *"comment déployer un agent?"*. Cette leçon répond aux questions qui suivent
dans une entreprise : **Où sont stockées les données de mon agent ? Qui les contrôle ? Comment satisfaire aux exigences de conformité,
de réseau et de gouvernance?**

L’idée la plus importante de cette leçon est la différence entre un **agent hébergé** et un
**hôte de capacités** — deux concepts faciles à confondre, mais qui répondent à des besoins complètement différents
.

## Objectifs d’apprentissage

À la fin de cette leçon, vous serez en mesure de :

- Expliquer ce qu’un **agent hébergé** vous apporte (une exécution gérée par Microsoft) et ce qu’il ne **fait**.
- Choisir qui prend en charge l’orchestration : un agent basé sur une invite, le mécanisme Microsoft Copilot **(en préversion)** dans
  Foundry, ou votre code d’agent hébergé.
- Expliquer ce qu’est un **hôte de capacités** et précisément dans quels cas vous en avez besoin.
- Choisir entre une configuration d’agent **de base** (avec stockage géré par Microsoft) et une configuration d’agent **standard**
  (avec vos propres ressources Azure).
- Comprendre comment **l’historique des conversations, les chargements de fichiers et les magasins vectoriels** sont conservés, et comment
  les rediriger vers vos propres ressources Azure Cosmos DB, Azure Storage et Azure AI Search.
- Appliquer des contrôles de gouvernance : souveraineté des données, réseau privé et **approbation des outils MCP hébergés**.

---

## Prérequis

1. Avoir terminé [la leçon 4](../lesson-4-agentdeployment/README.md) — vous avez déployé un agent hébergé.
2. Un projet **Microsoft Foundry** et un compte Azure disposant des autorisations nécessaires pour créer des ressources
   (Cosmos DB, Storage, Azure AI Search) et attribuer des rôles dans l’abonnement/ou le groupe de ressources.
3. **Azure CLI** authentifié : `az login` (et `az account set --subscription <id>` si vous avez
   plusieurs abonnements).
4. Si vous suivez la procédure facultative de provisionnement, **Azure CLI avec Bicep** et un quota pour
   le modèle, la référence SKU et la région choisis. Aucune installation de package Python n’est nécessaire pour cette leçon.

> Cette leçon est principalement conceptuelle et porte sur le plan de contrôle. Vous pouvez la lire intégralement sans
> rien provisionner, puis effectuer les exercices pratiques lorsque vous serez prêt à configurer une
> configuration standard.

---

## 1. Agents hébergés : ce que Foundry prend en charge pour vous

Un **agent hébergé** est un agent dont l’ *environnement d’exécution* est entièrement géré par Microsoft
Foundry Agent Service. Lorsque vous déployez un agent hébergé (comme vous l’avez fait dans la leçon 4), Foundry fournit :

- **Calcul** — l’environnement d’exécution qui exécute le code et les outils de votre agent.
- **Dimensionnement du calcul** — Foundry gère l’allocation des environnements isolés ; les `azure.yaml` requêtes
  de la leçon 4 spécifient le processeur et la mémoire de chaque environnement isolé.
- **Identité** — une identité managée pour l’agent, qui lui permet de s’authentifier auprès d’Azure sans secrets.
- **Observabilité** — traçage et télémétrie (consultez la section sur l’observabilité de la leçon 3).
- **Gestion des sessions** — la plateforme gère les sessions hébergées. Les appelants doivent toujours identifier
  la conversation, chaîner les réponses ou envoyer l’historique nécessaire au tour suivant.

> **Point clé:** Vous n’avez **pas** besoin de configurer un hôte de capacités simplement pour *exécuter* un agent
> hébergé. Un agent hébergé fonctionne dès le départ sur une infrastructure gérée par Microsoft.

> **Option d’hébergement (en préversion).** Par défaut, Foundry gère également le calcul. Si votre
> organisation doit exécuter les charges de travail des agents dans son propre périmètre Kubernetes, Foundry peut héberger
> le même agent conteneurisé sur un **cluster AKS que vous possédez**. La gestion du cluster vous incombe alors
> et certaines fonctionnalités diffèrent. Consultez la [leçon 8](../lesson-8-hosted-agents-on-aks/README.md).

### Exploiter un agent hébergé déployé

À partir du **répertoire de déploiement initialisé** de la leçon 4, examinez la version et son
point de terminaison appelable. `show` indique si la version est active ; `endpoint show` indique comment les clients peuvent
y accéder. Aucune des deux commandes n’envoie de requête au modèle.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Utilisez le `agent_session_id` renvoyé par `create` pour le `SESSION_ID` ci-dessous (Bash). Cette session est
un environnement isolé sur machine virtuelle, **pas** une transcription. Normalement, le premier appel en crée un pour vous ;
créez-en un explicitement si vous devez préparer un fichier avant la première requête.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` libère les ressources de calcul en cours d’exécution et conserve les fichiers d’une session ordinaire ; `delete` supprime définitivement
la session et ses fichiers. Aucune de ces commandes ne remplace la suppression d’une conversation Responses.
Foundry effectue la mise à l’échelle **par session**, et non par réplique : les ressources processeur et mémoire allouées à la leçon 4 sont facturées
pour chaque environnement isolé actif, y compris pendant les périodes d’inactivité jusqu’à sa suspension. Vérifiez la [disponibilité régionale des agents hébergés
et les tarifs](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
avant de choisir une région de déploiement. Aucun indicateur de préversion n’est nécessaire pour cet exercice.
Pour appeler automatiquement l’agent selon un calendrier ou un événement, consultez la [leçon 10 : routines](../lesson-10-routines/README.md) (en préversion).
Pour les contrôles d’évaluation des demandes de fusion, les tests rapides, le déploiement par étapes et la promotion, consultez la
[leçon 13 : intégration continue/et livraison continue pour les agents](../lesson-13-agent-cicd/README.md).

---

## 2. Agent hébergé, agent basé sur une invite ou mécanisme Copilot ?

Dans [la leçon 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), vous avez choisi un type d’agent
avant de choisir les détails du déploiement. Un **agent hébergé** concerne *l’endroit où s’exécute votre agent*, mais
le choix du type et de l’environnement d’exécution détermine aussi **qui prend en charge l’orchestration**. L’hébergement par Foundry
ne signifie pas que votre code définit le flux de contrôle.

| Choix dans Foundry | Qui prend en charge l’orchestration ? | Ce que vous gérez | À choisir lorsque |
|---|---|---|---|
| **Agent basé sur une invite** | Foundry coordonne le modèle configuré et les outils pris en charge | Une définition versionnée : modèle, instructions et outils | La configuration couvre la tâche |
| **Agent basé sur une invite avec le mécanisme Microsoft Copilot (en préversion)** | Microsoft gère la boucle, les outils, les compétences, l’espace de travail isolé et la délégation intégrée aux sous-agents | La définition de l’agent basé sur une invite ainsi que les outils et compétences approuvés | Vous avez besoin d’opérations en plusieurs étapes avec des outils, compétences, fichiers ou commandes, sans gérer l’environnement d’exécution |
| **Agent hébergé** | Vous gérez le framework et le flux de contrôle de l’application ; Foundry gère l’hébergement | Code, conteneur, dépendances, intergiciels et comportement de récupération | Vous avez besoin d’un état personnalisé, de branchements, d’approbations humaines, de transferts ou d’une orchestration multi-agents |

Le mécanisme est un **choix d’environnement d’exécution pour un agent basé sur une invite**, et non un autre type d’agent. Les agents basés sur une invite
avec ou sans le mécanisme sont appelés via l’API Responses. Choisissez un agent hébergé si
vous devez modifier le framework, les dépendances ou le modèle de processus plutôt que configurer la
boucle gérée. La résilience des agents hébergés de longue durée est devenue généralement disponible le
**28 octobre 2026**; votre application doit tout de même prévoir des points de contrôle et empêcher les actions en double.
Elle n’est pas activée simplement parce qu’une conversation est conservée.

> **Point clé:** Le mécanisme Microsoft Copilot dans Foundry est en **(préversion)**. Sélectionnez-le uniquement lors de la
> création de l’agent ; il n’est pas possible de basculer un agent existant. L’utilisation de votre propre modèle n’est
> pas prise en charge, et Microsoft déconseille cet environnement d’exécution en préversion pour les charges de travail de production.

Prenez séparément la décision concernant les données. **Les hôtes de capacités** déterminent toujours où sont stockées les données prises en charge par Agent Service,
quel que soit le type d’agent choisi ; ils ne sélectionnent pas le moteur d’orchestration.
L’espace de travail de conversation du mécanisme ne remplace pas un stockage durable des résultats, et un
hôte de capacités n’est pas un commutateur permettant de rediriger les fichiers de tous les environnements isolés ou les données des outils externes.
Examinez les limites de stockage et d’approbation de chaque service connecté.

Copilot Studio propose également le mécanisme Microsoft Copilot en plus de son mécanisme standard.
Sa création en langage naturel, ses **(compétences en préversion)**, , ses hooks, son interpréteur de code natif et sa mémoire
**(en préversion)** ont leurs propres conditions de prise en charge et sont facturés selon l’utilisation, en crédits Copilot.
La mise à niveau de Studio, en **(préversion)** crée un nouvel agent avec mécanisme à partir d’un agent standard au lieu de
modifier l’agent existant sur place.
Ne transposez pas les contraintes de la préversion ni les hypothèses de facturation de Foundry à une autre plateforme.

---

## 3. Agents hébergés et hôtes de capacités

**Les agents hébergés et les hôtes de capacités répondent à des besoins différents.**

**Les agents hébergés** fournissent un environnement d’exécution géré par Microsoft, notamment le calcul, la mise à l’échelle,
l’identité, l’observabilité et la gestion des sessions. Vous n’avez **pas** besoin d’hôtes de capacités simplement pour exécuter
un agent hébergé.

**Les hôtes de capacités** ne sont nécessaires que si vous souhaitez qu’Agent Service utilise des **ressources dont vous êtes propriétaire
au lieu d’un stockage géré par Microsoft. Si le stockage, la recherche vectorielle et la persistance des conversations gérés par Microsoft par défaut vous conviennent,** aucune configuration d’
hôte de capacités **n’est
requise..**

Si votre organisation exige la **souveraineté des données, des contrôles de conformité ou le stockage dans ses propres ressources
Azure Cosmos DB, compte Azure Storage et Azure AI Search**, vous devez alors
configurer des hôtes de capacités pour connecter Agent Service à ces ressources.
Choisissez séparément la configuration réseau : le réseau privé est pris en charge avec les configurations de base et standard,
sous réserve des [exigences réseau](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

En une phrase :

> Un **agent hébergé** concerne *l’endroit où s’exécute votre agent.*. Un **hôte de capacités** concerne *l’endroit où se trouvent les données de votre
> agent.*.

| Élément | Agent hébergé | Hôte de capacités |
|---------|--------------|-----------------|
| Calcul / mise à l’échelle / identité | ✅ Fourni | — |
| Observabilité / traçage | ✅ Fourni | — |
| Gestion des sessions de conversation et de fil | ✅ Fournie | Redirige *vers l’emplacement de stockage* |
| Emplacement de stockage de l’historique des conversations | Géré par Microsoft par défaut | Votre Azure Cosmos DB |
| Emplacement de stockage des fichiers chargés | Géré par Microsoft par défaut | Votre compte Azure Storage |
| Emplacement de stockage des incorporations vectorielles | Géré par Microsoft par défaut | Votre Azure AI Search |
| Nécessaire pour exécuter un agent ? | Uniquement si vous choisissez le type d’agent hébergé | ❌ Non — facultatif |
| Nécessaire pour la souveraineté des données / Votre propre stockage ? | ❌ Insuffisant à lui seul | ✅ Oui |

---

## 4. Configuration d’agent de base ou standard

Foundry désigne les deux configurations de données comme **configuration** de **base** et standard.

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
- Vous souhaitez mettre rapidement en place un agent avec un minimum d’infrastructure.

### Quand opter pour la configuration standard (avec des hôtes de capacités)

- **Souveraineté des données** — les données prises en charge par Agent Service doivent rester dans la région de votre abonnement Azure/.
- **Contrôles de sécurité** — vous devez utiliser vos propres comptes de stockage, bases de données et services de recherche.
- **Conformité** — vous devez respecter des exigences réglementaires ou organisationnelles concernant l’emplacement des données.

Le réseau privé, à lui seul, n’exige pas une configuration standard. Les configurations de base et standard prennent toutes deux en charge
vos propres réseaux virtuels ; la configuration standard place en outre les données d’agent prises en charge dans vos ressources.

> **Recommandation de Microsoft:** utilisez des *comptes Foundry et des* projets distincts/pour les configurations standard et
> de base. Les définitions d’agents, fichiers, conversations et magasins vectoriels existants **ne sont pas
> migrés** lorsque vous changez de stockage. N’effectuez pas vos essais sur le projet de la leçon 4 que vous utilisez déjà.

---

## 5. Fonctionnement des hôtes de capacités

Un **hôte de capacités** est une sous-ressource que vous configurez à **deux niveaux :**: le **compte Foundry**
et le **projet Foundry**. Il indique à Agent Service où stocker et traiter les données des agents :
historique des conversations, fichiers chargés et magasins vectoriels.

Deux règles sont essentielles :

1. **Le compte avant le projet.** Vous ne pouvez pas créer un hôte de capacités au niveau du projet tant qu’un hôte de capacités
   au niveau du compte n’existe pas.
2. **Aucun héritage de configuration.** L’hôte de capacités au niveau du **projet** est celui qu’Agent Service
   consulte réellement pour déterminer les ressources de stockage,/de conversation et/vectorielles à utiliser. Les
   connexions au niveau du compte *ne sont* pas utilisées automatiquement par un projet — l’hôte de capacités du projet doit
   les référencer explicitement.

### Connexions nécessaires à une configuration standard

Les hôtes de capacités référencent des **connexions** (créées dans votre compte ou/projet Foundry) et pointant vers
vos ressources Azure :

| Propriété de l’hôte de capacités | Stockage | Votre ressource Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Définitions d’agents et historique des conversations | Azure Cosmos DB |
| `storageConnections` | Fichiers chargés / stockage Blob | Compte Azure Storage |
| `vectorStoreConnections` | Incorporations vectorielles pour la recherche d’informations/recherche | Azure AI Search |
| `aiServicesConnections` *(facultatif)* | Vos propres déploiements de modèles | Azure OpenAI |

Chaque connexion doit contenir `authType`, `category`, `target` (l’URL du point de terminaison du **service,**, et non l’
ID de ressource), ainsi que `metadata.ResourceId` (l’ID complet de la ressource Azure) renseigné, sans quoi Agent Service
ne peut pas résoudre la ressource à l’exécution.

### Configuration des hôtes de capacités (sur le plan de contrôle)

Pour un nouvel environnement de test, utilisez le [modèle Bicep de configuration standard de Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Il provisionne ou connecte les services de stockage, configure les connexions et les attributions de rôles,
et crée les hôtes de capacités dans l’ordre requis. Examinez les paramètres du modèle **avant de**
le déployer : sélectionnez la version de modèle et la capacité prises en charge `gpt-5.1` dans votre région au lieu d’accepter un modèle par défaut, et examinez les ressources de télémétrie facultatives.
Cela peut entraîner des frais
même si personne n’appelle l’agent. Utilisez la configuration [de réseau privé](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
plutôt que le modèle de réseau public lorsque cela est nécessaire.

Les requêtes suivantes **Azure Resource Manager** illustrent uniquement les deux ressources d’hébergement de capacités
ressources ; elles ne **créent pas** les services sous-jacents, les autorisations ou les connexions. Commencez par
créer l’ **hôte de capacités du compte** et attendez que le provisionnement réussisse :

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Créez ensuite l’hôte de capacités du **projet** qui référence vos connexions :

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
> - **Un hôte de capacités par étendue.** Un deuxième au même niveau d’étendue renvoie `409 Conflict`.
> - **Aucune mise à jour.** Pour modifier la configuration, vous devez **supprimer et recréer** l’hôte de capacités.
> - **La suppression est destructive.** La suppression d’un hôte de capacités retire aux agents l’accès aux fichiers,
>   aux conversations et aux magasins vectoriels auxquels il faisait référence.

### Vérifier le bon fonctionnement

Après la configuration, lancez une conversation de test et vérifiez que :

- les conversations apparaissent dans **votre Azure Cosmos DB**.
- les fichiers téléversés apparaissent dans **votre compte Azure Storage**.
- les données vectorielles apparaissent dans **votre index Azure AI Search**.

---

## 6. Gestion de la mémoire et du contexte

« Gestion des sessions » (une fonctionnalité de Hosted Agent) et « où les fils de conversation sont stockés » (une fonctionnalité de Capability Host
se combinent) pour donner à votre agent une **mémoire**:

- Une **conversation** Foundry contient des éléments de discussion ordonnés. Vous pouvez aussi utiliser l’API Responses pour
  enchaîner les appels via `previous_response_id`, comme dans les tests de validation de la leçon 4. Cela ne revient pas
  à stocker un état de processus arbitraire ni à mémoriser toutes les conversations précédentes.
- Avec la **configuration de base, l’état de la**, conversation/est stocké dans un espace de stockage géré par Microsoft.
- Avec la **configuration standard,**, ce même état est conservé dans **votre Azure Cosmos DB** via
  `threadStorageConnections` — vous disposez ainsi d’un historique des conversations durable, interrogeable et souverain.

Le fil de discussion ChatKit de la leçon 4 **ChatKit** est un enregistrement distinct dans la base de données SQLite du serveur principal. Les
éléments récents sont rejoués lors de la requête suivante. Un Capability Host ne **déplace pas** cette
base de données, les traces, le trafic MCP ni les données des outils externes vers Cosmos DB. Tenez compte séparément de ces copies
lors de la conception des politiques de conservation, d’accès et de suppression.

**Mémoire à long terme (en préversion).** Une conversation mémorise une discussion. Pour mémoriser les informations d’un utilisateur
d’une conversation à l’autre, utilisez un magasin de mémoire Foundry, présenté dans la
[leçon 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Liste de vérification de la gouvernance et de la sécurité

Utilisez cette liste de vérification lorsque vous faites passer un agent hébergé du prototype à la production :

- [ ] **Documenter le type d’agent et le choix du runtime;** ne déployez pas en production des runtimes en préversion tels que le
      Microsoft Copilot harness **(en préversion)** dans Foundry.
- [ ] **Choisir entre la configuration de base et la configuration standard** en vous appuyant sur les questions de la §4 — consignez votre décision.
- [ ] **Souveraineté des données:** si nécessaire, configurez les Capability Hosts afin que l’historique des conversations
      (Cosmos DB)les fichiers (Storage)et les vecteurs (AI Search) restent dans votre abonnement/et votre région.
- [ ] **Réseau privé:** choisissez une configuration de réseau virtuel BYO prise en charge pour la configuration de base ou
      standard, et examinez les dépendances sortantes au lieu de supposer que tout le trafic des outils reste
      à l’intérieur de votre réseau.
- [ ] **RBAC:** accordez le privilège minimal. La création d’hôtes de capacités nécessite le rôle **Contributor** sur le
      compte Foundry ; l’attribution d’accès à vos ressources Azure nécessite le rôle **User Access Administrator**
      ou **Owner**.
- [ ] **Gouvernance des outils MCP hébergés:** examinez chaque serveur MCP que votre agent peut appeler et définissez un
      **mode d’approbation** (voir §8). N’exposez jamais un outil externe non vérifié à un agent en production.
- [ ] **Observabilité:** vérifiez que le traçage/et la télémétrie sont activés (dans la leçon 3) afin de pouvoir auditer les appels d’outils.
- [ ] **Coût:** Les ressources BYO (Cosmos DB, AI Search, Storage) sont facturées à *votre* abonnement —
      dimensionnez-les et surveillez-les. La configuration de base intègre le stockage au service géré.

---

## 8. Outils MCP hébergés et workflows d’approbation

L’agent d’intégration des développeurs de la leçon 4 utilise déjà un **outil MCP hébergé** — le
[serveur MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — ajouté avec :

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Le **Model Context Protocol (MCP)** est une norme ouverte qui permet à un agent de découvrir et d’appeler
des outils externes via une interface uniforme. **Les outils MCP hébergés** permettent à Foundry d’appeler un serveur MCP au nom de
l’agent. Deux leviers de gouvernance sont importants en production :

- **`approval_mode`** — détermine si un utilisateur/doit approuver chaque appel d’outil.
  - `never_require` est pratique pour un serveur fiable en lecture seule, tel que Microsoft Learn.
  - Pour les serveurs capables d’ **écrire** ou d’accéder à des systèmes sensibles, exigez une approbation afin que l’appel soit
    examiné avant son exécution. C’est votre **workflow d’approbation**.
- **Liste d’autorisation des serveurs** — ne connectez que des serveurs MCP que vous avez examinés et auxquels vous faites confiance. Traitez une URL MCP
  comme toute autre dépendance de production.

> **Exercice de conception:** modifiez la politique sur papier pour la régler sur `always_require`. Où afficheriez-vous
> le nom de l’outil et ses arguments, comment authentifieriez-vous la personne chargée de l’examen et comment renverriez-vous son approbation ou son refus
> à l’agent ? L’adaptateur ChatKit en texte seul de la leçon 4 ne **met pas** en œuvre cet aller-retour ;
> la simple modification de l’indicateur ne créera pas d’interface de confirmation.

---

## Éléments validés

Vérifié le 10 décembre 2026 avec `azd` 1.40.2 et `azure.ai.agents` 1.3.1 sur un projet Microsoft Foundry temporaire, à l’aide de l’agent de la leçon 4.
projet Microsoft Foundry temporaire, à l’aide de l’agent de la leçon 4.

- **Exécuté en direct:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` et `delete --force`.
- **Exécuté en direct avec le SDK, et non avec l’interface CLI:** pour créer, répertorier et afficher une session. La latence de connexion sur la
  machine de test a entraîné des échecs intermittents des appels équivalents `azd ai agent sessions create`, `list` et `show` , donc
  les commandes exactes de [Exploiter un agent hébergé déployé](#operate-a-deployed-hosted-agent) n’ont pas été
  vérifiées en direct pour ces trois sous-commandes (bien qu’elles figurent dans l’aide de la CLI).
- **Non exécuté:** une configuration standard avec des Capability Hosts (sections 3 à 5), le stockage que vous fournissez et la
  liste de vérification de la gouvernance. Considérez ces sections comme des conseils de conception et vérifiez chaque commande sur la page Learn correspondante
  avant de l’exécuter dans votre environnement.

---

## Exercices pratiques

1. **Classer un scénario.** Pour chacun des cas suivants, choisissez une configuration *de base* ou *standard* et justifiez votre choix :
   (a) une démonstration lors d’un hackathon, (b) un assistant d’intégration dans le secteur de la santé qui traite des informations personnelles identifiables, (c) un bot interne de
   FAQ, (d) un agent bancaire qui doit conserver toutes les données dans la région.
2. **Cartographier le stockage.** Pour l’agent de la leçon 4, indiquez quelle propriété de l’hôte de capacités stockerait
   son (a) historique de discussion, (b) fichiers d’employés téléversés, (c) incorporations vectorielles.
3. **Concevoir un workflow d’approbation.** Ajoutez à l’agent un outil MCP hypothétique « créer un ticket Jira ».
   Que `approval_mode` utiliseriez-vous et pourquoi ?
4. **Compromis sur les coûts.** Rédigez deux ou trois phrases sur les conséquences financières du passage d’une configuration de base
   à une configuration standard pour un agent très sollicité.
5. **Classer un scénario : agent d’invite, agent d’invite + Copilot harness ou agent hébergé.**
   Choisissez pour (a) une FAQ utilisant les outils de recherche pris en charge, (b) une expérimentation exclusivement en préversion qui recherche des
   fichiers à l’aide de compétences et de commandes shell, et (c) un workflow de production d’intégration avec un intergiciel personnalisé, des approbations et des transferts à des spécialistes. Expliquez qui est responsable de l’orchestration et pourquoi le
   Microsoft Copilot harness
   en préversion **(dans Foundry n’est pas une option de production.)** Ressources

---

## Modèle Bicep et prérequis pour la configuration standard

- [Hôtes de capacités — Microsoft Foundry](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Configuration standard de l’agent](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [préparation intégrée à l’entreprise (Utiliser vos propres ressources)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Configurer votre environnement d’agent](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [de base ou standard (Configurer un réseau privé pour Foundry Agent Service)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Ajouter une connexion à votre projet](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Serveur MCP Microsoft Learn](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Model Context Protocol](https://learn.microsoft.com/training/support/mcp)
- [Présentation de Foundry Agent Service](https://modelcontextprotocol.io/)
- [Agents d’invite dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Utiliser Microsoft Copilot harness avec des agents d’invite](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [en préversion (Annonce de Microsoft Copilot harness et résilience des agents hébergés)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Agents utilisant Microsoft Copilot harness dans Copilot Studio](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Intégration de Microsoft Agent Framework avec Foundry Agent Service](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Résilience des agents hébergés de longue durée](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Options réseau pour Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Agent hébergé sur votre propre cluster AKS](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [en préversion (— voir)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) leçon 8 [Harnais dans Copilot Studio](../lesson-8-hosted-agents-on-aks/README.md)
- [Passer à Microsoft Copilot harness dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [en préversion (Nettoyage)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Si vous avez provisionné un environnement de laboratoire dédié, vérifiez ses ressources et supprimez le groupe de ressources du laboratoire:** lorsque vous avez terminé. La suppression de l’agent seul n’interrompt pas la facturation des ressources BYO de
recherche, de base de données, de stockage ou de surveillance. Ne supprimez pas les ressources partagées.
Précédent

**Leçon 4 — Déploiement d’agents:** [Suivant](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Leçon 6 — Boîte à outils Microsoft:** [Boîte à outils Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->