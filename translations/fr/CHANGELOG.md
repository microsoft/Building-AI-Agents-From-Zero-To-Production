# Journal des modifications

Toutes les modifications notables apportées à **Building AI Agents from Zero to Production** sont consignées ici.

Le format s’inspire de [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ce cours est un programme évolutif plutôt qu’un progiciel versionné ; les entrées sont donc regroupées
selon la date de mise en œuvre d’un ensemble de modifications plutôt que par numéro de version sémantique.

## 13 juillet 2026

### Ajouté
- **Hygiène du dépôt pour le partage public** — renforcée `.gitignore` au moyen d’une section dédiée
  Python / blocs-notes / secrets / OS (variantes de fichiers env-file, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), tout en conservant chaque élément `*.env.example`
  suivi. Ajout de ce `CHANGELOG.md`, d’un `AGENTS.md` contributeur/guide des agents, ainsi que des compétences du cours
  fichiers.

### Modifié
- Préparé le dépôt en vue de son partage public : suppression des identifiants personnels et d’environnements actifs
  (noms de comptes, de projets, de groupes de ressources et d’identités) dans la documentation publiée, et déplacement du rapport interne d’analyse des écarts de
  modernisation/hors du dépôt (son résumé destiné aux apprenants figure dans ce
  journal des modifications).

## [2026 Foundry modernisation]

Une refonte complète de la technique, de la terminologie et du programme, alignant le cours sur la plateforme
**Microsoft Foundry 2026** Voir `MIGRATION-GUIDE.md` pour les détails de la migration au niveau du code.

### Ajouté
- **Leçon 5 – Agents hébergés en production** (`lesson-5-hosted-agents-production/`): Agents hébergés par rapport aux
  hôtes de capacités, Cosmos DB fourni par le client / Stockage / AI Search, mémoire et persistance des fils de conversation,
  workflows d’approbation Hosted MCP et liste de contrôle de gouvernance.
- **Leçon 6 – Boîte à outils Microsoft** (`lesson-6-toolbox/`): définir les outils une seule fois et les gouverner
  de manière centralisée, ainsi qu’un exemple exécutable de consommation (`toolbox_agent.py`) qui accède à une boîte à outils via un
  point de terminaison MCP unique.
- **Leçon 7 – Multi-agent et A2A** (`lesson-7-multi-agent-a2a/`): exposer un agent via le protocole ouvert
  Agent-to-Agent (A2A) protocole (`a2a_server.py`) et consommer un agent distant en tant que pair
  (`a2a_client.py`). Validé en direct de bout en bout.
- **Agent de recommandation de tâches** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implémente le scénario 2 de la leçon 1 en utilisant le serveur MCP distant GitHub comme outil.
- **Script de configuration du magasin vectoriel** (`setup_vector_store.py`): crée et remplit le magasin vectoriel
  dont dépend l’agent de recherche des employés (précédemment référencé, mais manquant).
- **Test de fumée CI + vérification statique** (`.github/workflows/smoke-test-hosted-agent.yml`): une `static` tâche exécute
  `py_compile` et markdown-link-check à chaque PR/et push ; une `smoke` tâche exécute l’action AI Smoke Test
  sur un agent hébergé déployé (OIDC, `workflow_dispatch`).
- **Prérequis et instructions de configuration** ajoutés à chaque leçon et au README racine
  (Python 3.12+, `az login`, recommandations de modèles, coûts et nettoyage).
- **Nouveau document phare**: `MIGRATION-GUIDE.md`.

### Modifié
- **Changement de marque**: *Azure AI Foundry* → **Microsoft Foundry** dans tout le cours.
- **Migration du SDK** vers la surface actuelle de Microsoft Agent Framework — les exemples utilisent désormais
  `agent-framework` `1.2.0` avec `FoundryChatClient` et la **Responses API**, à la place des
  anciennes `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` pratiques.
- **Dépendances épinglées**: `requirements.txt` épingle désormais `agent-framework`, `agent-framework-foundry`
  et les paquets associés au lieu d’installer des préversions sans version fixe, ce qui rend les exemples reproductibles.
- **Variables d’environnement** harmonisées entre `deploy.py`, `agent.yaml`, `main.py` et les
  `.env.example` fichiers.
- Les diagrammes d’architecture du README et le/catalogue des scénarios d’agents réécrits pour correspondre au code livré.

### Corrigé
- Correction du lien brisé dans le README racine vers la leçon 4 (`lesson-4-agentdeployment`).
- Rédaction du README de la leçon 3, auparavant vide (évaluations + observabilité).
- Remplacement du modèle obsolète `asyncio.get_event_loop().run_until_complete` dans le
  agent de recommandation d’apprentissage.

### Obsolète / Supprimé
- Suppression de toute utilisation des modèles retirés **GPT-4o / GPT-4.1** . Les exemples de chat et d’évaluation utilisent désormais
  **gpt-5.1**; les exemples de codage utilisent **gpt-5-codex**.
- Documentation indiquant que **GitHub Models** est en cours de retrait (30 juillet 2026); le cours propose tous les modèles
  via Microsoft Foundry et ne dépend pas de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->