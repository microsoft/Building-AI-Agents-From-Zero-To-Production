# Leçon 11 : Donnez une voix à votre agent avec les agents vocaux Foundry

> **État (vérifié par rapport à Microsoft Learn le 10 décembre 2026).** Les agents vocaux Microsoft Foundry **sont
> généralement disponibles (disponibilité générale)**. Quelques éléments qui les entourent sont encore en **préversion**: agents vocaux GPT-Live
> (`sub_protocol: live`), le `microsoft-realtime-flash-1` modèle, les liaisons SIP, les campagnes téléphoniques,
> la livraison après appel, les sous-agents intégrés et WebRTC. Cette leçon utilise uniquement le parcours en disponibilité générale et signale chaque élément en
> préversion. *Préversion* signifie qu'aucun contrat de niveau de service ne s'applique, que les fonctionnalités peuvent changer et que Microsoft ne
> le recommande pas pour la production.

> **Ce qui est validé.** Exécuté en direct le 10 décembre 2026 avec un projet Foundry temporaire :
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), en créant l'agent vocal géré
> et `voice_client.py` avec `--text` et `--wav` (accueil, appel d'outil, transcription et audio
> en retour). **Non exécuté:** `azd deploy` jusqu'à son terme (voir la dernière section), le client microphone, le
> chemin du wrapper hébergé et le terrain de jeu. Les tests hors ligne s'exécutent en CI sans compte Azure.

Dans [Leçon 2](../lesson-2-agent-development/README.md) vous avez créé des agents textuels. Beaucoup d'utilisateurs réels ne
veulent pas écrire : ils veulent parler, les mains libres, et entendre une réponse en moins d'une seconde. Un **agent vocal**
fait exactement cela. Dans cette leçon, vous en créez un avec une seule `azd` commande, déployez-le et menez une
conversation avec lui depuis Python **sans microphone**.

## Ce que vous apprendrez

- En quoi un agent vocal diffère des agents textuels que vous avez créés auparavant.
- Les deux façons d'en exécuter un : **géré** (Foundry héberge tout) ou un **wrapper hébergé** (votre code
  génère les réponses).
- Le rôle des paramètres du modèle temps réel, de la voix, de la détection des tours de parole et de la transcription.
- Comment un client se connecte via un WebSocket, et l'ordre des événements que vous voyez dans une conversation.
- Comment tester avec du texte saisi ou un fichier audio enregistré, et (éventuellement) avec un microphone.
- Principes de base de la latence, du coût, de la région et de la sécurité.

## Prérequis

1. [Leçon 2](../lesson-2-agent-development/README.md) (vous savez ce que sont un agent, des instructions et un outil).
2. Un projet Microsoft Foundry dans une région où les agents vocaux sont disponibles (voir
   [régions prises en charge](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   et la page **Modèles** de votre projet).
3. Le rôle **Utilisateur Foundry** sur le projet (il vous permet de créer et d'appeler des agents).
4. Azure CLI avec une session ouverte (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ou ultérieure** avec l'extension
   `azure.ai.agents` extension **1.0.0 ou ultérieure** (la leçon a été exécutée avec azd 1.40.2 et l'extension 1.3.1), et
   **Python 3.12 ou ultérieur**.
5. **Remarque sur les coûts.** Les agents vocaux facturent les jetons d'entrée et de sortie du modèle temps réel (audio), la reconnaissance vocale
   pour la transcription, ainsi que toutes les fonctionnalités téléphoniques ou d'avatar que vous ajoutez. Une courte conversation de test
   coûte quelques centimes ; laisser une session ouverte n'entraîne pas de frais. Voir
   [Tarification des agents vocaux](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Configurez Python depuis le dossier de la leçon :

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. Agent vocal ou agent textuel ?

Un **agent vocal** est un agent Foundry dont le runtime est une session **de parole à parole** en direct plutôt qu'une
requête et réponse. L'audio circule dans les deux sens sur une seule connexion ouverte. Foundry exécute la
session via **Voice Live**, , le service qui gère la reconnaissance vocale, **la gestion des tours de parole** (c'est-à-dire savoir
quand vous avez cessé de parler), le modèle et la synthèse vocale.

| | Agent textuel (Leçon 2) | Agent vocal |
|---|---|---|
| Entrée et sortie | Texte, une requête et une réponse | Audio en continu dans les deux sens (le texte fonctionne aussi) |
| Connexion | HTTPS (Responses API) | Un WebSocket par conversation |
| Qui décide quand un tour se termine | Vous (vous envoyez un message) | Le service (détection des tours de parole) |
| L'utilisateur peut-il interrompre ? | Non | Oui (interruption en cours de parole (barge-in)) |
| Tester avec `azd ai agent invoke` | Oui | **Non.** Ce n'est pas un client vocal. Utilisez le terrain de jeu ou un client Voice Live comme celui de cette leçon |
| Mode d'interaction | Modifiable | **Fixé lors de la création.** Pour changer, créez un autre agent |

Deux **architectures** existent. Le service en choisit une en fonction du modèle que vous sélectionnez :

| Architecture | Flux | À choisir lorsque |
|---|---|---|
| **Parole native à parole** (modèle temps réel) | audio entrant, modèle, audio sortant | Vous voulez la conversation la plus naturelle et la latence la plus faible. Cette leçon l'utilise |
| **En cascade** | reconnaissance vocale, modèle de texte, synthèse vocale | Vous avez besoin d'un modèle de texte, d'un contrôle total de la transcription ou des voix Azure, et acceptez une latence plus élevée |

## 2. Agent géré ou wrapper hébergé ?

| Option | Exécution de votre logique | État | À utiliser lorsque |
|---|---|---|---|
| **Agent vocal géré** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Aucun code, aucun conteneur, **aucun déploiement de modèle qui vous soit propre** | disponibilité générale | Les instructions et les outils suffisent. **Cette leçon** |
| Agent vocal géré avec votre propre modèle (`modelType: self_deployed`) | Foundry, sur un déploiement que vous avez créé | disponibilité générale | Vous devez utiliser votre propre déploiement (quota, conformité, modèle de texte en cascade) |
| **Wrapper vocal hébergé** (`conversationEngine: { type: hosted_agent }`) | Votre agent hébergé ([Leçon 4](../lesson-4-agentdeployment/README.md)) génère le texte de la réponse ; un wrapper vocal ajoute la parole | Consultez l'article Learn : certaines parties sont marquées comme préversion | Votre logique nécessite du code personnalisé, par exemple un framework ou l'accès à des données privées |

Les deux options gérées offrent la même expérience client. Le wrapper hébergé ajoute deux services dans un
`azure.yaml` (la cible hébergée et un wrapper vocal qui pointe vers elle avec `conversationEngine`). Cette leçon
ne le déploie pas ; partez du
[guide pas à pas Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Les paramètres qui façonnent une conversation

| Paramètre | Ce qu'il fait | Dans cette leçon |
|---|---|---|
| **Modèle** (`model.id`) | Le modèle vocal temps réel. Avec `modelType: managed`, le **service** l'héberge | `gpt-realtime-2.1` |
| **Voix** (`voice`, ou `audio.output.voice`) | Le son de l'agent. Voix Azure standard telles que `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Détection des tours de parole** (`audio.input.turnDetection`) | Le moment où l'appelant a fini de parler. Activée par défaut. Les types incluent `server_vad` (basée sur le silence), `semantic_vad` et les types sémantiques Azure | Par défaut |
| **Transcription** (`audio.input.transcription`) | Texte de ce qu'a dit l'appelant, pour les journaux et l'affichage. Un modèle *nommé* tel que `azure-speech`, et non un déploiement | Par défaut |
| **Accueil** (`greeting`) | Ce que dit l'agent au démarrage d'une session | Un modèle |
| **Instructions** | Les invites vocales sont courtes : personnalité, environnement (« lors d'un appel »), ton, objectif, garde-fous | Voir `azure.yaml` |
| **Outils** (`tools`) | Fonctions que l'agent peut appeler. Votre client exécute un `function` outil et renvoie le résultat | `get_onboarding_checklist` |
| **Format audio** | 24 kHz, PCM mono 16 bits par défaut | Identique |

Ouvrir `azure.yaml` dans ce dossier. Tout ce que vous avez défini ci-dessus constitue un bloc de service, sans code.
Learn décrit la liste complète des champs avancés
[Configurer un agent vocal](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Choisissez le modèle avec le calendrier de retrait ouvert.** Les modèles temps réel sont retirés selon un
> calendrier publié. Le 10 décembre 2026, Learn indiquait `gpt-realtime` (2025-08-28) dont le retrait est prévu le 2 mars 2027 (remplacé par
> `gpt-realtime-2.1`), `gpt-realtime-mini` le 15 juin 2027 (remplacé par `gpt-realtime-2.1-mini`) et
> `gpt-live-1` le 10 septembre 2027 (remplacé par `gpt-live-1.1`). L'aide affiche toujours `azd` comme valeur par défaut
> `gpt-realtime` ; cette leçon définit donc `gpt-realtime-2.1` explicitement. Consultez le
> [calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> avant de créer. La politique du cours concernant `gpt-5.1` les agents textuels ne s'applique pas aux modèles temps réel. Ce sont
> des familles de modèles distinctes, avec leurs propres dates.

## 4. Créer et déployer l'agent vocal

`azd ai agent init --kind prompt-voice` crée le manifeste pour vous. Ce dépôt inclut déjà le
résultat avec les instructions, l'accueil et l'outil de Dev Buddy ; vous pouvez donc ignorer `init` et utiliser `azure.yaml` tel quel.
Pour voir ce que `init` génère, exécutez-le dans un dossier temporaire vide :

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

La commande écrit `kind: prompt-voice`, `modelType: managed`, `model.id` et `voice`. Le `--voice`
indicateur ne concerne que les **nouveaux** agents vocaux : pour modifier la voix ultérieurement, modifiez `azure.yaml`. Notez que `init` sur un
projet existant écrit également le point de terminaison du projet dans `azure.yaml`. Ne validez pas ce fichier avec votre vrai
point de terminaison.

Pour déployer l'agent de cette leçon, copiez `azure.yaml` dans un dossier vide, puis exécutez `azd ai agent init`
et choisissez votre projet, ou indiquez un projet que vous avez déjà. Les étapes ci-dessous supposent que vous êtes dans un
dossier dont le `azure.yaml` définit le `dev-onboarding-voice` service et un environnement azd :

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` n'est nécessaire que si le projet n'existe pas encore ; si vous réutilisez un projet existant,
ignorez-le. Dans la sortie du point de terminaison, recherchez `endpoints.voice` se terminant par `/endpoint/protocols/voice?api-version=v1`.
C'est l'adresse WebSocket du protocole vocal.

## 5. Se connecter depuis Python sans microphone

`voice_client.py` ouvre un WebSocket Voice Live vers votre agent à l'aide du SDK Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) et de votre propre authentification
(`DefaultAzureCredential`). Il ne nécessite que le point de terminaison du projet et le nom de l'agent :

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

Le client affiche l'accueil, exécute votre question, répond localement à tout appel d'outil et affiche la transcription,
la quantité d'audio reçue, le délai avant le premier audio et les types d'événements reçus. Pour lui faire entendre un enregistrement comme s'il provenait d'un microphone, transmettez un fichier WAV mono 24 kHz, 16 bits avec
question `--wav question.wav`; le client
le diffuse à vitesse réelle, puis ajoute une seconde de silence pour que la détection des tours de parole remarque que vous avez cessé de parler.

### Le flux d'événements

Vous n'avez pas besoin de mémoriser le protocole, mais connaître l'ordre vous aide à déboguer :

| Étape | Événement (serveur vers client, sauf indication contraire) | Signification |
|---|---|---|
| 1 | `session.created`, `session.updated` | La session s'est ouverte avec les paramètres de votre agent |
| 2 | `response.created`, puis `response.output_audio.delta` et `response.output_audio_transcript.*` | L'accueil est diffusé |
| 3 | `conversation.item.create` et `response.create` (du client vers le serveur) | Vous envoyez un tour sous forme de texte. Avec de l'audio, vous envoyez `input_audio_buffer.append` à la place |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | La détection des tours de parole a repéré le début et la fin de votre prise de parole (audio uniquement) |
| 5 | `conversation.item.input_audio_transcription.completed` | Le texte de ce que vous avez dit |
| 6 | `response.function_call_arguments.done` | L'agent veut utiliser votre outil. Vous répondez avec un `function_call_output` élément et `response.create` |
| 7 | `response.output_audio.delta` (plusieurs), `response.output_audio_transcript.done` | La réponse parlée, en petits segments que vous lisez à mesure de leur arrivée |
| 8 | `response.done` | Le tour est terminé. `status` est `completed`, ou indique pourquoi non |

Tout est du texte JSON sur un seul WebSocket ; l’audio est encodé en base64 à l’intérieur `delta`. Dans un navigateur, vous utiliseriez
les mêmes événements, ce qui explique pourquoi le SDK les expose sous forme d’objets typés.

## 6. Facultatif : utiliser un microphone

`voice_mic.py` transmet le son de votre microphone à l’agent et diffuse la réponse, avec interruption possible (lorsque vous parlez,
l’audio en attente est abandonné). Utilisez un casque pour que l’agent ne s’entende pas lui-même.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Cette étape est **facultative et n’est pas évaluée** dans ce cours : la machine de test n’avait aucun matériel audio. Si
> son fonctionnement est problématique, testez le même agent dans l’aire de jeu du portail Foundry (**Créer > Agents >** votre agent **> Ouvrir
> dans l’aire de jeu**) pour distinguer un problème client d’un problème d’agent.

## 7. Latence, coût, régions et sécurité

- **Latence.** Une conversation naturelle nécessite que le premier son arrive bien en moins d’une seconde. Le client affiche
  *le délai avant le premier son*. Les appels d’outils augmentent ce délai : gardez donc vos outils rapides et utilisez une réponse intermédiaire (un court
  « un instant ») pour les plus lents. Une architecture en cascade ajoute un saut à chaque étape.
- **Coût.** Les frais dépendent des jetons audio et des services vocaux ; une longue session silencieuse entraîne donc quand même des coûts. Fermez les sessions dont vous n’avez plus besoin. L’événement
  peut inclure une estimation du coût que `response.done` le client affiche. Considérez-la comme une estimation, et non comme une facture.
  le client affiche. Considérez-la comme une estimation, et non comme une facture.
- **Régions et modèles.** La disponibilité dépend de la région du projet, du modèle, de la voix et de l’abonnement.
  Consultez la page **Modèles** du portail, et pas seulement cette leçon.
- **Sécurité.** Ne placez jamais de clés ou de jetons dans une page Web ou une application mobile. Le client Python s’authentifie avec
  votre identité Microsoft Entra ID. Une application de navigateur doit obtenir un identifiant temporaire auprès de **votre propre
  serveur dorsal**, qui détient l’identité et le rôle Foundry User. Ne consignez pas l’audio complet ni les transcriptions : une
  voix peut permettre d’identifier une personne, c’est pourquoi `.gitignore` exclut `*.wav`.
- **Mesures de protection.** Indiquez dans vos instructions que l’agent ne doit pas demander de mots de passe ni de jetons, comme le font les instructions de
  cette leçon, et ajoutez une politique de sécurité du contenu comme dans la [Leçon 5](../lesson-5-hosted-agents-production/README.md).

## 8. Nettoyage

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Ajoutez `--force` car un agent avec des sessions actives ou récentes ne sera sinon pas supprimé. Supprimez les fichiers locaux
`reply.wav` Si `azd` vous avez créé un projet dédié, `azd down` supprime le **groupe de ressources
entier**: ne l’exécutez jamais sur un projet que vous partagez.

## Dépannage

| Symptôme | Cause | Solution |
|---|---|---|
| `azd ai agent invoke` indique qu’il ne peut pas démarrer une conversation vocale | Les agents vocaux ne sont pas des agents textuels | Utilisez `voice_client.py` ou l’aire de jeu |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | La variable est manquante | Définissez-la sur le point de terminaison du projet (avec `/api/projects/<project>`) |
| `Could not get an access token` | Non connecté | Exécutez `az login` |
| `403` ou une erreur d’autorisation lors de la connexion | Rôle manquant | Demandez le rôle **Foundry User** sur le projet |
| Le modèle ou la voix est rejeté au moment du déploiement | Non disponible dans votre région | Choisissez un autre modèle ou une autre voix sur la page **Modèles** du portail, ou choisissez une autre région |
| `needs 24 kHz, 16-bit, mono PCM` | Format WAV incorrect | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| L’agent termine sans audio | Modalité de sortie audio supprimée | Conservez `outputModalities` comme valeur par défaut ou incluez `audio` |
| Aucune transcription de ce que vous avez dit | Transcription désactivée | Définissez `audio.input.transcription.model` sur `azure-speech` |
| L’agent ne cesse de se répondre à lui-même | Les haut-parleurs alimentent le microphone | Utilisez un casque |
| `Timed out waiting for the agent` | Outil lent ou capacité insuffisante | Augmentez `--timeout`, vérifiez l’outil |

## Éléments validés

Vérifié en direct, avec `azure-ai-projects` 2.11.0 et le modèle géré `gpt-realtime-2.1` (aucun modèle
déploiement de votre propre modèle n’était nécessaire):

- **`azd ai agent init`** avec `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  a produit la structure de manifeste utilisée ici (`modelType: managed`, `model.id`, de premier niveau `voice`). Il écrit
  le véritable point de terminaison de votre projet dans le fichier généré `azure.yaml`, ne validez donc pas ce fichier dans le dépôt.
- **`azd deploy`** a accepté le manifeste et est arrivé à « Déploiement de l’agent vocal », mais sur la machine de test, il
  a échoué trois fois avec `AzureDeveloperCLICredential: exit status 1`: une requête de jeton `az` lente a dépassé
  le délai d’authentification court d’azd. Nous avons plutôt créé la même version de l’agent avec le SDK Python
  (`agents.create_version` avec le même modèle, les mêmes instructions, le même message d’accueil et le même outil). Si vous voyez cette erreur,
  faites d’abord une requête de préchauffage avec `az account get-access-token`, puis réessayez. Ce cours n’a pas confirmé la réussite d’un déploiement propre avec azd.
- **`--text "What should I do on day two?"`**: le message d’accueil a été diffusé sous forme audio (en environ 9 s)l’agent a appelé
  `get_onboarding_checklist` avec `{"day": 2}`, a relu les trois éléments et a diffusé environ 14 s d’audio
  avec une transcription. Le délai avant le premier son était de 0,78 s, appel d’outil compris. Environ 120 événements, principalement
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` et `response.output_item.added`. Le service a indiqué environ
  0,013 USD pour l’échange (une estimation).
- **`--wav`** avec un fichier mono de 24 kHz diffusé en temps réel : l’agent a répondu et appelé l’outil
  (premier son à 1,5 s), mais le client a affiché `Heard: (nothing)`, donc aucune transcription de l’entrée n’a été renvoyée
  lors de cet essai. Considérez la transcription de votre propre voix comme non confirmée.
- Nettoyage : l’agent a été supprimé avec force et une vérification ultérieure de la liste n’en a trouvé aucun.

## Sources

- [Démarrage rapide : créer un agent d’invite vocal](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurer un agent vocal](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agents dans Microsoft Foundry (agents vocaux, disponibilité générale et fonctionnalités en préversion)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Déployer un agent vocal hébergé](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Tarification des agents vocaux](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Régions prises en charge et limites](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Étapes suivantes

- Retour à [Leçon 2 : créer des agents](../lesson-2-agent-development/README.md).
- Ensuite, [Leçon 12 : surveiller les agents en production](../lesson-12-production-monitoring/README.md). Les graphiques vocaux
  tels que la latence de connexion nécessitent Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->