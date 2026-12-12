# Créer des agents IA, de zéro à la production

![Créer des agents IA, de zéro à la production](../../translated_images/fr/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Prise en charge multilingue

#### Traductions maintenues avec [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabe](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgare](../bg/README.md) | [Birman (Myanmar)](../my/README.md) | [Chinois (Simplifié)](../zh-CN/README.md) | [Chinois (Traditionnel, Hong Kong)](../zh-HK/README.md) | [Chinois (Traditionnel, Macao)](../zh-MO/README.md) | [Chinois (Traditionnel, Taïwan)](../zh-TW/README.md) | [Croate](../hr/README.md) | [Tchèque](../cs/README.md) | [Danois](../da/README.md) | [Néerlandais](../nl/README.md) | [Estonien](../et/README.md) | [Finnois](../fi/README.md) | [Français](./README.md) | [Allemand](../de/README.md) | [Grec](../el/README.md) | [Hébreu](../he/README.md) | [Hindi](../hi/README.md) | [Hongrois](../hu/README.md) | [Indonésien](../id/README.md) | [Italien](../it/README.md) | [Japonais](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Coréen](../ko/README.md) | [Lituanien](../lt/README.md) | [Malais](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Népalais](../ne/README.md) | [Pidgin nigérian](../pcm/README.md) | [Norvégien](../no/README.md) | [Persan (Farsi)](../fa/README.md) | [Polonais](../pl/README.md) | [Portugais (Brésil)](../pt-BR/README.md) | [Portugais (Portugal)](../pt-PT/README.md) | [Pendjabi (Gurmukhi)](../pa/README.md) | [Roumain](../ro/README.md) | [Russe](../ru/README.md) | [Serbe (Cyrillique)](../sr/README.md) | [Slovaque](../sk/README.md) | [Slovène](../sl/README.md) | [Espagnol](../es/README.md) | [Swahili](../sw/README.md) | [Suédois](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamoul](../ta/README.md) | [Télougou](../te/README.md) | [Thaï](../th/README.md) | [Turc](../tr/README.md) | [Ukrainien](../uk/README.md) | [Ourdou](../ur/README.md) | [Vietnamien](../vi/README.md)

> **Préférer un clonage local?**
>
> Ce dépôt contient plus de 50 traductions, ce qui augmente considérablement la taille du téléchargement. Pour le cloner sans les traductions, utilisez un clone partiel :
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Vous disposerez ainsi de tout le nécessaire pour suivre le cours, avec un téléchargement beaucoup plus rapide.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Un cours qui enseigne les fondamentaux du cycle de développement des agents IA

[![Licence GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Contributeurs GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problèmes GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Demandes de tirage GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Contributions bienvenues](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Premiers pas

Ce cours comprend des leçons sur les fondamentaux de la création et du déploiement d’agents IA.

Chaque leçon s’appuie sur la précédente. Nous vous recommandons donc de commencer au début et de suivre le cours jusqu’à la fin.

Si vous souhaitez en savoir plus sur les agents IA, vous pouvez consulter le [Cours sur les agents IA pour débutants](https://aka.ms/ai-agents-beginners).

### Rencontrez d’autres apprenants et obtenez des réponses à vos questions

Si vous rencontrez un problème ou avez des questions sur la création d’agents IA, rejoignez notre canal Discord dédié sur le [Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Prérequis

Les leçons 1 et 5 portent sur les choix de conception et de mise en production. Les autres leçons comprennent des exemples exécutables. Vous pouvez [créer un fork de ce dépôt](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) pour en créer votre propre copie.

Ce cours utilise actuellement les éléments suivants :

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — un projet avec un déploiement de modèle **de la série GPT-5** modèle (par exemple `gpt-5.1`). N’utilisez **pas** les modèles GPT-4o retirés / ni les modèles GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — connectez-vous avec `az login` avant d’exécuter un exemple
- **Python 3.12 ou une version ultérieure**

Assurez-vous d’avoir accès à ces services avant de commencer.

**Cycle de vie des modèles:** Les modèles Foundry sont retirés selon un calendrier publié. Au 10 décembre 2026, Microsoft Learn indique que `gpt-5-codex` (le modèle de l’agent de programmation) sera retiré le **17 mars 2027** et le `gpt-5.1` 13 juillet 2027 **les nouveaux modèles GPT-5 et GPT-6 sont généralement disponibles. La plupart des exemples d’agents textuels lisent le nom du déploiement depuis une variable d’environnement telle que**; ou `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ; certains en ont besoin, tandis que d’autres en définissent une par défaut. Pour passer à un modèle plus récent, déployez-le et modifiez la variable de l’exemple ou la configuration de l’agent enregistrée. Quelques manifestes définissent directement un modèle, notamment celui de la leçon 8 `MODEL_DEPLOYMENT`. Consultez le `azure.yaml`calendrier de retrait des modèles [avant de commencer. Une vérification CI hebdomadaire vous avertit lorsqu’un modèle mentionné dans ce cours approche de sa date de retrait.](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) Développer dans un conteneur

### Le

configuration du devcontainer [fournit Python 3.12,](../../.devcontainer/devcontainer.json) Node.js 22, Azure CLI, Azure Developer CLI
, Docker CLI, ainsi que les extensions Python et Bicep (`azd`)pour VS Code. Il fonctionne également dans GitHub Codespaces.
Pour le développement local, installez Docker Desktop

1. ou un autre environnement compatible avec Docker (ainsi que l’extension) Dev Containers **de VS Code, puis démarrez Docker.** Ouvrez ce dépôt dans VS Code et exécutez
2. Dev Containers : rouvrir dans un conteneur **depuis la palette de commandes, ou créez un Codespace pour le dépôt.** Attendez que la configuration installe les dépendances Python à la racine dans
3. , sélectionné automatiquement pour Python et les nouveaux terminaux. N’activez pas un environnement virtuel créé sur votre système hôte. `/home/vscode/.venvs/course`Créez un fichier racine
4. à partir de `.env` , en conservant les valeurs existantes, puis renseignez les paramètres de votre projet Microsoft Foundry et de votre modèle. [`.env.example`](../../.env.example)Dans le terminal du conteneur, connectez-vous avec
5. . Pour les leçons sur le déploiement, exécutez également `az login --use-device-code`Suivez les instructions des leçons pour exécuter les exemples. Les ports DevUI `azd auth login --use-device-code`.

le port A2A **8090-8096**, du serveur
et les ports ChatKit **9000**, et **3000** sont transférés automatiquement. **8001** Aucun agent n’est démarré et aucune ressource Azure n’est provisionnée pendant la configuration du conteneur.
La leçon 4 nécessite des dépendances supplémentaires pour le backend, l’agent hébergé et le frontend. Suivez ses

instructions de configuration
[, en utilisant des environnements virtuels distincts pour ses composants Python afin que chacun ait ses propres dépendances.](./lesson-4-agentdeployment/README.md)Installez les packages du frontend avec
depuis son répertoire frontend.
Python 3.12 du conteneur de développement peut exécuter les exemples du cours et ChatKit. Pour `npm ci`
l’environnement d’exécution hébergé lui-même, utilisez son Dockerfile Python 3.13 ou le déploiement de la leçon

source
; les deux sélectionnent l’environnement d’exécution indépendamment du conteneur de développement. `azd` Dans GitHub Codespaces basé sur un navigateur, démarrez le frontend depuis ce répertoire
en autorisant explicitement son nom d’hôte transféré en exécutant

Le conteneur peut accéder au démon Docker de l’hôte pour créer les images de la leçon 4. N’ouvrez que des dépôts
de confiance, car l’accès à Docker permet de contrôler le démon de l’hôte.
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Les identifiants Azure ne sont pas montés depuis votre hôte ; reconnectez-vous dans le conteneur
après sa reconstruction. Les fichiers
existants ne sont jamais écrasés lors de la configuration du conteneur.
Coûts et nettoyage `.env` Les leçons pratiques créent de véritables ressources Azure : un projet Microsoft Foundry

> **💰 un déploiement de modèle, un magasin de vecteurs et.** dans les leçons 4 à 6,
> des agents hébergés et des boîtes à outils. (Ces ressources peuvent engendrer des coûts tant qu’elles existent. À la fin d’une leçon — ou du cours — supprimez les) ressources dont vous n’avez plus besoin. Le plus simple est de tout placer dans un groupe de ressources dédié
> et de supprimer le groupe entier lorsque vous avez terminé :
> Vous pouvez également supprimer des agents, des magasins de vecteurs et des boîtes à outils individuellement depuis le portail Foundry.
> Remarque sur les modèles
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Ce cours propose tous les modèles par l’intermédiaire de

> **Microsoft Foundry.** . Il n’utilise **pas**. le service **GitHub Models**
> , qui a été retiré le *30 juillet 2026*, — Microsoft Foundry est la voie de migration **officielle. Si vous avez du code plus ancien qui appelle GitHub Models, dirigez-le plutôt vers un déploiement de modèle Foundry.** Commencez par
> Choisir un type d’agent
> pour comparer les agents d’invite et les agents hébergés de Foundry, le harnais Microsoft Copilot

en préversion [dans](./lesson-1-agent-design/README.md#choosing-an-agent-type)
Foundry, et les agents Microsoft 365 Copilot. Le cours conserve la logique de l’agent Developer Onboarding **(dans votre code, tandis que Foundry gère son hébergement en production.)** Pour voir la différence dans le code, exécutez le
laboratoire sur l’agent d’invite enregistré et le harnais géré
. L’agent d’invite par défaut renvoie une liste de vérification d’intégration. L’exemple de harnais l’enregistre dans un espace de travail de conversation et la récupère au tour suivant. Utilisez

la leçon 4 [à la place lorsque vous avez besoin que Foundry exécute votre propre processus Python. Consultez le](./lesson-2-agent-development/saved-agents/README.md)tableau de disponibilité Foundry [avant de choisir un modèle, un outil ou un environnement d’exécution en préversion.](./lesson-4-agentdeployment/README.md) 🗃️ Leçons [Leçon](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) Description

## Conception d’agents

| **Présentation du cas d’utilisation de notre agent « Developer Onboarding » et de la conception d’agents efficaces**         | **Développement d’agents**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [À l’aide de Microsoft Agent Framework](./lesson-1-agent-design/README.md)       | MAF  |
| [, créez un ensemble d’agents spécialisés pour aider les nouveaux développeurs à s’intégrer.](./lesson-2-agent-development/README.md)  | Évaluation des agents (Avec Microsoft Foundry, découvrez les performances de nos agents IA et comment les améliorer.)Déploiement d’agents       |
| [Découvrez comment déployer un agent IA en production à l’aide des agents hébergés Microsoft Foundry et d’OpenAI ChatKit.](./lesson-3-agent-evals/README.md)  | Agents hébergés en production |
| [Faites passer un agent hébergé en production dans une entreprise : agents hébergés ou hôtes de capacités, stockage personnel, mémoire et gouvernance.](./lesson-4-agentdeployment/README.md)   | Microsoft Toolbox       |
| [Définissez les outils une seule fois et gérez-les de manière centralisée : créez une boîte à outils, utilisez-la depuis un agent via un point de terminaison MCP et gérez les versions des outils en toute sécurité.](./lesson-5-hosted-agents-production/README.md)   | Définissez les outils une seule fois et gérez-les de manière centralisée : créez une boîte à outils, utilisez-la depuis un agent via un point de terminaison MCP et gérez les versions des outils en toute sécurité.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Définissez les outils une seule fois et gérez-les de manière centralisée : créez une boîte à outils, utilisez-la depuis un agent via un point de terminaison MCP et gérez les versions des outils en toute sécurité.       |
| [Multi-agent et A2A](./lesson-7-multi-agent-a2a/README.md)   | Composez des agents sous forme de services en réseau : exposez un agent via le protocole ouvert Agent-to-Agent (A2A) et utilisez un agent distant comme pair.       |
| [Agents hébergés sur votre propre AKS (Aperçu)](./lesson-8-hosted-agents-on-aks/README.md)   | Exécutez un agent hébergé sur un cluster Kubernetes que vous gérez : apportez votre propre AKS, adoptez le modèle opérationnel partagé, effectuez une vérification préalable du cluster et suivez le guide de déploiement.       |
| [Optimiseur d’agent (Aperçu)](./lesson-9-agent-optimizer/README.md)   | Améliorez un agent grâce à une boucle pilotée par l’évaluation : évaluez une référence, laissez l’Optimiseur d’agent proposer des candidats, puis examinez et appliquez le meilleur.       |
| [Routines (Aperçu)](./lesson-10-routines/README.md)   | Exécutez un agent selon un calendrier ou en réponse à un événement, consultez l’historique des exécutions et supprimez les routines pour qu’elles cessent de consommer des jetons.       |
| [Agents vocaux](./lesson-11-voice-agents/README.md)   | Donnez une voix à un agent : créez un agent vocal géré, interagissez avec lui depuis Python sans microphone et découvrez le flux d’événements, la latence et la sécurité.       |
| [Surveillance en production](./lesson-12-production-monitoring/README.md)   | Exploitez un agent après son lancement : envoyez les traces vers Application Insights, interrogez-les avec KQL et évaluez le trafic en direct grâce à une évaluation continue (aperçu).       |
| [CI/CD pour les agents](./lesson-13-agent-cicd/README.md)   | Empêchez les régressions des agents : exécutez des évaluations et des tests rapides dans GitHub Actions, puis déployez en production une version testée.       |
| [Mémoire et compétences (Aperçu)](./lesson-14-memory-and-skills/README.md)   | Dotez un agent d’une mémoire à long terme entre les conversations et créez des compétences réutilisables et versionnées à associer aux agents.       |


## Valider les exemples

Le [flux de validation du cours](../../.github/workflows/smoke-test-hosted-agent.yml) s’exécute lors des demandes de tirage, des poussées vers `main`, et chaque semaine. L’exécution hebdomadaire détecte les changements hors de ce dépôt, notamment les dépendances, les nouvelles versions d’azd ou des extensions Foundry, ainsi que les modifications de la documentation. Ces tâches nécessitent un accès réseau pour installer les packages, mais **aucun compte Azure, déploiement de modèle, PAT ni identifiant réel `.env`**.

| Vérification | Reproduire localement |
| --- | --- |
| Comportement des exemples Python et compatibilité du SDK | Utilisez un **environnement virtuel distinct** à la racine du dépôt (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, conformément à son environnement d’exécution), et `lesson-4-agentdeployment/chatkit-server` (3.12). Dans chacun, exécutez `python -m pip install -r requirements.txt`, `python -m pip check`, puis `python -m unittest discover -v -s tests`. |
| Contrats du dépôt | Inclus dans la suite de tests racine (`tests/test_repository_contracts.py`). L’exécution échoue lorsqu’une définition azd pointe vers un point d’entrée, un Dockerfile ou un dossier de projet manquant, lit une variable non documentée ou possède une suite de tests que CI n’exécute pas. Elle recherche également dans les sources les modèles retirés, les clients obsolètes et les identifiants ou secrets actifs. |
| Interface frontend ChatKit | Depuis `lesson-4-agentdeployment/chatkit-server/frontend`, exécutez `npm ci` et `npm run build` avec Node.js 22. |
| Empaquetage du déploiement | CI compile le Bicep de registre facultatif, crée les images Docker de l’agent hébergé de la leçon 4 et de l’agent AKS de la leçon 8 à partir de leurs exigences épinglées, et vérifie `/readiness` sur chacune. Elle exécute `azd ai agent doctor --local-only` avec un point de terminaison de test non routable sur chaque `azure.yaml` du cours (hébergé, harnais géré et [hébergé sur AKS](./lesson-8-hosted-agents-on-aks/README.md) aujourd’hui). Les demandes de tirage utilisent des versions épinglées d’azd et des extensions (`.github/azd-extensions.txt`); l’exécution hebdomadaire installe également les versions les plus récentes avec `azd ext install microsoft.foundry`. Aucun agent n’est déployé. |
| Syntaxe des flux de travail | CI exécute actionlint sur le flux de travail du cours et les modèles de déploiement et d’évaluation de la leçon 13. En local, exécutez `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Commandes azd documentées | `python .github/scripts/check_azd_docs.py` vérifie les exemples Markdown et les blocs GitHub Actions `run:` et échoue si une `azd` commande, sous-commande ou option est absente de l’interface de ligne de commande installée. Exécutez-le après avoir installé les extensions répertoriées dans `.github/azd-extensions.txt`; aucune connexion n’est nécessaire. |
| Cycle de vie des modèles | Lors de l’exécution hebdomadaire, `python .github/scripts/check_model_lifecycle.py` compare tous les modèles mentionnés dans les sources au [calendrier de retrait de Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Un avertissement est émis 180 jours avant le retrait et l’exécution échoue 60 jours avant. |
| Documentation et syntaxe | CI compile les fichiers Python suivis et vérifie les chemins locaux, les ancres et les liens publics dans les fichiers Markdown sources. Les traductions générées ne sont pas modifiées. |

**Ce qui nécessite Azure:** les vérifications locales ne peuvent pas confirmer qu’un modèle est disponible dans votre région, qu’une identité peut lire vos données ou qu’un agent fournit une réponse utile. Pour tester rapidement un déploiement **existant** , exécutez **Validation du cours Foundry → Exécuter le flux de travail** sur `main`. Choisissez `hosted`, `prompt`, ou `harness` et fournissez le nom de l’agent correspondant. L’invite/Le test du harnais vérifie l’environnement d’exécution enregistré, envoie une invite via le point de terminaison Responses associé à l’agent, exige un texte terminé et non vide, puis nettoie sa conversation. Le test de l’agent hébergé utilise les [cas de test rapide de la leçon 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Aucun des deux travaux ne déploie d’agent.

Configurez la variable du dépôt `FOUNDRY_PROJECT_ENDPOINT`, ainsi que les secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` et `AZURE_SUBSCRIPTION_ID` pour une [identité GitHub fédérée par OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) disposant de l’accès **Utilisateur Foundry** au projet de test. Les appels aux modèles et aux outils peuvent entraîner des frais. Utilisez [la leçon 3](./lesson-3-agent-evals/README.md) pour l’évaluation de la qualité ; un test rapide réussi ne constitue pas une évaluation de la qualité.

## 🎒 Autres cours

Notre équipe propose d’autres cours! À découvrir :

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j pour débutants](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js pour débutants](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain pour débutants](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agents
[![AZD pour débutants](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA Edge pour débutants](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP pour débutants](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agents IA pour débutants](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Série sur l’IA générative
[![IA générative pour débutants](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA générative (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![IA générative (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![IA générative (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Apprentissage fondamental
[![Apprentissage automatique pour débutants](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Science des données pour débutants](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![IA pour débutants](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersécurité pour débutants](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Développement web pour débutants](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT pour débutants](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Développement XR pour débutants](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Série Copilot
[![Copilot pour la programmation assistée par l’IA](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot pour C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![L’aventure Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Contribuer

Ce projet accueille les contributions et les suggestions. La plupart des contributions nécessitent que vous acceptiez un
Contrat de licence de contributeur (CLA) déclarant que vous avez le droit de nous accorder, et que vous nous accordez effectivement,
les droits d’utiliser votre contribution. Pour en savoir plus, consultez <https://cla.opensource.microsoft.com>.

Lorsque vous soumettez une demande de tirage, un bot CLA déterminera automatiquement si vous devez fournir
un CLA et adaptera la demande de tirage en conséquence (par exemple, une vérification d’état ou un commentaire). Suivez simplement les instructions
fournies par le bot. Vous n’aurez à le faire qu’une seule fois pour l’ensemble des dépôts qui utilisent notre CLA.

Ce projet a adopté le [Code de conduite Open Source de Microsoft](https://opensource.microsoft.com/codeofconduct/).
Pour en savoir plus, consultez la [FAQ sur le Code de conduite](https://opensource.microsoft.com/codeofconduct/faq/) ou
contactez [opencode@microsoft.com](mailto:opencode@microsoft.com) pour toute autre question ou remarque.

## Marques commerciales

Ce projet peut contenir des marques commerciales ou des logos de projets, produits ou services. L’utilisation autorisée des marques commerciales ou des logos de Microsoft
est soumise aux
[Directives de Microsoft relatives aux marques commerciales et à l’image de marque](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
L’utilisation des marques commerciales ou des logos de Microsoft dans des versions modifiées de ce projet ne doit pas créer de confusion ni laisser entendre que Microsoft parraine le projet.
Toute utilisation de marques commerciales ou de logos de tiers est soumise aux politiques de ces tiers.

## Obtenir de l’aide

Si vous rencontrez des difficultés ou avez des questions sur la création d’applications d’IA, rejoignez :

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Si vous avez des commentaires sur le produit ou rencontrez des erreurs lors du développement, rendez-vous sur :

[![Forum des développeurs Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->