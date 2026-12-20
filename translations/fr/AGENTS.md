# AGENTS.md

Consignes pour les agents de codage IA (et les contributeurs humains) qui travaillent dans ce dépôt. Si vous êtes un
agent automatisé qui apporte des modifications ici, lisez d’abord ce fichier et suivez ses consignes.

## Présentation de ce dépôt

**Building AI Agents from Zero to Production** est un cours Microsoft. Il apprend aux développeurs
à concevoir, créer, évaluer, déployer et exploiter des agents IA sur **Microsoft Foundry** à l’aide de
**Microsoft Agent Framework (MAF)**. Le contenu est organisé sous forme d’une série de leçons, chacune comprenant un
`README.md` et des exemples Python exécutables.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Documentation racine : `README.md` (commencez ici), `MIGRATION-GUIDE.md` (détails sur la migration du SDK), `CHANGELOG.md`.

## Règles d’or

1. **Ne validez jamais de secrets.** Seuls les fichiers `*.env.example` sont suivis ; les fichiers `.env` réels sont
   ignorés par git. N’inscrivez pas en dur de points de terminaison, clés, jetons ou chaînes de connexion dans les exemples ou la documentation.
2. **Ne modifiez pas `translations/` ni `translated_images/`.** Ces fichiers sont générés automatiquement par une
   action GitHub de traduction. Ne les modifiez jamais manuellement ; apportez les modifications aux fichiers de leçon
   de premier niveau uniquement.
3. **Aucun modèle obsolète.** Utilisez **`gpt-5.1`** pour la conversation/l’évaluation et **`gpt-5-codex`** pour le codage.
   N’introduisez **pas** de `gpt-4o`, `gpt-4.1`, ni aucun modèle retiré, et n’utilisez pas *GitHub Models*
   (retiré le 30 juillet 2026) — tous les modèles sont fournis via Microsoft Foundry. Les modèles sont retirés selon le
   [calendrier publié par Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   au 10 décembre 2026, `gpt-5-codex` est retiré le 17 mars 2027 et `gpt-5.1` le 13 juillet 2027. L’exécution hebdomadaire de
   `check_model_lifecycle.py` avertit 180 jours à l’avance et échoue 60 jours à l’avance. Dans ce cas, déployez le
   modèle de remplacement, modifiez les valeurs par défaut, les fichiers `.env.example` de `azure.yaml` et la documentation ensemble, puis répétez les
   vérifications en direct des leçons avant la fusion.
4. **Utilisez la surface actuelle du SDK.** Les exemples ciblent les packages de composants Agent Framework épinglés dans `requirements.txt`
   avec `FoundryChatClient` et l’API **Responses**. Ne réintroduisez pas les anciens
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` modèles.
5. **Gardez la terminologie à jour**: *Microsoft Foundry* (et non « Azure AI Foundry »), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agent hébergé sur votre propre cluster AKS (BYO AKS, préversion)*.

## Configuration

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Prérequis : **Python 3.12+**, l’ **Azure CLI**, et l’accès à un projet **Microsoft Foundry** avec un modèle de série GPT-5 déployé. Le fichier README de chaque leçon indique ses propres prérequis et les variables d’environnement
dont il a besoin
le cas échéant, consultez le (fichier de niveau de la leçon `.env.example` le cas échéant).

## Exécution des exemples

La plupart des exemples de la leçon 2 lancent une instance locale de **DevUI** sur un port dédié (par exemple, de 8090 à 8096); le serveur A2A de la leçon 7 écoute sur le port 9000. Consultez la docstring de chaque exemple
et son README pour connaître la commande exacte/et le port. Comme les exemples appellent des points de terminaison Foundry en direct, ils ont besoin d’un
valide et de `.env` Valider les modifications `az login`.

## Utilisez les commandes de

validation du README [Exécutez chaque suite de tests de contrat Python dans l’environnement qui lui est propre](./README.md#validate-the-samples).
Le contrôle statique `requirements.txt`.

- **doit réussir avant la validation (compile en octets chaque exemple.):** Dans Windows PowerShell :
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Liens Markdown
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **La CI vérifie tous les fichiers Markdown source avec lychee. Vérifiez les ancres locales hors ligne:** et les liens publics avec
  Les tests de contrat hors ligne `.github/lychee.toml`.
- **font échouer la compilation si un:** `tests/test_repository_contracts.py` azd
  `azure.yaml` pointe vers un projet, un point d’entrée ou un Dockerfile manquant, lit une variable qui n’est documentée dans aucun README ou
  `.env.example` fichier, ou si une suite de tests est absente de la matrice CI. Ils analysent également les sources à la recherche de
  modèles retirés, d’anciens clients, de points de terminaison GitHub Models et d’identifiants en direct ou de secrets. Leurs
  messages indiquent le fichier et la règle, jamais la valeur détectée.
- **Définitions azd et commandes documentées:** Le travail CI installe les extensions azd répertoriées `manifests` dans
  , exécute `.github/azd-extensions.txt`sur chaque `azd ai agent doctor --local-only` qu’il `azure.yaml` trouve, et exécute
  , qui vérifie les exemples Markdown et les actions `python .github/scripts/check_azd_docs.py`GitHub
  à la recherche de `run:` commandes, sous-commandes et options absentes de la version installée de l’interface de ligne de commande. Les demandes de tirage utilisent les versions épinglées d’azd et des `azd` extensions ; l’exécution hebdomadaire utilise également la version la plus récente
  ; ainsi, toute modification en amont est détectée avant qu’elle n’atteigne les apprenants. Placez
  sur la ligne précédant un bloc de code pour exempter un exemple délibéré d’une commande retirée. (`azd ext install
  microsoft.foundry`)En local, installez les mêmes extensions, puis exécutez le script depuis la racine du dépôt.
  `docs-check: skip` Cycle de vie des modèles
  lors des exécutions hebdomadaires et manuelles
- **mais pas lors des demandes de tirage, car il lit:** Microsoft Learn (et trouve chaque nom de modèle utilisé dans les
  sources, puis le compare au calendrier de retrait de Learn. Il émet un avertissement 180 jours avant le retrait et échoue), `python .github/scripts/check_model_lifecycle.py` 60 jours avant, ou dès qu’un modèle est retiré. Les modèles interdits par le cours sont ignorés.
  Test rapide
  peut invoquer un déploiement existant hébergé, avec une invite par défaut ou un banc d’essai géré
- **sur:** `.github/workflows/smoke-test-hosted-agent.yml` , avec OIDC
  Aucun identifiant ni déploiement Azure n’est nécessaire pour les vérifications des demandes de tirage. La leçon sur l’hébergement AKS (`workflow_dispatch` (leçon 8) `main`est couverte uniquement hors ligne : tests unitaires et).
  La CI découvre automatiquement les fichiers
  (et les définitions) , si bien que les nouveaux exemples sont couverts sans modifier le flux de travail. Une nouvelle suite de tests `azd ai agent doctor --local-only`.

dans un dossier `.py` à côté d’un `azure.yaml` nécessite une entrée dans la matrice ; le test de contrat échoue tant qu’elle n’est pas ajoutée. Ne validez pas de code qui échoue aux
Conventions de validation (Rédigez des validations ciblées avec des messages clairs et à l’impératif. `tests/` Ajoutez la mention de co-auteur aux validations assistées par un agent : `requirements.txt`) - Ne validez pas les caches générés, les environnements virtuels ou les fichiers
`python-samples` ignorés par git
`py_compile`.

## Où apporter des modifications précises

- Modification
- Emplacement
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
Récit du cours `.env` texte des leçons (uniquement dans les sources — jamais).

## Code exécutable

| Dépendances | fichiers |
|--------|----------|
| conservez les versions épinglées / . Dependabot ouvre des mises à jour groupées chaque semaine ; ne les fusionnez que si le flux de validation du cours réussit | `lesson-*/README.md` (Documentation des variables d’environnement `translations/`) |
| , au niveau de la leçon | `lesson-*/**.py`, `setup_vector_store.py` |
| CI | `requirements.txt` contrôle statique (Compétences du cours pour les assistants IA)dans le dépôt |
| script de validation | `.env.example`les scripts de validation `.env.example` |
| workflow / tests hors ligne | `.github/workflows/` |
| CI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->