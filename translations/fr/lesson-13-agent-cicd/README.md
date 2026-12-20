# Leçon 13 : Livrer des agents avec CI/CD/CD

Dans les leçons 4 et 5, vous avez déployé manuellement l’agent Developer Onboarding avec `azd deploy`. Cela fonctionne pour une première mise en production. Pas pour la dixième : personne ne se souvient de la version en ligne, personne ne relance les vérifications, et une modification défectueuse du prompt atteint les utilisateurs avant que quiconque ne la lise.

Dans cette leçon, vous mettez en place un pipeline autour du même agent. Chaque pull request est évaluée. Chaque fusion est compilée, testée, déployée en préproduction, soumise à un test de fumée, puis promue en production uniquement après l’approbation d’une personne. Vous obtenez deux workflows GitHub Actions prêts à copier, un fichier de tests de fumée que vous pouvez rejouer sur votre ordinateur portable, une petite évaluation et un guide de procédure pour le retour arrière.

> **Statut:** vérifié le 10 décembre 2026. L’ `azd ai eval` commande (extension `azure.ai.evaluations` 1.0.0-beta.2) et l’ `microsoft/ai-agent-evals` action GitHub sont en **bêta**, et certaines parties des conseils Learn sur la CI/CD pour les agents hébergés sont indiquées comme étant en **(aperçu)**. Les commandes et les résultats peuvent changer. Les pages Learn sont répertoriées dans [Sources](#sources).

> **Éléments validés:** les tests hors ligne dans `tests/test_agent_cicd.py` et `actionlint` vérifient tous deux les modèles de workflow. Les commandes exécutées par les workflows ont été rejouées manuellement sur un projet Microsoft Foundry temporaire avec azd 1.40.2 et `azure.ai.agents` 1.3.1. **Aucune exécution de workflow hébergé par GitHub n’a été effectuée, et `azd pipeline config` n’a pas été exécuté.** La liste complète se trouve dans [Éléments validés](#what-is-validated).

## Objectifs d’apprentissage

À la fin de cette leçon, vous pourrez :

- Expliquer en quoi la livraison d’un agent diffère de celle d’une application ordinaire.
- Configurer une authentification sans mot de passe entre GitHub et Azure (OIDC), et savoir exactement ce que `azd pipeline config` crée.
- Conditionner les pull requests à un taux de réussite minimal de l’évaluation avec `azd ai eval`.
- Déployer en préproduction, effectuer un test de fumée et promouvoir en production après approbation, sans envoyer de trafic vers une version non testée.
- Effectuer un retour arrière en faisant pointer le point de terminaison vers une version connue comme étant stable.
- Maintenir le coût du pipeline à un niveau faible, le sécuriser pour les pull requests provenant de forks et le protéger contre les attaques de la chaîne d’approvisionnement.

## Prérequis

| Vous avez besoin de | Pourquoi |
| --- | --- |
| L’agent hébergé de la leçon 4, déployé au moins une fois | Le pipeline déploie `lesson-4-agentdeployment/hosted-agent`. |
| [Leçon 3](../lesson-3-agent-evals/README.md) (évaluations) | La condition de validation reprend le principe des évaluateurs notés par un juge. |
| Un dépôt GitHub que vous pouvez administrer, avec des environnements | Les environnements contiennent les approbations et les variables propres à chaque étape. Avec l’offre GitHub Free, les environnements sont disponibles uniquement pour les dépôts publics. |
| Azure Developer CLI (`azd`) 1.40.2 ou version ultérieure | Les modèles épinglent la version 1.40.2. |
| L’ `azure.ai.agents` extension (1.3.1) | Installez-la avec `azd extension install azure.ai.agents --version 1.3.1`. |
| L’ `azure.ai.evaluations` extension (**bêta**, 1.0.0-beta.2) | Installez-la avec `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. L’ `microsoft.foundry` extension n’inclut pas ce package, vous devez donc l’installer explicitement. |
| Python 3.13 | Les tests de l’agent de la leçon 4 s’exécutent avec la version 3.13 dans la CI. |
| GitHub CLI (`gh`) | Définit les variables et vérifie les versions épinglées des actions. |
| `jq` et `yq` (facultatif) | Rejouez les étapes du workflow sur votre machine. Les modèles utilisent les copies déjà présentes sur les exécuteurs hébergés par GitHub. |
| L’autorisation de créer une inscription d’application Microsoft Entra et d’attribuer des rôles sur le projet Foundry | OIDC nécessite une identité pour le pipeline. Demandez à un administrateur si vous ne pouvez pas la créer. |

Les modèles lisent le nom du déploiement du modèle dans la variable `MODEL_DEPLOYMENT` , et le cours utilise `gpt-5.1` pour la conversation et pour le juge de l’évaluation. Les modèles sont retirés selon un calendrier publié : consultez le [calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) avant de choisir un déploiement pour un pipeline qui s’exécutera pendant des mois.

## En quoi la livraison d’un agent diffère de celle d’une application

Un pipeline d’agent comporte les mêmes étapes que tout autre pipeline : compilation, test, déploiement, mise en production. Ce qui change, c’est ce que chaque étape peut garantir.

| Aspect | Pipeline d’application ordinaire | Pipeline d’agent |
| --- | --- | --- |
| Ce que signifie la réussite d’un test | Même entrée, même sortie. Vous vérifiez l’égalité. | Le même prompt produit une formulation différente à chaque fois. **Cas de test de fumée** utilisent des sous-chaînes approximatives, sans tenir compte de la casse, pour vérifier que l’agent fonctionne et reste dans son périmètre. Une **évaluation** note la qualité : un modèle juge évalue les réponses sur un jeu de données, et le seuil est un taux de réussite, pas « tout au vert ». |
| Ce qui change sans commit | Presque rien : les dépendances sont verrouillées. | Les versions du déploiement du modèle (sont retirées, les quotas évoluent), ainsi que les points de terminaison des outils et le contenu des magasins vectoriels. Le même commit peut se comporter différemment la semaine suivante : exécutez donc aussi des vérifications selon un calendrier ([Leçon 12](../lesson-12-production-monitoring/README.md)). |
| Déploiement ou mise en production | Le déploiement constitue la mise en production. | `azd deploy` crée une nouvelle version d’agent immuable **version**. Le point de terminaison de l’agent sert la version la plus récente, sauf si vous en épinglez une. La mise en production est une modification du routage : épinglez donc d’abord la version de production. |
| Retour arrière | Redéployer l’ancienne compilation. | Faire pointer le point de terminaison vers une version antérieure. Les versions sont conservées jusqu’à leur suppression, et les numéros de version ne sont jamais réutilisés. |
| Identités | Une identité de déploiement. | L’identité du pipeline effectue le déploiement. L’identité propre à chaque agent appelle les modèles et les outils au moment de l’exécution. Attribuez à chacune uniquement les rôles dont elle a besoin. |
| Environnements | Souvent une seule application avec plusieurs emplacements. | Learn recommande un projet Foundry par environnement. |
| Coût d’une exécution de test | Minutes de processeur. | Également des jetons de modèle. Une évaluation de cinq lignes a utilisé environ 10 000 à 12 000 jetons de juge et a duré environ une minute lors du rejeu de cette leçon. |

## Contenu de cette leçon

| Parcours | Contenu |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push vers `main`: compilation et tests, déploiement en préproduction, test de fumée, puis promotion en production après approbation. |
| `workflows/evaluate-agent.yml` | Condition de validation des pull requests : vérifications hors ligne pour tout le monde, évaluation en direct pour les pull requests provenant du même dépôt. |
| `smoke-cases.json` | Cinq cas de test de fumée rejouables, au format utilisé par le workflow de test de fumée du cours. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | La définition de l’évaluation et son jeu de données de cinq lignes. |
| `evals/evidence.jq` | Crée l’artefact de preuves à partir d’une liste d’autorisation, afin que les réponses de l’agent ne quittent jamais l’exécution. |
| `rollback.md` | Le guide de procédure pour le retour arrière. |

Les workflows se trouvent dans ce dossier, et non dans `.github/workflows/`, ils ne s’exécutent donc jamais dans le dépôt du cours. Copiez-les dans votre propre dépôt pour les utiliser ([étape 5](#step-5-copy-and-adapt-the-templates)).

## Aperçu du pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Condition de validation | Où | Le pipeline s’arrête si |
| --- | --- | --- |
| Tests unitaires | `build-test`, `offline-checks` | Un test de l’agent échoue ou si l’agent n’a aucun test. |
| `azd ai agent doctor --local-only` | `build-test` | La définition du projet ou les fichiers de packaging sont incorrects. Aucune authentification Azure. |
| Cas de test de fumée | `deploy-staging`, `promote-production` | Une version déployée ne répond pas ou sort de son périmètre. |
| Taux de réussite de l’évaluation | `live-eval` | Moins de 80 % des lignes réussissent. |
| Approbation de l’environnement | `evaluation`, `production` | Un approbateur requis n’a pas donné son accord. |
| Vérification de la version servie | `promote-production` | Le point de terminaison ne sert pas la version que vous venez de promouvoir. |

## Étape 1 : Exécuter les vérifications sur votre machine

Exécutez ce que le travail `build-test` exécute, afin qu’un pipeline en échec ne vous prenne jamais par surprise.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Exécutez ensuite la vérification hors ligne du projet. Elle ne nécessite aucune authentification : des valeurs fictives remplacent le projet Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

La commande se termine avec le code 0 si au moins une vérification a réussi et qu’aucune n’a échoué, avec le code 1 si une vérification a échoué, et avec le code 2 si toutes les vérifications ont été ignorées. `azd env new` définit le nouvel environnement comme environnement par défaut ; une fois terminé, supprimez le dossier `.azure/offline` et exécutez `azd env select <your-environment>` pour revenir au vôtre.

## Étape 2 : Rejouer les cas de test de fumée

`smoke-cases.json` a le même format que le fichier utilisé par le workflow de test de fumée du cours. Chaque cas envoie un prompt au point de terminaison Responses de l’agent et vérifie la réponse :

| Assertion | Signification |
| --- | --- |
| `status` | Le statut HTTP doit correspondre. |
| `contains_any` | Au moins un des mots doit apparaître. |
| `contains_all` | Tous les mots doivent apparaître. |
| `contains_none` | Aucun des mots ne doit apparaître. |

La correspondance ne tient pas compte de la casse, ce qui permet à l’agent de reformuler sa réponse. `save_response_id_as` et `use_previous_response_id` enchaînent deux tours, ce qui permet à `threading-turn-2` de vérifier que l’agent se souvient de ce que vous avez dit.

Limitez les cas de test de fumée : ils doivent être peu nombreux et peu coûteux. Ils prouvent que l’agent fonctionne et reste dans son périmètre. L’évaluation juge la qualité.

Le pipeline exécute ces cas avec l’action `JFolberth/ai-smoketest` . Vous pouvez exécuter le même script d’exécution, épinglé sur le même commit, depuis votre ordinateur portable. Déployez d’abord l’agent et lisez la version qu’il a créée :

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

La `show` sortie inclut des identifiants ; ne lisez donc que les champs dont vous avez besoin : `name`, `version` et `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Remplacez `--agent-version 1` par la version `show` indiquée. Omettez l’option pour tester la version servie par le point de terminaison. Définissez `FOUNDRY_PROJECT_ENDPOINT` sur `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Supprimez `smoke-tests.py` une fois terminé. Il s’agit d’une copie téléchargée, qui ne fait pas partie de la leçon.

## Étape 3 : Laisser GitHub s’authentifier auprès d’Azure sans secret

OpenID Connect (OIDC) permet à un workflow d’échanger un jeton GitHub de courte durée contre un jeton Azure. Vous n’enregistrez aucun mot de passe. Azure fait confiance à un identifiant **fédéré** qui indique que les jetons provenant de ce dépôt et ayant ce sujet peuvent agir en tant que cette application. L’ `azure/login` action effectue l’échange. `azd config set auth.useAzCliAuth true` permet ensuite à azd de réutiliser cette session Azure CLI.

Vous avez deux façons de créer l’identité :

| | `azd pipeline config` | Manuelle (portail ou `az`) |
| --- | --- | --- |
| Effort | Une commande interactive. | Davantage d’étapes. |
| Rôles | Attribue par défaut les rôles Contributeur et Administrateur de l’accès utilisateur. `--principal-role` permet de modifier les rôles. | Vous attribuez les rôles répertoriés par Learn : **Utilisateur Foundry** et **Contributeur** sur le projet Foundry. |
| Informations d’identification fédérées | Sujets des branches et des pull requests uniquement. | Une pour chaque sujet utilisé, y compris les environnements. |
| Variables | Écrit les variables du dépôt. | Vous les écrivez. |
| Adapté à | L’apprentissage dans un abonnement de bac à sable. | Les abonnements partagés et de production. |

### Ce que `azd pipeline config` fait

`azd pipeline config` est interactif. Il ne peut pas s’exécuter avec `--no-prompt`, même lorsque azd active de lui-même le mode sans invite dans la CI. Comme cela modifie votre locataire, cette leçon ne l’a **pas** exécuté. La description ci-dessous provient de l’aide de la commande et du code source d’azd 1.40.2.

```bash
azd pipeline config
```

La commande :

1. Crée ou réutilise (`--principal-id`, `--principal-name`), une inscription d’application Microsoft Entra et un principal de service.
2. Lui attribue des rôles. Par défaut, il s’agit des rôles Contributeur et Administrateur de l’accès utilisateur sur votre abonnement, soit bien plus que ce dont un pipeline de déploiement a besoin.
3. Ajoute des informations d’identification fédérées avec l’émetteur `https://token.actions.githubusercontent.com` et l’audience `api://AzureADTokenExchange`. Les sujets sont `repo:<owner>/<repo>:pull_request`, votre branche actuelle et `main`.
4. Définit les **variables**, du dépôt, et non des secrets : `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` et `AZURE_CLIENT_ID`. Ces identifiants ne sont pas des justificatifs d’authentification. Les secrets proviennent uniquement de `pipeline.secrets` dans `azure.yaml`.
5. Ajoute un fichier de démarrage `.github/workflows/azure-dev.yml` si votre dépôt n’en contient aucun. Il n’est pas épinglé et comporte une clé de premier niveau `id-token: write`, utilisez donc plutôt les modèles de cette leçon.

Cela **ne** crée pas d’identifiants fédérés pour les environnements GitHub. Si vous utilisiez une ancienne version d’azd et que vos paramètres Bicep ou Terraform contiennent des guillemets, des barres obliques inverses ou des retours à la ligne, exécutez-le à nouveau après la mise à niveau vers azd 1.40.2, car cette version a modifié la manière dont ces valeurs sont stockées (consultez les notes de version dans [Sources](#sources)).

N’utilisez pas `--auth-type client-credentials` pour ce pipeline. Il crée un secret à longue durée de vie, exactement ce que l’OIDC permet d’éviter.

### Ajouter les identifiants d’environnement

Un job qui déclare `environment:` obtient le sujet OIDC `repo:<owner>/<repo>:environment:<name>`. Chacun des trois environnements des modèles doit avoir son propre identifiant fédéré :

| Job | Environnement | Sujet |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Enregistrez ceci sous `credential-production.json`, puis répétez l’opération pour les deux autres, avec leur propre nom et sujet. Cette étape n’a pas été exécutée pour la leçon :

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Attribuez ensuite à l’identité les rôles que Learn indique pour le déploiement du code : **Foundry User** et **Contributor**, sur le projet Foundry cible. Limitez l’attribution au projet, et non à l’abonnement. Les déploiements de conteneurs nécessitent des rôles supplémentaires dans Azure Container Registry. Utilisez un projet Foundry distinct et, idéalement, une identité distincte pour la production.

## Étape 4 : créer les environnements et les variables

Créez les environnements dans **Paramètres** > **Environnements**:

| Environnement | Utilisé par | Protection |
| --- | --- | --- |
| `evaluation` | L’évaluation en direct de la demande de fusion | Réviseurs obligatoires. Une demande de fusion provenant du même dépôt peut modifier le fichier de workflow ; cette approbation empêche donc que du code non révisé accède à Azure. |
| `staging` | Déployer en préproduction | Branches de déploiement : `main` uniquement. |
| `production` | Promouvoir en production | Réviseurs obligatoires (jusqu’à six), **Empêcher l’auto-révision**, Branches de déploiement : `main` uniquement. |

L’ `environment:` détermine les variables et secrets de l’environnement qu’il lit, et les secrets d’environnement ne sont accessibles à un job qu’une fois ses approbations obtenues. C’est pourquoi les modèles lisent les valeurs Foundry depuis chaque environnement. La seule exception est `AGENT_EVAL_ENABLED`: le `live-eval` du job `if:` est évalué avant que son environnement soit connu ; ce commutateur doit donc être une variable **du dépôt** de configuration.

Ajoutez ces variables à **chaque** environnement, avec les valeurs propres à cet environnement. Utilisez `gh variable set` ou la page des paramètres :

| Nom | Valeur |
| --- | --- |
| `AZURE_CLIENT_ID` | L’identifiant d’application de l’inscription d’application (client) . |
| `AZURE_TENANT_ID` | L’identifiant de votre locataire Entra. |
| `AZURE_SUBSCRIPTION_ID` | L’abonnement qui héberge le projet Foundry. |
| `AZURE_LOCATION` | La région du projet, par exemple `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | L’identifiant de ressource Azure du projet, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Le nom du déploiement du modèle dans ce projet, par exemple `gpt-5.1`. |
| `VECTOR_STORE_ID` | Le magasin vectoriel dans lequel l’agent de la leçon 4 effectue ses recherches. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Activez ensuite l’évaluation en direct. Elle est désactivée tant que vous n’avez pas défini cette variable de dépôt :

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets ou variables ?

| Valeur | À stocker comme | Pourquoi |
| --- | --- | --- |
| Identifiants du client, du locataire et de l’abonnement | Variable (ou secret d’environnement si votre organisation le préfère) | Ils identifient l’identité. Ce ne sont pas des identifiants d’authentification : c’est le sujet de l’identifiant fédéré qui détermine qui peut se connecter. Les modèles lisent `secrets.X || vars.X`, donc les deux conviennent. |
| Point de terminaison Foundry, identifiant du projet, nom du modèle | Variable | Configuration. |
| Mots de passe, clés, secrets client | Nulle part. | OIDC les élimine. Si vous en ajoutez un, stockez-le comme secret d’environnement et ne l’affichez jamais. |

## Étape 5 : copier et adapter les modèles

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Modifiez ces éléments avant de pousser vos changements :

| Emplacement | Élément |
| --- | --- |
| `env:` en haut de chaque fichier | `AGENT_DIR`, `SERVICE` (le nom du service dans `azure.yaml`), `SMOKE_CASES`, ainsi que les versions épinglées. |
| `paths:` filtres | Les filtres ne peuvent pas lire `env`, modifiez donc également les chemins littéraux. |
| `PASS_RATE`, `MAX_ROWS` | Le seuil de contrôle et la limite de taille du jeu de données dans `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` et votre propre jeu de données. |

Chaque action des modèles est épinglée à un SHA de commit complet, avec la version dans un commentaire à la fin. Vérifiez chaque épinglage vous-même. Cette commande affiche le commit vers lequel pointe l’étiquette :

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Pour `actions/checkout` à `v7.0.1` elle affiche `3d3c42e5aac5ba805825da76410c181273ba90b1`, la valeur utilisée dans les modèles.

## Fonctionnement du workflow de déploiement

`deploy-hosted-agent.yml` s’exécute lors d’un push qui modifie l’agent, les cas de test rapide ou le workflow, ainsi qu’à la demande. Au niveau supérieur, les `main` sont vides. Chaque job ne demande que les autorisations dont il a besoin, et seuls les deux jobs de déploiement obtiennent `permissions` Construire et tester `id-token: write`.

### n’a aucun accès à Azure. Il installe les dépendances de l’agent, exécute ses tests unitaires

`build-test` et échoue s’il n’y en a aucun, car un pipeline sans tests ne contrôle rien (, valide)avec `smoke-cases.json` , puis exécute `jq`avec des valeurs fictives. `azd ai agent doctor --local-only` Déployer en préproduction

### s’exécute dans l’environnement

`deploy-staging` , un à la fois `staging` , afin qu’une exécution plus récente attende au lieu d’interrompre un déploiement en cours (`cancel-in-progress: false`. Il se connecte avec OIDC, puis :)s’exécute sur un nouveau runner ; le workflow définit donc toutes les valeurs dont l’agent a

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` besoin : le locataire, le point de terminaison et l’identifiant du projet, le déploiement du modèle et le magasin vectoriel. Le workflow écrit la `azure.yaml` sortie dans un fichier sous `show` et n’affiche que la version et l’état. L’état doit être `$RUNNER_TEMP` . Les cas de test rapide s’exécutent ensuite précisément sur cette version. `active`Avant le déploiement, le workflow vérifie que

figure dans le `azure.yaml` de l’agent. azd empaquette `.agentignore`le code, sauf si vous l’excluez, et le job de production modifie `azure.yaml` dans l’espace de travail du runner. Sans cette exclusion, une modification du routage changerait le paquet et créerait une nouvelle version. `azure.yaml` Promouvoir en production

### attend l’approbation d’un réviseur. Celui-ci peut approuver plusieurs heures après le push ; le job commence donc par une vérification : si

`promote-production` a un commit plus récent que celui créé par cette exécution, le job s’arrête. Approuvez plutôt l’exécution la plus récente. Ensuite : `main` Trouver la version actuellement servie en production

1. **Un nouveau runner ne possède aucun état azd pour l’agent ; le job demande donc à l’API REST Foundry quelle version est servie par le point de terminaison. Une réponse 404 signifie qu’il s’agit de la première version..** Épingler la production sur cette version
2. **Le point de terminaison suit la version la plus récente, sauf si un sélecteur de version indique le contraire, et.** applique le sélecteur dans `azd deploy` . Le job écrit donc une règle à 100 % pour la version actuelle dans `azure.yaml`, puis exécute `azure.yaml`et vérifie le résultat avec `azd ai agent endpoint update "$SERVICE" --force --no-prompt` . Aucune nouvelle version n’est créée. `azd ai agent endpoint show "$SERVICE" -o json`Déployer la version candidate
3. **crée la nouvelle version. La production continue de servir la version épinglée..** `azd deploy --no-prompt` Tester la version candidate
4. **avec une session épinglée à une version. Une session épinglée reste sur la version candidate pendant l’exécution de son calcul. Après le délai d’inactivité** de 15 minutes par défaut (, elle reprend sur la version du point de terminaison.) Promouvoir
5. **Écrire une règle à 100 % pour la version candidate et exécuter.** à nouveau. `endpoint update` Vérifier
6. **Une nouvelle requête sans session doit renvoyer une réponse provenant de la version promue. La réponse indique la version dans.** Effectuer à nouveau un test rapide, comme le feraient les clients `agent_reference.version`.
7. **sans version.**, Annuler en cas d’échec
8. **Si une étape échoue après la promotion, le job épingle à nouveau la version précédente. Il ne supprime jamais la version candidate. Consultez.** rollback.md [Trois détails sont importants, et la relecture de cette leçon a permis de constater chacun d’eux :](rollback.md).

Le sélecteur est une valeur littérale. azd ne développe pas

- dans `${VAR}` ; le job modifie donc le fichier dans l’espace de travail du runner. Cette modification n’est jamais validée dans le dépôt. `agentEndpoint`Le sélecteur accepte une seule règle à 100 %. Un partage en deux règles a été rejeté avec une réponse HTTP 400 ; les modèles acheminent donc tout le trafic vers une seule version.
- La première version ne peut pas être soumise à un contrôle préalable. Il n’y a rien à épingler et le sélecteur par défaut sert la version la plus récente. L’approbation et le test rapide en préproduction la protègent tout de même.
- Étape 6 : soumettre les demandes de fusion à une évaluation

## comporte deux jobs.

`evaluate-agent.yml` s’exécute pour chaque demande de fusion, y compris celles provenant de forks. Il exécute les tests de l’agent, valide les cas de test rapide, vérifie que la définition de l’évaluation comporte une cible d’agent et au moins un évaluateur, et échoue si le jeu de données est vide, contient une ligne sans

**`offline-checks`** , ou comporte plus de `query`lignes. Il ne consomme aucun jeton. `MAX_ROWS` ne s’exécute que si toutes les conditions suivantes sont réunies : la variable de dépôt

**`live-eval`** est `AGENT_EVAL_ENABLED` , la demande de fusion provient du même dépôt, elle n’est pas en brouillon et son auteur n’est pas Dependabot. Les demandes de fusion provenant de forks et celles de Dependabot ne reçoivent aucun secret ni jeton OIDC ; elles n’atteignent donc jamais ce job. Celui-ci : `true`Déploie le code de la demande de fusion sous la forme d’un agent

1. temporaire **nommé** , en attribuant un nouveau nom au service dans la copie de `<agent>-pr<number>-<run id>`du runner. Chaque demande de fusion teste son propre code et ne touche jamais à l’agent réel. `azure.yaml`Effectue des tests rapides sur l’agent temporaire. Cinq requêtes peu coûteuses vérifient que le déploiement fonctionne avant que l’évaluation ne consomme des jetons de jugement.
2. Enregistre l’évaluation sous un nom unique à cette exécution, la lance et attend son résultat :
3. Génère un artefact de

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. preuve **avec** , écrit un tableau récapitulatif dans le job et fait échouer le contrôle si l’évaluation échoue. `evals/evidence.jq`Supprime toujours l’évaluation et l’agent temporaire, même en cas d’échec ou d’annulation :
5. Fonctionnement du taux de réussite

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### divise le nombre de lignes réussies par le nombre total de lignes. Les lignes en échec, en erreur ou ignorées comptent toutes comme des échecs ; une ligne défectueuse pénalise donc autant l’exécution qu’une réponse incorrecte.

`--fail-on "pass-rate=0.8"` La définition dans

utilise l’évaluateur intégré `evals/azure.eval.yaml` , qui attribue à chaque réponse une note de 1 à 5. Une ligne réussit lorsque sa note atteint le seuil de l’évaluateur, qui est de 3 sauf si vous définissez `builtin.relevance` . La relecture a confirmé qu’un seuil propre à l’évaluateur est bien pris en compte. Le modèle de jugement provient de `initializationParameters.threshold`, l’exécution n’a donc besoin d’aucun autre déploiement. `MODEL_DEPLOYMENT`Deux détails ont pris du temps lors de la relecture :

Mapper la réponse vers

- **Le mappage par défaut envoie `{{sample.output_text}}`.** , ce qui provoque une erreur pour les lignes où l’agent a appelé l’outil MCP hébergé. Les lignes en erreur pénalisent le taux de réussite. `sample.output_items`Utiliser le nom de l’évaluation, et non son identifiant, lors de la première exécution
- **a besoin de.** `azd ai eval run start` et de `--eval <name>` . Le `--path`d’un nouveau runner crée toujours un nouveau groupe d’évaluations, d’où le nom propre à chaque exécution et sa suppression. `create` Codes de sortie

### Learn indique que la commande renvoie le code 1 en cas de problème de qualité comme d’échec opérationnel. Lors de la relecture, azd 1.40.2 avec

1.0.0-beta.2 a renvoyé le code `azure.ai.evaluations` en cas de problème de qualité et le code **2** en cas d’erreur opérationnelle. Le workflow considère tout code de sortie non nul comme un échec ; il ne dépend donc pas de cette différence. Vos propres scripts devraient faire de même. **1** Contenu de l’artefact de preuve

### Contenu de l’artefact de preuve

L’export brut contient les réponses complètes de l’agent, un lien vers un rapport et un nom d’utilisateur ; le workflow ne le téléverse donc jamais. `evals/evidence.jq` ne copie qu’une liste d’autorisation : les paramètres du contrôle, l’état et le nombre d’exécutions, l’utilisation des jetons et, pour chaque ligne, la requête, la version de l’agent, l’évaluateur, le score, le seuil, le libellé et une justification du juge limitée à 300 caractères. La justification peut citer quelques mots de la réponse ; traitez donc cet artefact comme sensible. Il est conservé pendant 14 jours. Les fichiers bruts sont supprimés lors de l’étape de nettoyage.

### Exécuter le contrôle vous-même

Avant de faire confiance à CI, exécutez le contrôle sur votre agent déployé. `evals/azure.eval.yaml` cibles `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Récupérez `<run-id>` depuis la sortie de `run start` laissez le code de sortie du contrôle être transmis à `--arg gate_exit`. `export.json` contient les réponses complètes et un lien vers un rapport ; il est donc ignoré par git. Supprimez-le lorsque vous avez terminé. Dans PowerShell, remplacez `"$FOUNDRY_PROJECT_ENDPOINT"` par `$env:FOUNDRY_PROJECT_ENDPOINT` et utilisez `cd lesson-13-agent-cicd\evals`.

### Solutions de remplacement (Bêta)

Learn décrit également la `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), qui prend les identifiants des agents comme `name:version`. Elle est en **bêta**, et son tag évolue ; cette leçon ne l’a pas exécutée. Si vous l’adoptez, épinglez-la à un commit vérifié, comme toutes les autres actions utilisées ici.

### Remarque sur l’API Evals

Le SDK Python OpenAI affiche un avis indiquant que l’API Evals de la plateforme OpenAI est obsolète et sera arrêtée le 30 novembre 2026. Les évaluations de cette leçon ont néanmoins réussi le 10 décembre 2026, et les pages Learn concernant `azd ai eval` et la GitHub Action, consultées ce jour-là, ne mentionnent pas cette obsolescence. Cette leçon utilise `azd ai eval`, la méthode que Learn documente pour les pipelines. Relisez les pages Learn dans [Sources](#sources) avant de vous appuyer dessus, et surveillez les changements.

## Protection des branches

Protégez `main` dans **Settings** > **Branches** (ou un ensemble de règles):

- Exigez une pull request avant la fusion et l’approbation des Code Owners. Ajoutez une entrée `CODEOWNERS` pour `.github/workflows/` afin que les modifications du workflow soient examinées par les personnes responsables du pipeline.
- Exigez les vérifications d’état **Offline checks** et **Evaluate the pull request's agent**.
- Exigez que les branches soient à jour avant la fusion.
- Bloquez les push forcés et les suppressions.

Un travail obligatoire qui est **ignoré** est signalé comme `Success` et n’empêche pas la fusion. C’est ainsi que les pull requests provenant de forks, les pull requests brouillons et celles dont le `AGENT_EVAL_ENABLED` n’est pas défini passent le contrôle en direct. Pour les contributions provenant d’un fork, examinez la modification, puis poussez la branche vers votre dépôt afin que la pull request provienne du même dépôt et exécute le contrôle. Considérez l’absence de `AGENT_EVAL_ENABLED` comme un contrôle désactivé, et non comme un contrôle réussi.

## Maîtrise des coûts

| Levier | Utilisation dans les modèles |
| --- | --- |
| Filtres de chemin | Les deux workflows ne s’exécutent que lorsque l’agent, l’évaluation, les cas de test rapide ou le fichier de workflow sont modifiés. |
| Concurrence | L’évaluation annule une exécution plus ancienne pour une même pull request. Les travaux de déploiement sont mis en file d’attente afin qu’un déploiement ne soit jamais interrompu en cours de route. |
| Règles d’exclusion | Les pull requests brouillons, celles provenant de forks et celles de Dependabot ne lancent jamais le travail en direct. |
| Un interrupteur | Le travail en direct reste désactivé tant que `AGENT_EVAL_ENABLED` n’est pas `true`. |
| Une limite de lignes | `MAX_ROWS` (25) fait échouer le travail hors ligne avant que le moindre jeton soit dépensé. |
| Petits jeux de données | Une évaluation de cinq lignes a utilisé environ 10 000 à 12 000 jetons de juge et a duré de 50 à 75 secondes. |

Les appels au juge sont comptabilisés dans le quota de jetons par minute du déploiement ; deux pull requests évaluées simultanément peuvent donc provoquer une erreur HTTP 429 sur un petit déploiement. Dans ce cas, utilisez un déploiement distinct pour CI. Si un exécuteur s’arrête avant l’étape de nettoyage, l’agent temporaire et l’évaluation restent en place. Supprimez régulièrement les éléments résiduels : les agents sont nommés `<agent>-pr<number>-<run id>`, et les évaluations `pr<number>-<run id>-<attempt>`. La suppression d’une évaluation ne supprime pas le jeu de données qu’elle a lu : après la réexécution des commandes de cette leçon, des jeux de données nommés `eval-data-<timestamp>` et correspondant à `evals/dataset.jsonl` étaient toujours dans le projet ; supprimez-les également (voir [Nettoyage](#clean-up)). Ne relancez pas les contrôles des pull requests selon un calendrier. L’évaluation continue de la production est traitée dans [la leçon 12](../lesson-12-production-monitoring/README.md).

## Retour arrière

`rollback.md` est le guide d’exploitation. En bref : un retour arrière consiste à modifier le routage, et non à redéployer. Épinglez le point de terminaison à la dernière version fonctionnelle avec `azd ai agent endpoint update`, puis vérifiez quelle version répond. Ne supprimez pas précipitamment la version défectueuse. Learn indique explicitement qu’une suppression n’est pas un retour arrière.

## Renforcer le pipeline

| Bonne pratique | Pourquoi |
| --- | --- |
| Épinglez chaque action à un SHA de commit complet, en indiquant la version dans un commentaire final | Les tags évoluent. Un tag compromis s’exécute dans votre pipeline avec vos autorisations. |
| Laissez Dependabot mettre à jour les épingles | Voir l’extrait ci-dessous. Il met à jour le SHA et le commentaire ensemble. |
| Activez la règle du dépôt qui exige des SHA de commit complets pour les actions | La plateforme rejette alors toute action non épinglée au lieu de se fier à l’examen. |
| `permissions: {}` en haut, puis pour chaque travail | Un travail ne reçoit que ce qu’il demande. `id-token: write` n’apparaît que dans les travaux qui se connectent à Azure. |
| `persist-credentials: false` lors de l’extraction du dépôt | Le jeton du travail ne reste pas dans le dépôt extrait. |
| N’utilisez jamais `pull_request_target` avec du code provenant de la pull request | Il s’exécute avec des secrets. Ces modèles utilisent `pull_request`. |
| Ne placez jamais de texte `${{ github.event.* }}` à l’intérieur de `run:` | Les titres non fiables et les noms de branche deviennent du code shell. Transmettez-les via `env:`. |
| N’affichez pas `azd env get-values` ni les valeurs brutes de `azd ai agent show` sortie | Ils contiennent des identifiants et des points de terminaison. Affichez les deux champs dont vous avez besoin. |
| Évitez de placer les identifiants dans les blocs d’étapes `env:` que vous ne pouvez pas masquer | GitHub affiche les valeurs d’une étape `env:` en haut de son journal ; les modèles transmettent donc les identifiants d’exécution au moyen de fichiers dans `$RUNNER_TEMP`. |
| Faites examiner les modifications de `.github/workflows/` par les Code Owners | Une pull request provenant du même dépôt peut modifier le workflow qui accède à Azure. L’approbation de l’environnement constitue le second contrôle. `evaluation` de l’environnement constitue le second contrôle. |

Dependabot ne lit que les workflows dans `.github/workflows/`, copiez donc d’abord les modèles. Enregistrez ceci sous `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Dépannage

| Symptôme | Cause | Correctif |
| --- | --- | --- |
| `azure/login` échoue avec `AADSTS70021`, aucun enregistrement d’identité fédérée correspondant | Le sujet OIDC du travail n’a pas d’informations d’identification fédérées. Les travaux qui `environment:` utilisent un sujet d’environnement, et `azd pipeline config` ne les crée pas. | Ajoutez des informations d’identification pour `repo:<owner>/<repo>:environment:<name>` ([l’étape 3](#add-the-environment-credentials)). |
| `azure/login` ne peut pas obtenir de jeton d’identification | Le travail ne dispose pas de `id-token: write`. | Ajoutez l’autorisation à ce travail uniquement. |
| `azd deploy` ou `azd ai agent delete` échoue avec une erreur d’autorisation (généralement HTTP 403) | L’identité ne dispose pas du rôle Foundry User ou Contributor sur le projet. | Attribuez les deux rôles au niveau du projet. |
| `azd ai agent show` échoue sur un environnement azd vierge | `show` lit des valeurs que `azd deploy` écrit dans l’environnement azd ; un exécuteur vierge n’en possède donc encore aucune. | Exécutez `show` après `azd deploy` dans le même travail. `azd ai agent endpoint show` fonctionne sur un environnement vierge. |
| `azd ai agent doctor` (sans `--local-only`) échoue sur **Les agents hébergés sont actifs** | L’agent n’a pas encore été déployé dans ce projet. | Exécutez `azd deploy`. Le pipeline n’utilise que `--local-only` avant le déploiement. |
| « Arrêt si un commit plus récent a été intégré » | Vous avez approuvé ou relancé une exécution plus ancienne. | Approuvez la dernière exécution. Un retour arrière consiste à réépingler, pas à relancer ([rollback.md](rollback.md)). |
| Un cas de test rapide échoue à l’étape `contains_any` | Il s’agit soit d’une véritable régression, soit d’une formulation qui a évolué. | Lisez la réponse dans le journal du travail, exécutez le même cas depuis votre ordinateur ([étape 2](#step-2-replay-the-smoke-cases)), puis corrigez les instructions ou élargissez les termes acceptés. |
| L’évaluation comporte `errored` lignes | Le mappage de réponse par défaut génère une erreur pour les lignes d’appel d’outil. | Mappez `response` sur `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` échoue | La première exécution nécessite le nom de l’évaluation et `--path`. | Transmettez le nom, comme le fait le workflow. |
| L’étape du contrôle se termine avec le code 2 | Un seuil de qualité n’est pas respecté (voir [Codes de sortie](#exit-codes)). | Lisez le tableau récapitulatif du travail, puis corrigez l’agent ou le seuil. |
| `azd ai eval` signale que l’état de l’extension n’a pas pu être lu | `delete` a été exécuté hors d’un projet azd. L’avertissement est sans conséquence. | Ignorez-le. Vérifiez que l’évaluation a bien été supprimée. |
| L’évaluation rencontre une erreur HTTP 429 | Le quota du déploiement du juge est épuisé. | Attendez et relancez, augmentez le quota ou utilisez un déploiement distinct pour CI. |
| Erreur « No tests/test_*.py » | L’agent ne possède aucun test unitaire. | Ajoutez des tests. Un pipeline sans tests ne contrôle rien. |
| Agents résiduels nommés `<agent>-pr<number>-<run id>` | L’étape de nettoyage ne s’est pas exécutée. | Supprimez-les dans le portail Foundry. |

## Nettoyage

Si vous avez créé un véritable pipeline pour vous entraîner, supprimez ce que vous avez créé :

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

La première commande supprime l’agent que le `dev-onboarding` service dans `azure.yaml` décrit, ainsi que toutes ses versions. Exécutez-la dans le dossier de l’agent : azd recherche le nom du service dans `azure.yaml`, donc un nom d’agent différent du nom du service est rejeté. Ajoutez `--version <number>` pour supprimer une version. `azd ai eval delete` supprime l’évaluation et ses exécutions, mais pas le jeu de données qu’elle a lu. Les jeux de données nommés `eval-data-<timestamp>` et dont les lignes correspondent à votre `evals/dataset.jsonl` restent dans le projet ; répertoriez-les et supprimez-les également. Les commandes de jeu de données proviennent de l’extension bêta distincte, et `azure.ai.dataset` la [leçon 9](../lesson-9-agent-optimizer/README.md#clean-up) explique comment l’installer, quelles commandes utiliser et pourquoi vérifier les lignes d’un jeu de données avant de le supprimer en fonction de son préfixe. Supprimez ensuite les environnements dans **Settings** > **Environments** ainsi que la variable `AGENT_EVAL_ENABLED` , puis supprimez les workflows copiés. La suppression de l’inscription d’application supprime ses informations d’identification fédérées.

## Éléments validés

Vérifié le 10 décembre 2026 avec azd 1.40.2, `azure.ai.agents` 1.3.1 et `azure.ai.evaluations` 1.0.0-beta.2 (**bêta**).

**Exécution en direct** sur un projet Microsoft Foundry de test, en lançant manuellement les commandes exécutées par les workflows avec une identité de développeur :

- Adoption de la `azure.yaml` de la leçon 4 dans un dossier de travail avec `azd ai agent init --template`, puis `azd deploy --no-prompt`.
- Les cinq cas de test rapide (5 réussis sur 5), à la fois via le script d’exécution dans [l’étape 2](#step-2-replay-the-smoke-cases) et sous forme de requête simple dans [`rollback.md`](rollback.md), dans bash et PowerShell.
- Épinglage du point de terminaison à une version, déploiement d’une nouvelle version, promotion, vérification de la version servie via `agent_reference.version`, retour arrière et `azd ai agent delete --version`.
- La `.agentignore` modification : le `.agentignore`, `azd package` propre à la leçon 4 place `azure.yaml` dans le paquet de code. Avec `azure.yaml` exclu, la modification du sélecteur de version suivie d’une nouvelle exécution de `azd deploy --no-prompt` n’a créé aucune nouvelle version.
- Le contrôle d’évaluation : `create`, `run start`, `run show --wait --fail-on`, `run output export`, et `delete`, notamment le filtre de preuve, un seuil par évaluateur et les codes de sortie.
- Le processus d’agent temporaire par pull request, avec nettoyage.
- `azd ai agent doctor --local-only` (7 réussis, 0 échec, 8 ignorés).

**Vérifié hors ligne:** `tests/test_agent_cicd.py` analyse les deux flux de travail et vérifie les épingles, les autorisations, les déclencheurs, les cas de test rapide, les fichiers d’évaluation, le filtre des éléments de preuve ainsi que les commandes et les options de ce README. `actionlint` 1.7.12 n’a signalé aucun problème pour l’un ou l’autre des modèles avec ShellCheck.

**Non exécuté:**

- Une exécution de flux de travail hébergée par GitHub, ce qui signifie que les approbations d’environnement, l’authentification OIDC à partir d’un exécuteur, le comportement de concurrence pendant qu’un travail attend une approbation et le chargement d’artefacts n’ont pas été testés.
- `azd pipeline config` et `az ad app federated-credential create`. Leurs descriptions proviennent du texte d’aide et du code source d’azd.
- L’ `microsoft/ai-agent-evals` action.
- L’ensemble minimal de rôles Azure. La répétition a utilisé une identité de développeur.
- La suppression d’un agent supprime-t-elle également son identité d’agent Entra ?
- Des projets de préproduction et de production distincts. La répétition a utilisé un seul projet pour les deux étapes.

## Sources

- [Configurer l’intégration continue/et la livraison continue pour les agents hébergés avec Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (préversion)
- [Configurer l’intégration continue/et la livraison continue pour un agent hébergé](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Comment exécuter une évaluation dans GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (préversion)
- [Exécuter des évaluations d’agent avec l’interface CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (préversion)
- [Présentation de l’extension d’évaluations Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promouvoir des agents hébergés en production avec Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gérer les agents hébergés](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Cycle de développement des agents dans Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agents hébergés dans Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [S’authentifier auprès d’Azure depuis GitHub Actions avec OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Découvrir la prise en charge de l’intégration continue par Azure Developer CLI/et de la livraison continue](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Notes de publication d’azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [À propos du renforcement de la sécurité avec OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gérer les environnements pour le déploiement](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Référence sur l’utilisation sécurisée](https://docs.github.com/en/actions/reference/security/secure-use)
- [Garder vos actions à jour avec Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Utiliser des conditions pour contrôler l’exécution des travaux](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) et [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Étapes suivantes

- Surveiller l’agent après sa mise en production : [Leçon 12 : surveillance en production](../lesson-12-production-monitoring/README.md).
- Améliorer l’agent à partir de ses traces avant la prochaine mise en production : [Leçon 9 : Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Exécuter des tâches planifiées sur votre agent : [Leçon 10 : routines](../lesson-10-routines/README.md).
- Doter l’agent d’une mémoire et de compétences : [Leçon 14 : mémoire et compétences](../lesson-14-memory-and-skills/README.md).
- Revoir le déploiement lui-même : [Leçon 4](../lesson-4-agentdeployment/README.md) et [Leçon 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->