# Leçon 5 : Agents hébergés en production — stockage, mémoire et gouvernance

Dans [la leçon 4](../lesson-4-agentdeployment/README.md) vous avez déployé l’agent Developer Onboarding
en tant qu’ **agent hébergé Microsoft Foundry** et placé une interface ChatKit devant lui. Cette
leçon répondait à la question *"comment déployer un agent?"*. Cette leçon répond aux questions qui suivent
en entreprise : **Où les données de mon agent sont-elles stockées ? Qui les contrôle ? Comment répondre aux exigences de conformité,
de réseau et de gouvernance?**

L’idée la plus importante de cette leçon est la différence entre un **agent hébergé** et un
**hôte de capacités** — deux concepts faciles à confondre, mais qui répondent à des besoins complètement différents
.

## Objectifs pédagogiques

À la fin de cette leçon, vous serez capable de :

- Expliquer ce qu’un **agent hébergé** vous apporte (une exécution gérée par Microsoft) et ce qu’il ne **fait**.
- Expliquer ce qu’est un **hôte de capacités** et préciser exactement quand vous en avez besoin.
- Choisir entre une **configuration d’agent de base** (avec stockage géré par Microsoft) et une **configuration d’agent standard**
  (avec vos propres ressources Azure).
- Comprendre comment **l’historique des conversations, les téléversements de fichiers et les magasins vectoriels** sont conservés, et comment
  les rediriger vers votre propre Azure Cosmos DB, Azure Storage et Azure AI Search.
- Appliquer des contrôles de gouvernance : souveraineté des données, réseau privé et **approbation des outils MCP hébergés**.

---

## Prérequis

1. Avoir terminé [la leçon 4](../lesson-4-agentdeployment/README.md) — vous avez déployé un agent hébergé.
2. Un projet **Microsoft Foundry** et un compte Azure autorisé à créer des ressources
   (Cosmos DB, Storage, Azure AI Search) et à attribuer des rôles dans le groupe de ressources de l’abonnement/.
3. **Azure CLI** authentifié : `az login` (et `az account set --subscription <id>` si vous avez
   plus d’un abonnement).
4. **Azure Developer CLI** (`azd`) installé — utilisé pour le flux de provisionnement de la configuration standard.
5. **Python 3.12+** avec les dépendances du cours installées (`pip install -r ../requirements.txt`).
6. Un déploiement de modèle actuel et non retiré (par exemple `gpt-5.1`). Évitez GPT-4o retiré / GPT-4.1.

> Cette leçon porte principalement sur les concepts et le plan de contrôle. Vous pouvez la lire d’un bout à l’autre sans
> rien provisionner, puis effectuer les exercices pratiques lorsque vous serez prêt à configurer une
> configuration standard.

---

## 1. Agents hébergés : ce que Foundry gère pour vous

Un **agent hébergé** est un agent dont l’ *environnement d’exécution* est entièrement géré par Microsoft
Foundry Agent Service. Lorsque vous déployez un agent hébergé (comme vous l’avez fait dans la leçon 4), Foundry fournit :

- **Calcul** — l’environnement d’exécution de votre code d’agent et de ses outils.
- **Mise à l’échelle** — le nombre de réplicas augmente ou diminue en fonction de la charge (voir `agent.yaml` `scale` dans la leçon 4).
- **Identité** — une identité managée pour l’agent, qui lui permet de s’authentifier auprès d’Azure sans secrets.
- **Observabilité** — traçage et télémétrie (voir la section sur l’observabilité de la leçon 3).
- **Gestion des sessions** — les threads/et les conversations, pour que les discussions à plusieurs tours « se souviennent » des tours précédents.

> **Point essentiel:** Vous n’ **avez pas** besoin de configurer un hôte de capacités simplement pour *exécuter* un
> agent hébergé. Un agent hébergé fonctionne immédiatement sur l’infrastructure gérée par Microsoft.

---

## 2. Agents hébergés et hôtes de capacités

**Les agents hébergés et les hôtes de capacités répondent à des besoins différents.**

**Les agents hébergés** fournissent l’environnement d’exécution géré par Microsoft, y compris le calcul, la mise à l’échelle,
l’identité, l’observabilité et la gestion des sessions. Vous n’ **avez pas** besoin d’hôtes de capacités simplement pour exécuter
un agent hébergé.

**Les hôtes de capacités** ne sont nécessaires que si vous souhaitez qu’Agent Service utilise des **ressources appartenant au client
plutôt que le stockage géré par Microsoft. Si le stockage par défaut** géré par Microsoft
vous convient, y compris la recherche vectorielle et la persistance des conversations, **aucune configuration d’hôte de capacités
n’est nécessaire.**

Si votre organisation exige la **souveraineté des données, un réseau privé, des contrôles de conformité ou le
stockage dans vos propres ressources Azure Cosmos DB, Azure Storage Account et Azure AI Search**, alors
configurez des hôtes de capacités pour connecter Agent Service à ces ressources.

En une phrase :

> Un **agent hébergé** concerne *l’endroit où votre agent s’exécute*. Un **hôte de capacités** concerne *l’endroit où résident les données de votre
> agent*.

| Préoccupation | Agent hébergé | Hôte de capacités |
|---------|--------------|-----------------|
| Calcul / mise à l’échelle / identité | ✅ Fourni | — |
| Observabilité / traçage | ✅ Fourni | — |
| Gestion des sessions de conversation et de thread | ✅ Fournie | Redirige *l’endroit où les données sont stockées* |
| Emplacement de stockage de l’historique des conversations | Géré par Microsoft par défaut | Votre Azure Cosmos DB |
| Emplacement de stockage des fichiers téléversés | Géré par Microsoft par défaut | Votre Azure Storage Account |
| Emplacement de stockage des embeddings vectoriels | Géré par Microsoft par défaut | Votre Azure AI Search |
| Nécessaire pour exécuter un agent ? | ✅ Oui (il *s’agit de* l’hôte de l’agent) | ❌ Non — facultatif |
| Nécessaire pour la souveraineté des données / Utiliser votre propre stockage ? | ❌ Insuffisant à lui seul | ✅ Oui |

---

## 3. Configuration d’agent de base ou standard

Foundry décrit les deux configurations de données comme des configurations d’agent **de base** et **standard** .

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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
- Outils internes pour lesquels le stockage géré par Microsoft respecte vos règles de gestion des données.
- Vous souhaitez obtenir un agent fonctionnel le plus rapidement possible, avec le moins d’infrastructure possible.

### Quand vous avez besoin de la configuration standard (avec des hôtes de capacités)

- **Souveraineté des données** — toutes les données de l’agent doivent rester dans la région de votre abonnement Azure/.
- **Contrôle de sécurité** — vous devez utiliser vos propres comptes de stockage, bases de données et services de recherche.
- **Conformité** — vous êtes soumis à des exigences réglementaires ou organisationnelles concernant l’emplacement des données.
- **Réseau privé** — le trafic doit rester à l’intérieur de votre réseau virtuel (avec votre propre réseau virtuel).

> **Recommandation de Microsoft:** utilisez *des* comptes Foundry/et des projets distincts pour les configurations standard et
> de base. Évitez de mélanger les types de configuration au sein d’un même compte Foundry.

---

## 4. Fonctionnement des hôtes de capacités

Un **hôte de capacités** est une sous-ressource que vous configurez à **deux niveaux**: le compte **Foundry**
et le projet **Foundry**. . Il indique à Agent Service où stocker et traiter les données de l’agent :
historique des conversations, téléversements de fichiers et magasins vectoriels.

Deux règles sont essentielles :

1. **Le compte avant le projet.** Vous ne pouvez pas créer d’hôte de capacités de projet tant qu’un hôte de capacités
   au niveau du compte n’existe pas déjà.
2. **Aucune configuration n’est héritée.** C’est l’hôte de capacités du **projet** qu’Agent Service
   lit réellement pour déterminer quelles ressources de stockage, de conversations et/vectorielles/utiliser. Les connexions au niveau du compte
   ne sont *pas* automatiquement utilisées par un projet — l’hôte de capacités du projet doit
   les référencer explicitement.

### Connexions nécessaires pour une configuration standard

Les hôtes de capacités référencent des **connexions** (créées dans votre projet de compte Foundry/ou) qui pointent vers
vos ressources Azure :

| Propriété de l’hôte de capacités | Stocke | Votre ressource Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Définitions d’agent et historique des conversations | Azure Cosmos DB |
| `storageConnections` | Fichiers téléversés / stockage Blob | Azure Storage Account |
| `vectorStoreConnections` | Embeddings vectoriels pour la récupération/recherche | Azure AI Search |
| `aiServicesConnections` *(facultatif)* | Vos propres déploiements de modèles | Azure OpenAI |

Chaque connexion doit comporter `authType`, `category`, `target` (le point de terminaison du service **son URL**, et non l’
ID de ressource), ainsi que `metadata.ResourceId` (l’ID complet de la ressource Azure) renseigné, sinon Agent Service
ne peut pas résoudre la ressource à l’exécution.

### Configuration des hôtes de capacités (plan de contrôle)

Les hôtes de capacités sont actuellement gérés au moyen de l’ **API REST Azure Resource Manager** (il n’existe pas encore de
SDK pour gérer les hôtes de capacités). Commencez par créer l’hôte de capacités du **compte** :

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
> - **Un seul hôte de capacités par niveau.** La création d’un second hôte au même niveau renvoie une erreur `409 Conflict`.
> - **Aucune mise à jour.** Pour modifier la configuration, vous devez **supprimer puis recréer** l’hôte de capacités.
> - **La suppression est destructive.** La suppression d’un hôte de capacités retire aux agents l’accès aux fichiers,
>   conversations et magasins vectoriels auxquels il donnait accès.

### Vérifier le fonctionnement

Après la configuration, lancez une conversation de test et vérifiez que :

- les conversations apparaissent dans **votre Azure Cosmos DB**.
- les fichiers téléversés apparaissent dans **votre compte Azure Storage**.
- les données vectorielles apparaissent dans **votre index Azure AI Search**.

---

## 5. Gestion de la mémoire et du contexte

La « gestion des sessions » (est une fonctionnalité des agents hébergés) et la question de l’« emplacement de stockage des threads » (relève d’un hôte de capacités
. Ces deux notions se combinent) pour donner à votre agent une **mémoire**:

- Un **thread** (de conversation) contient les tours d’une discussion dans l’ordre. Les threads de l’API Responses regroupent les appels
  au moyen de `previous_response_id` (comme vous l’avez vu dans les tests de vérification de la leçon 4).
- Dans une **configuration de base**, l’état des conversations du thread/réside dans le stockage géré par Microsoft.
- Dans une **configuration standard**, ce même état est conservé dans **votre Azure Cosmos DB** au moyen de
  `threadStorageConnections` — vous disposez ainsi d’un historique des conversations durable, interrogeable et souverain.

Voilà la différence entre un agent qui « se souvient pendant une session » et un système d’entreprise
où chaque conversation est conservée dans votre propre périmètre de conformité.

---

## 6. Liste de contrôle de gouvernance et de sécurité

Utilisez cette liste pour passer d’un prototype d’agent hébergé à la production :

- [ ] **Choisir entre configuration de base et standard** à l’aide des questions de la section 3 — consignez votre décision.
- [ ] **Souveraineté des données:** si elle est requise, configurez des hôtes de capacités pour que l’historique des conversations
      ((Cosmos DB)), les fichiers ((Storage))et les données vectorielles ((AI Search)) restent dans la région de votre abonnement/.
- [ ] **Réseau privé:** pour une configuration standard, limitez le trafic en utilisant votre propre réseau virtuel
      afin que les données ne puissent pas quitter votre réseau (contribue à empêcher l’exfiltration de données).
- [ ] **RBAC:** accordez le minimum de privilèges. La création d’hôtes de capacités nécessite le rôle **Contributeur** sur le
      compte Foundry ; l’attribution des accès à vos ressources Azure nécessite le rôle **Administrateur de l’accès utilisateur**
      ou **Propriétaire**.
- [ ] **Gouvernance des outils MCP hébergés:** examinez chaque serveur MCP que votre agent peut appeler et définissez un
      **mode d’approbation** (voir la section 7). N’exposez jamais un outil externe non vérifié à un agent en production.
- [ ] **Observabilité:** vérifiez que le traçage et la/télémétrie sont activés ((leçon 3)) afin de pouvoir auditer les appels d’outils.
- [ ] **Coût:** les ressources que vous possédez ((Cosmos DB, AI Search, Storage)) sont facturées sur *votre* abonnement —
      dimensionnez-les et surveillez-les. Avec la configuration de base, le stockage est inclus dans le service géré.

---

## 7. Outils MCP hébergés et flux d’approbation

L’agent Developer Onboarding de la leçon 4 utilise déjà un **outil MCP hébergé** — le serveur MCP
[Microsoft Learn](https://learn.microsoft.com/api/mcp) — ajouté avec :

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Le **Model Context Protocol ((MCP))** est une norme ouverte qui permet à un agent de découvrir et d’appeler
des outils externes au moyen d’une interface uniforme. **Les outils MCP hébergés** permettent à Foundry d’appeler un serveur MCP au nom de l’
agent. En production, deux leviers de gouvernance sont importants :

- **`approval_mode`** — détermine si l’/appelant humain doit approuver chaque invocation d’outil.
  - `never_require` est pratique pour un serveur fiable en lecture seule, comme Microsoft Learn.
  - Pour les serveurs qui peuvent **écrire** ou accéder à des systèmes sensibles, exigez une approbation afin que chaque appel soit
    examiné avant son exécution. C’est votre **flux d’approbation**.
- **Liste d’autorisation des serveurs** — connectez uniquement des serveurs MCP que vous avez vérifiés et auxquels vous faites confiance. Traitez une URL MCP
  comme n’importe quelle autre dépendance de production.

> **Essayez:** de modifier l’agent de la leçon 4 pour que son `approval_mode` mode d’approbation exige une approbation, redéployez-le, puis
> observez comment les appels d’outils sont désormais suspendus pour confirmation avant leur exécution.

---

## Exercices pratiques

1. **Classer un scénario.** Pour chacun des scénarios suivants, choisissez une configuration *de base* ou *standard* et justifiez votre choix :
   (a)) une démonstration lors d’un hackathon, (b)) un assistant d’accueil pour le secteur de la santé qui traite des données personnelles, (c)) un bot interne de
   FAQ, (d)) un agent bancaire qui doit conserver toutes les données dans la région.
2. **Associer les données au stockage.** Pour l’agent de la leçon 4, indiquez quelle propriété de l’hôte de capacités stockerait
   son (a)) historique de conversation, (b)) fichiers d’employés téléversés, (c)) embeddings vectoriels.
3. **Concevoir un flux d’approbation.** Ajoutez à l’agent un outil MCP hypothétique « créer un ticket Jira ».
   Quel `approval_mode` mode d’approbation choisiriez-vous, et pourquoi ?
4. **Compromis sur les coûts.** Rédigez deux ou trois phrases sur les implications financières du passage d’une configuration de base
   à une configuration standard pour un agent très sollicité.

---

## Ressources

- [Hôtes de capacités — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configuration d’agent standard (préparation intégrée aux exigences des entreprises)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Utiliser vos propres ressources](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurer l’environnement de votre agent (de base ou standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurer le réseau privé pour Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Ajouter une connexion à votre projet](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Serveur MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Précédent:** [Leçon 4 — Déploiement d’agent](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Suivant:** [Leçon 6 — Boîte à outils Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->