# Leçon 9 : Optimiser votre agent avec Agent Optimizer (aperçu)

Dans [la leçon 3](../lesson-3-agent-evals/README.md) vous avez évalué un agent. Maintenant, vous laissez Microsoft
Foundry **l’améliorer pour vous**. L’ **optimiseur d’agent** exécute votre agent sur un petit jeu de tests,
évalue les réponses, propose de meilleures configurations, les évalue également et vous indique laquelle a gagné.
Vous examinez la configuration gagnante, vous l’appliquez et vous redéployez l’agent.

> **Aperçu.** L’optimiseur d’agent et la commande `azd ai agent optimize` sont en **version préliminaire**
> (Documentation Microsoft Learn vérifiée le 10 décembre 2026). Pour vous, cela signifie que les commandes, les indicateurs et les sorties peuvent
> changer d’une version à l’autre. Les
> [Conditions d’utilisation supplémentaires des versions préliminaires de Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> s’appliquent, et votre abonnement doit peut-être être autorisé à l’utiliser (Learn signale une erreur HTTP 400 avec
> `optimize` comme « abonnement non autorisé »). Épinglez les versions de vos outils et relisez
> `azd ai agent optimize --help` avant de vous fier à un indicateur. Chaque exécution **appelle vos modèles et votre
> agent**, et entraîne donc des frais.

> **Ce qui a été validé dans ce dépôt.** Exécuté en direct le 10 décembre 2026 avec `azd` 1.40.2 et
> `azure.ai.agents` 1.3.1 : init, deploy, invoke, `optimize` (indicateurs directs, `gpt-5.1` pour les deux
> modèles, 2 candidats), `status`, `status --candidate`, `list`, `download`, `apply`, le
> redéploiement, puis l’invocation du candidat gagnant, ainsi que les commandes de nettoyage (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Non vérifié en direct:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ni `cancel` sur une tâche en cours d’exécution
> (l’annulation d’une tâche terminée renvoie une erreur). Les tests hors ligne vérifient les commandes, les indicateurs et les fichiers d’exemple.

## Objectifs pédagogiques

À la fin de cette leçon, vous saurez :

- Expliquer ce que l’optimiseur d’agent modifie (les instructions, les descriptions des outils, le modèle) et ce qu’il
  ne modifie jamais (votre code, la logique des outils, les types de paramètres).
- Rendre un agent hébergé **prêt pour l’optimiseur** avec `load_config()` et un dossier `.agent_configs/baseline/` .
- Écrire un petit jeu de données d’évaluation avec des critères au niveau des tâches et exécuter le cycle : référence, jeu de données,
  évaluateur, objectif, candidats, état, application ou déploiement, téléchargement, annulation et liste.
- Lire le tableau des résultats et déterminer si une hausse du score est réelle.
- Choisir entre **l’optimisation,**, **la modification des instructions vous-même** et **l’exécution d’une évaluation de la leçon 3**.

---

## Prérequis

1. [Leçon 3](../lesson-3-agent-evals/README.md) (évaluations) et
   [Leçon 4](../lesson-4-agentdeployment/README.md) (vous avez déployé un agent hébergé à partir du code source).
2. Un projet Microsoft Foundry dans une région où
   [les agents hébergés sont disponibles](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   L’optimisation des agents hébergés est disponible partout où ces agents le sont, sauf dans la région Norvège Est.
3. Rôles : **Foundry User** sur le projet (pour déployer, invoquer et exécuter des optimisations). La création d’un
   projet ou d’un déploiement de modèle nécessite des rôles supplémentaires, comme (Owner, ou Contributor accompagné d’un rôle permettant l’attribution de rôles).
4. Un **`gpt-5.1` déploiement** dans le projet. Cette leçon l’utilise pour l’agent, le *modèle d’évaluation*
   (évalue les réponses) et le *modèle d’optimisation* (rédige les candidats). Utilisez `gpt-5.1` le même modèle
   pour les trois. [Vérifiez le](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   calendrier de retrait des modèles
5. avant de planifier l’utilisation d’un modèle. (`az login`), **Outils : Azure CLI (`azd`) 1.40.2** Azure Developer CLI
   **`azure.ai.agents` 1.3.1** et l’extension (`azd extension install azure.ai.agents`), Python 3.12 ou version ultérieure.
6. **Coût.** Une exécution avec 8 tâches, 1 évaluateur et 2 candidats évalue l’agent sur
   (1 référence + 2 candidats) × 8 lignes, et le juge note chaque réponse. La formule d’estimation de Learn
   se trouve dans [Coût et utilisation des jetons d’Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ni l’estimation ni le montant affiché dans le portail ne constituent une limite de dépenses. Supprimez ce que vous créez ; (voir
   [Nettoyage](#clean-up)).

> **La sécurité d’abord.** Pendant une exécution, l’optimiseur **appelle réellement les outils de votre agent**, avec les
> autorisations de l’agent. N’optimisez jamais un agent dont les outils écrivent, envoient ou suppriment des données dans un
> système réel. Les outils de cette leçon ne font que lire des données fictives conservées en mémoire.

---

## 1. Ce que fait l’optimiseur (et ce qu’il ne fait pas)

Vous fournissez à l’optimiseur une **configuration de référence** (la configuration actuellement chargée par votre agent), un **jeu de données**
(des tâches avec leurs vérifications), **des évaluateurs** (la méthode de notation) et un **objectif**. Il exécute ensuite une boucle :

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Il modifie | Il ne modifie pas |
| --- | --- |
| **Les instructions** (`instructions.md`) | Votre code Python, votre framework ou votre adaptateur d’hébergement |
| **Les descriptions des outils** et les descriptions des paramètres (`tools.json`) | La logique des outils, les types de paramètres, les valeurs par défaut et les champs obligatoires |
| **Les compétences** (un dossier `skills/` , agents hébergés uniquement ; non utilisé dans cette leçon) | Vos données, vos sources de connaissances ou votre infrastructure |
| **Le modèle** (uniquement si vous lui fournissez d’autres déploiements à explorer `--target-model`) | Le jeu de données et les évaluateurs |

Votre agent appelle `load_config()` au démarrage. En l’absence d’exécution active, l’agent renvoie la configuration de référence ; pendant une
exécution, le service associe le *même code* à un candidat ; vous n’avez donc jamais à modifier le code pour en essayer un.

### Quel type d’agent ?

La présentation de Learn indique que les **agents basés sur des invites** s’optimisent depuis le portail Foundry, dans (l’onglet **Optimiser**
,) et que les **agents hébergés** s’optimisent depuis Azure Developer CLI. Cette leçon utilise l’interface CLI ; la cible est donc
un petit **agent hébergé**. Les agents basés sur des invites ne nécessitent aucune modification du code et le portail affiche une estimation des coûts
avant la soumission. C’est une bonne raison d’essayer le portail ultérieurement pour un agent basé sur une invite
([Démarrage rapide : optimiser un agent basé sur une invite](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimiser, modifier manuellement ou évaluer ?

| Situation | À utiliser |
| --- | --- |
| Vous ne savez pas encore si l’agent est performant | Une [évaluation de la leçon 3](../lesson-3-agent-evals/README.md) d’abord. Optimiser sans disposer d’une référence fiable est une perte d’argent. |
| Un défaut bien précis (ton inadapté, règle manquante) | Modifiez les instructions vous-même. C’est plus rapide et gratuit. |
| De nombreuses petites faiblesses dans plusieurs tâches, ou vous souhaitez comparer équitablement plusieurs reformulations et modèles | L’optimiseur : il teste chaque candidat sur le même jeu de données. |
| La faiblesse vient du code de l’outil, des données ou de la récupération d’informations | Corrigez le code ou les données. L’optimiseur ne modifie que ce que lit le modèle. |
| L’agent obtient déjà un score proche du maximum | Aucun gain à espérer : selon Learn, les gains inférieurs à 0,03 relèvent du « bruit ». |

---

## 2. L’exemple : un agent d’accueil volontairement médiocre

`onboarding-agent/` est un petit agent hébergé pour une entreprise fictive (Contoso). Il dispose de trois outils
en lecture seule (pour rechercher des collègues, trouver un parcours de formation et obtenir une liste de vérification). Sa configuration de référence est faible à dessein, afin que l’optimiseur ait quelque chose à corriger :
L’agent a besoin d’un objectif à atteindre :

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` constitue toute l’intégration :

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Comme les instructions de référence imposent « dix mots ou moins », l’agent ne peut ni énumérer une liste de vérification ni
renvoyer du code fonctionnel. Son exhaustivité au regard de chaque critère de tâche `ground_truth` est donc faible. C’est cette lacune que l’optimiseur comble.

### Le jeu de données

Un jeu de données est un fichier **JSONL**: contenant une tâche par ligne, avec un identifiant `name`unique, un `query`et éventuellement des critères
`criteria` (au niveau de chaque tâche, chacun comprenant un `name` et un critère précis et vérifiable `instruction`). Les évaluateurs sélectionnés sont exécutés pour chaque
tâche ; les critères ajoutent des vérifications propres à chacune.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Limitez-vous à 3 à 10 tâches pendant l’apprentissage. Incluez des cas limites, comme (un sujet inconnu ou une demande hors périmètre
;)car c’est dans ces situations que les instructions médiocres échouent.

---

## 3. Mise en pratique

Exécutez toutes les commandes depuis `lesson-9-agent-optimizer`. Utilisez un nom d’agent **nouveau et unique**. Les agents Foundry
ont un nom unique au sein d’un projet ; réutiliser un nom crée donc une nouvelle version de cet agent.

### Étape 1. Créer le projet azd et déployer la configuration de référence

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Constat : la configuration de référence répond brièvement, en dix mots ou moins.*

> Si `init` indique que vous n’êtes pas connecté ou tente de cloner un modèle depuis GitHub, exécutez la commande dans
> un dépôt Git (votre clone de ce cours) et réessayez ; avec `--debug` cela a fonctionné dans notre cas lorsque
> l’appel simple échouait. Il s’agissait d’un problème de connexion intermittent dans notre environnement, et non d’un comportement documenté.

### Étape 2. Exécuter l’optimiseur

La forme la plus simple transmet directement le jeu de données et les évaluateurs. `builtin.task_adherence` détermine
si l’agent a fait ce qui était demandé ; `builtin.response_completeness` compare chaque réponse à la
ligne du jeu de données `ground_truth`, ce qui révèle qu’une configuration de référence est trop laconique.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Indicateur | Signification |
| --- | --- |
| `--dataset` | Fichier JSONL local ou jeu de données enregistré, par exemple `name:version`. |
| `--evaluator` | Évaluateur intégré ou personnalisé. Répétez l’indicateur pour en ajouter d’autres. |
| `--eval-model` | Modèle qui **évalue** les réponses. |
| `--optimize-model` | Modèle qui **rédige** les candidats (`gpt-5.1` dans ce cours). Obligatoire. |
| `--goal` | `improve_quality` (par défaut) ou `reduce_cost`. |
| `--max-candidates` | Nombre de candidats à générer. Selon Learn, 2 candidats prennent environ 5 à 10 minutes ; la valeur par défaut est 5. |
| `--target-model` | Autres déploiements à explorer comme modèle de service. À utiliser avec `--goal reduce_cost`. Un modèle identique à celui que l’agent utilise actuellement est écarté. |
| `--no-wait` | Soumettre et renvoyer l’identifiant de l’opération au lieu d’attendre. |

> `azd` La version 1.40.2, avec `azure.ai.agents` 1.3.1 **rejette l’ancien agent `eval.yaml`**. Si vos
> anciennes notes le mentionnent, créez une évaluation avec `azd ai eval init` (voir
> [Créer un jeu de données et des évaluateurs pour l’évaluation](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> et transmettez `--eval <name>`, ou utilisez `--config` un fichier de requête d’optimisation.

### Étape 3. Suivre l’exécution

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Avec 2 candidats et 8 tâches, une exécution prend environ 8 à 16 minutes. Un candidat peut afficher `-`
si la recherche s’interrompt avant la fin de sa validation ; l’exécution réussit tout de même.

### Étape 4. Examiner un candidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Étape 5. Appliquer le candidat gagnant, examiner les différences et redéployer

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` écrit le candidat dans `.agent_configs/<candidate-id>/` puis `azd deploy` le déploie.
`azd ai agent optimize deploy --candidate <candidate-id>` crée directement la version via l’API sans toucher à vos fichiers. Learn recommande
cette méthode, puis `apply` de procéder ainsi `deploy` pour tout ce qui dépasse un simple
test, afin que la modification puisse être examinée et soit présente dans le contrôle de code source.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Étape 6. Comparer les résultats de référence et optimisés

Invoquez de nouveau la même question et comparez le résultat à celui de l’étape 1.

### Étape 7. Gérer les exécutions

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` ne fonctionne que tant qu’une tâche est en attente ou en cours d’exécution. `download` récupère un fichier qu’un candidat
déclare (par exemple un rapport d’analyse de trace); récupérez les chemins avec
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Lire les résultats

Exécution réelle effectuée lors de la validation (8 tâches, 2 évaluateurs, `--max-candidates 2`, environ 16 minutes):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Comment interpréter les résultats :

- Le score est un résultat composite compris entre 0,0 et 1,0. Learn considère les gains inférieurs à 0,03 comme du bruit. Ce gain
  (+0.28) est important, mais il concerne **8 tâches**, considérez-le donc comme un signal, pas comme une preuve.
- **Coût par tâche** compte. Le gagnant coûte environ 2,7 fois plus par tâche que la référence.
- **Examinez les différences avant le déploiement.** Les instructions gagnantes sont passées d’une ligne à environ 66
  et contiennent des noms et des réponses cités tirés du jeu de données. Cela constitue du **surapprentissage sur votre jeu de test**.
  Testez à nouveau l’agent appliqué sur des tâches que l’optimiseur n’a jamais vues (un fichier réservé aux tests, ou une évaluation de la leçon 3
  évaluation) avant de le déployer.
- Si tous les candidats obtiennent un score inférieur à celui de la référence, ne les déployez pas. C’est un résultat valide.
- Lorsque la référence obtient déjà un score de 1,0, le processus s’arrête prématurément (« tous les candidats obtiennent déjà
  des scores parfaits »). Deux exécutions de validation l’ont montré : une référence qui satisfait déjà le critère d’évaluation
  ne laisse rien à améliorer à l’optimiseur ; rendez donc le jeu de données plus difficile ou renoncez à l’optimisation.

Constats pratiques issus de la validation :

- `builtin.task_adherence` à lui seul a obtenu un score de 1,0 avec une référence concise, car l’agent a bien suivi ses
  propres instructions. L’ajout de `builtin.response_completeness` ainsi qu’un `ground_truth` par ligne a permis de
  mettre en évidence la faiblesse. Choisissez des évaluateurs qui mesurent ce que vous souhaitez améliorer.
- Dans les résultats téléchargés par tâche, les justifications du juge ne citaient pas le niveau de la tâche
  `criteria`, ne vous fiez donc pas à elles seules ; utilisez `ground_truth` et des évaluateurs.
- Lors d’une exécution, le candidat utilisant uniquement des outils a obtenu un score inférieur à celui de la référence. Les candidats peuvent être moins bons.
- `apply` écrit `.agent_configs/<candidate>/`, un dossier de sauvegarde et définit `baseline_opt_<job>` sous le service
  `OPTIMIZATION_CANDIDATE_ID` dans `env` , ce qui permet à `azure.yaml`de choisir le candidat après
  `load_config()` la sélection du candidat `azd deploy <service-name>`.
- La CLI réécrit `metadata.yaml` à l’aide de la clé `tool_file` (au singulier).
- `azd ai agent init` a écrit le point de terminaison de votre projet dans `azure.yaml`; ne suivez pas ce fichier dans le contrôle de code source.

---

## Nettoyage

Les exécutions de l’optimiseur laissent des ressources dans votre projet. Supprimez-les une fois terminé :

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Exécutez-le depuis le dossier du projet azd. `<service-name>` est la clé sous `services:` dans `azure.yaml`,
qui peut différer de celle de l’agent déployé `name:`. azd rejette un nom d’agent qui n’est pas également un nom de
service. Conservez `--force` une fois l’agent appelé : sans cela, le service peut répondre par
HTTP 409, car les sessions empêchent la suppression.

L’agent n’est pas le seul élément créé. Chaque tâche enregistre également une **évaluation**
(`agent_optimization_eval_...`), un `opt-inline-...` **jeu de données**, et un `eval-data-<timestamp>`
jeu de données pour chaque exécution d’évaluation. Lors de la validation de cette leçon, trois tâches ont laissé 3 évaluations et
43 jeux de données (40 exécutions d’évaluation). Les commandes d’évaluation proviennent de l’extension `azure.ai.evaluations`
et les commandes de jeu de données de l’extension distincte `azure.ai.dataset` . Toutes deux sont en version
**bêta**, et le package `microsoft.foundry` n’inclut ni l’une ni l’autre. Installez-les, puis supprimez les
éléments restants depuis le dossier du projet azd :

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

La suppression d’une évaluation supprime ses exécutions, mais pas ses jeux de données ; supprimez donc les deux. Le préfixe `eval-data-`
est également utilisé pour les jeux de données laissés par d’autres `azd ai eval` flux de travail, par exemple dans
[la leçon 13](../lesson-13-agent-cicd/README.md). Ouvrez donc un jeu de données et vérifiez ses lignes ainsi que sa date de création
avant de le supprimer à l’aide du préfixe. Il n’existe aucune commande `optimize delete` dans la version 1.3.1 ; les tâches restent donc dans l’
`optimize list` historique.

---

## Dépannage

| Symptôme | Cause probable | Solution |
| --- | --- | --- |
| `optimize` renvoie HTTP 400 | Abonnement non autorisé pour la version préliminaire | Demandez un accès à votre contact Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Un agent hérité `eval.yaml` ou un fichier `--config` avec une clé de premier niveau `agent` Utilisez des indicateurs, | ou un fichier de requête d’optimisation actuel. `--eval`ou un fichier de requête d’optimisation actuel. |
| `a dataset is required` / `at least one evaluator is required` | Élément manquant `--dataset` ou `--evaluator` | Fournissez les deux. |
| `optimization_model ... required` | Aucun `--optimize-model` | Transmettez un modèle `gpt-5.1` déployé. |
| Aucune configuration trouvée au démarrage | `.agent_configs/baseline` n’est pas déployé | Conservez le dossier à côté de `main.py` et hors de `.agentignore`. |
| Tâche bloquée | Problème de service | `azd ai agent optimize cancel <operation-id>` et réessayez. |
| HTTP 429 | Quota de modèle partagé | Patientez et réessayez ; utilisez moins de lignes et de candidats. |

---

## Sources

- [Qu’est-ce que l’optimiseur d’agent ?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Préparez votre agent pour l’optimisation](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimiser les instructions, les compétences, les outils et les modèles d’un agent](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Créer un jeu de données d’évaluation et des évaluateurs](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Coût et utilisation des jetons de l’optimiseur d’agent](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Démarrage rapide : optimiser un agent hébergé](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Étapes suivantes

- Retour à [Leçon 3 : Évaluations d’agent](../lesson-3-agent-evals/README.md) pour créer des évaluateurs plus performants.
- Passer à [Leçon 12 : Surveillance en production](../lesson-12-production-monitoring/README.md) pour surveiller l’agent optimisé en production.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->