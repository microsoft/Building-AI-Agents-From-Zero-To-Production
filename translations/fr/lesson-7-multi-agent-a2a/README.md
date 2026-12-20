# Leçon 7 : orchestration multi-agents et agent-à-agent (A2A)

Dans la [Leçon 6](../lesson-6-toolbox/README.md) vous pouvez créer des outils gouvernés et des agents hébergés.
Mais les systèmes réels n'utilisent que rarement **un** agent. À mesure que vous évoluez, vous en composez **plusieurs** — certains que vous
possédez, certains appartenant à d'autres équipes, et certains exécutés entièrement dans d'autres organisations. Cette leçon porte sur
la manière dont les agents collaborent **ensemble**.

Vous avez déjà découvert une forme de conception multi-agents dans
[la `agent-orchestration.py`](../lesson-2-agent-development/README.md): le modèle de **transfert**
où un agent de triage oriente les demandes vers des spécialistes **au sein d'un seul processus**. Cette leçon monte
d'un niveau — vers **l'agent-à-agent (A2A)**, le protocole ouvert destiné aux agents qui s'exécutent comme des
**services en réseau** et s'appellent les uns les autres au-delà des limites des processus, des équipes et des organisations.

## Objectifs d'apprentissage

À la fin de cette leçon, vous serez en mesure de :

- Expliquer la différence entre **l'orchestration en processus** (les transferts/de flux de travail) et la
  **communication agent-à-agent (A2A)** , et choisir la solution la plus adaptée.
- Décrire les éléments constitutifs d'A2A : **fiche d'agent**, **compétences**, **tâches**, et **découverte**.
- **Exposer** un agent Microsoft Agent Framework en tant que service A2A avec `A2AExecutor`.
- **Consommer** un agent distant en tant que pair en réseau avec `A2AAgent`.
- Appliquer à A2A les préoccupations propres aux entreprises : **sécurité, identité, gouvernance, observabilité et coûts**.

---

## Prérequis

1. Avoir terminé la [Leçon 2](../lesson-2-agent-development/README.md) (sur le développement et l'orchestration d'agents).
2. Pour le **serveur**, un **projet Microsoft Foundry** avec un `gpt-5-codex` déploiement, et
   **Azure CLI** authentifié avec `az login`. Le client local n'a pas besoin d'identifiants Azure.
3. **Python 3.12+** avec les dépendances du cours installées (`python -m pip install -r requirements.txt`
   depuis la racine du dépôt). L' `agent-framework-a2a` **adaptateur** est en préversion ; l'exemple utilise
   le SDK Python A2A 1.x avec son extra `http-server` et Uvicorn pour servir HTTP.
4. Définissez `FOUNDRY_PROJECT_ENDPOINT` à la racine `.env`. Si votre déploiement de codage a un nom personnalisé, définissez
   sur ce nom ; la valeur par défaut est `FOUNDRY_CODING_MODEL` 1. Deux façons de faire collaborer les agents `gpt-5-codex`.

---

## 1. Deux façons de faire collaborer les agents

Il n'existe pas de modèle multi-agents unique. Choisissez celui qui correspond à votre **frontière**:

| Modèle | Où les agents s'exécutent | Comment ils se connectent | À utiliser lorsque |
|---------|------------------|------------------|----------|
| **Transfert / de flux de travail** (Leçon 2) | Un processus, une base de code | Graphe en mémoire (`HandoffBuilder`, `WorkflowBuilder`) | Vous possédez tous les agents et les déployez ensemble. |
| **Agent-à-agent (A2A)** (cette leçon) | Services séparés, cycles de vie distincts | Protocole A2A **ouvert** sur HTTP, avec découverte via les **fiches d'agent** | Les agents appartiennent à différentes équipes/ou organisations, évoluent indépendamment ou sont écrits avec différents frameworks. |

Le transfert concerne le **routage au sein d'une application**. A2A concerne la **composition d'agents en tant que
services indépendants** — l'équivalent, pour les agents, du passage des appels de fonctions aux microservices.

L'orchestration multi-agents personnalisée et les pairs A2A en réseau que vous créez ici relèvent du parcours des
**agents hébergés** dans Foundry ; les agents du moteur personnalisé de Microsoft 365 Copilot **prennent** également en charge
les scénarios agent-à-agent.
Le harnais Microsoft Copilot **(en préversion)** dans Foundry peut déléguer à des sous-agents intégrés, mais
cela ne correspond pas à la même frontière que celle de pairs A2A en réseau déployés indépendamment.
L'outil [A2A géré](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
de Foundry constitue une autre façon d' **appeler** des agents distants : `a2a` pour le protocole 1.0 est en disponibilité générale ;
`a2a_preview` pour le protocole 0.3 reste en préversion. Ici, vous exécutez vous-même le **serveur et le client**;
aucun des deux n'est déployé par l'exemple.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Ils peuvent être composés.** Un orchestrateur que vous créez avec `HandoffBuilder` peut inclure des **agents A2A distants**
> comme participants — le routage en processus vers des services qui peuvent eux-mêmes s'exécuter n'importe où.

---

## 2. Les éléments constitutifs d'A2A

A2A est un **protocole ouvert** (qui n'est pas spécifique à Microsoft), de sorte qu'un agent A2A peut être utilisé par Microsoft
Agent Framework, LangGraph, du code personnalisé ou la pile d'une autre entreprise. Quatre concepts sont importants :

- **Fiche d'agent** — un petit document JSON, publié à l'adresse
  `/.well-known/agent-card.json`, qui annonce le **nom, la description, l'URL, la version,
  les compétences et les capacités de l'agent**. C'est ainsi qu'un client **découvre** ce qu'un agent distant peut faire.
- **Compétences** — les actions que l'agent déclare pouvoir effectuer (`id`, `name`, `description`, `tags`,
  `examples`). Les clients (et les modèles) s'en servent pour décider s'il faut l'appeler.
- **Tâches** — un service peut renvoyer directement un message ou suivre une requête en tant que **tâche** (soumise →
  en cours → terminée/échouée). Ce serveur suit les tâches en mémoire et publie le
  texte diffusé en continu comme un **artefact**: la sortie que le client lit depuis la tâche terminée.
- **Découverte** — un client qui ne dispose que d'une URL récupère la fiche d'agent et sait comment appeler l'agent.

---

## 3. Exposer un agent en tant que service A2A — `a2a_server.py`

Le côté **création/et service** enveloppe l'assistant de codage avec `A2AExecutor`. Dans
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` deux opérations sont effectuées. Premièrement, sa fiche d'agent
déclare `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: le client
découvre à la fois où envoyer un message et comment l'encoder. Deuxièmement, le serveur monte deux routes :

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Notez que le code de l'agent reste **inchangé** — `A2AExecutor` adapte votre agent existant au protocole.
L'exemple `FoundryTextExecutor` préserve un détail du flux Responses : l'instantané final du
texte **remplace** les fragments diffusés en continu au lieu d'ajouter une deuxième fois la réponse.
La fiche d'agent permet de le rendre **découvrable** par tout client A2A.

---

## 4. Consommer un agent distant — `a2a_client.py`

Le côté **consommation** se connecte à un agent distant **par URL**, récupère sa fiche d'agent et l'appelle
exactement comme un agent local. Consultez [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Ici `url` correspond à l'URL de base du serveur de confiance. En passant uniquement `url` à `A2AAgent` vous construiriez
une fiche minimale au lieu de récupérer celle qui est publiée.

C'est tout l'intérêt d'A2A : du point de vue de l'appelant, un agent distant se comporte comme n'importe quel autre
`agent_framework` agent. Vous pouvez donc l'insérer dans un flux de travail ou lui transférer une tâche, même s'il s'exécute
dans un autre processus, sur une autre machine et appartient à une autre équipe.

### Exécution de bout en bout

Exécutez ces commandes depuis la **racine du dépôt**, en utilisant l'environnement du cours dans les deux terminaux.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Vous verrez la réponse de l'assistant de codage arriver via le protocole A2A. Ouvrez
`http://localhost:9000/.well-known/agent-card.json` dans un navigateur pour voir la fiche d'agent publiée.
Si le port 9000 est occupé, modifiez les deux valeurs `A2A_PORT` et `A2A_SERVER_URL` dans `.env`. Gardez `A2A_HOST`
sur l'interface de bouclage : la démonstration n'a **aucune authentification**. Arrêtez le serveur avec Ctrl+C.

**Sans Azure:** exécutez `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Le test A2A
démarre un serveur sur un port d'interface de bouclage disponible, découvre la fiche d'agent et envoie une véritable requête
JSON-RPC via `A2AAgent`. Seul l'agent adossé au modèle est remplacé par un agent déterministe.

---

## 5. Enjeux pour l'entreprise

La transformation des agents en services en réseau entraîne les mêmes enjeux que pour tout système distribué —
auxquels s'ajoutent quelques enjeux propres à l'IA :

- **Identité et authentification.** Les champs de la fiche d'agent `security_schemes` et `security_requirements`
  **décrivent l'authentification**, sans toutefois l'imposer. Avant le déploiement, imposez l'authentification et
  autorisez les identifiants de tâche et de contexte de chaque appelant. Les clients peuvent joindre des identifiants avec un
  `auth_interceptor`; utilisez HTTPS et des URL d'agents de confiance pour les pairs en réseau.
- **Gouvernance.** Associez A2A à la [boîte à outils de la leçon 6](../lesson-6-toolbox/README.md): un agent distant peut être publié comme
  outil A2A **au sein d'une boîte à outils gouvernée, afin que le RBAC, l'injection d'identifiants** et les politiques de garde-fous s'appliquent de manière centralisée.
  et les politiques de garde-fous s'appliquent de manière centralisée.
- **Observabilité.** Une requête traverse désormais des frontières de processus ; propagez donc le traçage à travers l'appel.
  Activez [l'observabilité Foundry / et OpenTelemetry](../lesson-3-agent-evals/README.md) sur **les deux** composants :
  l'orchestrateur et chaque agent distant, afin d'obtenir un traçage de bout en bout unique.
- **Gestion des versions.** La fiche d'agent comporte une `version`. Traitez-la comme une API : les changements additifs sont sûrs ;
  la modification incompatible du contrat d'une compétence nécessite une nouvelle version et une période de migration pour les consommateurs.
- **Fiabilité.** Les agents distants peuvent tomber en panne indépendamment. Définissez des délais d'attente (`A2AAgent(timeout=...)`) et
  gérez les défaillances partielles. `InMemoryTaskStore` perd les tâches au redémarrage ; les réplicas de production ont besoin d'un
  stockage partagé et durable avec vérification de la propriété.
- **Coûts.** Un agent distant peut effectuer zéro, un ou plusieurs appels de modèle. La répartition peut multiplier les dépenses en jetons ; privilégiez l'acheminement vers
  un seul **agent** adapté plutôt que la diffusion à plusieurs.

Pour un agent qui doit s'exécuter plus tard selon un calendrier ou un événement, plutôt que d'appeler immédiatement un pair, consultez
[Leçon 10 : routines](../lesson-10-routines/README.md) (préversion).

---

## Exercices pratiques

1. **Ajouter un deuxième service.** Copiez `a2a_server.py` pour exposer l'agent **de recherche d'employés** sur le port
   9001, avec sa propre fiche d'agent et ses compétences. Exécutez les deux services et faites appeler chacun par un client.
2. **Orchestrer des pairs distants.** Créez un petit `HandoffBuilder` (routeur simple) dont les participants
   comprennent deux `A2AAgent`s pointant vers vos deux services. Acheminez une requête vers le bon service.
3. **Sécuriser le tout.** Ajoutez un `auth_interceptor` au client et exigez un jeton Bearer sur le serveur.
   Que se passe-t-il si le jeton est absent ? Où stockeriez-vous le jeton en production ?
4. **Transfert ou A2A.** Rédigez deux courts paragraphes : dans quels cas conserveriez-vous le transfert en processus de la
   leçon 2, et dans quels cas la complexité supplémentaire d'A2A est-elle justifiée ? Donnez un exemple concret de chaque cas.

---

## Ressources

- [Agents A2A auto-hébergés — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Fonctionnalités de flux de travail et orchestration multi-agents — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Spécification du protocole A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Se connecter à un point de terminaison A2A depuis Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents d'invite dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harnais Microsoft Copilot avec des agents d'invite (préversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harnais Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents propulsés par le harnais Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents de moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework à Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Se connecter à des agents A2A distants avec Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Précédent:** [Leçon 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->