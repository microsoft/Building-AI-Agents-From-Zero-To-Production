# Leçon 11 : Donnez une voix à votre agent avec les agents vocaux Foundry

> **Statut (vérifié par rapport à Microsoft Learn le 10 décembre 2026).** Microsoft Foundry **les agents vocaux sont
> généralement disponibles (disponibilité générale)**. Quelques éléments associés sont encore en **préversion**: agents vocaux GPT-Live
> (`sub_protocol: live`), le `microsoft-realtime-flash-1` modèle, les liaisons SIP, les campagnes téléphoniques,
> la livraison après l'appel, les sous-agents intégrés et WebRTC. Cette leçon utilise uniquement la voie en disponibilité générale et signale chaque élément en
> préversion. *Préversion* signifie qu'il n'y a pas d'accord de niveau de service, que les fonctionnalités peuvent changer et que Microsoft ne
> le recommande pas pour la production.

> **Éléments validés.** Exécution en direct le 10 décembre 2026 avec un projet Foundry temporaire :
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1)création de l'
> agent vocal `voice_client.py` avec `--text` et `--wav` (salutation, appel d'outil, transcription et audio
> en retour). **Non exécuté:** `azd deploy` jusqu'à son terme (voir la dernière section), le client microphone, la voie avec wrapper hébergé et l'aire de jeux. Les tests hors ligne s'exécutent dans CI sans compte Azure.
> Configurez Python depuis le dossier de la leçon :

Dans [la leçon 2](../lesson-2-agent-development/README.md) ne veulent pas taper : ils veulent parler, les mains libres, et entendre une réponse en moins d'une seconde. Un
agent vocal **fait exactement cela. Dans cette leçon, vous en créez un avec une seule**
commande, le déployez et tenez une `azd` conversation avec lui depuis Python
sans microphone **Ce que vous allez apprendre**.

## Comment un agent vocal diffère des agents textuels créés précédemment.

- Les deux façons d'en exécuter un :
- géré **Foundry héberge tout** (ou un) wrapper hébergé **votre code** (génère les réponses
  Fonctionnement des paramètres du modèle temps réel, de la voix, de la détection des tours de parole et de la transcription.).
- Comment un client se connecte via un WebSocket et dans quel ordre les événements apparaissent au cours d'une conversation.
- Comment tester avec du texte saisi ou un fichier audio enregistré, et
- éventuellement (avec un microphone.) Notions de base sur la latence, le coût, la région et la sécurité.
- Prérequis

## La leçon 2

1. [vous a appris ce que sont un agent, des instructions et un outil](../lesson-2-agent-development/README.md) (Un projet Microsoft Foundry dans une région où les agents vocaux sont disponibles).
2. consultez (les régions prises en charge
   [et la page](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   Modèles **de votre projet** Le rôle).
3. Utilisateur Foundry **sur le projet** il vous permet de créer des agents et de les appeler (Azure CLI connecté).
4. Azure Developer CLI (`az login`), **1.37.0 ou ultérieur (`azd`) avec l'** extension
   `azure.ai.agents` 1.0.0 ou ultérieure **la leçon a été exécutée avec azd 1.40.2 et l'extension 1.3.1** (, et)Python 3.12 ou ultérieur
   **Note sur les coûts**.
5. **Les agents vocaux sont facturés pour les jetons audio d'entrée et de sortie du modèle temps réel.** ainsi que pour (la reconnaissance vocale de la transcription et les fonctionnalités téléphoniques ou d'avatar que vous ajoutez. Une courte conversation de test)coûte quelques centimes ; laisser une session ouverte n'en coûte pas. Consultez
   Tarifs des agents vocaux
   Configurez Python depuis le dossier de la leçon :
   [1. Agent vocal ou agent textuel ?](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Un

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

## agent vocal

est un agent Foundry dont l'environnement d'exécution est une session en direct de **voix à voix** plutôt qu'une **requête-réponse. L'audio circule dans les deux sens sur une seule connexion ouverte. Foundry exécute la** session via
Voice Live
le service qui gère la reconnaissance vocale, la **gestion des tours de parole**, c'est-à-dire déterminer **quand vous avez cessé de parler** (, le modèle et la synthèse vocale.
Agent textuel)Leçon 2

| | Agent vocal (Entrée et sortie) | Texte, une requête et une réponse |
|---|---|---|
| Audio diffusé en continu dans les deux sens | le texte fonctionne aussi | Connexion (HTTPS) |
| API Responses | Un WebSocket par conversation (Qui décide de la fin d'un tour) | Vous |
| vous envoyez un message | Le service (détection des tours de parole) | L'utilisateur peut-il interrompre ? (Non) |
| Oui | interruption en cours de parole | Tester avec (Oui) |
| Non `azd ai agent invoke` | Ce n'est pas un client vocal. Utilisez l'aire de jeux ou un client Voice Live, comme celui de cette leçon | **Mode d'interaction.** Modifiable |
| Fixé lors de la création | Pour changer, créez un autre agent | **Il existe deux.** architectures |

. Le service en choisit une en fonction du modèle sélectionné : **Architecture** Flux

| À choisir quand | Voix à voix native | modèle temps réel |
|---|---|---|
| **audio entrant, modèle, audio sortant** (Vous voulez la conversation la plus naturelle et la plus rapide. Cette leçon l'utilise) | En cascade | reconnaissance vocale, modèle textuel, synthèse vocale |
| **Vous avez besoin d'un modèle textuel, d'un contrôle total sur la transcription ou les voix Azure, et acceptez une latence plus élevée** | 2. Agent géré ou wrapper hébergé ? | Option |

## Exécution de votre logique

| Statut | À utiliser quand | Agent vocal géré | Foundry. Pas de code, pas de conteneur, |
|---|---|---|---|
| **pas de déploiement de modèle à vous** (`kind: prompt-voice`, `modelType: managed`) | Disponibilité générale **Instructions et outils suffisent.** | Cette leçon | Agent vocal géré avec votre propre modèle **Foundry, sur un déploiement que vous avez créé** |
| Disponibilité générale (`modelType: self_deployed`) | Vous devez utiliser votre propre déploiement | quota, conformité, modèle textuel en cascade | Wrapper vocal hébergé (Votre agent hébergé) |
| **Leçon 4** (`conversationEngine: { type: hosted_agent }`) | génère le texte de réponse ; un wrapper vocal ajoute la parole ([Consultez l'article Learn : certaines parties sont marquées comme étant en préversion](../lesson-4-agentdeployment/README.md)) Votre logique nécessite du code personnalisé, par exemple un framework ou l'accès à des données privées | Les deux options gérées offrent la même expérience client. Le wrapper hébergé ajoute deux services dans un seul | la cible hébergée et un wrapper vocal qui la référence avec |

. Cette leçon
`azure.yaml` (ne le déploie pas ; commencez par le `conversationEngine`)guide pratique Learn
3. Les paramètres qui façonnent une conversation
[Paramètre](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## Fonctionnement

| Dans cette leçon | Modèle | Le modèle vocal temps réel. Avec |
|---|---|---|
| **, le** (`model.id`) | service `modelType: managed`l'héberge **Voix** , ou | `gpt-realtime-2.1` |
| **La voix de l'agent. Voix Azure standard telles que** (`voice`Détection des tours de parole `audio.output.voice`) | Quand l'appelant a fini de parler. Activée par défaut. Les types comprennent la détection `en-US-AvaNeural` | `en-US-AvaNeural` |
| **basée sur le silence** (`audio.input.turnDetection`) | et les types sémantiques Azure `server_vad` (Par défaut), `semantic_vad` Transcription | Texte de ce qu'a dit l'appelant, pour les journaux et l'affichage. Un |
| **nom** (`audio.input.transcription`) | tel que *, et non un déploiement* Par défaut `azure-speech`Salutation | Ce que dit l'agent au début d'une session |
| **Un modèle** (`greeting`) | Instructions | Les invites vocales sont concises : personnalité, contexte |
| **« pendant un appel »** | , ton, objectif et garde-fous (Consultez)Outils | Fonctions que l'agent peut appeler. Votre client exécute un `azure.yaml` |
| **outil et renvoie le résultat** (`tools`) | Format audio `function` PCM mono, 24 kHz, 16 bits par défaut | `get_onboarding_checklist` |
| **Identique** | Ouvrez | dans ce dossier. Tout ce qui précède que vous configurez constitue un bloc de service, sans code. |

Learn appelle la liste complète des champs avancés `azure.yaml` Configurer un agent vocal
Choisissez le modèle en gardant ouvert le calendrier de retrait
[Les modèles temps réel sont retirés selon un](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **calendrier publié. Le 10 décembre 2026, Learn indiquait que.** serait retiré le 2 mars 2027
> remplacement `gpt-realtime` (2025-08-28) le 15 juin 2027 (remplacement
> `gpt-realtime-2.1`), `gpt-realtime-mini` et (le 10 septembre 2027 `gpt-realtime-2.1-mini`) remplacement
> `gpt-live-1` . L' (aide affiche toujours `gpt-live-1.1`)comme valeur par défaut ; cette leçon le définit donc `azd` explicitement. Consultez le
> `gpt-realtime` calendrier de retrait des modèles `gpt-realtime-2.1` avant de créer votre agent. La politique du cours concernant les
> [agents textuels ne s'applique pas aux modèles temps réel. Ce sont](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> des familles de modèles distinctes, avec leurs propres dates. `gpt-5.1` 4. Créer et déployer l'agent vocal
> crée le manifeste pour vous. Ce dépôt inclut déjà le

## résultat avec les instructions, la salutation et l'outil de Dev Buddy ; vous pouvez donc ignorer

`azd ai agent init --kind prompt-voice` et utiliser
tel quel. `init` Pour voir ce que `azure.yaml` génère, exécutez-le dans un dossier temporaire vide :
La commande écrit `init` et

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

. Le `kind: prompt-voice`, `modelType: managed`, `model.id` drapeau `voice`ne sert qu'aux `--voice`
nouveaux **agents vocaux : pour changer de voix plus tard, modifiez** . Notez que `azure.yaml`sur un `init` projet existant écrit également le point de terminaison du projet dans
. Ne validez pas ce fichier s'il contient votre véritable `azure.yaml`point de terminaison.
Pour déployer l'agent de cette leçon, copiez

dans un dossier vide, puis exécutez `azure.yaml` et choisissez votre projet, ou indiquez un projet existant. Les étapes ci-dessous supposent que vous vous trouvez dans un `azd ai agent init`
dossier dont le
fichier définit le `azure.yaml` service et un environnement azd : `dev-onboarding-voice` n'est nécessaire que si le projet n'existe pas encore ; si vous réutilisez un projet existant,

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

`azd provision` ignorez cette étape. Dans la sortie du point de terminaison, recherchez une adresse
se terminant par `endpoints.voice` Il s'agit de l'adresse WebSocket du protocole vocal. `/endpoint/protocols/voice?api-version=v1`.
5. Se connecter depuis Python sans microphone

## ouvre un WebSocket Voice Live vers votre agent à l'aide du SDK Foundry

`voice_client.py` et de votre propre authentification
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) . Il ne faut que le point de terminaison du projet et le nom de l'agent :
(`DefaultAzureCredential`)Le client affiche la salutation, exécute votre question, répond localement à tout appel d'outil et affiche la transcription,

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

la quantité d'audio reçue, le délai avant le premier son et les types d'événements reçus. Pour lui faire entendre une question enregistrée
comme si elle provenait d'un microphone, transmettez un fichier WAV mono de 24 kHz et 16 bits avec
; le client `--wav question.wav`le diffuse à vitesse réelle, puis ajoute une seconde de silence afin que la détection des tours remarque que vous avez cessé de parler.
Le flux des événements

### Vous n'avez pas besoin de mémoriser le protocole, mais connaître l'ordre vous aidera à déboguer :

Étape

| Événement | du serveur au client, sauf indication contraire (Signification) | La session s'est ouverte avec les paramètres de votre agent |
|---|---|---|
| 1 | `session.created`, `session.updated` | , puis |
| 2 | `response.created`et `response.output_audio.delta` La salutation est diffusée `response.output_audio_transcript.*` | et |
| 3 | `conversation.item.create` du client au serveur `response.create` (Vous envoyez un tour sous forme de texte. Avec l'audio, vous envoyez) | à la place `input_audio_buffer.append` La détection des tours a repéré le début et la fin de votre prise de parole |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | audio uniquement (Le texte de ce que vous avez dit) |
| 5 | `conversation.item.input_audio_transcription.completed` | L'agent veut appeler votre outil. Vous répondez avec un |
| 6 | `response.function_call_arguments.done` | élément et `function_call_output` plusieurs `response.create` |
| 7 | `response.output_audio.delta` (La réponse parlée, en petits blocs que vous diffusez à mesure de leur arrivée), `response.output_audio_transcript.done` | Le tour est terminé. |
| 8 | `response.done` | est `status` , ou indique pourquoi ce n'est pas le cas `completed`ou indique pourquoi ce n'est pas le cas |

Tout est du texte JSON sur un seul WebSocket ; l’audio est encodé en base64 dans `delta`. Dans un navigateur, vous utiliseriez
les mêmes événements, c’est pourquoi le SDK les expose sous forme d’objets typés.

## 6. Facultatif : utiliser un microphone

`voice_mic.py` transmet le son de votre microphone à l’agent et diffuse la réponse, avec interruption (lorsque vous parlez,
l’audio en attente est supprimé). Utilisez un casque pour que l’agent ne s’entende pas lui-même.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Cette étape est **facultative et n’est pas validée** dans ce cours : la machine de test n’avait pas de matériel audio. Si
> elle se comporte mal, testez le même agent dans l’aire de jeu du portail Foundry (**Créer > Agents >** votre agent **> Ouvrir
> dans l’aire de jeu**) afin de distinguer un problème client d’un problème d’agent.

## 7. Latence, coût, régions et sécurité

- **Latence.** Une conversation naturelle nécessite le premier audio en bien moins d’une seconde. Le client affiche
  *le délai avant le premier audio*. Les appels d’outils augmentent ce délai ; gardez donc les outils rapides et utilisez une réponse provisoire (courte
  « un instant ») pour ceux qui sont lents. Une architecture en cascade ajoute un saut par étape.
- **Coût.** La facturation dépend des jetons audio et des services vocaux ; une longue session silencieuse reste donc
  facturée. Fermez les sessions dont vous n’avez plus besoin. L’ `response.done` événement peut inclure un coût estimé que
  le client affiche. Considérez-le comme une estimation, pas comme une facture.
- **Régions et modèles.** La disponibilité dépend de la région du projet, du modèle, de la voix et de l’abonnement.
  Consultez la page **Modèles** du portail, et pas seulement cette leçon.
- **Sécurité.** Ne mettez jamais de clés ou de jetons dans une page Web ou une application mobile. Le client Python s’authentifie avec
  votre identité Microsoft Entra ID. Une application de navigateur doit obtenir des informations d’identification à courte durée de vie auprès de **votre propre
  serveur dorsal**, qui détient l’identité et le rôle Foundry User. Ne consignez pas l’audio intégral ni les transcriptions : une
  voix peut identifier une personne, c’est pourquoi `.gitignore` exclut `*.wav`.
- **Garde-fous.** Indiquez dans vos instructions que l’agent ne doit pas demander de mots de passe ou de jetons, comme le font les instructions de
  cette leçon, et ajoutez une stratégie de sécurité du contenu comme dans la [Leçon 5](../lesson-5-hosted-agents-production/README.md).

## 8. Nettoyage

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Ajoutez `--force` car un agent ayant des sessions actives ou récentes ne sera sinon pas supprimé. Supprimez les fichiers locaux
`reply.wav` . Si `azd` vous avez créé un projet dédié pour vous, `azd down` supprime le **groupe de ressources
entier**: ne l’exécutez jamais sur un projet partagé.

## Dépannage

| Symptôme | Cause | Solution |
|---|---|---|
| `azd ai agent invoke` indique qu’il ne peut pas démarrer une conversation vocale | Les agents vocaux ne sont pas des agents textuels | Utilisez `voice_client.py` ou l’aire de jeu |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | La variable est absente | Définissez-la sur le point de terminaison du projet (avec `/api/projects/<project>`) |
| `Could not get an access token` | Non connecté | Exécutez `az login` |
| `403` ou une erreur d’autorisation lors de la connexion | Rôle manquant | Demandez le rôle **Foundry User** sur le projet |
| Le modèle ou la voix est rejeté lors du déploiement | Non disponible dans votre région | Choisissez un autre modèle ou une autre voix sur la page **Modèles** du portail, ou une autre région |
| `needs 24 kHz, 16-bit, mono PCM` | Format WAV incorrect | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| L’agent se termine sans audio | Modalité de sortie audio supprimée | Conservez `outputModalities` comme valeur par défaut ou incluez `audio` |
| Aucune transcription de ce que vous avez dit | Transcription désactivée | Définissez `audio.input.transcription.model` sur `azure-speech` |
| L’agent continue de se répondre à lui-même | Les haut-parleurs alimentent le microphone | Portez un casque |
| `Timed out waiting for the agent` | Outil lent ou capacité insuffisante | Augmentez `--timeout`, vérifiez l’outil |

## Éléments validés

Vérifié en direct, avec `azure-ai-projects` 2.11.0 et le modèle géré `gpt-realtime-2.1` (aucun modèle
déploiement personnel n’était nécessaire):

- **`azd ai agent init`** avec `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  a produit la structure du manifeste utilisée ici (`modelType: managed`, `model.id`, au niveau supérieur `voice`). Il écrit
  le véritable point de terminaison de votre projet dans le fichier généré `azure.yaml`, ne validez donc pas ce fichier.
- **`azd deploy`** a accepté le manifeste et est arrivé à « Déploiement de l’agent vocal », mais sur la machine de test, il
  a échoué trois fois avec `AzureDeveloperCLICredential: exit status 1`une requête lente `az` de jeton a dépassé
  le délai d’expiration court de connexion d’azd. Nous avons plutôt créé la même version de l’agent avec le SDK Python
  (`agents.create_version` avec le même modèle, les mêmes instructions, le même message d’accueil et le même outil). Si vous voyez cette erreur,
  amorcez avec `az account get-access-token`, puis réessayez. Ce cours n’a pas confirmé un déploiement azd réussi.
- **`--text "What should I do on day two?"`**: le message d’accueil a été reçu sous forme audio (environ 9 s), l’agent a appelé
  `get_onboarding_checklist` avec `{"day": 2}`, a relu les trois éléments et a diffusé environ 14 s d’audio
  avec une transcription. Le délai avant le premier audio était de 0,78 s, appel d’outil compris. Environ 120 événements, principalement
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` et `response.output_item.added`. Le service a indiqué environ
  0,013 USD pour l’échange (une estimation).
- **`--wav`** avec un fichier mono de 24 kHz diffusé en temps réel : l’agent a répondu et appelé l’outil
  (premier audio à 1,5 s), mais le client a affiché `Heard: (nothing)`, donc aucune transcription de l’entrée n’est revenue dans
  cette exécution. Considérez la transcription de votre propre parole comme non confirmée.
- Nettoyage : l’agent a été supprimé avec force, et une liste affichée ensuite n’en montrait aucun.

## Sources

- [Démarrage rapide : créer un agent d’invite vocal](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurer un agent vocal](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agents dans Microsoft Foundry (agents vocaux, fonctionnalités GA et en préversion)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Déployer un agent vocal hébergé](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Tarification des agents vocaux](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Régions prises en charge et limites](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Étapes suivantes

- Retour à [Leçon 2 : créer des agents](../lesson-2-agent-development/README.md).
- Ensuite, [Leçon 12 : surveiller les agents en production](../lesson-12-production-monitoring/README.md). Les
  graphiques tels que la latence de connexion nécessitent Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->