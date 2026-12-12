# Restaurer une version précédente d’un agent hébergé

Une version d’agent hébergé est immuable et les numéros de version ne sont jamais réutilisés. Une restauration est donc une **modification du routage**: qui fait pointer le point de terminaison de l’agent vers la dernière version fonctionnelle. Rien n’est reconstruit ni redéployé, et la version défectueuse reste disponible pour le diagnostic.

> **État:** vérifié le 10 décembre 2026 avec azd 1.40.2 et l’ `azure.ai.agents` extension 1.3.1. Certaines parties des instructions Learn sur la CI des agents hébergés/et le déploiement continu sont signalées comme **(en aperçu)**, ; les commandes et les résultats peuvent donc changer. Ce guide opérationnel fait partie de [Leçon 13](README.md).

## Avant de commencer

Il vous faut trois éléments :

- Le **nom de l’agent** (le `name` du service dans `azure.yaml`) et le **nom du service** (la clé sous `services:`). Dans la leçon, il s’agit de `dev-onboarding` pour les deux. Les `azd ai agent` commandes attendent le nom du service. azd s’arrête avec `no azure.ai.agent service named '<agent-name>' found in azure.yaml` si vous lui indiquez un nom d’agent différent du nom du service. Les URL de requête ci-dessous utilisent le nom de l’agent.
- Le **numéro de la dernière version fonctionnelle**. Le résumé de la tâche de l’exécution ayant échoué l’indique comme `Previous version`. Vous pouvez aussi le consulter dans le portail Foundry.
- L’environnement azd pour l’étape que vous corrigez, créé avec `azd env new` ou sélectionné avec `azd env select <environment>`, ainsi que des identifiants authentifiés pour le projet.

## 1. Épingler le point de terminaison sur la bonne version

Le point de terminaison sert la version la plus récente, sauf si un sélecteur de version indique le contraire. Ajoutez un sélecteur au service dans `azure.yaml`. Utilisez un numéro de version littéral, une seule règle et 100 % du trafic. azd ne développe pas les `${VAR}` références dans ce bloc.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Appliquez la modification. Cela ne crée pas de nouvelle version :

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

L’étape du pipeline **Rétablir la version précédente** fait automatiquement la même chose lorsqu’une étape après la promotion échoue, et émet un avertissement. Cette étape restaure uniquement la version précédente. Elle ne supprime jamais la version candidate.

## 2. Vérifier la version servie par le point de terminaison

Relisez le sélecteur. Le résultat doit afficher une seule règle, pour la bonne version, à 100 % :

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Confirmez ensuite avec une véritable requête. Envoyez-en une **sans** session, car une session épinglée à une version reste sur celle-ci tant que son environnement de calcul est actif. La réponse indique la version qui a répondu dans `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Enfin, rejouez les cas de test rapide de la même manière que le pipeline ([l’étape 2 de la leçon](README.md#step-2-replay-the-smoke-cases)). Ils n’envoient aucune version ; ils testent donc la route utilisée par vos clients.

## 3. Comprendre qui utilise encore la version défectueuse

- **Les nouvelles requêtes** suivent le point de terminaison et atteignent donc la bonne version dès que la mise à jour réussit.
- **Les sessions épinglées à une version** continuent de l’utiliser. Après le délai d’inactivité (de 15 minutes par défaut) une telle session reprend sur la version du point de terminaison.

## 4. Corriger définitivement le problème

Un nouvel épinglage est une solution temporaire. Une fois la cause connue, déployez le correctif via le pipeline :

1. Annulez ou corrigez la modification sur `main`. Le pipeline déploie ensuite une **nouvelle** version, épingle la production sur la version actuellement active, teste rapidement la version candidate et la promeut après approbation.
2. Ne relancez pas l’exécution du workflow d’un ancien commit. Sa première étape s’arrête volontairement lorsque `main` a un commit plus récent, afin qu’une exécution obsolète ne puisse jamais remplacer une version plus récente.
3. Consignez le numéro de version et la raison dans l’enregistrement de version (la demande de fusion ou un ticket). Un réépinglage manuel n’est pas enregistré dans git, car le pipeline modifie `azure.yaml` uniquement dans la copie de l’exécuteur.

## Ne supprimer une version défectueuse que pour faire le ménage

La suppression d’une version n’est pas une restauration, car elle ne change pas la version servie par le point de terminaison. Une fois le point de terminaison épinglé de manière sûre et la version devenue inutile, supprimez uniquement cette version :

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Sans `--version`, la commande supprime l’agent entier et toutes ses versions. `--force` met fin aux sessions actives et est requis comme consentement lorsque vous exécutez avec `--no-prompt`.

## Lorsque la route ne change pas

| Symptôme | Cause probable | Que faire |
| --- | --- | --- |
| `endpoint update` vous demande de confirmer une modification | azd demande votre consentement pour une modification incompatible. `--force` ignore la confirmation. | Lisez le message, puis transmettez `--force` si la modification est bien celle que vous souhaitez. |
| `endpoint show` affiche toujours la version défectueuse | La règle n’a pas été enregistrée dans le `azure.yaml` lu par azd. | Vérifiez que vous vous trouvez dans le dossier de l’agent et que le nom du service correspond, puis effectuez à nouveau la mise à jour. |
| Les requêtes proviennent toujours de la version défectueuse | L’appelant utilise une session épinglée à cette version. | Démarrez une nouvelle session ou attendez le délai d’inactivité. |
| `azd ai agent show` échoue | Il lit des valeurs que `azd deploy` écrit dans l’environnement azd, et cet environnement n’en contient encore aucune. | Utilisez `azd ai agent endpoint show`. Cela fonctionne avec un environnement vierge. |
| Le pipeline n’a pas restauré la version | L’échec s’est produit avant la promotion ; la production n’a donc jamais été déplacée. | Aucune action requise. Vérifiez le point de terminaison pour vous en assurer. |

## Voir aussi

- [Leçon 13 : Déployer des agents avec CI/et déploiement continu](README.md)
- [Gérer les agents hébergés](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promouvoir des agents hébergés en production avec Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->