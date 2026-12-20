# Revenir à une version antérieure d’un agent hébergé

Un agent hébergé est immuable et ses numéros de version ne sont jamais réutilisés. Une restauration consiste donc en un **changement de routage**: qui dirige le point de terminaison de l’agent vers la dernière version fonctionnelle. Rien n’est reconstruit ni redéployé, et la version défectueuse reste disponible pour le diagnostic.

> **État:** vérifié le 10 décembre 2026 avec azd 1.40.2 et l’ `azure.ai.agents` extension 1.3.1. Certaines parties des recommandations Learn sur le CI/CD pour les agents hébergés sont indiquées **(en préversion)**, ; les commandes et leur sortie peuvent donc changer. Ce guide fait partie de [Leçon 13](README.md).

## Avant de commencer

Vous avez besoin de trois éléments :

- Le **nom de l’agent** (le `name` du service dans `azure.yaml`) et le **nom du service** (la clé sous `services:`). Dans la leçon, il s’agit de `dev-onboarding` dans les deux cas. Les `azd ai agent` commandes utilisent le nom du service. azd s’arrête avec `no azure.ai.agent service named '<agent-name>' found in azure.yaml` lorsque vous lui fournissez un nom d’agent différent du nom du service. Les URL de requête ci-dessous utilisent le nom de l’agent.
- Le **numéro de la dernière version fonctionnelle**. Le résumé du travail de l’exécution ayant échoué l’indique comme `Previous version`. Vous pouvez également le consulter dans le portail Foundry.
- L’environnement azd de l’étape que vous corrigez, créé avec `azd env new` ou sélectionné avec `azd env select <environment>`, ainsi que des identifiants connectés au projet.

## 1. Épingler le point de terminaison à la bonne version

Le point de terminaison sert la version la plus récente, sauf si un sélecteur de version indique le contraire. Ajoutez un sélecteur au service dans `azure.yaml`. Utilisez un numéro de version littéral, une seule règle et 100 % du trafic. azd ne développe pas les `${VAR}` références à l’intérieur de ce bloc.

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

Appliquez cette modification. Cela ne crée pas de nouvelle version :

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

L’étape du pipeline **Rétablir la version précédente** fait automatiquement la même chose si une étape après la promotion échoue, et émet un avertissement. Cette étape restaure uniquement la version précédente. Elle ne supprime jamais la version candidate.

## 2. Vérifier ce que sert le point de terminaison

Relisez le sélecteur. La sortie doit afficher une seule règle, pour la bonne version, à 100 % :

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Confirmez ensuite avec une vraie requête. Envoyez une requête **sans** session, car une session épinglée à une version reste sur cette version tant que son calcul est en cours. La réponse indique la version qui a répondu dans `agent_reference.version`:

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

Enfin, rejouez les cas de test de fumée de la même manière que le pipeline à l’étape ([2 de la leçon](README.md#step-2-replay-the-smoke-cases)). Ils n’envoient aucune version, ils testent donc la route utilisée par vos clients.

## 3. Comprendre qui utilise encore la version défectueuse

- **Les nouvelles requêtes** suivent le point de terminaison et atteignent donc la bonne version dès que la mise à jour réussit.
- **Les sessions épinglées à une version** continuent de fonctionner sur celle-ci. Après le délai d’inactivité (de 15 minutes par défaut) une telle session reprend sur la version du point de terminaison.

## 4. Corriger définitivement le problème

Un nouvel épinglage n’est qu’une solution provisoire. Une fois la cause connue, livrez le correctif par le pipeline :

1. Annulez ou corrigez la modification sur `main`. Le pipeline déploie alors une **nouvelle** version, épingle la production à la version actuellement en service, teste la candidate avec les tests de fumée et la promeut après approbation.
2. Ne relancez pas l’exécution de workflow d’un ancien commit. Sa première étape s’arrête volontairement si `main` un commit plus récent existe, afin qu’une exécution obsolète ne puisse jamais remplacer une version plus récente.
3. Consignez le numéro de version et le motif dans l’enregistrement de livraison (de la demande de tirage ou d’un problème). Un épinglage manuel n’est pas enregistré dans git, car le pipeline modifie `azure.yaml` uniquement la copie du runner.

## Ne supprimer une version défectueuse qu’à titre de nettoyage

Supprimer une version n’est pas une restauration, car cela ne modifie pas la version servie par le point de terminaison. Une fois le point de terminaison épinglé en toute sécurité et la version devenue inutile, supprimez uniquement cette version :

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Sans `--version`, la commande supprime l’agent entier et toutes ses versions. `--force` met fin aux sessions actives et constitue le consentement requis lorsque vous exécutez avec `--no-prompt`.

## Lorsque la route ne change pas

| Symptôme | Cause probable | Que faire |
| --- | --- | --- |
| `endpoint update` vous demande de confirmer une modification | azd demande votre consentement pour une modification avec rupture. `--force` ignore la confirmation. | Lisez le message, puis transmettez `--force` si c’est bien la modification que vous souhaitez effectuer. |
| `endpoint show` affiche toujours la version défectueuse | La règle n’a pas été enregistrée dans le `azure.yaml` qu’azd a lu. | Vérifiez que vous êtes dans le dossier de l’agent et que le nom du service correspond, puis mettez à nouveau à jour. |
| Les requêtes proviennent toujours de la version défectueuse | L’appelant utilise une session épinglée à cette version. | Démarrez une nouvelle session ou attendez le délai d’inactivité. |
| `azd ai agent show` échoue | Il lit des valeurs que `azd deploy` écrit dans l’environnement azd, et cet environnement n’en contient encore aucune. | Utilisez `azd ai agent endpoint show`. Cela fonctionne dans un environnement vierge. |
| Le pipeline n’a pas restauré la version | L’échec s’est produit avant la promotion, la production n’a donc jamais été déplacée. | Rien à faire. Vérifiez le point de terminaison pour vous en assurer. |

## Voir aussi

- [Leçon 13 : Déployer des agents avec CI/CD](README.md)
- [Gérer les agents hébergés](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promouvoir les agents hébergés en production avec Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->