# Leçon 7 : Orchestration multi-agents et Agent-to-Agent (A2A)

À la [leçon 6](../lesson-6-toolbox/README.md) vous savez créer des outils gouvernés et des agents hébergés.
Mais les systèmes réels utilisent rarement **un seul** agent. À mesure que vous passez à l’échelle, vous composez **plusieurs** agents : certains vous
appartiennent, d’autres appartiennent à d’autres équipes, et d’autres encore s’exécutent dans des organisations entièrement distinctes. Cette leçon explique
comment les agents travaillent **ensemble**.

Vous avez déjà rencontré une forme de conception multi-agents dans
[la leçon 2 : `agent-orchestration.py`](../lesson-2-agent-development/README.md): le **transfert**
, où un agent de triage dirige les demandes vers des spécialistes **au sein d’un même processus**. Cette leçon passe
au niveau supérieur : **Agent-to-Agent (A2A)**, le protocole ouvert destiné aux agents qui fonctionnent comme des
**services réseau** indépendants et s’appellent au-delà des frontières des processus, des équipes et des organisations.

## Objectifs d’apprentissage

À la fin de cette leçon, vous serez capable de :

- Expliquer la différence entre **l’orchestration dans un même processus** (transfert/flux de travail) et la communication
  **Agent-to-Agent (A2A)** , et choisir la solution adaptée.
- Décrire les éléments constitutifs d’A2A : **Agent Card**, **compétences**, **tâches**, et **découverte**.
- **Exposer** un agent Microsoft Agent Framework comme service A2A avec `A2AExecutor`.
- **Utiliser** un agent distant comme pair sur le réseau avec `A2AAgent`.
- Appliquer à A2A les considérations propres aux entreprises : **sécurité, identité, gouvernance, observabilité et coût**.

---

## Prérequis

1. Avoir terminé la [leçon 2](../lesson-2-agent-development/README.md) (développement et orchestration d’agents).
2. Un projet **Microsoft Foundry** avec un déploiement de modèle actuel (par exemple `gpt-5.1`, et
   `gpt-5-codex` pour l’exemple de code). Évitez les modèles retirés GPT-4o / GPT-4.1.
3. **Azure CLI** authentifié : `az login`.
4. **Python 3.12+** avec les dépendances du cours installées (`pip install -r ../requirements.txt`).
   La leçon 7 ajoute les packages en préversion `agent-framework-a2a`, `a2a-sdk`, et `uvicorn` .
5. `FOUNDRY_PROJECT_ENDPOINT` et `FOUNDRY_MODEL` définis dans votre `.env` (voir le README du cours).

---

## 1. Deux façons dont les agents travaillent ensemble

Il n’existe pas de modèle « multi-agents » unique. Choisissez celui qui correspond à votre **périmètre**:

| Modèle | Lieu d’exécution des agents | Mode de connexion | Cas d’utilisation |
|---------|------------------|------------------|----------|
| **Transfert / Flux de travail** (leçon 2) | Un processus, une base de code | Graphe en mémoire (`HandoffBuilder`, `WorkflowBuilder`) | Vous possédez tous les agents et les déployez ensemble. |
| **Agent-to-Agent (A2A)** (cette leçon) | Services distincts, cycles de vie distincts | Protocole ouvert **A2A** sur HTTP, découvert via des **Agent Cards** | Les agents appartiennent à différentes équipes/organisations, évoluent indépendamment ou sont écrits avec différents frameworks. |

Le transfert concerne **le routage au sein d’une application**. A2A concerne **la composition d’agents sous forme de
services indépendants** — l’équivalent, pour les agents, du passage des appels de fonctions aux microservices.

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

> **Ils se combinent.** Un orchestrateur que vous créez avec `HandoffBuilder` peut avoir des **agents A2A distants**
> comme participants : le routage dans un même processus mène alors à des services qui s’exécutent eux-mêmes n’importe où.

---

## 2. Les éléments constitutifs d’A2A

A2A est un **protocole ouvert** (non spécifique à Microsoft), donc un agent A2A peut être utilisé par Microsoft
Agent Framework, LangGraph, du code personnalisé ou la pile technologique d’une autre entreprise. Quatre concepts sont importants :

- **Agent Card** — un petit document JSON, publié à l’adresse
  `/.well-known/agent-card.json`, qui décrit le **nom, la description, l’URL, la version,
  les compétences et les capacités de l’agent**. C’est ainsi qu’un client **découvre** ce qu’un agent distant peut faire.
- **Compétences** — les actions déclarées que l’agent peut effectuer (`id`, `name`, `description`, `tags`,
  `examples`). Les clients (et les modèles) s’en servent pour décider s’ils doivent l’appeler.
- **Tâches** — un appel à un agent A2A est une **tâche** dotée d’un cycle de vie (soumise → en cours →
  terminée/échouée). Le serveur suit les tâches dans un **magasin de tâches**; les mises à jour en streaming sont prises en charge.
- **Découverte** — un client disposant uniquement d’une URL récupère l’Agent Card et sait comment appeler l’agent.

---

## 3. Exposer un agent comme service A2A — `a2a_server.py`

Le volet **Build/serve** encapsule tout agent Microsoft Agent Framework avec `A2AExecutor` et l’intègre
à une application HTTP A2A. Voir [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py). Voici l’intégration essentielle :

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

Notez que le code de l’agent reste **inchangé** — `A2AExecutor` adapte votre agent existant au protocole.
L’Agent Card le rend **détectable** par tout client A2A.

---

## 4. Utiliser un agent distant — `a2a_client.py`

Le volet **Consume** se connecte à un agent distant **par URL**, récupère son Agent Card et l’appelle
exactement comme un agent local. Voir [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

C’est tout l’intérêt d’A2A : du point de vue de l’appelant, un agent distant se comporte comme tout autre agent
`agent_framework` . Vous pouvez donc l’intégrer à un flux de travail ou lui transférer une demande, même s’il s’exécute
dans un autre processus, sur une autre machine et appartient à une autre équipe.

### Exécution de bout en bout

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

Vous verrez la réponse de l’assistant de programmation arriver via le protocole A2A. Ouvrez
`http://localhost:9000/.well-known/agent-card.json` dans un navigateur pour voir l’Agent Card publiée.

---

## 5. Considérations pour les entreprises

Transformer des agents en services réseau soulève les mêmes questions que pour tout système distribué,
ainsi que quelques questions propres à l’IA :

- **Identité et authentification.** N’exposez jamais un agent A2A sans authentification. L’Agent Card contient
  `security` / `security_schemes`, et `A2AAgent` accepte un `auth_interceptor` afin que les appelants joignent des
  identifiants (jetons OAuth Bearer, clés API). Utilisez Entra ID / des identités managées pour
  l’authentification entre services en production ; placez le service derrière une passerelle.
- **Gouvernance.** Combinez A2A avec [la Toolbox de la leçon 6](../lesson-6-toolbox/README.md): un agent
  distant peut être publié comme **outil A2A** dans une boîte à outils gouvernée afin que le RBAC, l’injection d’identifiants
  et les politiques de garde-fous s’appliquent de manière centralisée.
- **Observabilité.** Une requête franchit désormais les limites des processus : propagez donc le traçage tout au long de l’appel.
  Activez [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) sur **à la fois** l’orchestrateur
  et chaque agent distant pour obtenir une trace unique de bout en bout.
- **Gestion des versions.** L’Agent Card possède un champ `version`. Traitez-le comme une API : les ajouts sont sans risque ;
  une modification incompatible du contrat d’une compétence nécessite une nouvelle version et une période de migration pour les consommateurs.
- **Fiabilité.** Les agents distants échouent indépendamment. Définissez des délais d’expiration (`A2AAgent(timeout=...)`), gérez
  les échecs partiels et ne laissez pas un pair lent bloquer toute l’orchestration.
- **Coût.** Chaque appel à un agent distant constitue une invocation distincte du modèle. La distribution parallèle multiplie la consommation de jetons :
  prévoyez le budget correspondant et privilégiez le routage vers **un seul** agent optimal plutôt que la diffusion à plusieurs agents.

---

## Exercices pratiques

1. **Ajouter un deuxième service.** Copiez `a2a_server.py` pour exposer l’agent **employee-search** sur le port
   9001 avec sa propre Agent Card et ses propres compétences. Exécutez les deux services et faites appeler chacun par un client.
2. **Orchestrer des pairs distants.** Créez un petit `HandoffBuilder` (ou un simple routeur) dont les participants
   comprennent deux `A2AAgent`pointant vers vos deux services. Dirigez une requête vers le bon service.
3. **Sécuriser le service.** Ajoutez un `auth_interceptor` au client et exigez un jeton Bearer sur le serveur.
   Qu’est-ce qui ne fonctionne plus si le jeton est absent ? Où stockeriez-vous le jeton en production ?
4. **Transfert ou A2A.** Rédigez deux courts paragraphes : quand conserveriez-vous le transfert dans un même processus de la leçon 2
   et quand la complexité supplémentaire d’A2A est-elle justifiée ? Donnez un exemple concret de chaque cas.

---

## Ressources

- [Agent-to-Agent (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [Orchestration multi-agents — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [Spécification du protocole A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service — modèles multi-agents](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**Précédent:** [Leçon 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->