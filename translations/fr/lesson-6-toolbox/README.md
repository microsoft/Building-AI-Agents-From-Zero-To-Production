# Leçon 6 : Microsoft Toolbox — des outils gouvernés pour les agents

Par [Leçon 5](../lesson-5-hosted-agents-production/README.md) votre agent hébergé s’exécute en
production avec le stockage et le niveau de gouvernance dont votre organisation a besoin. Mais revenons à l’
agent de la leçon 4 : chaque outil était **codé en dur** dans `main.py` — l’URL MCP de Microsoft Learn, le
magasin vectoriel de recherche de fichiers, etc. Cela fonctionne pour un seul agent, mais ne **se** met pas à l’échelle pour une
organisation comptant des dizaines d’agents et d’équipes.

Cette leçon présente **Microsoft Toolbox**: la manière dont Foundry vous permet de définir un ensemble organisé d’
outils **une fois**, de les gérer **de manière centralisée**, et de les exposer à n’importe quel agent via un point de terminaison **unique,
gouverné**. Le [service Toolbox est généralement disponible](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
les outils individuels et les intégrations clientes peuvent avoir un statut de version différent.

## Objectifs d’apprentissage

À la fin de cette leçon, vous serez en mesure de :

- Expliquer le problème de prolifération des outils que Toolbox résout.
- Décrire comment créer, découvrir, utiliser et gouverner les outils Toolbox.
- **Créer** une version de Toolbox avec le SDK Foundry.
- **Utiliser** une Toolbox depuis un agent local Microsoft Agent Framework via un point de terminaison MCP unique.
- Utiliser **la gestion des versions** pour déployer des modifications d’outils sans modifier le code de l’agent ni le redéployer.
- Appliquer **la gouvernance**: RBAC, injection d’informations d’identification et politiques de garde-fous (RAI) .

---

## Prérequis

1. Avoir terminé [la leçon 4](../lesson-4-agentdeployment/README.md) et, idéalement,
   [la leçon 5](../lesson-5-hosted-agents-production/README.md).
2. Un **projet Microsoft Foundry** avec l’autorisation de créer et gérer des ressources Toolbox.
3. **Azure CLI** authentifié : `az login`. L’exemple demande des jetons pour
   `https://ai.azure.com/.default` utiliser votre identité de développeur.
4. **Python 3.12+** avec les dépendances du cours installées (`python -m pip install -r requirements.txt`
   depuis la racine du dépôt).
5. Un déploiement de modèle (par exemple `gpt-5.1`). À la racine, `.env`définissez `FOUNDRY_PROJECT_ENDPOINT`
   sur le point de terminaison de votre projet et `FOUNDRY_MODEL` sur le **nom du déploiement**.

---

## 1. Le problème : la prolifération des outils

Un agent peut dépendre de nombreux outils — API REST, serveurs MCP, connecteurs et flux — chacun
avec son propre modèle d’authentification et son équipe responsable. À mesure que vous vous développez dans une organisation :

- Les équipes **réimplémentent les mêmes outils** de façon indépendante.
- **Les informations d’identification sont dupliquées** entre les agents et les dépôts.
- **La gouvernance devient incohérente** — chaque agent applique la (politique) à sa manière, ou l’oublie.
- La **visibilité est faible** sur les outils existants ou sur leurs utilisateurs.

Les développeurs sont bloqués — non pas parce que les modèles ne sont pas capables, mais parce que **l’intégration des outils devient
le goulot d’étranglement**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Les entreprises disposent déjà de l’infrastructure — passerelles, coffres d’informations d’identification, politiques, observabilité.
Ce qui manquait, c’était une expérience développeur permettant de regrouper tout cela dans quelque chose de **réutilisable,
découvrable et gouverné par défaut**. C’est là qu’intervient Toolbox.

---

## 2. Qu’est-ce qu’une Toolbox ?

Une **Toolbox** est une **ressource Foundry gérée**. Vous définissez une sélection d’outils une fois, vous les gérez
de manière centralisée dans Foundry et vous les exposez via **un point de terminaison compatible avec MCP unique** que n’importe quel
agent peut utiliser. À l’exécution, la plateforme gère **l’injection des informations d’identification, l’actualisation des jetons et
l’application des politiques d’entreprise**.

Comme une Toolbox est une ressource gérée, vous pouvez ajouter, supprimer ou reconfigurer des outils **sans
modifier le code de votre agent** — l’agent se connecte toujours au même point de terminaison.

La [présentation de Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
décrit quatre façons de travailler avec les outils :

| Axe | Fonctionnalité |
|--------|-----------------|
| **Créer** | Sélectionner des outils, configurer leurs connexions et publier une version. |
| **Découvrir** | Utiliser la recherche d’outils pour trouver ceux qui sont pertinents sans répertorier chaque définition dans chaque requête au modèle. |
| **Utiliser** | Connecter un agent à un point de terminaison compatible MCP unique pour découvrir et appeler des outils. |
| **Gouverner** | Gérer les accès, les politiques et la promotion des versions de manière centralisée. |

La surface de consommation est **ouverte**: tout environnement d’exécution ou client compatible MCP peut utiliser une Toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ou
du code personnalisé.

Les Toolboxes sont partagées entre les différents types d’agents et ne sont pas réservées aux agents hébergés.
Un agent basé sur une invite utilisant le harnais Microsoft Copilot **(préversion)** peut appeler une Toolbox, mais sa propre
identité d’instance nécessite le rôle **Foundry User** sur le projet, indépendamment du rôle de votre utilisateur.
Attribuez ce rôle uniquement une fois l’agent créé ; consultez les
[prérequis d’identité du harnais](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Types d’outils qu’une Toolbox peut contenir

Recherche web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **d’agent à agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · références de compétences (préversion), ainsi qu’une
**politique de garde-fou (RAI) appliquée** au niveau de la Toolbox.

> **Conseil:** Utilisez des noms distincts et des descriptions claires pour que le modèle puisse distinguer les outils similaires.
> Consultez le [guide Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> pour connaître la prise en charge par outil, région, modèle et client.

---

## 3. Créer une Toolbox

Avec le `azure-ai-projects` package `project.toolboxes.create_version` du cours, utilisez
et une classe d’outil spécifique à Toolbox. L’exemple suivant publie une version contenant la recherche en lecture seule dans la documentation de
Microsoft Learn. **Son exécution écrit dans votre projet Foundry.**. Si vous disposez déjà
d’une Toolbox, ignorez cette étape et utilisez son point de terminaison destiné aux consommateurs.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Le serveur MCP public de Learn ne nécessite pas d’informations d’identification en aval. Pour un serveur protégé,
configurez une **connexion** Foundry et faites-y référence avec `project_connection_id`; ne placez pas de clé API
dans votre agent. Vous pouvez également gérer les Toolboxes avec l’API REST, `azd`ou le Foundry Toolkit.

---

## 4. Utiliser une Toolbox depuis votre agent

Une Toolbox expose un **point de terminaison MCP**. Il existe deux modèles :

| Rôle | Point de terminaison | Quand l’utiliser |
|------|----------|-------------|
| **Consommateur de Toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Connecter des agents. Sert toujours la **version par défaut**. |
| **Développeur de Toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Tester une version spécifique avant sa promotion. |

> **Connectez les agents au point de terminaison *des consommateurs* Comme il sert toujours la version par défaut, vous.** pouvez promouvoir de nouvelles versions
> sans modifier le code de l’agent ni le redéployer **Connecter l’agent local**.

### utilise

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) fourni par le package `FoundryToolbox`en préversion
. Contrairement à un outil MCP hébergé invoqué par le service de modèle, `agent-framework-foundry-hosting` cet adaptateur s’exécute dans le processus de votre agent. Il authentifie
à la fois **la découverte des outils et les appels d’outils** et convertit les paramètres d’approbation propres à chaque outil de la Toolbox en demandes d’approbation Agent Framework.
Définissez ces variables à la racine de votre

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

. Utilisez le point de terminaison HTTPS approuvé de votre propre Toolbox : `.env`l’adaptateur envoie un jeton bearer Foundry à cette URL.
Vérifiez d’abord

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Utilisez un client MCP authentifié avec le point de terminaison spécifique à la.** version **et** pour examiner les noms des outils. La liste confirme leur découverte, pas l’accès aux services en aval : testez un
> `tools/list` appel d’outil en lecture seule avant de promouvoir la version.
> Exécuter l’exemple d’utilisation

### Depuis la racine du dépôt :

Ouvrez l’URL DevUI locale affichée pour le port

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Si une invite apparaît, utilisez le jeton DevUI affiché dans **8096**. votre terminal ; il est valable uniquement pour cette session locale. Pour l’exemple ci-dessus, demandez : « Rechercher dans Microsoft
Learn les prérequis d’une Toolbox Foundry. » Vérifiez le nom et les arguments de l’outil avant
d’approuver la recherche. Si la découverte ou l’appel renvoie
ou `401` , vérifiez quelle identité `403`accède à la Toolbox et, séparément, quelle connexion accède à son service en aval.
Pour vérifier la configuration de l’exemple

sans Azure, **exécutez**, Il utilise un serveur MCP en boucle locale et un jeton synthétique, pas un projet Foundry. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5. Gestion des versions : déployer les modifications d’outils en toute sécurité

---

## La gestion des versions de Toolbox vous permet de contrôler explicitement le moment où les modifications prennent effet :

Créer

1. **une nouvelle version de Toolbox avec l’ensemble d’outils mis à jour.** Tester
2. **cette version sur le point de terminaison spécifique à la version** développeur (.) La promouvoir
3. **en version** lorsque vous êtes prêt. `default_version` Chaque agent dirigé vers le point de terminaison

des consommateurs **récupère automatiquement la version promue —** aucune **modification du code, aucun redéploiement
. La première version que vous créez est automatiquement promue comme version par défaut.**. (Il s’agit de l’équivalent de la gouvernance des outils d’un déploiement bleu-)

vert : vous validez une modification de façon isolée,/puis définissez la version par défaut pour tous les consommateurs en même temps.
6. Gouvernance : comment Toolbox renforce le contrôle

---

## Toolbox est

gouverné par défaut **Voici les leviers de gouvernance à connaître :**. RBAC

- **Attribuez le rôle.** Foundry User **sur le projet de la Toolbox au** développeur **qui** gère les versions et, pour les flux OAuth, à chaque
  utilisateur final **dont l’identité est utilisée comme intermédiaire.** Les agents basés sur une invite nécessitent également cette attribution sur leur propre identité d’instance. Pour les agents hébergés,
  vérifiez l’identité appelante et les exigences d’authentification de la connexion au lieu de supposer que
  vos autorisations de développeur sont transférées à l’environnement d’exécution.
  Informations d’identification centralisées
- **Les informations d’identification des outils sont stockées dans les.** connexions **Foundry,**, pas dans le code de l’agent
  ni dans les `.env` fichiers. La plateforme les injecte et actualise les jetons à l’exécution.
- **Garde-fous (Politique RAI).** Associez une politique d’IA responsable nommée à une version de Toolbox via
  `policies.rai_config.rai_policy_name`. Elle s’exécute au **niveau de la Toolbox**, indépendamment de tout
  filtre de contenu au niveau du modèle, en examinant les entrées et sorties des outils.
- **Approbation MCP.** `tools/list` indique la politique par outil. Le point de terminaison Toolbox **ne**
  bloque pas `tools/call` pour le compte de `require_approval="always"`: l’ **environnement d’exécution de l’agent** doit suspendre l’exécution et attendre
  la décision de l’utilisateur avant chaque appel. Ne remplacez pas la politique de métadonnées de l’adaptateur par une règle générale « ne jamais demander d’approbation ». Consultez
  Appliquer l’approbation des outils [Mise en réseau privée](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Toolbox prend en charge les configurations de réseau virtuel pour les entreprises qui.** maintiennent le trafic à l’intérieur de leur réseau.
  Visibilité
- **Comme les outils sont répertoriés de manière centralisée, vous disposez enfin d’un inventaire de ce qui.** existe et de ses utilisateurs.
  Exercices pratiques

---

## Refactoriser la leçon 4

1. **L’agent de la leçon 4 code en dur l’outil MCP Microsoft Learn. Décrivez comment vous.** transféreriez cet outil dans une
   Toolbox et redirigeriez `agent-tools` vers le point de terminaison destiné aux consommateurs de la Toolbox `main.py` . Qu’est-ce qui change dans
   ? Qu’est-ce qui n’y figure plus ? `main.py`Concevoir une mise à niveau de version
2. **Vous devez ajouter un outil de recherche web à une Toolbox en production utilisée par cinq.** agents. Décrivez la séquence création → test → promotion et expliquez pourquoi aucun des cinq agents
   n’a besoin d’être redéployé.
   Choisir les identités d’authentification
3. **Pour un agent hébergé qui appelle un outil MCP basé sur OAuth via une.** Toolbox, indiquez quelles identités ont besoin du rôle
   Foundry User **et pourquoi.** Emplacement du garde-fou
4. **Expliquez la différence entre un filtre de contenu au niveau du modèle et un.** garde-fou Toolbox, et donnez un exemple de situation où le garde-fou Toolbox est spécifiquement nécessaire.
   À lire aussi : les compétences

---

## Une Toolbox partage des

outils **(des éléments qu’un agent peut appeler)** (. Une)compétence **partage des** instructions **(un package de connaissances versionné que suit un agent)** (. La). [leçon 14](../lesson-14-memory-and-skills/README.md) ((préversion)) compare les deux et montre comment créer et versionner une compétence.

---

## Ressources

- [Créer, tester et déployer une Toolbox dans Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Catalogue d’outils — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — fournisseur Microsoft Foundry (outils)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Présentation des garde-fous](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Bien démarrer avec Foundry dans VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents basés sur une invite dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harnais Microsoft Copilot avec des agents basés sur une invite (préversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harnais Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents propulsés par le harnais Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents de moteur déclaratifs et personnalisés pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework à Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Précédent:** [Leçon 5 — Agents hébergés en production](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Suivant:** [Leçon 7 — Multi-agents et A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->