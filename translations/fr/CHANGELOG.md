# Journal des modifications

Toutes les modifications notables apportées à **Building AI Agents from Zero to Production** sont documentées ici.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ce cours est un programme évolutif plutôt qu’un logiciel versionné ; les entrées sont donc regroupées
selon la date à laquelle un ensemble de modifications a été publié, plutôt que par numéro de version sémantique.

## 11 décembre 2026

- Actualisation de l’image de base publique du conteneur de développement vers
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, tout en conservant l’environnement d’exécution
  Python 3.12 du cours et l’épinglage explicite de la version majeure de l’image.
- Ajout d’une couverture CI qui construit l’intégralité du conteneur de développement, exécute sa commande de configuration,
  vérifie les dépendances et lance la suite de tests à la racine en tant qu’ `vscode` utilisateur non privilégié.
  Un test de contrat hors ligne empêche les mises à jour de l’image de modifier silencieusement Python
  sans actualiser la matrice CI du cours.

## 10 décembre 2026

- Ajout de [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  pour l’option **préliminaire** d’AKS à apporter. Le cours explique quand la choisir, le modèle opérationnel partagé
  et les identités, les limites de la version préliminaire (notamment l’absence de déploiement du code source, qui nécessite donc une
  image de conteneur), ainsi que le réseau, les autorisations et une présentation du déploiement, de l’invocation et de la surveillance
  pas à pas. Il comprend un agent exemple basé sur un conteneur, avec un `azure.yaml` qui utilise
  `agentHosting`, et un outil `aks_preflight.py` qui vérifie qu’un cluster AKS respecte les exigences
  documentées. Une nouvelle `aks-hosted-agents` compétence et des tests hors ligne sont inclus. L’
  agent exemple et son image de conteneur ont été exécutés sur un `gpt-5.1` déploiement actif en dehors d’AKS.
  Le provisionnement du cluster, le déploiement sur AKS et la surveillance suivent Microsoft Learn et l’exemple
  officiel, mais n’ont pas été exécutés de bout en bout, car ils nécessitent un abonnement avec accès à la version préliminaire et des nœuds Kata
  facturables.
- Ajout d’un [atelier sur les agents à invites enregistrées et le harnais Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Les apprenants peuvent comparer une définition d’invite versionnée, un harnais préliminaire avec un espace de travail de fichiers par conversation,
  et l’environnement d’exécution Python hébergé existant. L’exemple de harnais permet de lire les fichiers/et de les écrire
  sans activer les commandes shell, la récupération Web ni les sous-agents.
- Mise à jour des exemples exécutables avec des composants SDK compatibles et épinglés. Correction de l’inscription DevUI,
  de l’indexation du magasin de vecteurs, des entrées d’évaluation, du déploiement hébergé, de la relecture des conversations ChatKit,
  de la découverte authentifiée de Toolbox et du traitement des demandes et/réponses A2A.
- Extension de la [CI du cours](./README.md#validate-the-samples) au-delà de la compilation en octets et des liens des documents modifiés, pour y ajouter des tests de contrat à l’exécution, des vérifications du frontend, des compilations de conteneurs qui démarrent les agents hébergés de Lesson 4
  et l’agent AKS de Lesson 8, des vérifications des définitions azd et l’ensemble des fichiers Markdown maintenus.
  Les demandes d’extraction et les exécutions hebdomadaires ne nécessitent aucun identifiant Azure. Un test de fumée manuel distinct peut
  cibler un déploiement existant d’agent hébergé, d’agent à invites par défaut ou de harnais géré. Les flux de travail
  GitHub Actions sont vérifiés avec actionlint, y compris les modèles de déploiement et d’évaluation de Lesson 13.
  La première exécution hébergée sur GitHub a révélé deux défauts que les exécutions locales n’avaient pas détectés : lychee 0.24 a reconditionné
  son archive, le vérificateur de liens est donc passé à la version
  2.9.0, et les sondes du conteneur `lychee-action` réessaient désormais après toute erreur de connexion, car Docker sous Linux réinitialise une connexion à un port publié
  tant que le serveur à l’intérieur du conteneur n’est pas à l’écoute.
  Extension de Dependabot, au-delà de GitHub Actions, aux sept ensembles d’exigences Python épinglés, au frontend ChatKit
- et aux images de base des conteneurs. Les mises à jour sont regroupées en demandes d’extraction hebdomadaires, après un
  délai de sept jours, afin que le flux de validation du cours les teste avant leur fusion.
  Transfert de la chaîne d’outils validée vers
- azd 1.40.2 **et l’extension Foundry agents** 1.3.1 **(précédemment**
  (). Les demandes d’extraction testent ces versions épinglées. L’exécution hebdomadaire teste également `1.0.0-beta.22`)la version la plus récente d’azd et
  , c’est le chemin d’installation enseigné dans les leçons `azd ext install microsoft.foundry`, afin que toute nouvelle version en amont y apparaisse avant d’être proposée aux apprenants. Le
  bundle n’inclut pas l’extension Beta evaluations
  `microsoft.foundry` , utilisée par
  (`azure.ai.evaluations`ni l’extension Beta dataset `azd ai eval`) , utilisée par
  (`azure.ai.dataset`; les leçons qui en ont besoin les installent explicitement. `azd ai dataset`)Une exécution avec une nouvelle installation a montré que les commandes de jeu de données utilisées pour le nettoyage dans Lesson 9 échouaient à la vérification de la documentation tant que cette extension n’était pas épinglée.
  Ajout de tests de contrat hors ligne pour le dépôt
  . L’exécution de la vérification CI
- sur un manifeste volontairement incorrect a montré que (`tests/test_repository_contracts.py`)ne vérifie
  pas l’existence d’un point d’entrée de déploiement du code ; les tests vérifient donc le dossier du projet, le point d’entrée, le Dockerfile et les variables documentées de chaque définition azd. `azd ai agent doctor --local-only` Ils échouent également lorsqu’une suite de tests n’est pas
  intégrée à la CI et analysent les sources à la recherche de modèles retirés, de clients hérités, ainsi que d’identifiants ou de secrets actifs.
  Chaque règle a été vérifiée en provoquant son échec à l’aide d’une violation préparée, sans afficher la valeur correspondante.
  Ajout d’une vérification de la documentation,
  , qui résout les
- commandes figurant dans les exemples Markdown et les blocs GitHub Actions `.github/scripts/check_azd_docs.py`en fonction du `azd` installé de la CLI, et échoue
  lorsqu’une sous-commande ou une option est inconnue. Elle s’exécute dans la CI avec les versions de l’extension épinglées dans `run:` , ainsi que chaque semaine avec la dernière version, afin qu’une option renommée soit détectée `--help`avant qu’un apprenant ne la rencontre. La dernière exécution locale, dans une configuration azd vierge ne contenant que les extensions
  épinglées, a vérifié 337 commandes
  `.github/azd-extensions.txt`distinctes, sans aucune commande obsolète. Une vérification antérieure
  du document avec six erreurs introduites volontairement les a toutes signalées.
  Documentation du cycle de vie des modèles et ajout d’une vérification hebdomadaire. Microsoft Learn indique que (est retiré) le 17 mars 2027 et que
  le 13 juillet 2027 ; le README racine et
- l’indiquent désormais et `gpt-5-codex` expliquent comment passer à un modèle plus récent.
  lit le calendrier de retrait de Learn, recherche tous les modèles mentionnés dans les sources et émet un avertissement 180 jours avant leur retrait, puis `gpt-5.1` échoue 60 jours avant. Il s’exécute selon la planification hebdomadaire, et non lors des demandes d’extraction. Les modèles du cours `AGENTS.md` eux-mêmes restent inchangés et une décision doit toujours être prise avant ces dates.
  Exécution des Lessons 1 à 7 sur un projet Microsoft Foundry actif `.github/scripts/check_model_lifecycle.py` et correction des problèmes découverts.
  Le client de Lesson 7 lit désormais l’Agent Card A2A avant d’appeler le serveur, et le serveur ne
  répète plus la réponse finale. Lors du premier test de fumée en direct, l’agent hébergé de Lesson 4 a répondu à une demande hors sujet ; ses consignes de périmètre sont donc plus strictes et l’ensemble des tests de fumée réussit désormais. Un
  exemple de Lesson 2 nécessitant un jeton GitHub personnel n’a pas été exécuté, et les étapes de stockage à apporter et d’hôte de capacités de Lesson 5 n’ont pas été testées en direct.
- Ajout de (`gpt-5.1`) Lesson 9: Agent Optimizer
  (préliminaire)
  , avec une boucle d’optimisation guidée par l’évaluation et d’examen des candidats. Le candidat gagnant en conditions réelles a amélioré le
  score mesuré, mais s’est surajusté au petit jeu de données ; la leçon exige donc une évaluation sur un jeu de données de réserve avant utilisation.
  Ajout de
  Lesson 10: Routines
- (préliminaire) [, avec des exécutions d’agents planifiées et](./lesson-9-agent-optimizer/README.md) (déclenchées par des événements, l’historique des exécutions, la gestion du cycle de vie et le nettoyage. Les routines ponctuelles et cron de cinq minutes)ont été testées en direct ; les parcours déclenchés par des événements sont documentés, mais pas vérifiés.
  Ajout de
  Lesson 11: Voice Agents
- , couvrant le parcours vocal géré en disponibilité générale [et les limites de la version préliminaire pour le temps réel, la téléphonie et les fonctionnalités associées. Les clients à texte saisi et WAV](./lesson-10-routines/README.md) (ont été testés en direct ; un parcours propre)et l’entrée microphone restent non vérifiés.
  Ajout de
  Lesson 12: Production Monitoring
- , couvrant les traces [Application Insights, KQL et l’évaluation continue. Les requêtes finales filtrées sur les exécutions, le volume et les](./lesson-11-voice-agents/README.md)erreurs ont été relancées en direct et ne comptent qu’une fois les segments d’agent côté serveur.
  Ajout de
  Lesson 13: CI `azd deploy` CD for Agents
- , avec des modèles GitHub Actions [pour les vérifications hors ligne des demandes d’extraction, les tests de fumée en préproduction, les seuils d’évaluation, la promotion et le retour arrière.](./lesson-12-production-monitoring/README.md)Les commandes ont été rejouées sur un projet temporaire ; ni une exécution hébergée sur GitHub ni
  n’a été lancé.
  Ajout de
- Lesson 14: Memory and Skills [(préliminaire)/, couvrant la mémoire entre les conversations, l’isolation des utilisateurs, la suppression de la mémoire et les compétences réutilisables versionnées. Les](./lesson-13-agent-cicd/README.md)flux de travail SDK ont été testés en direct ;
  les opérations CLI restent non vérifiées.
  2 décembre 2026
  `azd pipeline config` Ajout de
- Choisir un type d’agent [dans Lesson 1 : Foundry prompt, prompt vocal et agents hébergés ;](./lesson-14-memory-and-skills/README.md) (appels directs à l’API Responses ; agents déclaratifs et à moteur personnalisé Microsoft 365 Copilot ; et)le harnais Microsoft Copilot comme choix d’environnement d’exécution, et non comme type d’agent supplémentaire.
  Courtes explications dans les Lessons 4 à 7 sur les raisons pour lesquelles le Developer Onboarding Agent utilise un agent hébergé,
  sur la manière dont les toolboxes couvrent différents types d’agents et sur la différence entre les sous-agents intégrés et les pairs A2A en réseau. `azd ai skill` Une comparaison en production, un élément de liste de vérification de la gouvernance de l’environnement d’exécution et un exercice de classification de scénarios

## dans Lesson 5, ainsi que des liens vers des sources à jour dans chaque leçon.

### Modifications
- **Validation de la mise à jour par rapport à la documentation Microsoft du** 2 décembre 2026
  Le harnais Microsoft
  Copilot dans Foundry reste en
- version préliminaire
  avec sélection uniquement à la création, sans prise en charge des modèles à apporter
- ni recommandation pour la production.
  Distinction entre la mise à niveau de Copilot Studio en

### version préliminaire
- qui crée un nouvel agent de harnais à partir d’un agent **standard, et le choix d’environnement d’exécution de Foundry, uniquement disponible à la création.**. Correction des consignes héritées :
  Azure AI User → Foundry User **(gratuit ;)**, traçage permanent → télémétrie configurée explicitement et potentiellement payante ; migration en cours → exemple déjà
  migré ; et affirmations sur Code Interpreter → exemple de codage fourni, limité au modèle.
- Distinction entre le réseau privé et le choix de stockage **(standard de base : le réseau virtuel à apporter)**, prend en charge les deux. Maintien de la distinction entre Hosted Agent et Capability Host.
  Signalement des extraits antérieurs du SDK Toolbox comme historiques ou illustratifs, avec un lien vers les consignes de gestion
- actuelles, sans modifier les exemples de code ni les dépendances épinglées. Précision : le guide de migration **consigne les signatures SDK de juillet plutôt que les versions actuelles des dépendances.**, Remplacement de l’espace réservé aux futures options d’hébergement dans le README racine par une présentation des types d’agents, et/passage au passé des consignes sur le retrait de GitHub Models.
  Réparation des liens vers les ressources ChatKit et A2A déplacées, ajout d’un lien vers la documentation Learn MCP plutôt que vers son
  point de terminaison programmatique, et suppression d’une entrée inexistante de plan de mise en œuvre dans Lesson 4.
- Obsolètes/Retrait des
  flux de travail déclaratifs Foundry
- en version
  préliminaire, retirés le 1 décembre 2026
  Utilisez une orchestration
- fondée sur le code avec Microsoft Agent Framework dans un agent hébergé. Cela ne signifie pas que les flux de travail Agent
  Framework sont retirés. Consultez les
- consignes de migration du service
  qui restent une référence SDK de juillet 2026, et non un guide de modification du service.

### 13 juillet 2026 / Ajout de
- **Bonnes pratiques pour le partage public du dépôt (— renforcement de) avec une section dédiée aux.** Python,
  notebooks,
  secrets et [systèmes d’exploitation](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` variantes de fichiers env, tout en gardant chaque

## suivi par Git. Ajout de ce

### , d’un
- **guide de contribution** pour les agents et des fichiers de compétences du cours. `.gitignore` Modifications
  Préparation du dépôt au partage public : suppression des identifiants personnels et des identifiants d’environnements actifs / (noms de compte, de projet, de groupe de ressources et d’identité) / des documents publiés, et déplacement du rapport interne d’analyse des lacunes de / modernisation (hors du dépôt ; `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)son résumé destiné aux apprenants figure dans ce `*.env.example`
  journal des modifications `CHANGELOG.md`Refonte complète des aspects techniques, de la terminologie et du programme afin d’aligner le cours sur la plateforme `AGENTS.md` Microsoft Foundry 2026/. Voir
  pour les détails de la migration au niveau du code.

### Ajout de
- Lesson 5 – Production Hosted Agents
  (: Hosted Agents et) Capability Hosts, Cosmos DB à apporter
  et stockage/AI Search, mémoire et persistance des fils de discussion, (flux de validation Hosted MCP et liste de vérification de gouvernance.
  Lesson 6 – Microsoft Toolbox).

## [2026 Foundry modernisation]

: définition des outils une seule fois et gouvernance
**centralisée, avec un exemple exécutable de consommation** qui accède à une toolbox par un `MIGRATION-GUIDE.md` point de terminaison MCP unique.

### Lesson 7 – Multi-Agent & A2A
- **: exposition d’un agent via le protocole ouvert** (`lesson-5-hosted-agents-production/`)Agent-to-Agent
  A2A / et utilisation d’un agent distant comme pair / . Validation complète de bout en bout en conditions réelles.
  Fin de la traduction des fragments.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): définition des outils une seule fois et gouvernance
  centralisée, avec un exemple exécutable de consommation (`toolbox_agent.py`) qui accède à une toolbox par un
  point de terminaison MCP unique.
- **Lesson 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): exposition d’un agent via le protocole ouvert
  Agent-to-Agent (A2A) et utilisation d’un agent distant comme pair (`a2a_server.py`) . Validation complète de bout en bout en conditions réelles.
  (`a2a_client.py`).
- **Agent de recommandation de tâches** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implémente le scénario 2 de la leçon 1 à l’aide du serveur MCP distant GitHub comme outil.
- **Script de configuration du magasin vectoriel** (`setup_vector_store.py`): crée et alimente le magasin vectoriel
  dont dépend l’agent de recherche d’employés (mentionné précédemment, mais manquant).
- **Test de fumée CI + contrôle statique** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` job exécute
  `py_compile` ainsi que markdown-link-check à chaque PR/push ; un `smoke` job exécute l’action AI Smoke Test
  sur un agent hébergé déployé (OIDC, `workflow_dispatch`).
- **Prérequis et instructions de configuration** ajoutés à chaque leçon et au README racine
  (Python 3.12+, `az login`, recommandations de modèles, coûts et nettoyage).
- **Nouvelle documentation phare**: `MIGRATION-GUIDE.md`.

### Modifications
- **Changement de marque**: *Azure AI Foundry* → **Microsoft Foundry** dans tout le cours.
- **Migration du SDK** vers l’interface actuelle de Microsoft Agent Framework — les exemples utilisent désormais
  `agent-framework` `1.2.0` avec `FoundryChatClient` et l’ **Responses API**, remplaçant les
  anciens `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` modèles.
- **Dépendances épinglées**: `requirements.txt` épingle désormais `agent-framework`, `agent-framework-foundry`
  et les packages associés au lieu d’installer des préversions sans version fixe, ce qui rend les exemples reproductibles.
- **Variables d’environnement** harmonisées dans `deploy.py`, `agent.yaml`, `main.py` et les
  `.env.example` fichiers.
- Schémas d’architecture du README et/catalogue de scénarios d’agents réécrits pour correspondre au code livré.

### Corrigé
- Le lien brisé vers la leçon 4 dans le README racine (`lesson-4-agentdeployment`).
- Rédigé le README de la leçon 3, auparavant vide (évaluations + observabilité).
- Remplacé le modèle obsolète `asyncio.get_event_loop().run_until_complete` dans le modèle de l’
  agent de recommandation d’apprentissage.

### Déprécié / Supprimé
- Suppression de toute utilisation des modèles **GPT-4o / GPT-4.1** Les exemples de conversation et d’évaluation utilisent désormais les modèles
  **gpt-5.1**; les exemples de programmation utilisent **gpt-5-codex**.
- Documenté que **GitHub Models** sera retiré le (30 juillet 2026); le cours utilise tous les modèles
  via Microsoft Foundry et ne dépend pas de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->