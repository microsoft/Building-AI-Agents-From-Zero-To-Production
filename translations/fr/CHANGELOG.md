# Journal des modifications

Toutes les modifications notables apportées à **Building AI Agents from Zero to Production** sont documentées ici.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ce cours est un programme pédagogique évolutif plutôt qu’un progiciel versionné ; les entrées sont donc regroupées
par date de publication d’un ensemble de modifications plutôt que par numéro de version sémantique.

## 10 décembre 2026

- Ajout [Leçon 8 : Agents hébergés sur votre propre cluster AKS](./lesson-8-hosted-agents-on-aks/README.md)
  pour l’option préliminaire **d’utilisation de votre propre cluster AKS. Elle explique quand la choisir, le modèle opérationnel partagé** et les identités. Elle couvre également les limites de la préversion
  (notamment l’absence de déploiement du code source, qui nécessite donc une image de conteneur), (la mise en réseau et les autorisations, ainsi qu’un parcours de déploiement, d’invocation et de supervision.
  Elle comprend un exemple d’agent basé sur un conteneur avec un)qui utilise
  et un outil hors ligne `azure.yaml` qui vérifie la conformité d’un cluster AKS aux exigences
  `agentHosting`documentées. Une nouvelle `aks_preflight.py` compétence et des tests hors ligne sont inclus. L’
  exemple d’agent et son image de conteneur ont été exécutés sur un déploiement actif `aks-hosted-agents` en dehors d’AKS.
  L’approvisionnement du cluster, le déploiement sur AKS et la supervision suivent Microsoft Learn et l’exemple officiel ; `gpt-5.1` ils n’ont pas été exécutés de bout en bout, car ils nécessitent un abonnement avec accès à la préversion et des nœuds Kata facturables.
  Ajout d’un
  laboratoire sur les agents à invites enregistrées et le banc d’essai Microsoft Copilot
  Les apprenants peuvent comparer une définition d’invite versionnée, un banc d’essai en préversion avec un espace de travail par conversation et l’environnement d’exécution Python hébergé existant. L’exemple du banc d’essai permet la lecture et l’écriture de fichiers
- sans activer les commandes shell, la récupération Web ni les sous-agents. [Mise à jour des exemples exécutables avec des composants SDK compatibles et verrouillés. Correction de l’inscription de DevUI,](./lesson-2-agent-development/saved-agents/README.md).
  de l’indexation du magasin vectoriel, des entrées d’évaluation, du déploiement hébergé, de la relecture des conversations ChatKit,
  de la découverte authentifiée de Toolbox et du traitement des requêtes A2A/et des réponses.
  Extension
- de l’intégration continue du cours
  au-delà de la compilation en octets et des liens des documents modifiés, avec des tests des contrats d’exécution, des vérifications frontend, des builds de conteneurs qui démarrent les agents hébergés des leçons 4
  et 8 sur AKS, des vérifications des définitions azd et de tous les fichiers Markdown maintenus./Les demandes de tirage et les exécutions hebdomadaires ne nécessitent aucun identifiant Azure. Un test manuel distinct peut cibler un déploiement existant d’agent hébergé, d’agent à invites par défaut ou de banc d’essai géré. Les workflows GitHub Actions
- sont vérifiés avec actionlint, y compris les modèles de déploiement et d’évaluation de la leçon 13. [La première exécution hébergée par GitHub a révélé deux défauts impossibles à détecter lors des exécutions locales : lychee 0.24 a reconditionné](./README.md#validate-the-samples) son archive, si bien que le vérificateur de liens est passé à
  2.9.0 ; les tests de conteneur
  réessaient désormais après toute erreur de connexion, car Docker sous Linux réinitialise la connexion à un port publié
  tant que le serveur dans le conteneur n’est pas à l’écoute.
  Extension de Dependabot au-delà de GitHub Actions : aux sept ensembles d’exigences Python verrouillés, au frontend ChatKit
  et aux images de base des conteneurs. Les mises à jour sont regroupées dans des demandes de tirage hebdomadaires après un
  délai de sept jours, afin que le workflow de validation du cours les teste avant leur fusion.
  Mise à jour de la chaîne d’outils validée vers `lychee-action` azd 1.40.2
  et l’extension Foundry agents 1.3.1
  auparavant. Les demandes de tirage testent ces versions verrouillées. L’exécution hebdomadaire teste également la version la plus récente d’azd et
- qui est le chemin d’installation enseigné dans les leçons ; ainsi, une nouvelle version en amont y apparaît avant d’atteindre les apprenants. L’ensemble
  n’inclut pas l’extension Beta evaluations
  utilisée par
- ni l’extension Beta dataset **utilisée par** ; les leçons qui en ont besoin les installent explicitement. **Une exécution après installation propre a montré que les commandes de jeu de données utilisées pour le nettoyage dans la leçon 9 échouaient à la vérification de la documentation tant que cette extension n’était pas verrouillée.**
  (Ajout de tests hors ligne des contrats du dépôt. L’exécution de la vérification CI `1.0.0-beta.22`)sur un manifeste volontairement défectueux a montré que
  ne vérifie pas l’existence d’un point d’entrée de déploiement de code ; les tests vérifient donc le dossier de projet, le point d’entrée, le Dockerfile et les variables documentées de chaque définition azd. `azd ext install microsoft.foundry`Ils échouent également lorsqu’une suite de tests n’est pas intégrée à CI, et analysent les sources à la recherche de modèles retirés, de clients obsolètes, ainsi que d’identifiants ou de secrets actifs.
  Chaque règle a été vérifiée en provoquant intentionnellement une violation, sans afficher la valeur correspondante.
  `microsoft.foundry` Ajout d’une vérification de la documentation,
  (`azure.ai.evaluations`qui résout les `azd ai eval`) commandes dans les exemples Markdown et les blocs GitHub Actions
  (`azure.ai.dataset`en fonction du `azd ai dataset`)de l’interface de ligne de commande installée et échoue
  en cas de sous-commande ou d’indicateur inconnu. Elle s’exécute dans CI avec les versions de l’extension verrouillées dans
  et chaque semaine avec la version la plus récente, afin qu’un indicateur renommé soit détecté
- avant qu’un apprenant ne le rencontre. L’exécution locale finale, dans une configuration azd propre contenant uniquement les extensions (`tests/test_repository_contracts.py`)verrouillées, a vérifié 337 commandes
  distinctes `azd ai agent doctor --local-only` sans commande obsolète. Un document testé précédemment
  comportant six erreurs introduites à dessein a donné lieu à six signalements.
  Documentation du cycle de vie des modèles et ajout d’un contrôle hebdomadaire. Microsoft Learn indique que
  sera retiré
  le 17 mars 2027 et que
- le sera le 13 juillet 2027 ; le fichier README racine et `.github/scripts/check_azd_docs.py`l’indiquent désormais et `azd` expliquent comment passer à un modèle plus récent.
  lit le calendrier de retrait de Learn, trouve tous les modèles cités dans les sources et avertit 180 jours avant le retrait ; `run:` il échoue 60 jours avant. Il s’exécute selon le calendrier hebdomadaire, et non lors des demandes de tirage. Les modèles utilisés dans le cours `--help`restent inchangés et nécessitent toujours une décision avant ces dates.
  Exécution des leçons 1 à 7 sur un projet Microsoft Foundry actif
  `.github/azd-extensions.txt`et correction des problèmes détectés.
  Le client de la leçon 7 lit désormais la fiche de l’agent A2A avant d’appeler le serveur, lequel ne
  répète plus la réponse finale. Lors du premier test en conditions réelles de l’agent hébergé de la leçon 4, celui-ci a répondu à une demande hors sujet ; ses consignes de portée ont donc été renforcées, et toute la série de tests réussit désormais. Un (exemple de la leçon 2 nécessitant un jeton GitHub personnel n’a pas été exécuté, et les étapes de la leçon 5 concernant le stockage personnel et l’hôte de capacités n’ont pas été testées en conditions réelles.) Ajout de
  la leçon 9 : Optimiseur d’agents
- en préversion, avec une boucle d’optimisation fondée sur l’évaluation et d’examen des candidats. Le candidat gagnant en conditions réelles a amélioré le `gpt-5-codex` score mesuré, mais s’est suradapté au petit jeu de données ; la leçon exige donc une évaluation sur des données réservées avant toute utilisation.
  Ajout de `gpt-5.1` la leçon 10 : Routines `AGENTS.md` en préversion, avec des exécutions d’agents planifiées et déclenchées par des événements, l’historique des exécutions, la gestion du cycle de vie et le nettoyage. Les routines ponctuelles et cron de cinq minutes ont été testées en conditions réelles ; les chemins déclenchés par des événements sont documentés, mais non vérifiés.
  Ajout de `.github/scripts/check_model_lifecycle.py` la leçon 11 : Agents vocaux
  portant sur le parcours vocal géré en disponibilité générale et les limites de préversion entourant le temps réel, la téléphonie et les fonctionnalités connexes. Les clients à texte saisi et WAV ont été testés en conditions réelles ; une configuration propre
  et l’entrée microphone restent non vérifiées.
  Ajout de
- la leçon 12 : Supervision en production (`gpt-5.1`) portant sur les traces Application Insights, KQL et l’évaluation continue. Les requêtes finales filtrées sur les exécutions, le volume et les erreurs ont été réexécutées en conditions réelles et ne comptent qu’une fois les segments d’agent côté serveur.
  Ajout de
  la leçon 13 : CI
  CD pour les agents
  avec des modèles GitHub Actions
  pour les vérifications hors ligne des demandes de tirage, les tests de fumée en préproduction, les contrôles d’évaluation, la promotion et la restauration. Les commandes ont été rejouées sur un projet temporaire ; ni une exécution hébergée par GitHub ni
- n’a été exécutée. [Ajout de](./lesson-9-agent-optimizer/README.md) (la leçon 14 : Mémoire et compétences)en préversion, portant sur la mémoire entre conversations, l’isolation des utilisateurs, la suppression de mémoire et les compétences réutilisables versionnées. Les workflows du SDK ont été testés en conditions réelles ;
  les opérations de l’interface de ligne de commande restent non vérifiées.
  2 décembre 2026
- Ajout [du choix du type d’agent](./lesson-10-routines/README.md) (dans la leçon 1 : agents Foundry à invites, à invites vocales et hébergés ;)appels directs à l’API Responses ; agents déclaratifs et à moteur personnalisé Microsoft 365 Copilot ; ainsi que le
  banc d’essai Microsoft Copilot comme choix d’environnement d’exécution, et non comme type d’agent supplémentaire.
  Courtes explications dans les leçons 4 à 7 indiquant pourquoi le Developer Onboarding Agent utilise un agent hébergé, comment les toolboxes couvrent plusieurs types d’agents et en quoi les sous-agents intégrés diffèrent des pairs A2A en réseau.
- Une comparaison pour la production, un élément de liste de contrôle sur la gouvernance des environnements d’exécution et un exercice de classification de scénarios [dans la leçon 5, ainsi que des liens vers des sources à jour dans chaque leçon.](./lesson-11-voice-agents/README.md)Modifié
  Actualisation validée par rapport à la documentation Microsoft
  du 2 décembre 2026 `azd deploy` Le
- banc d’essai Copilot dans Foundry reste en [préversion](./lesson-12-production-monitoring/README.md)avec une sélection à la création uniquement, sans prise en charge de l’utilisation de son propre modèle et sans recommandation pour la production.
  Distinction entre la mise à niveau de Copilot Studio en
  préversion
- qui crée un nouvel agent du banc d’essai à partir d’un agent [standard, et le choix d’environnement d’exécution de Foundry, disponible uniquement à la création./Correction des anciennes recommandations :](./lesson-13-agent-cicd/README.md)Azure AI User → Foundry User
  la traçabilité permanente
  gratuite →
  `azd pipeline config` télémétrie configurée explicitement, susceptible d’entraîner des frais ; migration en cours → exemple déjà migré ; et affirmations sur Code Interpreter → exemple de codage livré, limité au modèle.
- Séparation du réseau privé du choix de stockage [standard de base : le réseau virtuel BYO](./lesson-14-memory-and-skills/README.md) (prend en charge les deux. Maintien de la distinction entre Hosted Agent et Capability Host.)Signalement des extraits antérieurs du SDK Toolbox comme historiques ou illustratifs, et ajout d’un lien vers les recommandations actuelles de gestion sans modifier les exemples de code ni les dépendances verrouillées. Précision : le guide de migration
  présente les signatures du SDK de juillet, et non les versions actuelles des dépendances.
  Remplacement de l’espace réservé aux futures options d’hébergement dans le fichier README racine par une présentation des types d’agents, `azd ai skill` et passage au passé des indications concernant le retrait de GitHub Models.

## Réparation des liens déplacés vers les ressources ChatKit et A2A ; ajout d’un lien vers la documentation MCP de Learn plutôt que vers son point de terminaison programmatique ; suppression d’une entrée de plan d’implémentation inexistante de la leçon 4.

### Obsolète
- **Supprimé** Workflows déclaratifs Foundry
  en préversion
  retirés le 1er décembre 2026.
- Utilisez l’orchestration basée sur le code
  avec Microsoft Agent Framework dans un agent hébergé. Cela ne marque pas la fin des workflows d’Agent
- Framework. Consultez les
  recommandations de migration du service

### qui restent une référence au SDK de juillet 2026, et non un guide de modification du service.
- 13 juillet 2026 **Ajout**. de l’hygiène du dépôt en vue de son partage public
  — renforcement de **(avec des sections dédiées à)**, Python
  aux notebooks
- aux secrets **(et aux systèmes d’exploitation)**, et variantes de fichiers d’environnement, tout en conservant chaque
  fichier suivi dans le dépôt. Ajout de ce
- guide, d’un guide de **contribution**, pour les agents et des fichiers de compétences du cours./Modifié
  Préparation du dépôt au partage public : suppression des identifiants personnels et d’environnements actifs
  (noms de comptes, de projets, de groupes de ressources et d’identités)
- des documents publiés, et déplacement du rapport interne d’analyse des lacunes de/modernisation
  hors du dépôt ;
- son résumé destiné aux apprenants figure dans ce
  journal des modifications
  Actualisation technique, terminologique et pédagogique complète pour aligner le cours sur la plateforme
- Microsoft Foundry 2026
  Voir
- pour les détails de la migration au niveau du code.
  Ajout

### Leçon 5 – Agents hébergés en production / : agents hébergés et
- **hôtes de capacités, propre Cosmos DB (Storage) AI Search, mémoire et persistance des fils de conversation,.** workflows d’approbation Hosted MCP et liste de contrôle de gouvernance.
  Leçon 6 – Microsoft Toolbox
  : définition et gouvernance centralisées des outils, [ainsi qu’un exemple exécutable de consommation](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` qui accède à une toolbox via un

## point de terminaison MCP unique.

### Leçon 7 – Multi-Agent et A2A
- **: exposition d’un agent via le protocole ouvert** Agent-to-Agent `.gitignore` A2A
  et consommation d’un agent distant en tant que pair / . Validation complète en conditions réelles. / Agent de recommandation de tâches / met en œuvre le scénario 2 de la leçon 1 en utilisant le serveur MCP distant GitHub comme outil. (Script de configuration du magasin vectoriel `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`): crée et remplit le magasin vectoriel `*.env.example`
  dont dépend l’agent de recherche d’employés `CHANGELOG.md`auquel il était fait référence, mais qui était manquant. `AGENTS.md` Contribution/agent
  fichiers

### À consulter
- précédemment référencé, mais manquant
  (Mise à jour) déploiement
  et suivi/technologie (pratique
  jour).

## [2026 Foundry modernisation]

Un guide complet
**Journal des modifications** Les modifications notables `MIGRATION-GUIDE.md` sont documentées ici

### 2026 Foundry modernisation
- **Ajout** (`lesson-5-hosted-agents-production/`)Leçon 5 – Agents hébergés en production
  Hôtes de capacités / votre propre base de données Cosmos DB / Stockage
  AI Search, mémoire et persistance des fils de conversation,
- **workflows d’approbation Hosted MCP et liste de contrôle de gouvernance.** (`lesson-6-toolbox/`)Leçon 6 – Microsoft Toolbox
  : définissez les outils une seule fois et gérez-les (`toolbox_agent.py`) de manière centralisée, avec un exemple exécutable de consommation
  qui accède à une toolbox par un
- **point de terminaison MCP unique.** (`lesson-7-multi-agent-a2a/`)Leçon 7 – Multi-Agent et A2A
  : exposition d’un agent via le protocole ouvert (Agent à agent) A2A (`a2a_server.py`) et consommation d’un agent distant comme pair
  (`a2a_client.py`). Validation complète en conditions réelles.
- **Agent de recommandation de tâches** (`lesson-2-agent-development/task-recommendation-agent.py`):
  met en œuvre le scénario 2 de la leçon 1 en utilisant le serveur MCP distant GitHub comme outil.
- **Script de configuration du magasin vectoriel** (`setup_vector_store.py`): crée et remplit le magasin vectoriel
  dont dépend l’agent de recherche d’employés (auquel il était fait référence précédemment, mais qui manquait.).
- **Test de fumée CI + contrôle statique** (`.github/workflows/smoke-test-hosted-agent.yml`): une `static` tâche s’exécute
  `py_compile` et markdown-link-check à chaque PR/push ; une `smoke` tâche exécute le test AI Smoke Test
  action sur un agent hébergé et déployé (OIDC, `workflow_dispatch`).
- **Prérequis et indications de configuration** ajoutés à chaque leçon et au README racine
  (Python 3.12+, `az login`, recommandations de modèles, coûts et nettoyage).
- **Nouveau document phare**: `MIGRATION-GUIDE.md`.

### Modifications
- **Rebaptisé**: *Azure AI Foundry* → **Microsoft Foundry** dans l’ensemble du cours.
- **Migration du SDK** vers l’interface actuelle de Microsoft Agent Framework — les exemples utilisent désormais
  `agent-framework` `1.2.0` avec `FoundryChatClient` et l’ **API Responses**, à la place des
  anciens `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` modèles.
- **Dépendances épinglées**: `requirements.txt` épingle désormais `agent-framework`, `agent-framework-foundry`
  et les packages associés, au lieu d’installer des versions préliminaires non épinglées, ce qui rend les exemples reproductibles.
- **Variables d’environnement** harmonisées dans `deploy.py`, `agent.yaml`, `main.py` et les
  `.env.example` fichiers.
- Les schémas d’architecture du README et le catalogue de scénarios d’agents/ont été réécrits pour correspondre au code livré.

### Corrections
- Correction du lien cassé dans le README racine vers la leçon 4 (`lesson-4-agentdeployment`).
- Rédaction du README de la leçon 3, auparavant vide (évaluations + observabilité).
- Remplacement du modèle obsolète `asyncio.get_event_loop().run_until_complete` dans l’agent de
  recommandation pédagogique.

### Obsolète / Supprimé
- Suppression de toute utilisation des anciens **GPT-4o / GPT-4.1** modèles. Les exemples de conversation et d’évaluation utilisent désormais
  **gpt-5.1**; les exemples de programmation utilisent **gpt-5-codex**.
- Précision que **GitHub Models** est en cours de retrait (30 juillet 2026); le cours prend en charge tous les modèles
  via Microsoft Foundry et ne dépend pas de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->