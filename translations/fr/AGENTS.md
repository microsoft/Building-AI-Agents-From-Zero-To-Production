# AGENTS.md

Consignes pour les agents de codage IA (et les contributeurs humains) qui travaillent dans ce dépôt. Si vous êtes un agent
automatisé qui apporte des modifications ici, lisez d’abord ce fichier et suivez ses consignes.

## Présentation du dépôt

**Construire des agents IA, de zéro jusqu’à la mise en production** est un cours de formation Microsoft. Il apprend aux développeurs
à concevoir, créer, évaluer, déployer et exploiter des agents IA sur **Microsoft Foundry** à l’aide de
**Microsoft Agent Framework (MAF)**. Le contenu est organisé en une série de leçons, chacune accompagnée d’un
`README.md` et d’exemples Python exécutables.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Documentation à la racine : `README.md` (commencez ici), `MIGRATION-GUIDE.md` (détails sur la migration du SDK), `CHANGELOG.md`.

## Règles d’or

1. **Ne jamais valider de secrets.** Seuls les fichiers `*.env.example` sont suivis par Git ; les vrais fichiers `.env` sont
   ignorés par Git. Ne codez en dur ni points de terminaison, ni clés, ni jetons, ni chaînes de connexion dans les exemples ou la documentation.
2. **Ne modifiez pas `translations/` ni `translated_images/`.** Ils sont générés automatiquement par une
   action GitHub de traduction. Ne les modifiez jamais à la main ; apportez les modifications aux sources uniquement dans les fichiers de leçon à la racine
   du dépôt.
3. **Aucun modèle obsolète.** Utilisez **`gpt-5.1`** pour le chat,/pour l’évaluation et **`gpt-5-codex`** pour le codage.
   N’introduisez **pas** de `gpt-4o`, `gpt-4.1`, ni aucun modèle retiré, et n’utilisez pas *GitHub Models*
   (dont le service prendra fin le 30 juillet 2026) — tous les modèles sont servis par Microsoft Foundry.
4. **Utilisez l’interface actuelle du SDK.** Les exemples ciblent `agent-framework` (épinglé dans `requirements.txt`)
   avec `FoundryChatClient` et l’ **API Responses**. Ne réintroduisez pas les anciens
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` modèles.
5. **Utilisez la terminologie actuelle**: *Microsoft Foundry* (et non « Azure AI Foundry »), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Configuration

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Prérequis : **Python 3.12+**, l’ **Azure CLI**, et l’accès à un **projet** Microsoft Foundry
avec un modèle de la série GPT-5 déployé. Le fichier README de chaque leçon indique ses propres prérequis et les variables d’environnement
dont il a besoin (voir au niveau de la leçon `.env.example` lorsqu’il est présent).

## Exécution des exemples

La plupart des exemples de la leçon 2 lancent une instance locale de **DevUI** sur un port dédié (par exemple, de 8090 à 8096); le serveur A2A de la leçon 7
écoute sur le port 9000. Consultez la docstring de chaque exemple et son fichier/README pour connaître la commande exacte
et le port. Comme les exemples appellent des points de terminaison Foundry actifs, ils nécessitent un `.env` valide et un `az login`.

## Validation des modifications

Il n’y a pas de suite de tests unitaires ; la validation est statique et en direct :

- **Contrôle statique (doit réussir avant la validation des modifications):** Compilez chaque exemple en bytecode.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Dans Windows PowerShell :
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Liens Markdown:** la tâche `static` de CI exécute `markdown-link-check`
  (la configuration : `.github/workflows/markdown-link-check-config.json`). Vérifiez que tout nouveau lien externe
  aboutit (à une réponse HTTP 200).
- **Test de fumée:** `.github/workflows/smoke-test-hosted-agent.yml` exécute l’action AI Smoke Test
  sur un agent hébergé déployé (`workflow_dispatch`OIDC). L’exécution d’agents en direct nécessite un accès à Azure.

La tâche (`static` de CI) découvre automatiquement les `.py` fichiers ; les nouveaux exemples sont ainsi pris en compte sans modifier le
workflow. Ne validez pas de code qui échoue à `py_compile`.

## Conventions de validation

- Rédigez des validations ciblées avec des messages clairs à l’impératif.
- Ajoutez la mention de co-auteur aux validations assistées par un agent :
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ne validez pas les caches générés, les environnements virtuels ni les fichiers `.env` de (ignorés par Git).

## Où apporter des modifications spécifiques

| Modification | Emplacement |
|--------|----------|
| Présentation du cours / texte des leçons | `lesson-*/README.md` (source uniquement — ne modifiez jamais `translations/`) |
| Code exécutable | `lesson-*/**.py`, `setup_vector_store.py` |
| Dépendances | `requirements.txt` (gardez les versions épinglées) |
| Documentation des variables d’environnement | `.env.example`, au niveau de la leçon `.env.example` |
| CI / contrôle statique | `.github/workflows/` |
| Compétences du cours pour les assistants IA | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->