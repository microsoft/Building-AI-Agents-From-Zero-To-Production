# Leçon 1 : Conception d’agents IA

Dans cette leçon, vous allez concevoir un assistant pour la première semaine d’un développeur au travail. Vous choisirez le type d’agent, déciderez qui gère le routage entre les spécialistes et associerez chaque tâche d’intégration aux outils et aux données dont elle a besoin.

> **Avant de commencer le cours.** Cette première leçon est conceptuelle : aucun code n’est à exécuter.
> À partir de [la leçon 2](../lesson-2-agent-development/README.md) vous aurez besoin de : un **Azure
> abonnement** avec accès à **Microsoft Foundry**, un modèle déployé **`gpt-5.1` modèle**
> (`gpt-5-codex` pour les tâches de programmation), **Python 3.12+**, et de l’ **Azure CLI**
> (`az login`). Consultez [Ce dont vous avez besoin](../README.md#what-you-need) dans le README du cours pour obtenir la
> liste complète et les liens.

## Que sont les agents IA ?

![Que sont les agents IA ?](../../../translated_images/fr/what-are-ai-agents.47a544a1d03481ab.webp)

Un agent utilise un modèle et des instructions pour décider comment accomplir une tâche. Par exemple, lorsqu’une nouvelle recrue demande « Qui gère mon équipe ? », l’agent employé doit rechercher la réponse plutôt que de la deviner.

- **Modèle et instructions:** Le modèle interprète la demande ; ses instructions expliquent son rôle et indiquent quand consulter l’annuaire.
- **Outils:** Un outil permet à l’agent d’effectuer une action en dehors du modèle, par exemple rechercher dans un fichier ou interroger une API pour connaître les problèmes ouverts.
- **État de la conversation:** L’état conserve le contexte d’un tour de conversation à l’autre. Pour se souvenir d’une information entre plusieurs conversations distinctes, il faut concevoir explicitement un mécanisme de stockage et de récupération ; cela ne se fait pas automatiquement.

## Choisir un type d’agent

Avant de choisir des outils, décidez dans quelle mesure vous devez gérer vous-même l’agent. Microsoft décrit les
types d’agents propres à chaque plateforme. Un agent prompt Foundry et un agent déclaratif Microsoft 365
ne sont pas des appellations interchangeables. Commencez par vous poser cette question de production : **qui gère l’orchestration
et l’environnement d’exécution : Microsoft ou vous ??** L’orchestration est la logique qui choisit le prochain appel au modèle,
outil, spécialiste ou étape d’approbation. Un hébergement géré ne signifie pas nécessairement que Microsoft gère cette
logique : un agent hébergé exécute votre code sur une infrastructure gérée par Foundry.

### Commencez par la plateforme et la limite de responsabilité

Utilisez cette vue d’ensemble pour adapter le niveau de contrôle à votre scénario d’intégration, plutôt que de
choisir par défaut l’option la plus flexible.

| Plateforme et option | Ce que vous fournissez | Qui gère l’orchestration et l’exécution ? | À choisir lorsque |
|---|---|---|---|
| **Foundry Agent Service : agent prompt** | Un modèle, des instructions et des outils pris en charge, enregistrés sous forme de configuration versionnée | Foundry exécute l’agent et coordonne son modèle et ses outils ; vous l’appelez via l’API Responses | Les instructions et les outils pris en charge suffisent pour la tâche, sans code d’exécution personnalisé |
| **Foundry Agent Service : agent prompt vocal** | La configuration de l’agent vocal | Foundry gère l’orchestration ; les clients se connectent via Voice Live | Vous avez besoin d’interactions vocales en temps réel sans héberger l’orchestration vocale |
| **Foundry Agent Service : agent hébergé** | Votre code et votre framework, empaquetés dans un conteneur | Vous gérez la logique de l’application ; Foundry fournit le point de terminaison, l’identité, la mise à l’échelle, les sessions et l’observabilité | Vous avez besoin d’une orchestration personnalisée, d’un middleware, d’un état, de branchements, d’approbations humaines ou de flux multi-agents |
| **Microsoft 365 Copilot : agent déclaratif** | Instructions, connaissances et actions | Copilot fournit son orchestrateur et ses modèles, sans hébergement de moteur supplémentaire | Vous souhaitez étendre Copilot tout en respectant son orchestration existante et les contrôles de Microsoft 365 |
| **Microsoft 365 Copilot : agent à moteur personnalisé** | Vos modèles et votre orchestration | Vous gérez le moteur et organisez l’hébergement en dehors de Microsoft 365 | Vous avez besoin de workflows complexes ou autonomes, ou d’une collaboration entre agents |

Ce cours utilise **Microsoft Foundry**. Un agent hébergé peut utiliser Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ou un autre framework ; le conteneur constitue la limite de déploiement,
et non une obligation d’utiliser une bibliothèque d’orchestration particulière. La résilience des agents hébergés de longue durée est devenue généralement disponible le
28 octobre 2026 **28 octobre 2026**. Cette disponibilité ne rend pas automatiquement toutes les
applications résilientes : prévoyez la reprise après incident et la gestion des actions en double dans votre conception.

L’appel direct de l’ **API Responses** est une autre possibilité si votre application gère la
définition et n’a pas besoin d’une ressource d’agent enregistrée. Ne confondez pas ce modèle avec le déploiement d’un
agent prompt versionné ou d’une application hébergée. Les workflows déclaratifs Foundry en (version préliminaire) ont été retirés
le **1er décembre 2026**; pour les nouveaux workflows personnalisés ; utilisez une orchestration basée sur le code avec Microsoft
Agent Framework dans un agent hébergé.

### Considérez le harnais Microsoft Copilot comme un choix d’environnement d’exécution

Le **harnais Microsoft Copilot** fournit une boucle d’agent gérée par Microsoft. Il choisit les étapes au fur et à mesure de
l’avancement du travail, appelle des outils, applique des compétences réutilisables, travaille sur des fichiers dans un bac à sable et
délègue des tâches circonscrites à des sous-agents intégrés. Il ne s’agit pas d’un quatrième type d’agent Foundry.

Dans Foundry, le harnais est entré en **version préliminaire publique le 28 octobre 2026**. Choisissez-le pour un
**agent prompt** qui nécessite plusieurs étapes avec des outils, des compétences, des fichiers ou des commandes, sans que votre
équipe ait à gérer la boucle. La ressource reste un agent prompt, appelé via son point de terminaison
d’API Responses propre à l’agent. Ses fonctionnalités comprennent des outils de système de fichiers, de shell, de récupération Web et de sous-agent, des compétences regroupées dans des
dossiers `SKILL.md` et des outils MCP compatibles. Chaque conversation dispose d’un
espace de travail isolé distinct.

> **Point essentiel:** Dans Foundry, sélectionnez le harnais Microsoft Copilot **(en version préliminaire)** uniquement lors de
> la création de l’agent ; il n’est pas possible de basculer un agent existant. L’utilisation de votre propre modèle n’est pas
> prise en charge avec cet environnement d’exécution. Microsoft ne recommande pas cette version préliminaire pour les charges de travail de production.

Comparez les deux environnements d’exécution dans le [laboratoire sur les agents enregistrés](../lesson-2-agent-development/saved-agents/README.md):
demandez d’abord à un agent prompt par défaut de créer une liste de contrôle, puis demandez au harnais de l’enregistrer et de la lire au tour suivant.

Copilot Studio propose également le harnais Microsoft Copilot en plus de son harnais standard.
La création en langage naturel **(en version préliminaire)** remplace la création explicite de rubriques ; les compétences remplacent
les outils d’invite, et les hooks remplacent les rubriques pour gérer le comportement du cycle de vie. La solution comprend Code
Interpreter natif et la mémoire **(en version préliminaire)**, avec une facturation à l’usage en **crédits Copilot**.
La mise à niveau de Copilot **(en version préliminaire)** permet de créer un nouvel agent avec harnais à partir d’un agent standard ; ne
supposez pas que les limites de sélection de Foundry s’appliquent de la même manière sur toutes les plateformes.

### Distinguez les décisions de production

Choisissez une boucle gérée par Microsoft lorsque les fonctionnalités prises en charge suffisent. Choisissez un agent hébergé
lorsque vous devez gérer le framework, l’orchestration, le middleware, les dépendances ou le modèle de processus.
Dans les deux cas, examinez les identités, les autorisations des outils, les limites d’approbation, le traçage et les coûts avant le
déploiement. Un environnement d’exécution géré ne vous dégage pas de votre responsabilité quant aux actions de vos outils.

Pour les utilisateurs de Microsoft 365, les agents déclaratifs héritent des contrôles de sécurité, de conformité et d’IA responsable de Microsoft 365. Les
agents à moteur personnalisé vous donnent le contrôle, mais vous laissent la responsabilité de la sécurité et de la conformité de votre moteur. Les agents Foundry peuvent également être publiés dans
Teams et Microsoft 365 Copilot : l’endroit où les utilisateurs interagissent avec un agent ne détermine pas qui gère son moteur.
Point essentiel

> **Vous souhaitez que Microsoft gère la boucle décisionnelle ? Choisissez un agent déclaratif ou un agent:** prompt Foundry ; envisagez le harnais Copilot
> en version préliminaire **(dans Foundry uniquement après avoir accepté les conditions de la)** version préliminaire. Vous devez gérer cette boucle ? Choisissez un agent à moteur personnalisé ou un agent hébergé Foundry.
> Pourquoi ce cours utilise un agent hébergé

### Votre agent d’intégration des développeurs couvre les responsabilités de

recherche des employés **Recherche des employés**, **Recommandation de tâches** et de
**assistant de programmation** . Microsoft Agent Framework vous permet de gérer leur routage, leurs
transferts et leur orchestration multi-agents au lieu de dépendre d’une boucle gérée fixe. **C’est
pourquoi la leçon 4 déploie un agent hébergé.** . Ce déploiement commence délibérément par un seul agent utilisant des outils, qui couvre la recherche d’employés, l’apprentissage et la programmation, et non par le workflow complet avec spécialistes ; les leçons 2 et 3
présentent les transferts, et la leçon 7 ajoute des agents pairs en réseau. Un agent hébergé préserve cette voie vers une orchestration personnalisée
sans vous obliger à gérer vous-même l’infrastructure d’hébergement.
Notre cas d’utilisation d’agent IA

## Que construisons-nous ?

![Que construisons-nous ?](../../../translated_images/fr/what-are-we-building.1ff3b9a752eb8570.webp)

Dans ce cours, nous allons créer une application d’agent IA qui aide les nouveaux développeurs à intégrer notre équipe de développement d’agents IA.!

Avant tout travail de développement, la première étape pour créer une application d’agent IA réussie consiste à définir clairement les scénarios dans lesquels les utilisateurs travailleront avec nos agents IA.

Pour cette application, nous allons étudier les scénarios suivants :

**Scénario 1**:  Un nouvel employé rejoint notre organisation et souhaite en savoir plus sur l’équipe qu’il rejoint et sur la façon d’entrer en contact avec ses membres.

**Scénario 2:** Un nouvel employé souhaite savoir quelle serait la meilleure première tâche à entreprendre.

**Scénario 3:** Un nouvel employé souhaite rassembler des ressources d’apprentissage et des exemples de code pour commencer à réaliser cette tâche.

## Identifier les outils et les services

Maintenant que nous avons défini ces scénarios, l’étape suivante consiste à les associer aux outils et aux services dont nos agents IA auront besoin pour accomplir ces tâches.

Ce processus relève de l’ingénierie du contexte : nous allons nous concentrer sur la mise à disposition du contexte adéquat à nos agents IA, au bon moment, pour accomplir les tâches.

Examinons chaque scénario séparément et appliquons de bonnes pratiques de conception d’agents en listant la tâche, les outils et les résultats souhaités pour chaque agent.

![Conception des agents](../../../translated_images/fr/agent-design.07edb7ae37f47803.webp)

### Scénario 1 - Agent de recherche des employés

**Tâche** -   Répondre aux questions sur les employés de l’organisation, par exemple leur date d’arrivée, leur équipe actuelle, leur lieu de travail et leur poste précédent.

**Outils** - Magasin de données contenant la liste actuelle des employés et l’organigramme

**Résultats** - Capacité à récupérer des informations dans le magasin de données afin de répondre aux questions générales sur l’organisation et aux questions précises sur les employés.

### Scénario 2 - Agent de recommandation de tâches

**Tâche** - En fonction de l’expérience en développement du nouvel employé, proposer de 1 à 3 problèmes sur lesquels il pourrait travailler.

**Outils** - Serveur MCP GitHub pour récupérer les problèmes ouverts et créer un profil de développeur

**Résultats** - Faire correspondre les commits récents visibles d’un développeur aux problèmes ouverts dans un dépôt indiqué par celui-ci. Si l’historique disponible est trop court pour formuler une recommandation, expliquer les informations manquantes.

### Scénario 3 - Agent assistant de programmation

**Tâche** - À partir des problèmes ouverts recommandés par l’agent « Recommandation de tâches », effectuer des recherches, fournir des ressources et générer des extraits de code pour aider l’employé.

**Outils** - Microsoft Learn MCP pour trouver des ressources ; un modèle de programmation pour générer des extraits de code personnalisés.

**Résultats** - Si vous demandez de l’aide supplémentaire en programmation, le workflow utilise Microsoft Learn MCP pour
trouver des ressources, puis passe le relais à l’agent de programmation afin qu’il génère des extraits accompagnés d’explications.
L’exemple de programmation fourni génère du code avec le modèle ; il ne l’exécute pas dans Code
Interpreter.

## Conception de l’architecture de notre application d’agents

Maintenant que nous avons défini chacun de nos agents, créons un diagramme d’architecture qui nous aidera à comprendre comment ils fonctionneront ensemble ou séparément selon la tâche :

![Architecture des agents](../../../translated_images/fr/agent-architecture.4fd5efa371e77a3c.webp)

Dans la leçon 2, le système de recommandation de tâches GitHub fonctionne séparément. Copiez un problème recommandé dans le workflow d’intégration si vous souhaitez obtenir de l’aide pour effectuer des recherches ou écrire du code à son sujet. Le workflow lui-même gère le routage entre les spécialistes des employés, de l’apprentissage et de la programmation.

## Étapes suivantes

Maintenant que nous avons conçu chaque agent et notre système d’agents, passons à la leçon suivante, où nous développerons chacun de ces agents.!

## Ressources

- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents prompt dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harnais Microsoft Copilot avec des agents prompt (version préliminaire)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harnais Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents optimisés par le harnais Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework à Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Retrait et migration des workflows déclaratifs Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Résilience des agents hébergés de longue durée](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Suivant:** [Leçon 2 — Développement d’agents](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->