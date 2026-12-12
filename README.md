# Building AI Agents from Zero to Production

![Building AI Agents from Zero to Production](./images/repo-thumbnail.png)

### 🌐 Multi-Language Support

#### Translations maintained with [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabic](./translations/ar/README.md) | [Bengali](./translations/bn/README.md) | [Bulgarian](./translations/bg/README.md) | [Burmese (Myanmar)](./translations/my/README.md) | [Chinese (Simplified)](./translations/zh-CN/README.md) | [Chinese (Traditional, Hong Kong)](./translations/zh-HK/README.md) | [Chinese (Traditional, Macau)](./translations/zh-MO/README.md) | [Chinese (Traditional, Taiwan)](./translations/zh-TW/README.md) | [Croatian](./translations/hr/README.md) | [Czech](./translations/cs/README.md) | [Danish](./translations/da/README.md) | [Dutch](./translations/nl/README.md) | [Estonian](./translations/et/README.md) | [Finnish](./translations/fi/README.md) | [French](./translations/fr/README.md) | [German](./translations/de/README.md) | [Greek](./translations/el/README.md) | [Hebrew](./translations/he/README.md) | [Hindi](./translations/hi/README.md) | [Hungarian](./translations/hu/README.md) | [Indonesian](./translations/id/README.md) | [Italian](./translations/it/README.md) | [Japanese](./translations/ja/README.md) | [Kannada](./translations/kn/README.md) | [Khmer](./translations/km/README.md) | [Korean](./translations/ko/README.md) | [Lithuanian](./translations/lt/README.md) | [Malay](./translations/ms/README.md) | [Malayalam](./translations/ml/README.md) | [Marathi](./translations/mr/README.md) | [Nepali](./translations/ne/README.md) | [Nigerian Pidgin](./translations/pcm/README.md) | [Norwegian](./translations/no/README.md) | [Persian (Farsi)](./translations/fa/README.md) | [Polish](./translations/pl/README.md) | [Portuguese (Brazil)](./translations/pt-BR/README.md) | [Portuguese (Portugal)](./translations/pt-PT/README.md) | [Punjabi (Gurmukhi)](./translations/pa/README.md) | [Romanian](./translations/ro/README.md) | [Russian](./translations/ru/README.md) | [Serbian (Cyrillic)](./translations/sr/README.md) | [Slovak](./translations/sk/README.md) | [Slovenian](./translations/sl/README.md) | [Spanish](./translations/es/README.md) | [Swahili](./translations/sw/README.md) | [Swedish](./translations/sv/README.md) | [Tagalog (Filipino)](./translations/tl/README.md) | [Tamil](./translations/ta/README.md) | [Telugu](./translations/te/README.md) | [Thai](./translations/th/README.md) | [Turkish](./translations/tr/README.md) | [Ukrainian](./translations/uk/README.md) | [Urdu](./translations/ur/README.md) | [Vietnamese](./translations/vi/README.md)

> **Prefer to Clone Locally?**
>
> This repository includes 50+ language translations which significantly increases the download size. To clone without translations, use sparse checkout:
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
> This gives you everything you need to complete the course with a much faster download.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## A course teaching you the fundamentals of the AI Agent Development Lifecycle

[![GitHub license](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub contributors](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub issues](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub pull-requests](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Getting Started

This course has lessons covering the fundamentals of building and deploying AI Agents.

Each lesson builds on the previous one, so we recommend starting from the beginning and working your way through to the end.

If you want to explore more about AI Agent topics, you can check out the [AI Agents For Beginners Course](https://aka.ms/ai-agents-beginners).

### Meet Other Learners, Get Your Questions Answered

If you get stuck or have any questions about building AI Agents, join our dedicated Discord Channel in the [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### What You Need

Lessons 1 and 5 focus on design and production decisions. The other lessons include runnable samples. You can [fork this repo](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) to create your own copy.

This course currently uses the following:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — a project with a deployed **GPT-5 series** model (for example `gpt-5.1`). Do **not** use the retired GPT-4o / GPT-4.1 models.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — sign in with `az login` before running any sample
- **Python 3.12 or later**

Please ensure you have access to these services before getting started.

**Model lifecycle:** Foundry models retire on a published schedule. As of 10 December 2026, Microsoft Learn lists `gpt-5-codex` (the coding agent's model) retiring on **17 March 2027** and `gpt-5.1` on **13 July 2027**; newer GPT-5 and GPT-6 models are generally available. Most text-agent samples read the deployment name from an environment variable such as `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` or `MODEL_DEPLOYMENT`; some require it, while others provide a default. To move to a newer model, deploy it and change the sample's variable or saved agent configuration. A few manifests set a model directly, including Lesson 8's `azure.yaml`. Check the [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) before you start. A weekly CI check warns when a model this course names is close to retirement.

### Develop in a Container

The [devcontainer configuration](./.devcontainer/devcontainer.json) uses the public
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` image and provides Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, and Python and Bicep
extensions for VS Code. It also works in GitHub Codespaces. The `3-` prefix pins the
image's major version; `3.12` pins Python to the version used by the course CI.
Container setup needs no private registry or Azure sign-in.

1. For local development, install Docker Desktop (or another Docker-compatible runtime) and the VS Code **Dev Containers** extension, then start Docker.
2. Open this repository in VS Code and run **Dev Containers: Reopen in Container** from the Command Palette, or create a Codespace for the repository.
3. Wait for setup to install the root Python requirements in `/home/vscode/.venvs/course`, selected automatically for Python and new terminals. Do not activate a virtual environment created on your host OS.
4. Create a root `.env` from [`.env.example`](./.env.example), preserving any existing values, and fill in your Microsoft Foundry project and model settings.
5. In the container terminal, sign in with `az login --use-device-code`. For deployment lessons, also run `azd auth login --use-device-code`.

Follow the lesson instructions to run samples. DevUI ports **8090-8096**, the A2A
server port **9000**, and ChatKit ports **3000** and **8001** are forwarded automatically.
No agents are started and no Azure resources are provisioned during container setup.

Lesson 4 has additional backend, hosted-agent, and frontend dependencies. Follow its
[setup instructions](./lesson-4-agentdeployment/README.md), using separate
virtual environments for its Python components so that each uses its own requirements.
Install frontend packages with `npm ci`
from its frontend directory.

The dev container's Python 3.12 can run the course samples and ChatKit. For the
hosted runtime itself, use its Python 3.13 Dockerfile or the lesson's `azd` source
deployment; both select the runtime independently of the dev container.

When using browser-based GitHub Codespaces, start the frontend from that directory
with its forwarded hostname explicitly allowed by running
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

The container can access the host Docker daemon to build lesson 4 images. Only open
trusted repositories in it, because Docker access grants control over the host daemon.
Azure credentials are not mounted from your host; sign in inside the container again
after rebuilding it. Existing `.env` files are never overwritten by container setup.

> **💰 Cost & cleanup.** The hands-on lessons create real Azure resources — a Microsoft Foundry
> project, a model deployment, a vector store, and (in Lessons 4–6) hosted agents and toolboxes.
> These can incur cost while they exist. When you finish a lesson — or the course — delete the
> resources you no longer need. The simplest approach is to put everything in a dedicated resource
> group and delete the whole group when you're done:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> You can also delete individual agents, vector stores, and toolboxes from the Foundry portal.

> **Note on models.** This course serves all models through **Microsoft Foundry**. It does **not**
> use *GitHub Models*, which retired on **July 30, 2026** — Microsoft Foundry is the
> official migration path. If you have older code that calls GitHub Models, point it at a Foundry
> model deployment instead.

Start with [Choosing an agent type](./lesson-1-agent-design/README.md#choosing-an-agent-type)
to compare Foundry prompt and hosted agents, the Microsoft Copilot harness **(preview)** in
Foundry, and Microsoft 365 Copilot agents. The course keeps the Developer Onboarding Agent's
logic in your code while Foundry manages its production hosting.

To see the difference in code, run the [saved prompt agent and managed harness lab](./lesson-2-agent-development/saved-agents/README.md). The default prompt agent returns an onboarding checklist. The harness example saves it to a conversation workspace and reads it back on the next turn. Use [Lesson 4](./lesson-4-agentdeployment/README.md) instead when you need Foundry to run your own Python process. Check the [Foundry availability table](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) before choosing a model, tool, or preview runtime.

## 🗃️ Lessons

| **Lesson**         | **Description**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agent Design](./lesson-1-agent-design/README.md)       | An introduction to our "Developer Onboarding" Agent Use Case and how to design effective agents  |
| [Agent Development](./lesson-2-agent-development/README.md)  | Using the Microsoft Agent Framework (MAF), build a set of specialised agents to help new developers onboard.       |
| [Agent Evaluations](./lesson-3-agent-evals/README.md)  | Using Microsoft Foundry, find out how well our AI Agents are performing and how to improve them. |
| [Agent Deployment](./lesson-4-agentdeployment/README.md)   | Using Microsoft Foundry hosted agents and OpenAI ChatKit, see how to deploy an AI Agent into production.       |
| [Production Hosted Agents](./lesson-5-hosted-agents-production/README.md)   | Take a hosted agent to enterprise production: Hosted Agents vs Capability Hosts, bring-your-own storage, memory, and governance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Define tools once and govern them centrally: build a toolbox, consume it from an agent via one MCP endpoint, and version tools safely.       |
| [Multi-Agent & A2A](./lesson-7-multi-agent-a2a/README.md)   | Compose agents as networked services: expose an agent over the open Agent-to-Agent (A2A) protocol and consume a remote agent as a peer.       |
| [Hosted Agents on Your Own AKS (Preview)](./lesson-8-hosted-agents-on-aks/README.md)   | Run a hosted agent on a Kubernetes cluster you operate: bring-your-own AKS, the shared operating model, a cluster preflight check, and a deploy walkthrough.       |
| [Agent Optimizer (Preview)](./lesson-9-agent-optimizer/README.md)   | Improve an agent with an evaluation-driven loop: score a baseline, let the Agent Optimizer propose candidates, then review and apply the winner.       |
| [Routines (Preview)](./lesson-10-routines/README.md)   | Run an agent on a schedule or in response to an event, read the run history, and delete routines so they stop spending tokens.       |
| [Voice Agents](./lesson-11-voice-agents/README.md)   | Give an agent a voice: create a managed voice agent, talk to it from Python without a microphone, and cover the event flow, latency and security.       |
| [Production Monitoring](./lesson-12-production-monitoring/README.md)   | Operate an agent after launch: send traces to Application Insights, query them with KQL, and score live traffic with continuous evaluation (preview).       |
| [CI/CD for Agents](./lesson-13-agent-cicd/README.md)   | Keep agents from regressing: run evaluations and smoke tests in GitHub Actions and promote a tested version to production.       |
| [Memory and Skills (Preview)](./lesson-14-memory-and-skills/README.md)   | Give an agent long-term memory across conversations, and package reusable, versioned skills you attach to agents.       |


## Validate the samples

The [course validation workflow](./.github/workflows/smoke-test-hosted-agent.yml) runs on pull requests, pushes to `main`, and weekly. The weekly run catches changes outside this repo, including dependencies, new azd or Foundry extension releases, and moved documentation. These jobs need network access to install packages, but **no Azure account, model deployment, PAT or real `.env`**.

| Check | Reproduce locally |
| --- | --- |
| Python sample behavior and SDK compatibility | Use a **separate virtual environment** in the repository root (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, matching its runtime), and `lesson-4-agentdeployment/chatkit-server` (3.12). In each, run `python -m pip install -r requirements.txt`, `python -m pip check`, then `python -m unittest discover -v -s tests`. |
| Dev container | CI builds the full `.devcontainer` configuration, including its features and `postCreateCommand`, then runs `python -m pip check` and the root test suite as `vscode` in the course virtual environment. To reproduce, rebuild the dev container in VS Code or Codespaces and run those checks in its terminal. The repository contract tests also require its Python version to match the course CI matrix. |
| Repository contracts | Part of the root suite (`tests/test_repository_contracts.py`). It fails when an azd definition points at a missing entry point, Dockerfile or project folder, reads an undocumented variable, or has a test suite that CI does not run. It also scans sources for retired models, legacy clients and live identifiers or secrets. |
| ChatKit frontend | From `lesson-4-agentdeployment/chatkit-server/frontend`, run `npm ci` and `npm run build` with Node.js 22. |
| Deployment packaging | CI compiles the optional registry Bicep, builds the Lesson 4 hosted and Lesson 8 AKS agent Docker images from their pinned requirements, and probes `/readiness` on each. It runs `azd ai agent doctor --local-only` with a non-routable test endpoint on every `azure.yaml` in the course (hosted, managed harness and [AKS-hosted](./lesson-8-hosted-agents-on-aks/README.md) today). Pull requests use pinned azd and extension versions (`.github/azd-extensions.txt`); the weekly run also installs the newest with `azd ext install microsoft.foundry`. It does not deploy an agent. |
| Workflow syntax | CI runs actionlint on the course workflow and Lesson 13's deploy and evaluation templates. Locally, run `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Documented azd commands | `python .github/scripts/check_azd_docs.py` checks Markdown examples and GitHub Actions `run:` blocks, failing when an `azd` command, subcommand or flag is absent from the installed CLI. Run it after installing the extensions listed in `.github/azd-extensions.txt`; it needs no sign-in. |
| Model lifecycle | On the weekly run, `python .github/scripts/check_model_lifecycle.py` compares every model the sources name with [Learn's retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). It warns 180 days before retirement and fails 60 days before. |
| Documentation and syntax | CI compiles tracked Python files and checks local paths, anchors and public links in the source Markdown. Generated translations are not edited. |

**What requires Azure:** local checks cannot establish that a model is available in your region, an identity can read your data, or an agent gives a useful answer. To smoke-test an **existing** deployment, run **Foundry course validation → Run workflow** on `main`. Choose `hosted`, `prompt`, or `harness` and supply the corresponding agent name. The prompt/harness check verifies the saved runtime, sends a prompt through its agent-scoped Responses endpoint, requires completed nonempty text, and cleans up its conversation. The hosted check uses the [Lesson 4 smoke cases](./lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Neither job deploys an agent.

Configure repository variable `FOUNDRY_PROJECT_ENDPOINT`, and secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID` for an [OIDC-federated GitHub identity](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) with **Foundry User** access to the test project. Model and tool calls can incur charges. Use [Lesson 3](./lesson-3-agent-evals/README.md) for quality evaluation; a successful smoke test is not a quality score.

## 🎒 Other Courses

Our team produces other courses! Check out:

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

This project welcomes contributions and suggestions.  Most contributions require you to agree to a
Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant us
the rights to use your contribution. For details, visit <https://cla.opensource.microsoft.com>.

When you submit a pull request, a CLA bot will automatically determine whether you need to provide
a CLA and decorate the PR appropriately (e.g., status check, comment). Simply follow the instructions
provided by the bot. You will only need to do this once across all repos using our CLA.

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
For more information see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or
contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.

## Trademarks

This project may contain trademarks or logos for projects, products, or services. Authorized use of Microsoft
trademarks or logos is subject to and must follow
[Microsoft's Trademark & Brand Guidelines](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Use of Microsoft trademarks or logos in modified versions of this project must not cause confusion or imply Microsoft sponsorship.
Any use of third-party trademarks or logos is subject to those third-parties' policies.

## Getting Help

If you get stuck or have any questions about building AI apps, join:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

If you have product feedback or errors while building visit:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)
