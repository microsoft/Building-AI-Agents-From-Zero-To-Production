# AGENTS.md

Guide à l’intention des agents de codage IA (et des contributeurs humains) qui travaillent dans ce dépôt&#46; Si vous êtes un
agent automatisé qui apporte des modifications ici, lisez d’abord ce fichier et suivez ses consignes&#46;

## Présentation de ce dépôt

**Building AI Agents from Zero to Production** est un cours de formation Microsoft&#46; Il apprend aux développeurs
à concevoir, créer, évaluer, déployer et exploiter des agents IA sur **Microsoft Foundry** à l’aide de
**Microsoft Agent Framework (MAF)**. Le contenu est organisé sous forme d’une série de leçons, chacune avec un
`README.md` et des exemples Python exécutables&#46;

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

Documentation à la racine &#58; `README.md` (commencez ici), `MIGRATION-GUIDE.md` (détails de la migration du SDK), `CHANGELOG.md`.

## Règles d’or

1. **Ne validez jamais de secrets.** Seuls les fichiers `*.env.example` sont suivis par Git ; les vrais fichiers `.env` sont
   ignorés par Git&#46; Ne codez pas en dur des points de terminaison, des clés, des jetons ou des chaînes de connexion dans les exemples ou la documentation&#46;
2. **Ne touchez pas à `translations/` ni à `translated_images/`.** Ces fichiers sont générés automatiquement par une
   action GitHub de traduction&#46; Ne les modifiez jamais manuellement ; apportez uniquement les modifications à la source dans les fichiers de leçon
   de premier niveau&#46;
3. **Pas de modèles obsolètes.** Utilisez **`gpt-5.1`** pour le chat/l’évaluation et **`gpt-5-codex`** le codage&#46;
   N’ **introduisez** pas `gpt-4o`, `gpt-4.1`ni aucun modèle retiré, et n’utilisez pas *GitHub Models*
   (retiré le 30 juillet 2026) — tous les modèles sont fournis via Microsoft Foundry&#46; Les modèles sont retirés selon le
   [calendrier publié par Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   au 10 décembre 2026, `gpt-5-codex` est retiré le 17 mars 2027 et `gpt-5.1` le 13 juillet 2027&#46; L’exécution hebdomadaire de
   `check_model_lifecycle.py` avertit 180 jours à l’avance et échoue 60 jours à l’avance&#46; Dans ce cas, déployez le
   remplaçant, modifiez les valeurs par défaut, les `.env.example` fichiers `azure.yaml` et la documentation ensemble, puis répétez les
   vérifications en direct des leçons avant la fusion&#46;
4. **Utilisez la surface actuelle du SDK.** Les exemples ciblent les packages de composants Agent Framework épinglés dans `requirements.txt`
   avec `FoundryChatClient` et l’API **Responses**. Ne réintroduisez pas les anciens modèles
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` de programmation&#46;
5. **Utilisez la terminologie actuelle**: *Microsoft Foundry* (et non « Azure AI Foundry »), *Microsoft Agent
   Framework*, *Agents hébergés*, *Hôtes de capacités*, *Microsoft Toolbox*, *MCP / MCP hébergé*, *A2A*,
   *agent hébergé sur votre propre cluster AKS (BYO AKS, en préversion)*.

## Configuration

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Prérequis &#58; **Python 3.12+**, l’ **Azure CLI**, et l’accès à un projet **Microsoft Foundry** avec un modèle de la série GPT&#45;5 déployé&#46; Le README de chaque leçon indique ses propres prérequis et les variables d’environnement
dont
elle a besoin (voir le document de la leçon `.env.example` le cas échéant).

## Exécution des exemples

La plupart des exemples de la leçon 2 lancent une **DevUI** locale sur un port dédié (par exemple 8090–8096); le serveur A2A
de la leçon 7 écoute sur le port 9000&#46; Consultez la docstring de chaque exemple/et son README pour connaître la commande exacte
et le port&#46; Comme les exemples appellent des points de terminaison Foundry actifs, ils nécessitent un `.env` valide et `az login`.

## Validation des modifications

Utilisez les [commandes de validation indiquées dans le README](./README.md#validate-the-samples).
Exécutez chaque suite de tests de contrat Python dans l’environnement qui lui est propre&#46; `requirements.txt`.

- **Vérification statique (doit réussir avant la validation):** Compilez en bytecode chaque exemple&#46;
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Dans Windows PowerShell &#58;
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Liens Markdown:** La CI vérifie tout le Markdown source à l’aide de lychee&#46; Vérifiez les ancres locales hors ligne
  et les liens publics avec `.github/lychee.toml`.
- **Tests de contrat hors ligne:** `tests/test_repository_contracts.py` fait échouer la compilation lorsqu’un fichier azd
  `azure.yaml` pointe vers un projet, un point d’entrée ou un Dockerfile manquant, lit une variable non documentée dans un README ou un
  `.env.example` autre document, ou lorsqu’une suite de tests manque dans la matrice CI&#46; Il analyse également les sources à la recherche de
  modèles retirés, de clients hérités, de points de terminaison GitHub Models et d’identifiants actifs ou de secrets&#46; Ses
  messages indiquent le fichier et la règle, jamais la valeur correspondante&#46;
- **Définitions azd et commandes documentées:** le `manifests` travail CI installe les extensions azd répertoriées
  dans `.github/azd-extensions.txt`, exécute `azd ai agent doctor --local-only` pour chaque élément `azure.yaml` qu’il
  trouve, et exécute `python .github/scripts/check_azd_docs.py`, qui vérifie les exemples Markdown et les
  GitHub Actions `run:` pour repérer les `azd` commandes, sous&#45;commandes et options absentes de l’interface CLI installée&#46; Les demandes de tirage utilisent les versions épinglées d’azd et des
  extensions ; la planification hebdomadaire utilise également la version la plus récente
  , afin qu’une modification en amont y soit détectée avant d’atteindre les apprenants&#46; Placez (`azd ext install
  microsoft.foundry`)sur la ligne précédant un bloc de code pour exclure un exemple délibéré d’une commande retirée&#46;
  `docs-check: skip` En local, installez les mêmes extensions, puis exécutez le script depuis la racine du dépôt&#46;
  Cycle de vie des modèles
- **selon la planification hebdomadaire et lors des exécutions manuelles:** pas lors des demandes de tirage, car il lit (Microsoft Learn
  repère chaque nom de modèle utilisé dans les), `python .github/scripts/check_model_lifecycle.py` sources et le compare au calendrier de retrait de Learn&#46; Il émet un avertissement 180 jours avant le retrait et échoue
  60 jours avant, ou dès qu’un modèle est retiré&#46; Les modèles interdits par le cours sont ignorés&#46;
  Test de fumée
- **peut invoquer un déploiement existant d’agent hébergé, d’invite:** `.github/workflows/smoke-test-hosted-agent.yml` par défaut ou de banc d’essai géré
  sur (`workflow_dispatch` , avec OIDC `main`Les vérifications des demandes de tirage ne nécessitent ni identifiants Azure ni déploiements&#46; La leçon sur l’hébergement AKS).
  &#40;leçon 8&#41;
  (est couverte uniquement hors ligne &#58; tests unitaires et) La CI découvre automatiquement les `azd ai agent doctor --local-only`.

fichiers et les `.py` définitions, de sorte que les nouveaux exemples sont couverts sans modifier `azure.yaml` le workflow&#46; Une nouvelle suite de tests
dans un (dossier situé à côté d’un `tests/` nécessite une entrée dans la `requirements.txt`) matrice ; le test de contrat échoue tant qu’elle n’y est pas ajoutée&#46; Ne validez pas de code qui échoue aux
`python-samples` Conventions de validation
`py_compile`.

## Rédigez des validations ciblées avec des messages clairs et à l’impératif&#46;

- Ajoutez la mention de co&#45;auteur aux validations assistées par un agent &#58;
- &#45; Ne validez pas les caches générés, les environnements virtuels ni les fichiers
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
&#45; Ne validez pas les fichiers `.env` ignorés par Git (Emplacement des modifications spécifiques).

## Modification

| Emplacement | Récit du cours |
|--------|----------|
| texte des leçons / source uniquement — jamais | `lesson-*/README.md` (Code exécutable `translations/`) |
| Dépendances | `lesson-*/**.py`, `setup_vector_store.py` |
| fichiers | `requirements.txt` conservez les versions épinglées (&#46; Dependabot ouvre des demandes de mise à jour groupées chaque semaine ; ne les fusionnez que si le workflow de validation du cours réussit)Documentation des variables d’environnement |
| , au niveau de la leçon | `.env.example`CI `.env.example` |
| vérification statique / Compétences du cours pour les assistants IA | `.github/workflows/` |
| Compétences du cours pour les assistants IA | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->