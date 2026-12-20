# Leçon 6 : Microsoft Toolbox — des outils gouvernés pour les agents

Par [la leçon 5](../lesson-5-hosted-agents-production/README.md) votre agent hébergé s’exécute en
production avec les pratiques de stockage et de gouvernance dont votre organisation a besoin. Mais repensez à l’agent de la
leçon 4 : chaque outil était **codé en dur** dans `main.py` — l’URL MCP Microsoft Learn, le
magasin vectoriel de recherche de fichiers, etc. Cela fonctionne pour un seul agent. Mais cela ne **passe pas** à l’échelle d’une
organisation comptant des dizaines d’agents et d’équipes.

Cette leçon présente **Microsoft Toolbox**: la solution de Foundry qui vous permet de définir un ensemble sélectionné d’
outils **une seule fois,**, de les gérer **de façon centralisée**, et de les exposer à n’importe quel agent via un **point de terminaison
unique et gouverné**. Le [service Toolbox est généralement disponible](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
la disponibilité des outils individuels et des intégrations clientes peut varier.

## Objectifs d’apprentissage

À la fin de cette leçon, vous serez en mesure de :

- Expliquer le problème de prolifération des outils que Toolbox résout.
- Décrire comment créer, découvrir, utiliser et gouverner les outils de Toolbox.
- **Créer** une version de toolbox avec le SDK Foundry.
- **Utiliser** une toolbox depuis un agent Microsoft Agent Framework local via un point de terminaison MCP unique.
- Utiliser **la gestion des versions** pour déployer des modifications d’outils sans modifier le code de l’agent ni le redéployer.
- Appliquer **la gouvernance**: RBAC, injection d’identifiants et politiques de garde-fous (RAI) .

---

## Prérequis

1. Avoir terminé [la leçon 4](../lesson-4-agentdeployment/README.md) et, idéalement,
   [la leçon 5](../lesson-5-hosted-agents-production/README.md).
2. Un **projet Microsoft Foundry** avec l’autorisation de créer et de gérer des ressources toolbox.
3. **Azure CLI** authentifié : `az login`. L’exemple demande des jetons pour
   `https://ai.azure.com/.default` utiliser votre identité de développeur.
4. **Python 3.12+** avec les dépendances du cours installées (`python -m pip install -r requirements.txt`
   depuis la racine du dépôt).
5. Un déploiement de modèle (par exemple `gpt-5.1`). À la racine, `.env`définissez `FOUNDRY_PROJECT_ENDPOINT`
   sur le point de terminaison de votre projet et `FOUNDRY_MODEL` sur le **nom du déploiement**.

---

## 1. Le problème : la prolifération des outils

Un seul agent peut dépendre de nombreux outils — API REST, serveurs MCP, connecteurs et flux — chacun
avec son propre modèle d’authentification et son équipe responsable. À mesure que l’organisation se développe :

- Les équipes **réimplémentent les mêmes outils** indépendamment.
- **Les identifiants sont dupliqués** dans les agents et les dépôts.
- **La gouvernance devient incohérente** — chaque agent applique (ou oublie) les règles de son côté.
- Il y a **peu de visibilité** sur les outils disponibles ou leurs utilisateurs.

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

Les entreprises disposent déjà de l’infrastructure — passerelles, coffres d’identifiants, politiques, observabilité.
Il manquait une expérience développeur qui regroupe tout cela sous une forme **réutilisable,
facile à découvrir et gouvernée par défaut**. C’est ce que propose Toolbox.

---

## 2. Qu’est-ce qu’une Toolbox ?

Une **Toolbox** est une **ressource Foundry gérée**. Vous définissez une seule fois un ensemble sélectionné d’outils, vous les gérez
de manière centralisée dans Foundry et vous les exposez via **un point de terminaison compatible avec MCP** que n’importe quel
agent peut utiliser. Au moment de l’exécution, la plateforme gère **l’injection des identifiants, le renouvellement des jetons et
l’application des politiques d’entreprise**.

Comme une toolbox est une ressource gérée, vous pouvez ajouter, supprimer ou reconfigurer des outils **sans
modifier le code de votre agent** — l’agent se connecte toujours au même point de terminaison.

La présentation de [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
décrit quatre façons de travailler avec les outils :

| Pilier | Fonctionnalité |
|--------|-----------------|
| **Créer** | Sélectionner des outils, configurer leurs connexions et publier une version. |
| **Découvrir** | Utiliser la recherche d’outils pour trouver ceux qui conviennent sans répertorier chaque définition dans chaque requête au modèle. |
| **Utiliser** | Connecter un agent à un point de terminaison unique compatible avec MCP pour découvrir et appeler des outils. |
| **Gouverner** | Gérer les accès, les politiques et la promotion des versions de manière centralisée. |

La surface d’utilisation est **ouverte**: tout environnement d’exécution ou client compatible avec MCP peut utiliser une toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ou
du code personnalisé.

Les toolboxes sont partagées entre les types d’agents et ne sont pas réservées aux agents hébergés.
Un agent d’invite utilisant le harnais Microsoft Copilot **(en préversion)** peut appeler une toolbox, mais sa propre
identité d’instance doit avoir le rôle **Foundry User** sur le projet, indépendamment de votre rôle utilisateur.
Attribuez ce rôle uniquement après la création de l’agent ; consultez les
[prérequis relatifs à l’identité du harnais](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Types d’outils pouvant être inclus dans une toolbox

Recherche Web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent à agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Automatisation du navigateur · Références de compétences (en préversion), ainsi qu’une politique
**Guardrail (RAI) appliquée** au niveau de la toolbox.

> **Conseil:** Utilisez des noms distincts et des descriptions claires pour que le modèle puisse différencier les outils similaires.
> Consultez le [guide Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> pour connaître la prise en charge selon l’outil, la région, le modèle et le client.

---

## 3. Créer une toolbox

Avec le `azure-ai-projects` package du cours, utilisez `project.toolboxes.create_version` et une classe d’outil propre à toolbox. L’exemple suivant publie une version qui inclut la recherche en lecture seule dans la documentation
Microsoft Learn.
Son exécution écrit dans votre projet Foundry. **Si vous avez déjà**. une toolbox, ignorez cette étape et utilisez son point de terminaison client.
Le serveur MCP public Learn ne nécessite pas d’identifiants en aval. Pour un serveur protégé,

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

configurez une connexion Foundry
et faites référence à ses **identifiants ; ne placez pas de clé** API `project_connection_id`dans votre agent. Vous pouvez également gérer les toolboxes avec l’API REST,
, ou Foundry Toolkit. `azd`4. Utiliser une toolbox depuis votre agent

---

## Une toolbox expose un

point de terminaison MCP **. Il existe deux modèles :**. Rôle

| Point de terminaison | Quand l’utiliser | Client de toolbox |
|------|----------|-------------|
| **Connecter des agents. Sert toujours la** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | version par défaut **.**. |
| **Développeur de toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Tester une version spécifique avant sa promotion. |

> **Connectez les agents au point de terminaison *client* ..** Comme il sert toujours la version par défaut, vous
> pouvez promouvoir de nouvelles versions **sans modifier le code de l’agent ni le redéployer**.

### Connecter l’agent local

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) utilise `FoundryToolbox`, fourni par le package
préliminaire `agent-framework-foundry-hosting` . Contrairement à un outil MCP hébergé appelé par le service de modèle,
cet adaptateur s’exécute dans le processus de votre agent. Il authentifie **à la fois** la découverte des outils et leurs appels
et convertit les paramètres d’approbation par outil de la toolbox en demandes d’approbation d’Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Définissez ces variables à la racine de votre dépôt `.env`. Utilisez le point de terminaison HTTPS approuvé de votre propre toolbox :
l’adaptateur envoie un jeton Bearer Foundry à cette URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Vérifiez d’abord.** Utilisez un client MCP authentifié avec le point de terminaison propre à la **version** et
> `tools/list` pour examiner les noms des outils. Leur affichage confirme la découverte, pas l’accès en aval : testez un appel d’outil
> en lecture seule avant de promouvoir la version.

### Exécuter l’exemple d’utilisation

Depuis la racine du dépôt :

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Ouvrez l’URL DevUI locale indiquée pour le port **8096**. Si vous y êtes invité, utilisez le jeton DevUI affiché dans
votre terminal ; il est réservé à cette session locale. Pour l’exemple ci-dessus, demandez « Rechercher dans Microsoft
Learn les prérequis pour une toolbox Foundry. » Vérifiez le nom et les arguments de l’outil avant
d’approuver la recherche. Si la découverte ou l’appel renvoie `401` ou `403`, vérifiez quelle identité
accède à la toolbox et, séparément, quelle connexion accède à son service en aval.

Pour vérifier la configuration de l’exemple **sans Azure,**, exécutez `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Il utilise un serveur MCP de bouclage et un jeton synthétique, pas un projet Foundry.

---

## 5. Gestion des versions : déployer les modifications d’outils en toute sécurité

La gestion des versions de Toolbox vous permet de contrôler explicitement quand les modifications prennent effet :

1. **Créer** une nouvelle version de la toolbox avec l’ensemble d’outils mis à jour.
2. **Tester** cette version avec son point de terminaison spécifique de (développeur) .
3. **Promouvoir** cette version vers `default_version` l’environnement de production lorsque vous êtes prêt.

Tous les agents connectés au point de terminaison **client** adoptent automatiquement la version promue — **aucune
modification du code ni aucun redéploiement**. (La première version que vous créez est automatiquement promue par défaut.)

C’est l’équivalent, pour la gouvernance des outils, d’un déploiement bleu-/vert : vous validez une modification de façon isolée,
puis vous changez la version par défaut pour tous les clients à la fois.

---

## 6. Gouvernance : comment Toolbox améliore le contrôle

Toolbox est **gouverné par défaut**. Voici les leviers de gouvernance à connaître :

- **RBAC.** Attribuez le rôle **Foundry User** sur le projet de la toolbox au **développeur** qui
  gère les versions et, pour les flux OAuth, à chaque **utilisateur final** dont l’identité est utilisée par procuration.
  Les agents d’invite doivent également recevoir cette attribution sur leur propre identité d’instance. Pour les agents hébergés,
  vérifiez les exigences d’authentification de l’identité appelante et de la connexion au lieu de supposer
  que vos autorisations de développeur s’appliquent aussi à l’environnement d’exécution.
- **Identifiants centralisés.** Les identifiants des outils sont stockés dans les **connexions**, Foundry, et non dans le code de l’agent
  ou les `.env` fichiers. La plateforme les injecte et renouvelle les jetons au moment de l’exécution.
- **Garde-fous (Politique RAI).** Associez une politique nommée d’IA responsable à une version de toolbox via
  `policies.rai_config.rai_policy_name`. Elle s’exécute au **niveau de la toolbox**, indépendamment de tout
  filtre de contenu au niveau du modèle, en examinant les entrées et les sorties des outils.
- **L’approbation MCP.** `tools/list` indique la politique propre à chaque outil. Le point de terminaison de la toolbox **ne**
  bloque `tools/call` pas `require_approval="always"`les appels : l’ **environnement d’exécution de l’agent** doit s’interrompre et attendre
  la décision de l’utilisateur avant chaque appel. Ne remplacez pas la politique de métadonnées de l’adaptateur par un réglage général « ne jamais exiger d’approbation ». Consultez
  Appliquer l’approbation des outils [.](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Réseau privé.** Toolbox prend en charge les configurations de réseau virtuel pour les entreprises qui souhaitent
  maintenir le trafic au sein de leur réseau.
- **Visibilité.** Comme les outils sont catalogués de manière centralisée, vous disposez enfin d’un inventaire de ce qui
  existe et de ses utilisateurs.

---

## Exercices pratiques

1. **Refactoriser la leçon 4.** L’agent de la leçon 4 code en dur l’outil MCP Microsoft Learn. Décrivez comment vous
   déplaceriez cet outil dans une `agent-tools` toolbox et redirigeriez `main.py` vers le point de terminaison client de la toolbox. Qu’est-ce qui change dans
   ? Qu’est-ce qui n’y figure plus ? `main.py`Concevoir une mise à niveau de version
2. **Vous devez ajouter un outil de recherche Web à une toolbox en production utilisée par cinq.** agents. Décrivez la séquence créer → tester → promouvoir et expliquez pourquoi aucun des cinq agents
   n’a besoin d’être redéployé.
   Choisir les identités d’authentification
3. **Pour un agent hébergé qui appelle un outil MCP basé sur OAuth via une.** toolbox, indiquez quelles identités doivent avoir le rôle
   Foundry User **et pourquoi.** Emplacement du garde-fou
4. **Expliquez la différence entre un filtre de contenu au niveau du modèle et un garde-fou de.** toolbox, et donnez un exemple de situation où le garde-fou de toolbox est nécessaire.
   À lire aussi : compétences

---

## Une toolbox partage des

outils **— des éléments qu’un agent peut appeler —** (. Une)compétence **partage des** instructions **— un ensemble versionné de connaissances que suit un agent —** (. La). [leçon 14](../lesson-14-memory-and-skills/README.md) (en préversion) compare les deux et montre comment créer et versionner une compétence.

---

## Ressources

- [Créer, tester et déployer une toolbox dans Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Catalogue d’outils — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — fournisseur Microsoft Foundry (outils)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Présentation des garde-fous](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Bien démarrer avec Foundry dans VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents d’invite dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harnais Microsoft Copilot avec les agents d’invite (en préversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harnais Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents propulsés par le harnais Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework avec Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Précédent:** [Leçon 5 — Agents hébergés en production](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Suivant:** [Leçon 7 — Multi-agents et A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->