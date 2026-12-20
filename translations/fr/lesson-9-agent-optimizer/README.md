# Leçon 9 : Optimisez votre agent avec Agent Optimizer (aperçu)

Dans [la leçon 3](../lesson-3-agent-evals/README.md) vous avez évalué un agent. Maintenant, vous laissez Microsoft
Foundry **l'améliorer pour vous**. L' **optimiseur d'agent** exécute votre agent sur un petit jeu de test,
évalue les réponses, propose de meilleures configurations, les évalue à leur tour et vous indique laquelle a gagné.
Vous examinez la configuration gagnante, l'appliquez et redéployez.

> **Aperçu.** L'optimiseur d'agent et la commande `azd ai agent optimize` sont en **version préliminaire**
> (Microsoft Learn consulté le 10 décembre 2026). Pour vous, cela signifie que les commandes, les options et la sortie peuvent
> changer d'une version à l'autre ; les
> [Conditions d’utilisation supplémentaires pour les aperçus Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> s'appliquent, et votre abonnement devra peut-être être autorisé à l'utiliser (Learn signale une erreur HTTP 400 avec
> `optimize` comme « abonnement non autorisé »). Épinglez les versions de vos outils et relisez
> `azd ai agent optimize --help` avant de vous fier à une option. Chaque exécution **fait appel à vos modèles et à votre
> agent**, et entraîne donc des frais.

> **Ce qui est validé dans ce dépôt.** Exécution réelle le 10 décembre 2026 avec `azd` 1.40.2 et
> `azure.ai.agents` 1.3.1 : init, deploy, invoke, `optimize` (options directes, `gpt-5.1` pour les deux
> modèles, 2 candidats), `status`, `status --candidate`, `list`, `download`, `apply`, un
> redéploiement suivi d'un invoke du gagnant, ainsi que les commandes de nettoyage (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Non vérifié en exécution réelle:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, et `cancel` sur une tâche en cours
> (cancel sur une tâche terminée renvoie une erreur). Les tests hors ligne vérifient les commandes, les options et les fichiers d'exemple.

## Objectifs d’apprentissage

À la fin de cette leçon, vous serez en mesure de :

- Expliquer ce que l'optimiseur d'agent modifie (les instructions, les descriptions des outils, le modèle) et ce qu'il
  ne modifie jamais (votre code, la logique des outils, les types de paramètres).
- Rendre un agent hébergé **prêt pour l'optimiseur** avec `load_config()` et un dossier `.agent_configs/baseline/` .
- Écrire un petit jeu de données d'évaluation avec des critères au niveau des tâches et exécuter la boucle : référence, jeu de données,
  évaluateur, objectif, candidats, état, application ou déploiement, téléchargement, annulation et liste.
- Lire le tableau de résultats et déterminer si le gain de score est réel.
- Choisir entre **l'optimisation**, **la modification des instructions vous-même** et **l'exécution d'une évaluation de la leçon 3**.

---

## Prérequis

1. [Leçon 3](../lesson-3-agent-evals/README.md) (évaluations) et
   [Leçon 4](../lesson-4-agentdeployment/README.md) (vous avez déployé un agent hébergé à partir du code source).
2. Un projet Microsoft Foundry dans une région où
   [les agents hébergés sont disponibles](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   L'optimisation des agents hébergés est disponible partout où ils le sont, à l'exception de Norway East.
3. Rôles : **Foundry User** sur le projet (pour déployer, invoquer et exécuter des optimisations). La création d'un
   projet ou d'un déploiement de modèle nécessite des autorisations supplémentaires : (Owner, ou Contributor avec un rôle d'attribution de rôles).
4. Un **`gpt-5.1` déploiement** dans le projet. Cette leçon l'utilise pour l'agent, le *modèle d'évaluation*
   (évalue les réponses) et le *modèle d'optimisation* (rédige les candidats). Utilisez `gpt-5.1` pour les trois.
   Consultez le [calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   avant de planifier l'utilisation d'un modèle.
5. Outils : Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** et l'extension
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12 ou version ultérieure.
6. **Coût.** Une exécution avec 8 tâches, 1 évaluateur et 2 candidats évalue l'agent sur
   (1 référence + 2 candidats) x 8 lignes, et l'évaluateur note chaque réponse. La formule d'estimation de Learn
   se trouve dans [Coût et utilisation des jetons d'Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ni l'estimation ni le chiffre affiché dans le portail ne constituent une limite de dépenses. Supprimez ce que vous créez (voir
   [Nettoyage](#clean-up)).

> **La sécurité avant tout.** Pendant une exécution, l'optimiseur **appelle réellement les outils de votre agent**, avec les
> autorisations de l'agent. N'optimisez jamais un agent dont les outils écrivent, envoient ou suppriment des données dans un
> système réel. Les outils de cette leçon lisent uniquement des données fictives en mémoire.

---

## 1. Ce que fait l'optimiseur (et ce qu'il ne fait pas)

Vous fournissez à l'optimiseur une **référence** (la configuration chargée actuellement par votre agent), un **jeu de données**
(des tâches avec des vérifications), **des évaluateurs** (la façon de noter) et un **objectif**. Il exécute ensuite une boucle :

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
| **Les instructions** (`instructions.md`) | Votre code Python, votre framework ou votre adaptateur d'hébergement |
| **Les descriptions des outils** et les descriptions des paramètres (`tools.json`) | La logique des outils, les types de paramètres, les valeurs par défaut et les champs obligatoires |
| **Les compétences** (un dossier `skills/` , agents hébergés uniquement ; non utilisé dans cette leçon) | Vos données, sources de connaissances ou infrastructures |
| **Le modèle** (uniquement si vous lui fournissez d'autres déploiements à rechercher `--target-model`) | Le jeu de données et les évaluateurs |

Votre agent appelle `load_config()` au démarrage. En l'absence d'exécution active, il renvoie la configuration de référence ; pendant une
exécution, le service oriente le *même code* vers un candidat, ce qui vous évite de modifier le code pour en essayer un.

### Quel type d'agent ?

La présentation générale de Learn indique que les **agents d'invite** sont optimisés depuis le portail Foundry (via l'onglet **Optimize**
du portail) et que les **agents hébergés** le sont à l'aide d'Azure Developer CLI. Cette leçon utilise la CLI ; la cible est donc
un petit **agent hébergé**. Les agents d'invite ne nécessitent aucune modification de code et le portail affiche une estimation des coûts
avant l'envoi, ce qui constitue une bonne raison d'essayer le portail ultérieurement pour un agent d'invite
([Démarrage rapide : optimiser un agent d'invite](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimiser, modifier manuellement ou évaluer ?

| Situation | À utiliser |
| --- | --- |
| Vous ne savez pas encore si l'agent est performant | Une [évaluation de la leçon 3](../lesson-3-agent-evals/README.md) en premier. Optimiser sans disposer d'une référence fiable est une perte d'argent. |
| Un problème évident (ton inadapté, règle manquante) | Modifiez vous-même les instructions. C'est plus rapide et gratuit. |
| De nombreuses petites faiblesses dans différentes tâches, ou vous voulez comparer équitablement plusieurs reformulations et modèles | L'optimiseur : il teste chaque candidat sur le même jeu de données. |
| La faiblesse vient du code des outils, des données ou de la récupération | Corrigez le code ou les données. L'optimiseur ne modifie que ce que le modèle lit. |
| L'agent obtient déjà un score proche du maximum | Aucun gain à espérer : pour Learn, les gains inférieurs à 0,03 sont du « bruit ». |

---

## 2. L'exemple : un agent d'intégration volontairement faible

`onboarding-agent/` est un petit agent hébergé pour une entreprise fictive (Contoso). Il dispose de trois outils
en lecture seule (pour rechercher des collègues, trouver un parcours d'apprentissage et obtenir une liste de contrôle). Sa configuration de référence est faible sur
le but, ce qui donne à l'optimiseur quelque chose à corriger :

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

`main.py` constitue l'ensemble de l'intégration :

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

Comme les instructions de référence indiquent « dix mots ou moins », l'agent ne peut pas présenter une liste de contrôle ni
renvoyer du code fonctionnel ; son niveau d'exhaustivité par rapport à chaque `ground_truth` critère est donc faible. C'est cet écart que l'optimiseur comble.

### Le jeu de données

Un jeu de données est un fichier **JSONL**: contenant une tâche par ligne, avec un `name`unique, un `query`et éventuellement des critères
`criteria` (chacun étant un `name` accompagné d'un critère précis et vérifiable `instruction`). Les évaluateurs que vous choisissez s'exécutent pour chaque
tâche ; les critères ajoutent des vérifications propres à chaque tâche.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Limitez-vous à 3 à 10 tâches pendant l'apprentissage. Incluez des cas limites (un sujet inconnu, une demande hors périmètre
par exemple), car c'est dans ces situations que les instructions faibles échouent.

---

## 3. Atelier pratique

Exécutez toutes les opérations depuis `lesson-9-agent-optimizer`. Utilisez un nom d'agent **nouveau et unique**. Les agents Foundry
ont un nom unique au sein d'un projet ; réutiliser un nom crée donc une nouvelle version de cet agent.

### Étape 1. Créez le projet azd et déployez la configuration de référence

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

*Observation : la configuration de référence répond de façon concise, en dix mots ou moins.*

> Si `init` indique que vous n'êtes pas connecté ou tente de cloner un modèle depuis GitHub, exécutez la commande dans
> un dépôt git (votre clone de ce cours) puis réessayez ; avec `--debug` cela a fonctionné pour nous alors que
> l'appel simple n'avait pas fonctionné. Il s'agissait d'un problème de connexion intermittent dans notre environnement, et non d'un comportement documenté.

### Étape 2. Exécutez l'optimiseur

La forme la plus simple transmet directement le jeu de données et les évaluateurs. `builtin.task_adherence` évalue
si l'agent a fait ce qui était demandé ; `builtin.response_completeness` compare chaque réponse à la
ligne du jeu de données `ground_truth`, ce qui révèle une configuration de référence trop concise.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Option | Signification |
| --- | --- |
| `--dataset` | Un fichier JSONL local ou un jeu de données enregistré, en tant que `name:version`. |
| `--evaluator` | Un évaluateur intégré ou personnalisé. Répétez l'option pour en ajouter d'autres. |
| `--eval-model` | Le modèle qui **évalue** les réponses. |
| `--optimize-model` | Le modèle qui **rédige** les candidats (`gpt-5.1` dans ce cours). Obligatoire. |
| `--goal` | `improve_quality` (valeur par défaut) ou `reduce_cost`. |
| `--max-candidates` | Nombre de candidats à générer. Dans Learn : 2 prennent environ 5 à 10 minutes ; la valeur par défaut est 5. |
| `--target-model` | Autres déploiements à considérer comme modèle de service. À utiliser avec `--goal reduce_cost`. Un modèle identique à celui actuellement utilisé par l'agent est écarté. |
| `--no-wait` | Envoyez la requête et renvoyez l'ID de l'opération au lieu d'attendre. |

> `azd` 1.40.2 avec `azure.ai.agents` 1.3.1 **rejette l'agent hérité `eval.yaml`**. Si vos
> anciennes notes le mentionnent, créez une évaluation avec `azd ai eval init` (voir
> [Créer un jeu de données d'évaluation et des évaluateurs](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> et transmettez `--eval <name>`, ou utilisez `--config` avec un fichier de requête d'optimisation.

### Étape 3. Surveillez l'exécution

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Une exécution avec 2 candidats et 8 tâches prend environ 8 à 16 minutes. Un candidat peut afficher `-`
si la recherche s'interrompt avant la fin de la validation ; l'exécution aboutit tout de même.

### Étape 4. Examinez un candidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Étape 5. Appliquez le gagnant, examinez les différences et redéployez

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` écrit le candidat dans `.agent_configs/<candidate-id>/` et `azd deploy` le déploie.
`azd ai agent optimize deploy --candidate <candidate-id>` crée directement la version via l'API sans toucher à vos fichiers. Learn recommande
puis `apply` pour tout ce qui dépasse un test rapide `deploy` ensuite
, car la modification peut alors être examinée et suivie dans le contrôle de code source.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Étape 6. Comparez la configuration de référence et la configuration optimisée

Invoquez de nouveau la même question et comparez le résultat à celui de l'étape 1.

### Étape 7. Gérez les exécutions

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` ne fonctionne que tant qu'une tâche est en file d'attente ou en cours. `download` récupère un fichier qu'un candidat
déclare (par exemple un rapport d'analyse de trace); récupérez les chemins avec
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Lire les résultats

Exécution réelle issue de la validation (8 tâches, 2 évaluateurs, `--max-candidates 2`environ 16 minutes):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Comment l'interpréter :

- Le score est un score composite compris entre 0,0 et 1,0. Learn considère les gains inférieurs à 0,03 comme du bruit. Ce gain
  (+0.28) est important, mais il porte sur **8 tâches**, il faut donc le considérer comme un signal, pas comme une preuve.
- **Coût par tâche** est important. Le gagnant coûte environ 2,7 fois plus par tâche que la référence.
- **Examinez le diff avant le déploiement.** Les instructions gagnantes sont passées d’une ligne à environ 66
  et citaient des noms et des réponses tirés du jeu de données. C’est du **surapprentissage de votre jeu de test**.
  Évaluez à nouveau l’agent obtenu sur des tâches que l’optimiseur n’a jamais vues (un fichier réservé, ou une évaluation de la leçon 3
  évaluation) avant de le déployer.
- Si tous les candidats obtiennent un score inférieur à celui de la référence, ne les déployez pas. C’est un résultat valide.
- Lorsque la référence obtient déjà un score de 1,0, le processus s’arrête prématurément (« tous les candidats obtiennent déjà
  des scores parfaits »). Deux exécutions de validation l’ont montré : une référence qui satisfait déjà aux critères du juge
  ne laisse rien à améliorer à l’optimiseur ; rendez donc le jeu de données plus difficile ou renoncez à l’optimisation.

Résultats pratiques de la validation :

- `builtin.task_adherence` à lui seul a attribué un score de 1,0 à une référence laconique, car l’agent a bien suivi ses
  propres instructions. L’ajout de `builtin.response_completeness` ainsi que d’un `ground_truth` par ligne a permis de
  révéler la faiblesse. Choisissez des évaluateurs qui mesurent ce que vous souhaitez améliorer.
- Dans les résultats téléchargés par tâche, les justifications du juge ne citaient pas le
  `criteria`au niveau des tâches ; ne vous y fiez donc pas seules. Utilisez `ground_truth` et des évaluateurs.
- Lors d’une exécution, le candidat utilisant uniquement des outils a obtenu un score inférieur à celui de la référence. Les candidats peuvent être moins performants.
- `apply` écrit `.agent_configs/<candidate>/`, un dossier de `baseline_opt_<job>` sauvegarde et définit
  `OPTIMIZATION_CANDIDATE_ID` sous le service `env` dans `azure.yaml`, ce qui permet à
  `load_config()` de choisir le candidat après `azd deploy <service-name>`.
- L’interface CLI réécrit `metadata.yaml` à l’aide de la clé `tool_file` (au singulier).
- `azd ai agent init` a écrit le point de terminaison de votre projet dans `azure.yaml`; excluez ce fichier du contrôle de code source.

---

## Nettoyage

Les exécutions de l’optimiseur laissent des ressources dans votre projet. Supprimez-les lorsque vous avez terminé :

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Exécutez-la depuis le dossier du projet azd. `<service-name>` est la clé sous `services:` dans `azure.yaml`,
, qui peut différer de celle de l’agent déployé `name:`. azd rejette un nom d’agent qui n’est pas également un nom de service. Conservez
une fois l’agent appelé : sans cela, le service peut répondre `--force` HTTP 409, car les sessions empêchent la suppression.
L’agent n’est pas le seul élément créé. Chaque tâche enregistre également une

évaluation **, un**
(`agent_optimization_eval_...`)jeu de données `opt-inline-...` **et un**, jeu de données pour chaque exécution d’évaluation. Lors de la validation de cette leçon, trois tâches ont laissé 3 évaluations et `eval-data-<timestamp>`
43 jeux de données
40 exécutions d’évaluation (. Les commandes d’évaluation proviennent de l’extension)et les commandes de jeux de données de l’extension distincte `azure.ai.evaluations`
. Les deux sont en `azure.ai.dataset` bêta
**et le**, package ne comprend ni l’une ni l’autre. Installez-les, puis supprimez les `microsoft.foundry` éléments restants depuis le dossier du projet azd :
La suppression d’une évaluation supprime ses exécutions, mais pas ses jeux de données ; supprimez donc les deux. Le préfixe

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

est également utilisé pour les jeux de données laissés par d’autres `eval-data-`
flux de travail, par exemple dans `azd ai eval` la leçon 13
[, alors ouvrez un jeu de données et vérifiez ses lignes ainsi que sa date de création](../lesson-13-agent-cicd/README.md)avant de le supprimer à l’aide du préfixe. Il n’existe pas de commande
dans la version 1.3.1 ; les tâches restent donc dans l’ `optimize delete` historique.
`optimize list` Dépannage

---

## Symptôme

| Cause probable | Solution | renvoie HTTP 400 |
| --- | --- | --- |
| `optimize` Abonnement non autorisé pour la préversion | Demandez un accès à votre contact Microsoft | Learn (Un agent hérité). |
| `legacy optimization/eval configuration is not supported` | ou un fichier `eval.yaml` avec une clé de premier niveau `--config` Utilisez des indicateurs, `agent` ou un fichier de requête d’optimisation actuel. | Absence de `--eval`ou de |
| `a dataset is required` / `at least one evaluator is required` | Indiquez les deux. `--dataset` Aucun `--evaluator` | Fournissez un modèle |
| `optimization_model ... required` | . `--optimize-model` | Aucune configuration trouvée au démarrage `gpt-5.1` n’est pas déployé |
| Conservez le dossier à côté de | `.agent_configs/baseline` et en dehors de | Tâche bloquée `main.py` Problème de service `.agentignore`. |
| et réessayez. | HTTP 429 | `azd ai agent optimize cancel <operation-id>` Quota de modèle partagé |
| Patientez et réessayez ; utilisez moins de lignes et de candidats. | Sources | Qu’est-ce que l’optimiseur d’agent ? |

---

## Préparer votre optimiseur d’agent

- [Optimiser les instructions, les compétences, les outils et les modèles de l’agent](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Créer un jeu de données d’évaluation et des évaluateurs](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Coût et utilisation des jetons de l’optimiseur d’agent](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Démarrage rapide : optimiser un agent hébergé](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Étapes suivantes](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Retour à](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Leçon 3 : Évaluations d’agent

- pour créer des évaluateurs plus performants. [Passer à](../lesson-3-agent-evals/README.md) Leçon 12 : Surveillance en production
- pour surveiller l’agent optimisé en production. [à](../lesson-12-production-monitoring/README.md) pour surveiller l’agent optimisé en production.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->