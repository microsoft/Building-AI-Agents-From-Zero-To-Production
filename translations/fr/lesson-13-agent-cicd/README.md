# Leçon 13 : Livrer des agents avec CI/CD/CD

Dans les leçons 4 et 5, vous avez déployé manuellement l’agent Developer Onboarding à l’aide de `azd deploy`. Cela convient pour une première version. Pas pour la dixième : personne ne se souvient de la version en production, personne ne relance les vérifications et une modification de prompt défectueuse parvient aux utilisateurs avant que quiconque ne la lise.

Dans cette leçon, vous ajoutez un pipeline autour du même agent. Chaque demande de tirage est évaluée. Chaque fusion est compilée, testée, déployée en préproduction, soumise à des tests de fumée, puis promue en production uniquement après l’approbation d’une personne. Vous obtenez deux workflows GitHub Actions prêts à copier, un fichier de test de fumée que vous pouvez rejouer sur votre ordinateur portable, une petite évaluation et une procédure de restauration.

> **État:** vérifié le 10 décembre 2026. La `azd ai eval` commande (extension `azure.ai.evaluations` 1.0.0-beta.2) et l’ `microsoft/ai-agent-evals` action GitHub sont en **bêta**, et certaines parties des conseils Learn sur la CI/CD pour les agents hébergés sont indiquées comme étant en **(préversion)**. Les commandes et leur résultat peuvent changer. Les pages Learn figurent dans [Sources](#sources).

> **Éléments validés:** les tests hors ligne dans `tests/test_agent_cicd.py` et `actionlint` vérifient tous deux les modèles de workflow. Les commandes exécutées par les workflows ont été rejouées manuellement sur un projet Microsoft Foundry temporaire avec azd 1.40.2 et `azure.ai.agents` 1.3.1. **Aucune exécution de workflow hébergé par GitHub n’a été lancée et `azd pipeline config` n’a pas été exécuté.** La liste complète figure dans [Éléments validés](#what-is-validated).

## Objectifs d’apprentissage

À la fin de cette leçon, vous saurez :

- Expliquer en quoi la livraison d’un agent diffère de celle d’une application ordinaire.
- Configurer une authentification sans mot de passe entre GitHub et Azure (OIDC), et savoir précisément ce que `azd pipeline config` crée.
- Conditionner les demandes de tirage à un taux de réussite minimal de l’évaluation avec `azd ai eval`.
- Déployer en préproduction, effectuer un test de fumée et promouvoir en production après approbation, sans envoyer de trafic vers une version non testée.
- Revenir en arrière en faisant pointer le point de terminaison vers une version reconnue comme fiable.
- Garder le pipeline peu coûteux, sûr pour les demandes de tirage provenant de forks et renforcé contre les attaques de la chaîne d’approvisionnement.

## Prérequis

| Vous avez besoin de | Pourquoi |
| --- | --- |
| L’agent hébergé de la leçon 4, déployé au moins une fois | Le pipeline déploie `lesson-4-agentdeployment/hosted-agent`. |
| [Leçon 3](../lesson-3-agent-evals/README.md) (évaluations) | La condition reprend le principe des évaluateurs notés par un modèle juge. |
| Un dépôt GitHub que vous pouvez administrer, avec des environnements | Les environnements hébergent les approbations et les variables propres à chaque étape. Avec l’offre GitHub Free, les environnements sont disponibles uniquement pour les dépôts publics. |
| Azure Developer CLI (`azd`) 1.40.2 ou version ultérieure | Les modèles épinglent la version 1.40.2. |
| L’ `azure.ai.agents` extension (1.3.1) | Installez-la avec `azd extension install azure.ai.agents --version 1.3.1`. |
| L’ `azure.ai.evaluations` extension (**bêta**, 1.0.0-beta.2) | Installez-la avec `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. L’ `microsoft.foundry` extension n’inclut pas le package : installez-le donc explicitement. |
| Python 3.13 | Les tests de l’agent de la leçon 4 s’exécutent avec la version 3.13 dans CI. |
| GitHub CLI (`gh`) | Définit les variables et vérifie l’épinglage des actions. |
| `jq` et `yq` (facultatif) | Rejouez les étapes du workflow sur votre machine. Les modèles utilisent les copies déjà présentes sur les exécuteurs hébergés par GitHub. |
| L’autorisation de créer une inscription d’application Microsoft Entra et d’attribuer des rôles au projet Foundry | OIDC nécessite une identité pour le pipeline. Demandez à un administrateur si vous ne pouvez pas la créer. |

Les modèles lisent le nom du déploiement de modèle dans la `MODEL_DEPLOYMENT` variable, et le cours utilise `gpt-5.1` pour le chat et pour le modèle juge de l’évaluation. Les modèles sont retirés selon un calendrier publié : consultez donc le [calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) avant de choisir un déploiement pour un pipeline qui s’exécutera pendant des mois.

## En quoi la livraison d’un agent diffère de celle d’une application

Un pipeline d’agent comporte les mêmes étapes que n’importe quel autre : compilation, test, déploiement, mise en production. Ce qui change, c’est ce que chaque étape peut garantir.

| Point concerné | Pipeline d’application ordinaire | Pipeline d’agent |
| --- | --- | --- |
| Signification d’un test réussi | Même entrée, même sortie. Vous vérifiez l’égalité. | Le même prompt produit une formulation différente à chaque fois. **Cas de test de fumée** utilisez des sous-chaînes approximatives, insensibles à la casse, pour prouver que l’agent fonctionne et reste dans son périmètre. Une **évaluation** évalue la qualité : un modèle juge note les réponses sur un jeu de données, et la condition porte sur un taux de réussite, pas sur « tout au vert ». |
| Ce qui change sans commit | Presque rien : les dépendances sont verrouillées. | Les versions du déploiement de modèle (sont retirées, les quotas évoluent), les points de terminaison des outils et le contenu du magasin vectoriel changent. Le même commit peut se comporter différemment la semaine suivante : exécutez donc également des vérifications selon un calendrier ([Leçon 12](../lesson-12-production-monitoring/README.md)). |
| Déploiement ou mise en production | Le déploiement est la mise en production. | `azd deploy` crée un nouvel agent immuable **versionné**. Le point de terminaison de l’agent sert la version la plus récente, sauf si vous en épinglez une. La mise en production consiste à modifier le routage : épinglez donc d’abord la version en production. |
| Restauration | Redéployez l’ancienne compilation. | Faites pointer le point de terminaison vers une version antérieure. Les versions restent disponibles jusqu’à leur suppression, et leurs numéros ne sont jamais réutilisés. |
| Identités | Une identité de déploiement. | L’identité du pipeline effectue le déploiement. L’identité propre à chaque agent appelle les modèles et les outils au moment de l’exécution. Attribuez à chacune uniquement les rôles nécessaires. |
| Environnements | Souvent une application avec plusieurs emplacements. | Learn recommande un projet Foundry par environnement. |
| Coût d’une exécution de test | Minutes de processeur. | Les jetons de modèle aussi. Une évaluation de cinq lignes a utilisé environ 10 000 à 12 000 jetons du modèle juge et a pris environ une minute lors du rejeu de cette leçon. |

## Contenu de cette leçon

| Parcours | Description |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push vers `main`: compilation et tests, déploiement en préproduction, test de fumée, puis promotion en production après approbation. |
| `workflows/evaluate-agent.yml` | Condition sur les demandes de tirage : vérifications hors ligne pour tout le monde, évaluation en direct pour les demandes provenant du même dépôt. |
| `smoke-cases.json` | Cinq cas de test de fumée rejouables, au format utilisé par le workflow de test de fumée du cours. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | La définition de l’évaluation et son jeu de données de cinq lignes. |
| `evals/evidence.jq` | Crée l’artefact de preuve à partir d’une liste d’autorisation, afin que les réponses de l’agent ne quittent jamais l’exécution. |
| `rollback.md` | La procédure de restauration. |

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

| Condition | Emplacement | Le pipeline s’arrête si |
| --- | --- | --- |
| Tests unitaires | `build-test`, `offline-checks` | Un test de l’agent échoue ou si l’agent n’a aucun test. |
| `azd ai agent doctor --local-only` | `build-test` | La définition du projet ou les fichiers de packaging sont défectueux. Aucune authentification Azure. |
| Cas de test de fumée | `deploy-staging`, `promote-production` | Une version déployée ne répond pas ou sort de son périmètre. |
| Taux de réussite de l’évaluation | `live-eval` | Moins de 80 % des lignes réussissent. |
| Approbation de l’environnement | `evaluation`, `production` | Un réviseur obligatoire n’a pas donné son approbation. |
| Vérification de la version servie | `promote-production` | Le point de terminaison ne sert pas la version que vous venez de promouvoir. |

## Étape 1 : Exécuter les vérifications sur votre machine

Exécutez ce que le travail `build-test` exécute, pour qu’un pipeline en échec ne vous prenne jamais par surprise.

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

La commande renvoie 0 si au moins une vérification a réussi et qu’aucune n’a échoué, 1 si une vérification a échoué et 2 si toutes les vérifications ont été ignorées. `azd env new` définit le nouvel environnement comme environnement par défaut ; une fois terminé, supprimez donc le dossier `.azure/offline` et exécutez `azd env select <your-environment>` pour retrouver votre propre environnement.

## Étape 2 : Rejouer les cas de test de fumée

`smoke-cases.json` a le même format que le fichier utilisé par le workflow de test de fumée du cours. Chaque cas envoie un prompt au point de terminaison Responses de l’agent et vérifie la réponse :

| Assertion | Signification |
| --- | --- |
| `status` | Le code d’état HTTP doit correspondre. |
| `contains_any` | Au moins un des mots doit apparaître. |
| `contains_all` | Tous les mots doivent apparaître. |
| `contains_none` | Aucun des mots ne doit apparaître. |

La comparaison ignore la casse et tolère donc que l’agent reformule une réponse. `save_response_id_as` et `use_previous_response_id` enchaînent deux tours, ce qui permet à `threading-turn-2` de vérifier que l’agent se souvient de ce que vous avez dit.

Limitez le nombre de cas de test de fumée et leur coût. Ils prouvent que l’agent fonctionne et reste dans son périmètre. L’évaluation juge la qualité.

Le pipeline exécute ces cas avec l’ `JFolberth/ai-smoketest` action. Vous pouvez exécuter le même script de test, épinglé au même commit, depuis votre ordinateur portable. Déployez d’abord l’agent et lisez la version qu’il a créée :

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Le `show` résultat inclut des identifiants ; ne lisez donc que les champs dont vous avez besoin : `name`, `version` et `status`.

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

Remplacez `--agent-version 1` par la version `show` indiquée. Omettez l’indicateur pour tester la version servie par le point de terminaison. Définissez `FOUNDRY_PROJECT_ENDPOINT` sur `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Supprimez `smoke-tests.py` une fois terminé. Il s’agit d’une copie téléchargée, qui ne fait pas partie de la leçon.

## Étape 3 : Laisser GitHub s’authentifier auprès d’Azure sans secret

OpenID Connect (OIDC) permet à un workflow d’échanger un jeton GitHub de courte durée contre un jeton Azure. Vous ne stockez aucun mot de passe. Azure fait confiance à un **justificatif d’identité fédéré** qui indique que les jetons issus de ce dépôt, avec ce sujet, peuvent agir en tant que cette application. L’ `azure/login` action effectue l’échange. `azd config set auth.useAzCliAuth true` permet ensuite à azd de réutiliser cette session Azure CLI.

Vous avez deux façons de créer l’identité :

| | `azd pipeline config` | Manuelle (portail ou `az`) |
| --- | --- | --- |
| Effort | Une commande interactive. | Davantage d’étapes. |
| Rôles | Attribue par défaut les rôles Contributeur et Administrateur de l’accès utilisateur. `--principal-role` modifie les rôles. | Vous attribuez les rôles indiqués par Learn : **Utilisateur Foundry** et **Contributeur** sur le projet Foundry. |
| Justificatifs d’identité fédérés | Sujets de branche et de demande de tirage uniquement. | Un pour chaque sujet utilisé, y compris les environnements. |
| Variables | Écrit les variables du dépôt. | Vous les écrivez. |
| Adapté à | L’apprentissage dans un abonnement sandbox. | Les abonnements partagés et de production. |

### Ce que `azd pipeline config` fait

`azd pipeline config` est interactif. Il ne peut pas s’exécuter avec `--no-prompt`, même lorsque azd active lui-même le mode sans invite dans CI. Comme cette commande modifie votre locataire, cette leçon ne l’a **pas** exécutée. La description ci-dessous provient de l’aide de la commande et du code source d’azd 1.40.2.

```bash
azd pipeline config
```

La commande :

1. crée ou réutilise (`--principal-id`, `--principal-name`), une inscription d’application Microsoft Entra et un principal de service.
2. Lui attribue des rôles. Par défaut, il s’agit des rôles Contributeur et Administrateur de l’accès utilisateur sur votre abonnement, ce qui dépasse largement les besoins d’un pipeline de déploiement.
3. Ajoute des justificatifs d’identité fédérés avec l’émetteur `https://token.actions.githubusercontent.com` et l’audience `api://AzureADTokenExchange`. Les sujets sont `repo:<owner>/<repo>:pull_request`, votre branche actuelle et `main`.
4. Définit les **variables**, du dépôt, et non des secrets : `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` et `AZURE_CLIENT_ID`. Ces identifiants ne sont pas des informations d’identification. Les secrets proviennent uniquement de `pipeline.secrets` dans `azure.yaml`.
5. Ajoute un fichier de démarrage `.github/workflows/azure-dev.yml` lorsque votre dépôt n’en contient aucun. Il n’est pas épinglé et comporte une `id-token: write`au niveau supérieur ; utilisez donc plutôt les modèles de cette leçon.

Cela ne **pas** crée d’identifiants fédérés pour les environnements GitHub. Si vous utilisiez une ancienne version d’azd et que vos paramètres Bicep ou Terraform contiennent des guillemets, des barres obliques inverses ou des retours à la ligne, relancez la commande après la mise à niveau vers azd 1.40.2, car cette version a changé la manière dont ces valeurs sont stockées (consultez les notes de version dans [Sources](#sources)).

N’utilisez pas `--auth-type client-credentials` pour ce pipeline. Il crée un secret à longue durée de vie, précisément ce qu’OIDC permet d’éviter.

### Ajouter les identifiants d’environnement

Un travail qui déclare `environment:` reçoit le sujet OIDC `repo:<owner>/<repo>:environment:<name>`. Chacun des trois environnements des modèles a besoin de son propre identifiant fédéré :

| Travail | Environnement | Sujet |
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

Accordez ensuite à l’identité les rôles répertoriés par Learn pour le déploiement du code, **Utilisateur Foundry** et **Contributeur**, sur le projet Foundry cible. Limitez l’affectation au projet, et non à l’abonnement. Les déploiements de conteneurs nécessitent des rôles Azure Container Registry supplémentaires. Utilisez un projet Foundry distinct et, idéalement, une identité distincte pour la production.

## Étape 4 : créer les environnements et les variables

Créez les environnements dans **Paramètres** > **Environnements**:

| Environnement | Utilisé par | Protection |
| --- | --- | --- |
| `evaluation` | L’évaluation en direct de la demande de fusion | Réviseurs obligatoires. Une demande de fusion provenant du même dépôt peut modifier le fichier de workflow ; cette approbation empêche donc le code non révisé d’accéder à Azure. |
| `staging` | Déployer en préproduction | Branches de déploiement : `main` uniquement. |
| `production` | Promouvoir en production | Réviseurs obligatoires (jusqu’à six), **Empêcher l’auto-révision**, branches de déploiement : `main` uniquement. |

Le `environment:` d’un travail détermine les variables et secrets de l’environnement qu’il lit, et les secrets d’environnement ne sont accessibles au travail qu’une fois les approbations obtenues. C’est pourquoi les modèles lisent les valeurs Foundry de chaque environnement. La seule exception est `AGENT_EVAL_ENABLED`: le `live-eval` du travail `if:` est évalué avant que son environnement soit connu ; ce paramètre doit donc être une variable de **dépôt** .

Ajoutez ces variables à **chaque** environnement, avec les valeurs propres à celui-ci. Utilisez `gh variable set` ou la page des paramètres :

| Nom | Valeur |
| --- | --- |
| `AZURE_CLIENT_ID` | L’identifiant d’application de l’inscription d’application (client) . |
| `AZURE_TENANT_ID` | L’identifiant de votre locataire Entra. |
| `AZURE_SUBSCRIPTION_ID` | L’abonnement qui contient le projet Foundry. |
| `AZURE_LOCATION` | La région du projet, par exemple `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | L’identifiant de ressource Azure du projet, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Le nom du déploiement de modèle dans ce projet, par exemple `gpt-5.1`. |
| `VECTOR_STORE_ID` | Le magasin de vecteurs dans lequel l’agent de la leçon 4 effectue ses recherches. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Activez ensuite l’évaluation en direct. Elle est désactivée tant que vous ne définissez pas cette variable de dépôt :

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets ou variables ?

| Valeur | À stocker sous | Pourquoi |
| --- | --- | --- |
| Identifiants client, de locataire et d’abonnement | Variable (ou secret d’environnement si votre organisation le préfère) | Ils identifient l’identité. Ce ne sont pas des identifiants d’authentification : c’est le sujet de l’identifiant fédéré qui détermine qui peut se connecter. Les modèles lisent `secrets.X || vars.X`, les deux options conviennent donc. |
| Point de terminaison Foundry, identifiant de projet, nom du modèle | Variable | Configuration. |
| Mots de passe, clés, secrets client | Nulle part. | OIDC les rend inutiles. Si vous en ajoutez un, stockez-le comme secret d’environnement et ne l’affichez jamais. |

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

Modifiez ces éléments avant l’envoi :

| Emplacement | Élément |
| --- | --- |
| `env:` en haut de chaque fichier | `AGENT_DIR`, `SERVICE` (le nom du service dans `azure.yaml`), `SMOKE_CASES`, ainsi que les versions épinglées. |
| `paths:` filtres | Les filtres ne peuvent pas lire `env`, modifiez donc aussi les chemins littéraux. |
| `PASS_RATE`, `MAX_ROWS` | Le seuil de validation et la limite de taille du jeu de données dans `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` et votre propre jeu de données. |

Chaque action des modèles est épinglée à un SHA de commit complet, avec la version dans un commentaire final. Vérifiez vous-même chaque épinglage. La commande affiche le commit vers lequel pointe l’étiquette :

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Pour `actions/checkout` à `v7.0.1` elle affiche `3d3c42e5aac5ba805825da76410c181273ba90b1`, la valeur utilisée dans les modèles.

## Fonctionnement du workflow de déploiement

`deploy-hosted-agent.yml` s’exécute lors d’un envoi qui modifie `main` l’agent, les cas de test de fumée ou le workflow, ainsi qu’à la demande. Ses `permissions` de niveau supérieur sont vides. Chaque travail ne demande que les autorisations nécessaires, et seuls les deux travaux de déploiement reçoivent `id-token: write`.

### Compiler et tester

`build-test` n’a pas accès à Azure. Il installe les dépendances de l’agent et exécute ses tests unitaires (et échoue s’il n’y en a aucun, car un pipeline sans tests ne valide rien), valide `smoke-cases.json` avec `jq`, puis exécute `azd ai agent doctor --local-only` avec des valeurs fictives.

### Déployer en préproduction

`deploy-staging` s’exécute dans l’environnement `staging` , un à la fois (`cancel-in-progress: false`, afin qu’une nouvelle exécution attende plutôt que d’interrompre un déploiement en cours). Le travail se connecte avec OIDC, puis :

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` s’exécute sur un exécuteur vierge ; le workflow définit donc chaque valeur dont l’agent `azure.yaml` a besoin : le locataire, le point de terminaison et l’identifiant du projet, le déploiement de modèle et le magasin de vecteurs. Le workflow écrit le résultat de `show` dans un fichier sous `$RUNNER_TEMP` et n’affiche que la version et l’état. L’état doit être `active`. Les cas de test de fumée s’exécutent ensuite exactement sur cette version.

Avant le déploiement, le workflow vérifie que `azure.yaml` figure dans le manifeste de l’agent `.agentignore`. azd empaquette `azure.yaml` le code, sauf si vous l’excluez, et le travail de production modifie `azure.yaml` dans l’espace de travail de l’exécuteur. Sans cette exclusion, une modification du routage changerait le paquet et créerait une nouvelle version.

### Promouvoir en production

`promote-production` attend l’approbation d’un réviseur. Comme celui-ci peut approuver plusieurs heures après l’envoi, le travail commence par une vérification : si `main` contient un commit plus récent que celui compilé par cette exécution, il s’arrête. Approuvez plutôt l’exécution la plus récente. Ensuite :

1. **Rechercher la version actuellement servie en production.** Un exécuteur vierge ne possède aucun état azd pour l’agent ; le travail interroge donc l’API REST Foundry pour connaître la version servie par le point de terminaison. Une réponse 404 signifie qu’il s’agit de la première mise en production.
2. **Épingler la production sur cette version.** Le point de terminaison suit la version la plus récente, sauf si un sélecteur de version indique le contraire, et `azd deploy` applique le sélecteur dans `azure.yaml`. Le travail écrit donc une règle à 100 % pour la version actuelle dans `azure.yaml`, puis exécute `azd ai agent endpoint update "$SERVICE" --force --no-prompt` et vérifie le résultat avec `azd ai agent endpoint show "$SERVICE" -o json`. Aucune nouvelle version n’est créée.
3. **Déployer la version candidate.** `azd deploy --no-prompt` crée la nouvelle version. La production continue de servir la version épinglée.
4. **Tester la version candidate** dans une session épinglée sur cette version. Une session épinglée reste sur la version candidate pendant son exécution. Après le délai d’inactivité (15 minutes par défaut) , elle reprend sur la version du point de terminaison.
5. **Promouvoir.** Écrire une règle à 100 % pour la version candidate et exécuter `endpoint update` de nouveau.
6. **Vérifier.** Une nouvelle requête sans session doit être traitée par la version promue. La réponse indique cette version dans `agent_reference.version`.
7. **Effectuer de nouveau le test de fumée comme le feraient les clients**, sans version spécifiée.
8. **Annuler en cas d’échec.** Si une étape échoue après la promotion, le travail épingle de nouveau la version précédente. Il ne supprime jamais la version candidate. Voir [rollback.md](rollback.md).

Trois détails sont importants, et la relecture de cette leçon a confirmé chacun d’eux :

- Le sélecteur est une valeur littérale. azd ne développe pas `${VAR}` dans `agentEndpoint`, le travail modifie donc le fichier dans l’espace de travail de l’exécuteur. Cette modification n’est jamais validée dans le dépôt.
- Le sélecteur accepte une seule règle à 100 %. Une répartition en deux règles a été rejetée avec une erreur HTTP 400 ; les modèles dirigent donc tout le trafic vers une seule version.
- La première mise en production ne peut pas être soumise à cette validation. Il n’y a rien à épingler et le sélecteur par défaut sert la version la plus récente. L’approbation et le test de fumée en préproduction la protègent tout de même.

## Étape 6 : soumettre les demandes de fusion à une évaluation

`evaluate-agent.yml` comporte deux travaux.

**`offline-checks`** s’exécute pour chaque demande de fusion, y compris celles provenant de forks. Il exécute les tests de l’agent, valide les cas de test de fumée, vérifie que la définition de l’évaluation comporte une cible d’agent et au moins un évaluateur, et échoue si le jeu de données est vide, contient une ligne sans `query`, ou comporte plus de `MAX_ROWS` lignes. Il ne consomme aucun jeton.

**`live-eval`** ne s’exécute que si toutes les conditions suivantes sont remplies : la variable de dépôt `AGENT_EVAL_ENABLED` est `true`, la demande de fusion provient du même dépôt, elle n’est pas en brouillon et son auteur n’est pas Dependabot. Les demandes de fusion provenant de forks ou de Dependabot ne reçoivent ni secret ni jeton OIDC et n’accèdent donc jamais à ce travail. Celui-ci :

1. Déploie le code de la demande de fusion sous la forme d’un agent **temporaire** nommé `<agent>-pr<number>-<run id>`, en attribuant au service un nouveau nom dans la copie de `azure.yaml`présente sur l’exécuteur. Chaque demande de fusion teste son propre code sans jamais toucher à l’agent réel.
2. Effectue des tests de fumée sur l’agent temporaire. Cinq requêtes peu coûteuses vérifient que le déploiement fonctionne avant que l’évaluation ne consomme des jetons de jugement.
3. Enregistre l’évaluation sous un nom propre à l’exécution, la lance et attend :

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Crée un artefact de **preuves** avec `evals/evidence.jq`, écrit un tableau récapitulatif dans le travail et fait échouer la vérification si le seuil d’évaluation n’est pas atteint.
5. Supprime toujours l’évaluation et l’agent temporaire, même en cas d’échec ou d’annulation :

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Fonctionnement du taux de réussite

`--fail-on "pass-rate=0.8"` divise le nombre de lignes réussies par le nombre total de lignes. Les lignes en échec, en erreur ou ignorées sont toutes comptabilisées dans le total ; une ligne défectueuse pèse donc autant qu’une réponse incorrecte.

La définition dans `evals/azure.eval.yaml` utilise l’évaluateur intégré `builtin.relevance` , qui attribue à chaque réponse une note de 1 à 5. Une ligne est réussie si sa note atteint le seuil de l’évaluateur, qui est de 3 sauf si vous définissez `initializationParameters.threshold`. La relecture a confirmé que le seuil propre à chaque évaluateur est respecté. Le modèle de jugement provient de `MODEL_DEPLOYMENT`, le travail n’a donc besoin d’aucun autre déploiement.

Deux détails ont pris du temps lors de la relecture :

- **Mapper la réponse sur `{{sample.output_text}}`.** Le mappage par défaut envoie `sample.output_items`, ce qui provoque une erreur lorsque l’agent a appelé l’outil MCP hébergé. Les lignes en erreur sont prises en compte dans le taux de réussite.
- **Utiliser le nom de l’évaluation, et non son ID, pour la première exécution.** `azd ai eval run start` a besoin de `--eval <name>` et de `--path`. La commande `create` d’un exécuteur vierge crée toujours un nouveau groupe d’évaluation, d’où le nom propre à chaque exécution et sa suppression.

### Codes de sortie

Learn indique que la commande renvoie le code 1 en cas de problème de qualité comme de défaillance opérationnelle. Lors de la relecture, azd 1.40.2 avec `azure.ai.evaluations` 1.0.0-beta.2 a renvoyé **2** en cas de problème de qualité et **1** en cas d’erreur opérationnelle. Le workflow considère tout code de sortie non nul comme un échec ; il ne dépend donc pas de cette distinction. Vos propres scripts devraient faire de même.

### Contenu des preuves

L’export brut contient les réponses complètes de l’agent, un lien vers un rapport et un nom d’utilisateur ; le workflow ne le téléverse donc jamais. `evals/evidence.jq` ne copie qu’une liste d’autorisation : les paramètres du contrôle, l’état et le nombre d’exécutions, l’utilisation des jetons et, pour chaque ligne, la requête, la version de l’agent, l’évaluateur, le score, le seuil, le libellé et une justification du juge limitée à 300 caractères. La justification peut citer quelques mots de la réponse ; traitez donc l’artefact comme sensible. Il est conservé pendant 14 jours. Les fichiers bruts sont supprimés lors de l’étape de nettoyage.

### Exécuter le contrôle soi-même

Avant de faire confiance à la CI, exécutez le contrôle sur votre agent déployé. `evals/azure.eval.yaml` cibles `dev-onboarding`.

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

Récupérez `<run-id>` depuis la sortie. Transmettez le code de sortie du contrôle à `run start` contient les réponses complètes et un lien vers un rapport ; il est donc ignoré par Git. Supprimez-le lorsque vous avez terminé. Dans PowerShell, remplacez `--arg gate_exit`. `export.json` par `"$FOUNDRY_PROJECT_ENDPOINT"` et utilisez `$env:FOUNDRY_PROJECT_ENDPOINT` Alternatives `cd lesson-13-agent-cicd\evals`.

### Bêta (Learn présente également)

l’action GitHub `microsoft/ai-agent-evals` , qui prend des identifiants d’agent comme (`v3-beta`). Elle est en `name:version`bêta **; il s’agit d’une balise mouvante, et cette leçon ne l’a pas exécutée. Si vous l’adoptez, épinglez-la sur un commit vérifié, comme toute autre action utilisée ici.**, Remarque sur l’API Evals

### Le SDK Python OpenAI affiche un avis indiquant que l’API Evals de la plateforme OpenAI est obsolète et sera arrêtée le 30 novembre 2026. Les exécutions d’évaluation de cette leçon ont néanmoins réussi le 10 décembre 2026, et les pages Learn concernant

et l’action GitHub, consultées ce jour-là, ne mentionnaient pas l’obsolescence. Cette leçon utilise `azd ai eval` , la méthode que Learn documente pour les pipelines. Relisez les pages Learn dans `azd ai eval`Sources [avant de vous appuyer dessus et surveillez les changements.](#sources) Protection des branches

## Protégez

dans `main` Paramètres **Branches** > **ou avec un jeu de règles** (:):

- Exigez une demande de tirage avant la fusion et l’approbation des propriétaires du code. Ajoutez une `CODEOWNERS` entrée pour `.github/workflows/` afin que les changements apportés aux workflows soient examinés par les personnes responsables du pipeline.
- Exiger les vérifications d’état **Vérifications hors ligne** et **Évaluer l’agent de la demande de tirage**.
- Exigez que les branches soient à jour avant la fusion.
- Bloquez les poussées forcées et les suppressions.

Un travail obligatoire qui est **ignoré** est signalé comme `Success` et ne bloque pas la fusion. C’est ainsi que les demandes de tirage provenant de forks, les demandes de tirage brouillon et celles sans `AGENT_EVAL_ENABLED` peuvent passer le contrôle en direct. Pour les contributions provenant d’un fork, examinez le changement, puis poussez la branche vers votre dépôt afin que la demande de tirage provienne du même dépôt et exécute le contrôle. Traitez l’absence de `AGENT_EVAL_ENABLED` comme un contrôle désactivé, et non comme un contrôle réussi.

## Maîtrise des coûts

| Mesure | Utilisation dans les modèles |
| --- | --- |
| Filtres de chemin | Les deux workflows ne s’exécutent que lorsque l’agent, l’évaluation, les cas de test rapide ou le fichier de workflow changent. |
| Concurrence | L’évaluation annule une exécution précédente de la même demande de tirage. Les travaux de déploiement sont plutôt mis en file d’attente, afin qu’un déploiement ne soit jamais interrompu en cours de route. |
| Règles d’exclusion | Les demandes de tirage brouillon, celles provenant de forks et celles de Dependabot ne lancent jamais le travail en direct. |
| Un interrupteur | Le travail en direct reste désactivé tant que `AGENT_EVAL_ENABLED` n’est pas `true`. |
| Une limite de lignes | `MAX_ROWS` (25) fait échouer le travail hors ligne avant que des jetons soient dépensés. |
| Petits jeux de données | Une évaluation de cinq lignes a utilisé environ 10 000 à 12 000 jetons de juge et a duré de 50 à 75 secondes. |

Les appels au juge sont comptabilisés dans le quota de jetons par minute du déploiement ; deux demandes de tirage évaluées simultanément peuvent donc provoquer une erreur HTTP 429 sur un petit déploiement. Si cela se produit, utilisez un déploiement distinct pour la CI. Si un exécuteur s’arrête avant l’étape de nettoyage, l’agent temporaire et l’évaluation restent en place. Supprimez régulièrement les éléments résiduels : les agents sont nommés `<agent>-pr<number>-<run id>`et les évaluations `pr<number>-<run id>-<attempt>`. La suppression d’une évaluation ne supprime pas le jeu de données qu’elle a utilisé : après la réexécution des commandes de cette leçon, les jeux de données nommés `eval-data-<timestamp>` dont les lignes correspondaient à `evals/dataset.jsonl` étaient encore dans le projet ; supprimez-les également ((voir [Nettoyage](#clean-up))). Ne relancez pas les contrôles des demandes de tirage selon un calendrier. L’évaluation continue de la production est [Leçon 12](../lesson-12-production-monitoring/README.md).

## Rétablir une version précédente

`rollback.md` est le guide d’exploitation. En bref : un retour arrière est un changement de routage, pas un redéploiement. Épinglez le point de terminaison sur la dernière version stable avec `azd ai agent endpoint update`, puis vérifiez quelle version répond. Ne supprimez pas précipitamment la mauvaise version. Learn précise explicitement que la supprimer ne constitue pas un retour arrière.

## Sécuriser le pipeline

| Pratique | Pourquoi |
| --- | --- |
| Épinglez chaque action sur le SHA complet d’un commit et ajoutez la version dans un commentaire final | Les balises changent. Une balise compromise s’exécute dans votre pipeline avec vos autorisations. |
| Laissez Dependabot mettre à jour les épingles | Voir l’extrait ci-dessous. Il met à jour le SHA et le commentaire ensemble. |
| Activez la règle du dépôt qui impose des SHA de commit complets pour les actions | La plateforme rejette alors les actions non épinglées au lieu de s’en remettre à leur examen. |
| `permissions: {}` en haut, puis pour chaque travail | Un travail ne reçoit que ce qu’il a demandé. `id-token: write` n’apparaît que dans les travaux qui se connectent à Azure. |
| `persist-credentials: false` lors de l’extraction du dépôt | Le jeton du travail ne reste pas dans le dépôt extrait. |
| N’utilisez jamais `pull_request_target` avec du code provenant de la demande de tirage | Il s’exécute avec des secrets. Ces modèles utilisent `pull_request`. |
| Ne placez jamais de texte `${{ github.event.* }}` à l’intérieur de `run:` | Les titres non fiables et les noms de branche deviennent du code shell. Transmettez-les via `env:`. |
| N’affichez pas `azd env get-values` ni la sortie brute de `azd ai agent show` dans les journaux | Ils contiennent des identifiants et des points de terminaison. Affichez uniquement les deux champs dont vous avez besoin. |
| Évitez de placer les identifiants dans les blocs d’étapes `env:` que vous ne pouvez pas masquer | GitHub affiche les valeurs d’une étape `env:` en haut de son journal ; les modèles transmettent donc les identifiants d’exécution dans des fichiers situés dans `$RUNNER_TEMP`. |
| Examinez les changements apportés à `.github/workflows/` via les propriétaires du code | Une demande de tirage provenant du même dépôt peut modifier le workflow qui obtient l’accès à Azure. L’approbation de l’ `evaluation` environnement constitue la deuxième mesure de contrôle. |

Dependabot ne lit les workflows que sous `.github/workflows/`; copiez donc d’abord les modèles. Enregistrez ceci sous `.github/dependabot.yml`:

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
| `azure/login` échoue avec `AADSTS70021`, aucun enregistrement d’identité fédérée correspondant | Le sujet OIDC du travail ne possède aucune information d’identification fédérée. Les travaux qui utilisent `environment:` ont un sujet d’environnement, et `azd pipeline config` n’en crée pas. | Ajoutez une information d’identification pour `repo:<owner>/<repo>:environment:<name>` ([l’étape 3](#add-the-environment-credentials)). |
| `azure/login` ne peut pas obtenir de jeton d’identification | Le travail ne dispose pas de l’autorisation `id-token: write`. | Ajoutez cette autorisation uniquement à ce travail. |
| `azd deploy` ou `azd ai agent delete` échoue avec une erreur d’autorisation (généralement une erreur HTTP 403) | L’identité ne dispose pas du rôle Foundry User ou Contributor sur le projet. | Attribuez les deux rôles au niveau du projet. |
| `azd ai agent show` échoue dans un environnement azd neuf | `show` lit des valeurs que `azd deploy` écrit dans l’environnement azd ; or un exécuteur neuf ne les possède pas encore. | Exécutez `show` après `azd deploy` dans le même travail. `azd ai agent endpoint show` fonctionne dans un environnement neuf. |
| `azd ai agent doctor` (sans `--local-only`) échoue sur **Les agents hébergés sont actifs** | L’agent n’a pas encore été déployé dans ce projet. | Exécutez `azd deploy`. Le pipeline utilise uniquement `--local-only` avant le déploiement. |
| « Arrêter si un commit plus récent a été poussé » | Vous avez approuvé ou relancé une ancienne exécution. | Approuvez la dernière exécution. Un retour arrière consiste à réépingler une version, pas à relancer ([rollback.md](rollback.md)). |
| Un cas de test rapide échoue à l’ `contains_any` | Il s’agit soit d’une véritable régression, soit d’une formulation qui a changé. | Lisez la réponse dans le journal du travail, exécutez le même cas depuis votre ordinateur ([l’étape 2](#step-2-replay-the-smoke-cases)), puis corrigez les instructions ou élargissez les termes acceptés. |
| L’évaluation contient `errored` lignes | Le mappage de réponse par défaut ne gère pas les lignes d’appel d’outil. | Mappez `response` sur `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` échoue | La première exécution nécessite le nom de l’évaluation et `--path`. | Transmettez le nom, comme le fait le workflow. |
| L’étape de contrôle se termine avec le code 2 | Un seuil de qualité n’est pas respecté ((voir [Codes de sortie](#exit-codes)). | ). Consultez le tableau récapitulatif du travail, puis corrigez l’agent ou le seuil. |
| `azd ai eval` avertit qu’il n’a pas pu lire l’état de l’extension | `delete` a été exécuté hors d’un projet azd. Cet avertissement est sans conséquence. | Ignorez-le. Vérifiez que l’évaluation a bien été supprimée. |
| L’évaluation reçoit une erreur HTTP 429 | Le quota du déploiement du juge est épuisé. | Attendez et relancez, augmentez le quota ou utilisez un déploiement distinct pour la CI. |
| « Aucun test/test_*.py » : erreur | L’agent n’a aucun test unitaire. | Ajoutez des tests. Un pipeline sans tests ne contrôle rien. |
| Agents résiduels nommés `<agent>-pr<number>-<run id>` | L’étape de nettoyage ne s’est pas exécutée. | Supprimez-les dans le portail Foundry. |

## Nettoyage

Si vous avez créé un vrai pipeline pour vous entraîner, supprimez ce que vous avez créé :

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

La première commande supprime l’agent que le service `dev-onboarding` dans `azure.yaml` décrit, avec toutes ses versions. Exécutez-la dans le dossier de l’agent : azd recherche le nom du service dans `azure.yaml`; un nom d’agent différent du nom du service est donc rejeté. Ajoutez `--version <number>` pour supprimer une version. `azd ai eval delete` supprime l’évaluation et ses exécutions, mais pas le jeu de données utilisé. Les jeux de données nommés `eval-data-<timestamp>` dont les lignes correspondent à votre `evals/dataset.jsonl` restent dans le projet ; répertoriez-les et supprimez-les également. Les commandes relatives aux jeux de données proviennent de l’extension distincte en bêta `azure.ai.dataset` et [la leçon 9](../lesson-9-agent-optimizer/README.md#clean-up) explique comment l’installer, quelles commandes utiliser et pourquoi vérifier les lignes d’un jeu de données avant de le supprimer à partir de son préfixe. Supprimez ensuite les environnements dans **Paramètres** > **Environnements** ainsi que la variable `AGENT_EVAL_ENABLED` , puis supprimez les workflows copiés. La suppression de l’inscription de l’application supprime ses informations d’identification fédérées.

## Éléments validés

Vérifié le 10 décembre 2026 avec azd 1.40.2, `azure.ai.agents` 1.3.1 et `azure.ai.evaluations` 1.0.0-beta.2 (**Bêta**).

**Exécuter en direct** sur un projet Microsoft Foundry temporaire, en exécutant manuellement les commandes des workflows avec une identité de développeur :

- Adoption de la `azure.yaml` leçon 4 dans un dossier de travail avec `azd ai agent init --template`, puis `azd deploy --no-prompt`.
- Les cinq cas de test rapide (5 sur 5 réussis), à la fois avec le script d’exécution de l’ [étape 2](#step-2-replay-the-smoke-cases) et avec la requête simple de [`rollback.md`](rollback.md), dans bash et PowerShell.
- Épinglage du point de terminaison sur une version, déploiement d’une nouvelle version, promotion de celle-ci, vérification de la version servie via `agent_reference.version`, retour arrière et `azd ai agent delete --version`.
- La `.agentignore` modification : le propre `.agentignore`, `azd package` de la leçon 4 place `azure.yaml` dans le package de code. En excluant `azure.yaml` , modifier le sélecteur de version et relancer `azd deploy --no-prompt` n’a créé aucune nouvelle version.
- Le contrôle d’évaluation : `create`, `run start`, `run show --wait --fail-on`, `run output export`et `delete`, y compris le filtre de données probantes, un seuil par évaluateur et les codes de sortie.
- Le processus qui crée un agent temporaire par demande de tirage, avec nettoyage.
- `azd ai agent doctor --local-only` (7 réussis, 0 échoué, 8 ignorés).

**Vérifié hors ligne:** `tests/test_agent_cicd.py` analyse les deux workflows et vérifie les épingles, les autorisations, les déclencheurs, les tests rapides, les fichiers d’évaluation, le filtre des preuves ainsi que les commandes et les indicateurs de ce README. `actionlint` La version 1.7.12 n’a signalé aucun problème avec ShellCheck pour l’un ou l’autre modèle.

**Non exécuté:**

- Une exécution de workflow hébergée par GitHub, donc les approbations d’environnement, l’authentification OIDC depuis un exécuteur, le comportement de concurrence lorsqu’un travail attend une approbation et le téléversement d’artefacts n’ont pas été testés.
- `azd pipeline config` et `az ad app federated-credential create`. Leurs descriptions proviennent du texte d’aide et du code source d’azd.
- L’ `microsoft/ai-agent-evals` action.
- L’ensemble minimal de rôles Azure. La relecture a utilisé une identité de développeur.
- La suppression d’un agent supprime-t-elle également son identité d’agent Entra ?
- Des projets distincts pour la préproduction et la production. La relecture a utilisé un seul projet pour les deux étapes.

## Sources

- [Configurer l’intégration continue/déploiement continu pour les agents hébergés avec l’Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (aperçu)
- [Configurer l’intégration continue/déploiement continu pour un agent hébergé](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Comment exécuter une évaluation dans une action GitHub](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (aperçu)
- [Exécuter des évaluations d’agents avec l’interface CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (aperçu)
- [Présentation de l’extension d’évaluations Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promouvoir des agents hébergés en production avec l’Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gérer les agents hébergés](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Cycle de vie du développement d’agents dans Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agents hébergés dans Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [S’authentifier auprès d’Azure à partir de GitHub Actions avec OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Découvrir la prise en charge de l’intégration continue et du déploiement continu par Azure Developer CLI/pipelines de déploiement continu](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Notes de version d’azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [À propos du renforcement de la sécurité avec OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Gérer les environnements de déploiement](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Référence sur l’utilisation sécurisée](https://docs.github.com/en/actions/reference/security/secure-use)
- [Maintenir vos actions à jour avec Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Utiliser des conditions pour contrôler l’exécution des tâches](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) et [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Étapes suivantes

- Surveiller l’agent après sa mise en production : [Leçon 12 : surveillance en production](../lesson-12-production-monitoring/README.md).
- Améliorer l’agent à partir de ses traces avant la prochaine mise en production : [Leçon 9 : Optimiseur d’agent](../lesson-9-agent-optimizer/README.md).
- Exécuter des tâches planifiées sur votre agent : [Leçon 10 : routines](../lesson-10-routines/README.md).
- Doter l’agent de mémoire et de compétences : [Leçon 14 : mémoire et compétences](../lesson-14-memory-and-skills/README.md).
- Revoir le déploiement lui-même : [Leçon 4](../lesson-4-agentdeployment/README.md) et [Leçon 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->