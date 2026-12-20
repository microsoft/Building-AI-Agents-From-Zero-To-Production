# How to Build AI Agents from Zero reach Production

![How to Build AI Agents from Zero reach Production](../../translated_images/pcm/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Support for Plenty Languages

#### Translations wey [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabic](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgarian](../bg/README.md) | [Burmese (Myanmar)](../my/README.md) | [Chinese (Simplified)](../zh-CN/README.md) | [Chinese (Traditional, Hong Kong)](../zh-HK/README.md) | [Chinese (Traditional, Macau)](../zh-MO/README.md) | [Chinese (Traditional, Taiwan)](../zh-TW/README.md) | [Croatian](../hr/README.md) | [Czech](../cs/README.md) | [Danish](../da/README.md) | [Dutch](../nl/README.md) | [Estonian](../et/README.md) | [Finnish](../fi/README.md) | [French](../fr/README.md) | [German](../de/README.md) | [Greek](../el/README.md) | [Hebrew](../he/README.md) | [Hindi](../hi/README.md) | [Hungarian](../hu/README.md) | [Indonesian](../id/README.md) | [Italian](../it/README.md) | [Japanese](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Korean](../ko/README.md) | [Lithuanian](../lt/README.md) | [Malay](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Nigerian Pidgin](./README.md) | [Norwegian](../no/README.md) | [Persian (Farsi)](../fa/README.md) | [Polish](../pl/README.md) | [Portuguese (Brazil)](../pt-BR/README.md) | [Portuguese (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Romanian](../ro/README.md) | [Russian](../ru/README.md) | [Serbian (Cyrillic)](../sr/README.md) | [Slovak](../sk/README.md) | [Slovenian](../sl/README.md) | [Spanish](../es/README.md) | [Swahili](../sw/README.md) | [Swedish](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Turkish](../tr/README.md) | [Ukrainian](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamese](../vi/README.md)

> **You Fit Clone Am Locally?**
>
> Dis repository get more than 50 language translations wey dey make the download size much bigger. To clone am without translations, use sparse checkout:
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
> Dis go give you everything wey you need to finish the course, and the download go much faster.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Course wey dey teach you the basics of AI Agent Development Lifecycle

[![GitHub license](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub contributors](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub issues](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub pull-requests](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![We Welcome PRs](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Start Here

Dis course get lessons wey cover the basics of how to build and deploy AI Agents.

Each lesson dey build on the one before am, so we recommend make you start from the beginning and continue reach the end.

If you wan learn more about AI Agent topics, you fit check [AI Agents For Beginners Course](https://aka.ms/ai-agents-beginners).

### Meet Other Learners, Get Answers to Your Questions

If you jam problem or get any questions about building AI Agents, join our special Discord Channel inside [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Wetin You Need

Lessons 1 and 5 focus on design and production decisions. The other lessons get samples wey you fit run. You fit [fork dis repo](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) to create your own copy.

Dis course dey use these things for now:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — project wey get deployed **GPT-5 series** model (for example `gpt-5.1`). No **ever** use the retired GPT-4o / GPT-4.1 models.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — sign in with `az login` before you run any sample
- **Python 3.12 or newer**

Abeg make sure say you fit access these services before you start.

**Model lifecycle:** Foundry dey retire models according to a published schedule. As of 10 December 2026, Microsoft Learn show say `gpt-5-codex` (the coding agent model) go retire on **17 March 2027** and `gpt-5.1` on **13 July 2027**; newer GPT-5 and GPT-6 models dey generally available. Most text-agent samples dey read the deployment name from an environment variable like `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` or `MODEL_DEPLOYMENT`; some need am, while others get default value. To move to a newer model, deploy am and change the sample variable or the agent configuration wey you save. Some manifests set model directly, including Lesson 8 `azure.yaml`. Check the [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) before you start. Weekly CI check dey warn when any model wey dis course name go soon retire.

### Develop Inside Container

The [devcontainer configuration](../../.devcontainer/devcontainer.json) dey use the public
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` image and get Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, and Python and Bicep
extensions for VS Code. E still dey work for GitHub Codespaces. The `3-` prefix dey pin the
image major version; `3.12` dey pin Python to the version wey the course CI dey use.
You no need private registry or Azure sign-in to set up the container.

1. For local development, install Docker Desktop (or another Docker-compatible runtime) and the VS Code **Dev Containers** extension, then start Docker.
2. Open dis repository for VS Code and run **Dev Containers: Reopen in Container** from the Command Palette, or create Codespace for the repository.
3. Wait make setup install the root Python requirements inside `/home/vscode/.venvs/course`, wey e automatically choose for Python and new terminals. No activate virtual environment wey you create for your host OS.
4. Create root `.env` from [`.env.example`](../../.env.example), keep any values wey already dey there, then fill in your Microsoft Foundry project and model settings.
5. For the container terminal, sign in with `az login --use-device-code`. For deployment lessons, run `azd auth login --use-device-code`.

Follow the lesson instructions to run samples. E go automatically forward DevUI ports **8090-8096**, the A2A
server port **9000**, and ChatKit ports **3000** and **8001** .
Container setup no dey start any agents or provision any Azure resources.

Lesson 4 get extra backend, hosted-agent, and frontend dependencies. Follow its
[setup instructions](./lesson-4-agentdeployment/README.md), and use separate
virtual environments for its Python components so each one dey use its own requirements.
Install frontend packages with `npm ci`
from its frontend directory.

The dev container Python 3.12 fit run the course samples and ChatKit. But for the
hosted runtime itself, use its Python 3.13 Dockerfile or the lesson `azd` source
deployment; both dey choose the runtime separately from the dev container.

When you dey use browser-based GitHub Codespaces, start the frontend from that directory
and explicitly allow its forwarded hostname by running
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

The container fit access the host Docker daemon to build Lesson 4 images. Open only
repositories wey you trust inside am, because Docker access dey give control over the host daemon.
E no dey mount Azure credentials from your host; sign in again inside the container
after you rebuild am. E no dey overwrite existing `.env` files during container setup.

> **💰 Cost and cleanup.** The hands-on lessons dey create real Azure resources — Microsoft Foundry
> project, model deployment, vector store, and (for Lessons 4–6) hosted agents and toolboxes.
> These fit cost money while dem dey active. When you finish lesson — or the course — delete the
> resources wey you no need again. The easiest way na to put everything for one resource
> group and delete the whole group when you don finish:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> You fit still delete individual agents, vector stores, and toolboxes from the Foundry portal.

> **Note about models.** Dis course dey serve all models through **Microsoft Foundry**. E no **ever**
> use *GitHub Models*, wey retire on **July 30, 2026** — Microsoft Foundry na the
> official migration path. If your old code dey call GitHub Models, point am to a Foundry
> model deployment instead.

Start with [Choosing an agent type](./lesson-1-agent-design/README.md#choosing-an-agent-type)
to compare Foundry prompt and hosted agents, the Microsoft Copilot harness **(preview)** for
Foundry, and Microsoft 365 Copilot agents. The course dey keep the Developer Onboarding Agent
logic inside your code while Foundry dey manage its production hosting.

To see the difference for code, run the [saved prompt agent and managed harness lab](./lesson-2-agent-development/saved-agents/README.md). The default prompt agent dey return onboarding checklist. The harness example dey save am to a conversation workspace and read am back on the next turn. Use [Lesson 4](./lesson-4-agentdeployment/README.md) instead when you need Foundry to run your own Python process. Check the [Foundry availability table](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) before you choose model, tool, or preview runtime.

## 🗃️ Lessons

| **Lesson**         | **Description**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agent Design](./lesson-1-agent-design/README.md)       | Introduction to our “Developer Onboarding” Agent use case and how to design effective agents  |
| [Agent Development](./lesson-2-agent-development/README.md)  | Using Microsoft Agent Framework (MAF), build a group of specialised agents to help new developers get onboard.       |
| [Agent Evaluations](./lesson-3-agent-evals/README.md)  | Use Microsoft Foundry to find out how well our AI Agents dey perform and how to improve dem. |
| [Agent Deployment](./lesson-4-agentdeployment/README.md)   | Use Microsoft Foundry hosted agents and OpenAI ChatKit to see how to deploy AI Agent to production.       |
| [Production Hosted Agents](./lesson-5-hosted-agents-production/README.md)   | Take hosted agent to enterprise production: Hosted Agents vs Capability Hosts, bring-your-own storage, memory, and governance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Set tools one time and manage dem centrally: build toolbox, use am from agent through one MCP endpoint, and safely version tools.       |
| [Multi-Agent & A2A](./lesson-7-multi-agent-a2a/README.md)   | Join agents together as network services: make agent available through the open Agent-to-Agent (A2A) protocol and use remote agent as another agent.       |
| [Hosted Agents for Your Own AKS (Preview)](./lesson-8-hosted-agents-on-aks/README.md)   | Run hosted agent on Kubernetes cluster wey you dey manage: bring-your-own AKS, shared way of operating am, cluster preflight check, and deployment walkthrough.       |
| [Agent Optimizer (Preview)](./lesson-9-agent-optimizer/README.md)   | Make agent better through evaluation-driven process: score the baseline, allow Agent Optimizer suggest options, then review and apply the best one.       |
| [Routines (Preview)](./lesson-10-routines/README.md)   | Run agent on schedule or when event happen, check run history, and delete routines so dem go stop using tokens.       |
| [Voice Agents](./lesson-11-voice-agents/README.md)   | Give agent voice: create managed voice agent, talk to am from Python without microphone, and explain event flow, latency and security.       |
| [Production Monitoring](./lesson-12-production-monitoring/README.md)   | Manage agent after launch: send traces to Application Insights, query dem with KQL, and score live traffic with continuous evaluation (preview).       |
| [CI/CD for Agents](./lesson-13-agent-cicd/README.md)   | Stop agents from getting worse: run evaluations and smoke tests in GitHub Actions and promote tested version to production.       |
| [Memory and Skills (Preview)](./lesson-14-memory-and-skills/README.md)   | Give agent long-term memory across conversations, and package reusable, versioned skills wey you fit attach to agents.       |


## Check say the samples dey work

The [course validation workflow](../../.github/workflows/smoke-test-hosted-agent.yml) dey run for pull requests, pushes to `main`, and every week. The weekly run dey catch changes outside this repo, including dependencies, new azd or Foundry extension releases, and documentation wey don move. These jobs need network access to install packages, but dem no need **Azure account, model deployment, PAT or real `.env`**.

| Check | Run am again for your computer |
| --- | --- |
| Python sample behavior and SDK compatibility | Use **different virtual environment** for the repository root (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, to match the runtime), and `lesson-4-agentdeployment/chatkit-server` (3.12). For each one, run `python -m pip install -r requirements.txt`, `python -m pip check`, then `python -m unittest discover -v -s tests`. |
| Dev container | CI dey build the complete `.devcontainer` configuration, including the features and `postCreateCommand`, then e dey run `python -m pip check` and the root test suite as `vscode` inside the course virtual environment. To reproduce am, rebuild the dev container for VS Code or Codespaces and run those checks for the terminal. The repository contract tests too need the Python version to match the course CI matrix. |
| Repository contracts | Na part of the root suite (`tests/test_repository_contracts.py`). E go fail if azd definition point to entry point, Dockerfile or project folder wey no dey, read variable wey no get documentation, or get test suite wey CI no dey run. E go also scan sources for retired models, old clients and live identifiers or secrets. |
| ChatKit frontend | From `lesson-4-agentdeployment/chatkit-server/frontend`, run `npm ci` and `npm run build` with Node.js 22. |
| Deployment packaging | CI dey compile the optional registry Bicep, build Lesson 4 hosted and Lesson 8 AKS agent Docker images from their pinned requirements, and check `/readiness` for each one. E dey run `azd ai agent doctor --local-only` with test endpoint wey no fit route, for every `azure.yaml` inside the course (hosted, managed harness and [AKS-hosted](./lesson-8-hosted-agents-on-aks/README.md) for now). Pull requests dey use pinned azd and extension versions (`.github/azd-extensions.txt`); the weekly run dey also install the newest ones with `azd ext install microsoft.foundry`. E no dey deploy agent. |
| Workflow syntax | CI dey run actionlint on the course workflow and Lesson 13 deploy and evaluation templates. To run am locally, use `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Documented azd commands | `python .github/scripts/check_azd_docs.py` dey check Markdown examples and GitHub Actions `run:` blocks, and go fail if any `azd` command, subcommand or flag no dey inside the installed CLI. Run am after you install the extensions wey dem list for `.github/azd-extensions.txt`; you no need sign in. |
| Model lifecycle | For the weekly run, `python .github/scripts/check_model_lifecycle.py` dey compare every model wey the sources mention with [Learn retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). E dey warn 180 days before retirement and fail 60 days before. |
| Documentation and syntax | CI dey compile tracked Python files and check local paths, anchors and public links for the source Markdown. E no dey edit generated translations. |

**Wetin need Azure:** local checks no fit confirm whether model dey available for your region, identity fit read your data, or agent dey give useful answer. To smoke-test **existing** deployment, run **Foundry course validation → Run workflow** on `main`. Choose `hosted`, `prompt`, or `harness` and provide the matching agent name. The prompt/harness check dey confirm the saved runtime, send prompt through its agent-scoped Responses endpoint, require completed text wey no empty, and clean up its conversation. The hosted check dey use the [Lesson 4 smoke cases](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). No one of these jobs dey deploy agent.

Set repository variable `FOUNDRY_PROJECT_ENDPOINT`, and secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID` for [OIDC-federated GitHub identity](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) wey get **Foundry User** access to the test project. Model and tool calls fit cost money. Use [Lesson 3](./lesson-3-agent-evals/README.md) for quality evaluation; successful smoke test no be quality score.

## 🎒 Other Courses

Our team dey create other courses! Check dem out:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j for Beginners](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js for Beginners](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain for Beginners](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agents
[![AZD for Beginners](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI for Beginners](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP for Beginners](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI Agents for Beginners](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generative AI Series
[![Generative AI for Beginners](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Core Learning
[![ML for Beginners](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Data Science for Beginners](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI for Beginners](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersecurity for Beginners](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Web Dev for Beginners](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT for Beginners](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR Development for Beginners](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot Series
[![Copilot for AI Paired Programming](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot for C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot Adventure](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Contributing

This project dey welcome contributions and suggestions. Most contributions go need you to agree to
Contributor License Agreement (CLA) wey dey state say you get the right to grant us, and say you really dey grant us
the rights to use your contribution. For details, visit <https://cla.opensource.microsoft.com>.

When you submit pull request, CLA bot go automatically check whether you need to provide
CLA and mark the PR the right way (for example, status check, comment). Just follow the instructions
wey the bot provide. Na only once you go need do am across all repos wey dey use our CLA.

This project don adopt the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
For more information, see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or
contact [opencode@microsoft.com](mailto:opencode@microsoft.com) if you get any other question or comment.

## Trademarks

This project fit contain trademarks or logos for projects, products, or services. Any allowed use of Microsoft
trademarks or logos must follow
[Microsoft's Trademark & Brand Guidelines](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
If you use Microsoft trademarks or logos for modified versions of this project, no cause confusion or make people think Microsoft dey sponsor am.
Any use of trademarks or logos wey belong to third parties must follow their policies.

## Get Help

If you get stuck or get any question about building AI apps, join:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

If you get product feedback or errors as you dey build, visit:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->