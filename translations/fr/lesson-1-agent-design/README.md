# Leçon 1 : Conception d’agents IA

Bienvenue dans la première leçon du « Cours de création d’agents IA, de zéro à la mise en production »!

Dans cette leçon, nous allons aborder :

- Définir ce que sont les agents IA
  
- Présenter l’application d’agent IA que nous construisons  

- Identifier les outils et services nécessaires à chaque agent
  
- Concevoir l’architecture de notre application d’agents
  
Commençons par définir ce qu’est un agent et pourquoi nous l’utiliserions dans une application.

> **Avant de commencer le cours.** Cette première leçon est théorique — il n’y a aucun code à exécuter.
> À partir de [Leçon 2](../lesson-2-agent-development/README.md) vous aurez besoin de : un **Azure
> abonnement** avec accès à **Microsoft Foundry**, un modèle de la série **GPT-5** (par
> exemple `gpt-5.1` — évitez le GPT-4o retiré / GPT-4.1), **Python 3.12+**, et l’ **Azure CLI**
> (`az login`). Consultez [Ce dont vous avez besoin](../README.md#what-you-need) dans le README du cours pour la liste complète
> et les liens.

## Que sont les agents IA ?

![Que sont les agents IA ?](../../../translated_images/fr/what-are-ai-agents.47a544a1d03481ab.webp)

Si c’est la première fois que vous explorez la création d’un agent IA, vous vous demandez peut-être comment définir précisément ce qu’est un agent IA.

Pour définir simplement ce qu’est un agent IA, examinons les composants qui le constituent :

**Grand modèle de langage** - Le LLM permet à la fois de traiter le langage naturel de l’utilisateur pour comprendre la tâche qu’il souhaite accomplir et d’interpréter la description des outils disponibles pour réaliser ces tâches.

**Outils** - Il peut s’agir de fonctions, d’API, de banques de données et d’autres services que le LLM peut choisir d’utiliser pour accomplir les tâches demandées par l’utilisateur.

**Mémoire** - C’est ainsi que nous stockons les interactions à court et à long terme entre l’agent IA et l’utilisateur. Le stockage et la récupération de ces informations sont importants pour apporter des améliorations et conserver les préférences de l’utilisateur au fil du temps.

## Cas d’utilisation de notre agent IA

![Que construisons-nous ?](../../../translated_images/fr/what-are-we-building.1ff3b9a752eb8570.webp)

Dans ce cours, nous allons créer une application d’agent IA qui aide les nouveaux développeurs à intégrer notre équipe de développement d’agents IA.!

Avant de commencer le développement, la première étape pour créer une application d’agent IA performante consiste à définir clairement les scénarios dans lesquels nos utilisateurs interagiront avec nos agents IA.

Pour cette application, nous allons étudier les scénarios suivants :

**Scénario 1**:  Un nouvel employé rejoint notre organisation et souhaite en savoir plus sur l’équipe qu’il intègre et sur la façon de la contacter.

**Scénario 2:** Un nouvel employé souhaite savoir quelle serait la meilleure première tâche à entreprendre.

**Scénario 3:** Un nouvel employé souhaite trouver des ressources d’apprentissage et des exemples de code pour l’aider à commencer à réaliser cette tâche.

## Identifier les outils et les services

Maintenant que nous avons défini ces scénarios, l’étape suivante consiste à les associer aux outils et services dont nos agents IA auront besoin pour accomplir ces tâches.

Ce processus relève de l’ingénierie du contexte : nous allons nous concentrer sur la mise à disposition du bon contexte à nos agents IA, au bon moment, pour accomplir les tâches.

Examinons chaque scénario l’un après l’autre et appliquons de bonnes pratiques de conception d’agents en répertoriant la tâche de chaque agent, ses outils et les résultats attendus.

![Conception d’agents](../../../translated_images/fr/agent-design.07edb7ae37f47803.webp)

### Scénario 1 - Agent de recherche d’employés

**Tâche** - Répondre aux questions sur les employés de l’organisation, telles que leur date d’arrivée, leur équipe actuelle, leur emplacement et leur dernier poste.

**Outils** - Magasin de données contenant la liste des employés actuels et l’organigramme

**Résultats attendus** - Être capable de récupérer des informations dans le magasin de données afin de répondre aux questions générales sur l’organisation et aux questions précises sur les employés.

### Scénario 2 - Agent de recommandation de tâches

**Tâche** - En fonction de l’expérience du nouvel employé en développement, proposer de 1 à 3 problèmes sur lesquels il pourrait travailler.

**Outils** - Serveur MCP GitHub pour récupérer les problèmes ouverts et établir le profil d’un développeur

**Résultats attendus** - Être capable de consulter les 5 derniers commits d’un profil GitHub ainsi que les problèmes ouverts d’un projet GitHub, puis de formuler des recommandations en fonction de la correspondance.

### Scénario 3 - Agent assistant de code

**Tâche** - À partir des problèmes ouverts recommandés par l’agent « Recommandation de tâches », effectuer des recherches, fournir des ressources et générer des extraits de code pour aider l’employé.

**Outils** - Microsoft Learn MCP pour trouver des ressources et Code Interpreter pour générer des extraits de code personnalisés.

**Résultats attendus** - Si l’utilisateur demande une aide supplémentaire, le flux de travail doit utiliser le serveur Learn MCP pour fournir des liens et des extraits de ressources, puis transmettre la tâche à l’agent Code Interpreter afin qu’il génère de petits extraits de code accompagnés d’explications.

## Conception de l’architecture de notre application d’agents

Maintenant que nous avons défini chacun de nos agents, créons un diagramme d’architecture qui nous aidera à comprendre comment ils collaboreront ou fonctionneront indépendamment selon la tâche :

![Architecture des agents](../../../translated_images/fr/agent-architecture.4fd5efa371e77a3c.webp)

## Étapes suivantes

Maintenant que nous avons conçu chaque agent et notre système d’agents, passons à la leçon suivante, où nous développerons chacun de ces agents.!

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->