# Leçon 1 : Conception d’un agent IA

Dans cette leçon, vous concevrez un assistant pour la première semaine de travail d’un développeur. Vous choisirez le type d’agent, déterminerez qui gère l’orientation entre les spécialistes et associerez chaque tâche d’intégration aux outils et aux données nécessaires.

> **Avant de commencer le cours.** Cette première leçon est théorique : il n’y a pas de code à exécuter.
> À partir de la [leçon 2](../lesson-2-agent-development/README.md) vous aurez besoin d’une **Azure
> souscription** avec accès à **Microsoft Foundry**, d’un **`gpt-5.1` modèle déployé**
> (`gpt-5-codex` pour les tâches de programmation), **Python 3.12+**, et de **Azure CLI**
> (`az login`). Consultez la section [Prérequis](../README.md#what-you-need) du README du cours pour obtenir la
> liste complète et les liens.

## Qu’est-ce qu’un agent IA ?

![Qu’est-ce qu’un agent IA ?](../../../translated_images/fr/what-are-ai-agents.47a544a1d03481ab.webp)

Un agent utilise un modèle et des instructions pour décider comment accomplir une tâche. Par exemple, lorsqu’une nouvelle recrue demande « Qui dirige mon équipe ? », l’agent chargé des employés doit rechercher la réponse, pas la deviner.

- **Modèle et instructions:** Le modèle interprète la demande ; ses instructions expliquent son rôle et quand consulter l’annuaire.
- **Outils:** Un outil permet à l’agent d’agir en dehors du modèle, par exemple pour effectuer une recherche dans un fichier ou interroger une API sur les tickets ouverts.
- **État de la conversation:** L’état conserve le contexte entre les tours de conversation. Mémoriser des informations entre des conversations distinctes nécessite de concevoir explicitement leur stockage et leur récupération ; cela ne se fait pas automatiquement.

## Choisir un type d’agent

Avant de choisir les outils, déterminez quelle part de l’agent vous devez prendre en charge. Microsoft décrit les
types d’agents propres à chaque plateforme : un agent à base de prompt Foundry et un agent déclaratif Microsoft 365
ne sont donc pas des noms interchangeables. Commencez par cette question de mise en production : **qui prend en charge l’orchestration
et l’environnement d’exécution : Microsoft ou vous?** L’orchestration est la logique qui choisit le prochain appel de modèle,
outil, spécialiste ou étape d’approbation. Un hébergement managé ne signifie pas nécessairement que Microsoft prend en charge cette
logique : un agent hébergé exécute votre code sur une infrastructure gérée par Foundry.

### Commencez par définir la plateforme et les responsabilités

Utilisez cet aperçu pour adapter le niveau de contrôle à votre scénario d’intégration, plutôt que de
choisir par défaut l’option la plus flexible.

| Plateforme et option | Ce que vous fournissez | Qui prend en charge l’orchestration et l’exécution ? | À choisir lorsque |
|---|---|---|---|
| **Foundry Agent Service : agent à base de prompt** | Un modèle, des instructions et des outils pris en charge, enregistrés dans une configuration versionnée | Foundry exécute l’agent et coordonne son modèle et ses outils ; vous l’appelez via la Responses API | Les instructions et les outils pris en charge suffisent à la tâche, sans code d’exécution personnalisé |
| **Foundry Agent Service : agent vocal à base de prompt** | La configuration de l’agent vocal | Foundry gère l’orchestration ; les clients se connectent via Voice Live | Vous avez besoin d’interactions vocales en temps réel sans héberger l’orchestration vocale |
| **Foundry Agent Service : agent hébergé** | Votre code et votre framework, empaquetés dans un conteneur | Vous prenez en charge la logique applicative ; Foundry fournit le point de terminaison, l’identité, la mise à l’échelle, les sessions et l’observabilité | Vous avez besoin d’une orchestration personnalisée, de middleware, d’un état, de branchements, d’approbations humaines ou de flux multi-agents |
| **Microsoft 365 Copilot : agent déclaratif** | Des instructions, des connaissances et des actions | Copilot fournit son orchestrateur et ses modèles, sans hébergement de moteur supplémentaire | Vous souhaitez étendre Copilot dans le cadre de son orchestration et des contrôles Microsoft 365 existants |
| **Microsoft 365 Copilot : agent à moteur personnalisé** | Vos modèles et votre orchestration | Vous prenez en charge le moteur et organisez son hébergement hors de Microsoft 365 | Vous avez besoin de workflows complexes ou autonomes, ou d’une collaboration entre agents |

Ce cours utilise **Microsoft Foundry**. Un agent hébergé peut utiliser Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ou un autre framework ; le conteneur constitue l’unité de déploiement,
et n’impose pas l’utilisation d’une bibliothèque d’orchestration particulière. La résilience des agents hébergés
de longue durée est devenue généralement disponible le **28 octobre 2026**. Cette disponibilité ne rend pas automatiquement chaque
application résiliente : prévoyez la reprise et la gestion des actions en double dans votre conception.

L’appel direct à la **Responses API** est une autre option lorsque votre application prend en charge la
définition et n’a pas besoin d’une ressource d’agent enregistrée. Ne confondez pas cette approche avec le déploiement d’un
agent à base de prompt versionné ou d’une application hébergée. Les workflows déclaratifs Foundry (en préversion) ont été retirés
le **1er décembre 2026**; pour les nouveaux workflows personnalisés, utilisez une orchestration basée sur du code avec Microsoft
Agent Framework dans un agent hébergé.

### Considérez le Microsoft Copilot harness comme un choix d’environnement d’exécution

Le **Microsoft Copilot harness** fournit une boucle d’agent gérée par Microsoft. Il choisit les étapes à mesure que
le travail progresse, appelle des outils, applique des compétences réutilisables, manipule des fichiers dans un bac à sable et
délègue des tâches délimitées à des sous-agents intégrés. Il ne s’agit pas d’un quatrième type d’agent Foundry.

Dans Foundry, le harness est entré en **préversion publique le 28 octobre 2026**. Sélectionnez-le pour un
**agent à base de prompt** qui doit effectuer des tâches en plusieurs étapes avec des outils, des compétences, des fichiers ou des commandes sans que votre
équipe ait à gérer la boucle. La ressource reste un agent à base de prompt, appelé via son point de terminaison
Responses API propre à l’agent. Ses capacités comprennent des outils de système de fichiers, de shell, de récupération web et de sous-agents,
des compétences empaquetées dans des dossiers `SKILL.md` et des outils MCP compatibles. Chaque conversation dispose d’un
espace de travail distinct en bac à sable.

> **Point essentiel:** Dans Foundry, sélectionnez le Microsoft Copilot harness **(en préversion)** uniquement lors de
> la création de l’agent ; il n’est pas possible de changer le harness d’un agent existant. L’utilisation de votre propre modèle n’est pas
> prise en charge avec cet environnement d’exécution. Microsoft ne recommande pas la préversion pour les charges de travail de production.

Comparez les deux environnements d’exécution dans le [laboratoire sur les agents enregistrés](../lesson-2-agent-development/saved-agents/README.md):
demandez d’abord une liste de contrôle à un agent à base de prompt par défaut, puis demandez au harness d’en enregistrer une et de la lire au tour suivant.

Copilot Studio propose également le Microsoft Copilot harness aux côtés de son harness standard.
La création en langage naturel **(en préversion)** remplace la création explicite de rubriques ; les compétences remplacent
les outils de prompt, et les hooks remplacent les rubriques pour les comportements liés au cycle de vie. Il comprend Code
Interpreter natif et la mémoire **(en préversion)**, avec une facturation à l’usage en **Copilot Credits**.
La mise à niveau de Studio **(en préversion)** peut créer un agent utilisant le harness à partir d’un agent standard ; ne
supposez pas que les limites de sélection de Foundry s’appliquent de façon identique sur toutes les plateformes.

### Distinguez les décisions de production

Choisissez une boucle gérée par Microsoft lorsque les comportements pris en charge suffisent. Choisissez un agent hébergé
lorsque vous devez prendre en charge le framework, l’orchestration, le middleware, les dépendances ou le modèle de processus.
Dans les deux cas, examinez les identités, les autorisations des outils, les limites d’approbation, le traçage et les coûts avant
le déploiement. Un environnement d’exécution managé ne vous décharge pas de la responsabilité des actions de vos outils.

Pour les utilisateurs de Microsoft 365, les agents déclaratifs héritent des contrôles de sécurité, de conformité et
d’IA responsable de Microsoft 365. Les agents à moteur personnalisé vous donnent le contrôle, mais vous laissent la responsabilité de la sécurité
et de la conformité de votre moteur. Les agents Foundry peuvent également être publiés dans Microsoft
Teams et Microsoft 365 Copilot : l’endroit où les utilisateurs accèdent à un agent ne détermine pas qui prend en charge son moteur.

> **Point essentiel:** Vous voulez que Microsoft exécute la boucle de décision ? Choisissez un agent déclaratif ou un agent
> à base de prompt Foundry ; n’envisagez le Copilot harness **(en préversion)** dans Foundry qu’après avoir accepté les
> conditions de la préversion. Vous devez prendre en charge cette boucle ? Choisissez un agent à moteur personnalisé ou un agent hébergé Foundry.

### Pourquoi ce cours utilise un agent hébergé

Votre agent d’intégration des développeurs couvre les fonctions **Employee Search**, **Task Recommendation** et
**Code Assistant** Microsoft Agent Framework vous permet de prendre en charge leur routage,
leurs transferts et leur orchestration multi-agents au lieu de dépendre d’une boucle managée fixe. **C’est
pourquoi la leçon 4 déploie un agent hébergé.** Ce déploiement commence volontairement par un seul agent utilisant des outils
pour la recherche d’employés, l’apprentissage et la programmation, et non par le workflow complet de spécialistes ; les leçons 2 et 3
enseignent les transferts, et la leçon 7 ajoute des agents pairs en réseau. Un agent hébergé préserve cette voie vers une orchestration
personnalisée sans vous obliger à gérer vous-même l’infrastructure d’hébergement.

## Notre cas d’utilisation d’agents IA

![Que construisons-nous ?](../../../translated_images/fr/what-are-we-building.1ff3b9a752eb8570.webp)

Dans ce cours, nous allons créer une application d’agents IA qui aide les nouveaux développeurs à intégrer notre équipe de développement d’agents IA!

Avant tout travail de développement, la première étape pour créer une application d’agents IA réussie consiste à définir des scénarios clairs sur la manière dont les utilisateurs interagiront avec nos agents IA.

Pour cette application, nous utiliserons les scénarios suivants :

**Scénario 1**:  Un nouvel employé rejoint notre organisation et souhaite en savoir plus sur son équipe et sur la manière de prendre contact avec ses membres.

**Scénario 2:** Un nouvel employé souhaite savoir quelle serait la meilleure première tâche sur laquelle travailler.

**Scénario 3:** Un nouvel employé souhaite rassembler des ressources d’apprentissage et des exemples de code pour commencer à réaliser cette tâche.

## Identifier les outils et les services

Maintenant que ces scénarios sont définis, l’étape suivante consiste à les associer aux outils et services dont nos agents IA auront besoin pour accomplir ces tâches.

Ce processus relève de l’ingénierie du contexte : nous allons veiller à ce que nos agents IA disposent du bon contexte au bon moment pour accomplir les tâches.

Procédons scénario par scénario et appliquons une bonne conception d’agents en recensant les tâches, les outils et les résultats attendus de chaque agent.

![Conception des agents](../../../translated_images/fr/agent-design.07edb7ae37f47803.webp)

### Scénario 1 - Agent de recherche d’employés

**Tâche** - Répondre aux questions sur les employés de l’organisation, notamment leur date d’arrivée, leur équipe actuelle, leur lieu de travail et leur poste précédent.

**Outils** - Stockage de données contenant la liste actuelle des employés et l’organigramme

**Résultats** - Pouvoir récupérer des informations dans le stockage de données pour répondre aux questions générales sur l’organisation et aux questions précises sur les employés.

### Scénario 2 - Agent de recommandation de tâches

**Tâche** - En fonction de l’expérience de développement du nouvel employé, proposer 1 à 3 tickets sur lesquels il peut travailler.

**Outils** - GitHub MCP Server pour récupérer les tickets ouverts et établir un profil de développeur

**Résultats** - Associer les commits récents visibles d’un développeur aux tickets ouverts dans un dépôt qu’il indique. Si l’historique disponible est trop court pour formuler une recommandation, expliquer ce qui manque.

### Scénario 3 - Agent assistant de programmation

**Tâche** - À partir des tickets ouverts recommandés par l’agent « Task Recommendation », rechercher et fournir des ressources, puis générer des extraits de code pour aider l’employé.

**Outils** - Microsoft Learn MCP pour trouver des ressources ; un modèle de programmation pour générer des extraits de code personnalisés.

**Résultats** - Si vous demandez une aide supplémentaire à la programmation, le workflow utilise Microsoft Learn MCP pour
trouver des ressources, puis transmet la tâche au Coding Agent pour générer des extraits accompagnés d’explications.
L’exemple de programmation fourni génère du code avec le modèle ; il n’exécute pas ce code dans Code
Interpreter.

## Concevoir l’architecture de notre application d’agents

Maintenant que nous avons défini chacun de nos agents, créons un diagramme d’architecture pour comprendre comment ils fonctionneront ensemble et séparément selon la tâche :

![Architecture des agents](../../../translated_images/fr/agent-architecture.4fd5efa371e77a3c.webp)

Dans la leçon 2, l’agent GitHub de recommandation de tâches s’exécute séparément. Copiez un ticket recommandé dans le workflow d’intégration si vous souhaitez obtenir de l’aide pour faire des recherches ou le traiter en code. Le workflow lui-même assure le routage entre les spécialistes des employés, de l’apprentissage et de la programmation.

## Prochaines étapes

Maintenant que nous avons conçu chaque agent et notre système d’agents, passons à la leçon suivante, où nous développerons chacun de ces agents!

## Ressources

- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents à base de prompt dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le Microsoft Copilot harness avec des agents à base de prompt (préversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du Microsoft Copilot harness et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents utilisant le Microsoft Copilot harness dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework avec Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Retrait des workflows déclaratifs Foundry et migration](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Résilience des agents hébergés de longue durée](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Suite:** [Leçon 2 — Développement d’agents](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->