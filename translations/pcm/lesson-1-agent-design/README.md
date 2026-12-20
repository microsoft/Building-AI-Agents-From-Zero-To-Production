# Leson 1: Design AI Agent

For dis leson, you go design assistant for developer first week for work. You go choose agent type, decide who dey handle routing between specialists, and match each onboarding task wit tools and data wey e need.

> **Before You Start the Course.** Dis first lesson na mainly about ideas — no code to run.
> From [Leson 2](../lesson-2-agent-development/README.md) go forward, you go need: one **Azure
> subscription** wey get access to **Microsoft Foundry**, one deployed **`gpt-5.1` model**
> (`gpt-5-codex` for coding tasks), **Python 3.12+**, and the **Azure CLI**
> (`az login`). See [Wetín You Need](../README.md#what-you-need) inside the course README for the full
> list and links.

## Wetín Be AI Agents?

![Wetín Be AI Agents?](../../../translated_images/pcm/what-are-ai-agents.47a544a1d03481ab.webp)

Agent dey use model and instructions to decide how e go do task. For example, when new staff ask “Who dey manage my team?”, the employee agent suppose check the answer, no be to guess.

- **Model and instructions:** The model dey understand the request; the instructions explain the work wey e get and when e suppose check the directory.
- **Tools:** Tool dey allow agent do something outside the model, like search file or ask API about open issues.
- **Conversation state:** State dey carry context between turns. To remember something across separate conversations, you need design how to store and retrieve am; e no dey happen by itself.

## Choosing agent type

Before you choose tools, decide how much of the agent you need to manage. Microsoft dey describe agent
types for each platform, so Foundry prompt agent and Microsoft 365 declarative agent
no be different names for the same thing. Start wit dis production question: **who dey own the orchestration
and runtime — na Microsoft or you?** Orchestration na the logic wey dey choose the next model call,
tool, specialist or approval step. Managed hosting no necessarily mean say Microsoft own that
logic: hosted agent dey run your code for infrastructure wey Foundry manage.

### Start wit platform and who own wetín

Use dis overview to match the level of control to your onboarding situation, instead of
choosing the option wey get the most flexibility by default.

| Platform and option | Wetín you provide | Who dey own orchestration and execution? | Choose am when |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Model, instructions and supported tools, saved as versioned configuration | Foundry dey run the agent and coordinate the model and tools; you call am through Responses API | Instructions and supported tools fit do the task, and no custom runtime code dey needed |
| **Foundry Agent Service: voice-based prompt agent** | The voice agent configuration | Foundry dey manage orchestration; clients dey connect through Voice Live | You need real-time spoken interaction without hosting voice orchestration |
| **Foundry Agent Service: hosted agent** | Your code and framework, packaged as container | You own the application logic; Foundry provide endpoint, identity, scaling, sessions and observability | You need custom orchestration, middleware, state, branching, human approvals or multi-agent flows |
| **Microsoft 365 Copilot: declarative agent** | Instructions, knowledge and actions | Copilot dey provide its orchestrator and models, without extra engine hosting | You wan extend Copilot inside its existing orchestration and Microsoft 365 controls |
| **Microsoft 365 Copilot: custom engine agent** | Your models and orchestration | You own the engine and arrange hosting outside Microsoft 365 | You need complex or autonomous workflows, or agent-to-agent collaboration |

Dis course dey use **Microsoft Foundry**. Hosted agent fit use Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK or another framework; the container na the deployment boundary,
no be requirement to use one particular orchestration library. Long-running resilience for hosted
agents become generally available on **28 October 2026**. That availability no mean say every
application go resilient automatically: include recovery and handling of duplicate actions for your design.

To call the **Responses API directly** na another option when na your application dey own the
definition and e no need saved agent resource. No mix up that pattern wit deploying
versioned prompt agent or hosted application. Foundry declarative workflows (preview) retire
on **1 December 2026**; for new custom workflows, use code-based orchestration wit Microsoft
Agent Framework inside hosted agent.

### See Microsoft Copilot harness as runtime choice

The **Microsoft Copilot harness** dey provide agent loop wey Microsoft manage. E dey choose steps as
work dey move forward, call tools, use reusable skills, work wit files inside sandbox and
give bounded work to built-in subagents. E no be fourth Foundry agent type.

For Foundry, the harness enter **public preview on 28 October 2026**. Choose am for
**prompt agent** wey need multi-step work wit tools, skills, files or commands, without making your
team manage the loop. The resource still be prompt agent, wey you call through its agent-specific
Responses API endpoint. E get file-system, shell, web-fetch and subagent
tools, skills wey dey inside `SKILL.md` folders, and compatible MCP tools. Each conversation get
separate sandboxed workspace.

> **Important point:** For Foundry, choose Microsoft Copilot harness **(preview)** only when
> you dey create the agent; you no fit change an existing agent to am. E no support bring-your-own-model
> wit dis runtime. Microsoft no dey recommend the preview for production workloads.

Compare the two runtimes inside the [saved agent lab](../lesson-2-agent-development/saved-agents/README.md):
first ask default prompt agent to make checklist, then ask the harness to save one and read am for the next turn.

Copilot Studio too get Microsoft Copilot harness beside its standard harness.
Natural-language authoring **(preview)** replace direct topic authoring; skills replace
prompt tools, and hooks replace topics for lifecycle behavior. E include native Code
Interpreter and memory **(preview)**, wit usage-based billing inside **Copilot Credits**.
Studio upgrade **(preview)** fit create new harness agent from standard agent; no
assume say Foundry selection limits apply the same way for every platform.

### Keep production decisions separate

Choose loop wey Microsoft manage when the supported behavior dey enough. Choose hosted agent
when you need to own the framework, orchestration, middleware, dependencies or process model.
For both cases, check identities, tool permissions, approval limits, tracing and cost before
deployment. Managed runtime no remove your responsibility for wetín your tools do.

For Microsoft 365 users, declarative agents dey inherit Microsoft 365 security, compliance and
Responsible AI controls. Custom engine agents give you control, but your engine security
and compliance responsibilities still dey with you. You fit also publish Foundry agents to Microsoft
Teams and Microsoft 365 Copilot: where users meet agent no determine who own its engine.

> **Important point:** You want make Microsoft run the decision loop? Choose declarative agent or Foundry
> prompt agent; think about Copilot harness **(preview)** for Foundry only after you accept its
> preview terms. You need to own the loop? Choose custom engine agent or Foundry hosted agent.

### Why dis course dey use hosted agent

Your Developer Onboarding Agent get work from **Employee Search**, **Task Recommendation** and
**Code Assistant** Microsoft Agent Framework dey let you own their routing,
handoffs and multi-agent orchestration instead of depending on fixed managed loop. **Na
why Lesson 4 dey deploy hosted agent.** That deployment dey start on purpose wit one agent wey use tools to handle employee search, learning and coding, no be the full specialist workflow; Lessons 2–3
go teach handoffs, and Lesson 7 go add networked peers. Hosted agent dey keep the path open for custom
orchestration without making you manage the hosting infrastructure yourself.
It dey keep the path open for custom orchestration, without making you manage the hosting infrastructure yourself.

## Our AI Agent Use Case

![Wetín We Dey Build?](../../../translated_images/pcm/what-are-we-building.1ff3b9a752eb8570.webp)

For dis course, we go build AI Agent application wey dey help new developers settle into our AI Agent Development Team!

Before we start any development work, the first step to create successful AI Agent application na to define clear examples of how we expect users to work wit our AI Agents.

For dis application, we go use these examples:

**Example 1**:  New employee join our organization and wan know more about the team wey dem join and how to connect wit dem.

**Example 2:** New employee wan know the best first task wey e fit start to work on.

**Example 3:** New employee wan gather learning resources and code samples wey go help am start and complete the task.

## Finding the Tools and Services

Now we don create these examples, the next step na to match dem wit the tools and services wey our AI agents go need to finish these tasks.

This process fall under Context Engineering because we go focus on making sure say our AI Agents get the right context for the right time to finish the tasks.

Make we do am one example at a time and do good agentic design by listing each agent task, tools and expected results.

![Agent Design](../../../translated_images/pcm/agent-design.07edb7ae37f47803.webp)

### Example 1 - Employee Search Agent

**Task** - Answer questions about employees for the organization, like when dem join, their current team, location and last position.

**Tools** - Datastore of current employee list and org chart

**Results** - Able to get information from the datastore to answer general questions about the organization and specific questions about employees.

### Example 2 - Task Recommendation Agent

**Task** - Based on the new employee developer experience, suggest 1–3 issues wey the new employee fit work on.

**Tools** - GitHub MCP Server to get open issues and create developer profile

**Results** - Match developer recent commits wey you fit see to open issues inside repository wey dem specify. If the history no long enough to make recommendation, explain wetín dey missing.

### Example 3 - Code Assistant Agent

**Task** - Based on the Open Issues wey the "Task Recommendation" Agent recommend, do research, provide resources and generate code snippets to help the employee.

**Tools** - Microsoft Learn MCP to find resources; coding model to generate custom code snippets.

**Results** - If you ask for more coding help, the workflow dey use Microsoft Learn MCP to
find resources, then hand over to the Coding Agent to generate snippets wit explanations.
The coding sample wey dem provide dey generate code wit the model; e no run that code inside Code
Interpreter.

## Designing Our Agent Application

Now we don define each of our Agents, make we create architecture diagram wey go help us understand how each agent go work together and on its own, depending on the task:

![Agent Architecture](../../../translated_images/pcm/agent-architecture.4fd5efa371e77a3c.webp)

For Lesson 2, the GitHub task recommender dey run separately. Copy one recommended issue into the onboarding workflow if you want help to research am or write code for am. The workflow itself dey route between employee, learning and coding specialists.

## Next Steps

Now we don design each agent and our agentic system, make we move to the next lesson where we go develop each of these agents!

## Resources

- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use Microsoft Copilot harness wit prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents wey Microsoft Copilot harness dey power for Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration wit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry declarative workflow retirement and migration](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Resilience for hosted agents wey dey run for long time](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Next:** [Lesson 2 — Agent Development](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->