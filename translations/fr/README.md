# Créer des agents IA, de zéro à la production

![Créer des agents IA, de zéro à la production](../../translated_images/fr/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Prise en charge multilingue

#### Traductions maintenues par [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabe](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgare](../bg/README.md) | [Birman (Myanmar)](../my/README.md) | [Chinois (simplifié)](../zh-CN/README.md) | [Chinois (traditionnel, Hong Kong)](../zh-HK/README.md) | [Chinois (traditionnel, Macao)](../zh-MO/README.md) | [Chinois (traditionnel, Taïwan)](../zh-TW/README.md) | [Croate](../hr/README.md) | [Tchèque](../cs/README.md) | [Danois](../da/README.md) | [Néerlandais](../nl/README.md) | [Estonien](../et/README.md) | [Finnois](../fi/README.md) | [Français](./README.md) | [Allemand](../de/README.md) | [Grec](../el/README.md) | [Hébreu](../he/README.md) | [Hindi](../hi/README.md) | [Hongrois](../hu/README.md) | [Indonésien](../id/README.md) | [Italien](../it/README.md) | [Japonais](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Coréen](../ko/README.md) | [Lituanien](../lt/README.md) | [Malais](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Népalais](../ne/README.md) | [Pidgin nigérian](../pcm/README.md) | [Norvégien](../no/README.md) | [Persan (Farsi)](../fa/README.md) | [Polonais](../pl/README.md) | [Portugais (Brésil)](../pt-BR/README.md) | [Portugais (Portugal)](../pt-PT/README.md) | [Pendjabi (Gurmukhi)](../pa/README.md) | [Roumain](../ro/README.md) | [Russe](../ru/README.md) | [Serbe (cyrillique)](../sr/README.md) | [Slovaque](../sk/README.md) | [Slovène](../sl/README.md) | [Espagnol](../es/README.md) | [Swahili](../sw/README.md) | [Suédois](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamoul](../ta/README.md) | [Télougou](../te/README.md) | [Thaï](../th/README.md) | [Turc](../tr/README.md) | [Ukrainien](../uk/README.md) | [Ourdou](../ur/README.md) | [Vietnamien](../vi/README.md)

> **Cloner le dépôt localement?**
>
> Ce dépôt comprend plus de 50 traductions, ce qui augmente considérablement la taille du téléchargement. Pour le cloner sans les traductions, utilisez un extraction partielle :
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
> Cela vous fournit tout ce dont vous avez besoin pour suivre le cours, avec un téléchargement beaucoup plus rapide.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Un cours pour apprendre les fondamentaux du cycle de développement des agents IA

[![Licence GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![Contributeurs GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problèmes GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Demandes de tirage GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Les demandes de tirage sont les bienvenues](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Discord de Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Bien démarrer

Ce cours comprend des leçons sur les fondamentaux de la création et du déploiement d’agents IA.

Chaque leçon s’appuie sur la précédente. Nous vous recommandons donc de commencer par le début et de progresser jusqu’à la fin.

Si vous souhaitez en savoir plus sur les sujets liés aux agents IA, vous pouvez consulter le [Cours sur les agents IA pour débutants](https://aka.ms/ai-agents-beginners).

### Rencontrez d’autres apprenants et obtenez des réponses à vos questions

Si vous êtes bloqué ou si vous avez des questions sur la création d’agents IA, rejoignez le canal Discord dédié sur le [Discord de Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Ce dont vous avez besoin

Chaque leçon comprend un exemple de code que vous pouvez exécuter localement. Vous pouvez [créer une copie dérivée de ce dépôt](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) pour en créer votre propre copie.

Ce cours utilise actuellement les éléments suivants :

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — un projet avec un déploiement de **la série GPT-5** modèle (par exemple `gpt-5.1`). N’ **utilisez pas** les modèles GPT-4o retirés / et GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — connectez-vous avec `az login` avant d’exécuter un exemple
- **Python 3.12 ou version ultérieure**

Veuillez vérifier que vous avez accès à ces services avant de commencer.

> **💰 Coûts et nettoyage.** Les leçons pratiques créent de véritables ressources Azure : un projet Microsoft Foundry,
> un déploiement de modèle, un magasin vectoriel et (dans les leçons 4 à 6) des agents hébergés et des boîtes à outils.
> Ces ressources peuvent engendrer des coûts tant qu’elles existent. À la fin d’une leçon — ou du cours — supprimez les
> ressources dont vous n’avez plus besoin. Le plus simple est de tout placer dans un groupe de ressources dédié
> et de supprimer le groupe entier une fois que vous avez terminé :
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Vous pouvez également supprimer des agents individuels, des magasins vectoriels et des boîtes à outils depuis le portail Foundry.

> **Remarque sur les modèles.** Ce cours fournit tous les modèles via **Microsoft Foundry**. Il ne **pas**
> utilise *GitHub Models*, dont le retrait est prévu le **30 juillet 2026** — Microsoft Foundry est la
> voie de migration officielle. Si vous avez du code plus ancien qui appelle GitHub Models, orientez-le plutôt vers un déploiement de modèle Foundry.
> à la place.

D’autres options d’hébergement de modèles et de services seront bientôt disponibles. 

## 🗃️ Leçons

| **Leçon**         | **Description**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Conception d’agents](./lesson-1-agent-design/README.md)       | Présentation de notre cas d’utilisation d’agent d’intégration des développeurs et de la conception d’agents efficaces  |
| [Développement d’agents](./lesson-2-agent-development/README.md)  | Avec Microsoft Agent Framework (MAF), créez un ensemble d’agents spécialisés pour aider les nouveaux développeurs à s’intégrer.       |
| [Évaluation des agents](./lesson-3-agent-evals/README.md)  | Avec Microsoft Foundry, découvrez les performances de nos agents IA et comment les améliorer. |
| [Déploiement d’agents](./lesson-4-agentdeployment/README.md)   | Avec les agents hébergés Microsoft Foundry et OpenAI ChatKit, découvrez comment mettre un agent IA en production.       |
| [Agents hébergés en production](./lesson-5-hosted-agents-production/README.md)   | Faites passer un agent hébergé à une production d’entreprise : agents hébergés ou hôtes de capacités, stockage et mémoire propres, et gouvernance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Définissez les outils une seule fois et gérez-les de manière centralisée : créez une boîte à outils, utilisez-la depuis un agent via un point de terminaison MCP unique et gérez les versions des outils en toute sécurité.       |
| [Multi-agents et A2A](./lesson-7-multi-agent-a2a/README.md)   | Composez des agents sous forme de services en réseau : exposez un agent via le protocole ouvert (A2A) Agent-to-Agent et utilisez un agent distant comme pair.       |


## 🎒 Autres cours

Notre équipe propose d’autres cours! À découvrir :

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j pour les débutants](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js pour les débutants](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain pour les débutants](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agents
[![AZD pour les débutants](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA Edge pour les débutants](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP pour les débutants](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agents IA pour les débutants](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Série sur l’IA générative
[![IA générative pour les débutants](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA générative (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![IA générative (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![IA générative (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Apprentissage fondamental
[![Apprentissage automatique pour les débutants](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Science des données pour les débutants](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![IA pour les débutants](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersécurité pour les débutants](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Développement web pour les débutants](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT pour les débutants](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Développement XR pour les débutants](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Série Copilot
[![Copilot pour la programmation en binôme avec l’IA](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot pour C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot Adventure](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Contribuer

Ce projet accueille les contributions et les suggestions. La plupart des contributions nécessitent que vous acceptiez un
Contrat de licence de contributeur (CLA) déclarant que vous avez le droit de nous accorder, et nous accordez effectivement,
les droits d’utiliser votre contribution. Pour en savoir plus, consultez <https://cla.opensource.microsoft.com>.

Lorsque vous soumettez une demande de tirage, un bot CLA déterminera automatiquement si vous devez fournir
un CLA et annotera la demande de tirage en conséquence (par exemple, avec un contrôle d’état ou un commentaire). Suivez simplement les instructions
fournies par le bot. Vous n’aurez à le faire qu’une seule fois pour tous les dépôts qui utilisent notre CLA.

Ce projet a adopté le [Code de conduite des logiciels libres de Microsoft](https://opensource.microsoft.com/codeofconduct/).
Pour en savoir plus, consultez la [FAQ sur le code de conduite](https://opensource.microsoft.com/codeofconduct/faq/) ou
écrivez à [opencode@microsoft.com](mailto:opencode@microsoft.com) si vous avez d’autres questions ou commentaires.

## Marques déposées

Ce projet peut contenir des marques ou des logos de projets, de produits ou de services. Toute utilisation autorisée des marques
ou des logos de Microsoft est soumise aux
[Directives relatives aux marques et à l’image de marque de Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
L’utilisation de marques ou de logos Microsoft dans des versions modifiées de ce projet ne doit pas prêter à confusion ni laisser entendre que Microsoft parraine le projet.
Toute utilisation de marques ou de logos de tiers est soumise aux politiques de ces tiers.

## Obtenir de l’aide

Si vous rencontrez des difficultés ou avez des questions sur la création d’applications d’IA, rejoignez :

[![Discord Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Si vous souhaitez donner votre avis sur le produit ou signaler des erreurs lors de sa création, rendez-vous sur :

[![Forum des développeurs Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->