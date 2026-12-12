# Lesson 1: AI Agent Design

For dis lesson, you go design assistant wey go help developer for im first week for work. You go choose the agent type, decide who go control how work dey pass between specialists, and match each onboarding task with the tools and data wey e need.

> **Before you start the course.** Dis first lesson na about concepts — no code dey to run.
> From [Lesson 2](../lesson-2-agent-development/README.md) go forward, you go need: **Azure
> subscription** wey get access to **Microsoft Foundry**, deployed **`gpt-5.1` model**
> (`gpt-5-codex` for coding tasks), **Python 3.12+**, and the **Azure CLI**
> (`az login`). See [Wetin You Need](../README.md#what-you-need) for the course README to see the complete
> list and links.

## Wetin Be AI Agents?

![Wetin Be AI Agents?](../../../translated_images/pcm/what-are-ai-agents.47a544a1d03481ab.webp)

Agent dey use model and instructions decide how e go carry out task. For example, when new employee ask “Who dey manage my team?”, the employee agent suppose find the answer, no be to guess am.

- **Model and instructions:** The model dey interpret the request; im instructions dey explain im work and when e suppose check the directory.
- **Tools:** Tool dey allow the agent do something outside the model, like search file or ask API for open issues.
- **Conversation state:** State dey carry context from one turn to another. To remember something across separate conversations, you need design how to store and retrieve am; e no dey happen automatically.

## How to choose agent type

Before you choose tools, decide how much of the agent you need to control. Microsoft dey describe agent
types within each platform, so Foundry prompt agent and Microsoft 365 declarative agent
no be names wey you fit use for the same thing. Start with dis production question: **who dey control the orchestration
and runtime — Microsoft or you?** Orchestration na the logic wey dey choose the next model call,
tool, specialist or approval step. Managed hosting no necessarily mean say Microsoft dey control that
logic: hosted agent dey run your code on infrastructure wey Foundry manage.

### Start with the platform and who controls wetin

Use dis overview match the level of control to your onboarding scenario, instead of
choosing the option wey flexible pass by default.

| Platform and option | Wetin you provide | Who dey control orchestration and execution? | Choose am when |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Model, instructions and supported tools, wey dem save as versioned configuration | Foundry dey run the agent and coordinate im model and tools; you dey invoke am through the Responses API | Instructions and supported tools fit handle the task, without custom runtime code |
| **Foundry Agent Service: voice-based prompt agent** | The voice agent configuration | Foundry dey manage orchestration; clients dey connect through Voice Live | You need real-time voice interaction without hosting voice orchestration |
| **Foundry Agent Service: hosted agent** | Your code and framework, wey you package as container | You dey control the application logic; Foundry dey provide the endpoint, identity, scaling, sessions and observability | You need custom orchestration, middleware, state, branching, human approvals or multi-agent flows |
| **Microsoft 365 Copilot: declarative agent** | Instructions, knowledge and actions | Copilot dey provide im orchestrator and models, without extra engine hosting | You wan extend Copilot within im existing orchestration and Microsoft 365 controls |
| **Microsoft 365 Copilot: custom engine agent** | Your models and orchestration | You dey control the engine and arrange hosting outside Microsoft 365 | You need complex or autonomous workflows, or collaboration between agents |

Dis course dey use **Microsoft Foundry**. Hosted agent fit use Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK or another framework; na the container be the deployment boundary,
no be requirement to use one particular orchestration library. Resilience for long-running hosted
agents become generally available on **28 October 2026**. Dat availability no mean say every
application go automatically become resilient: include recovery and how to handle duplicate actions for your design.

To call the **Responses API directly** na another option when your application dey control the
definition and no need saved agent resource. No confuse dat pattern with deploying
versioned prompt agent or hosted application. Foundry declarative workflows (preview) dem retire am
on **1 December 2026**; for new custom workflows, use code-based orchestration with Microsoft
Agent Framework inside hosted agent.

### See the Microsoft Copilot harness as runtime choice

The **Microsoft Copilot harness** dey provide agent loop wey Microsoft manage. E dey choose steps as
work dey progress, call tools, apply reusable skills, work with files inside sandbox and
give built-in subagents work wey get clear limits. E no be fourth Foundry agent type.

For Foundry, the harness enter **public preview on 28 October 2026**. Select am for
**prompt agent** wey need multi-step tool, skill, file or command work without making your
team manage the loop. The resource still be prompt agent, wey you invoke through im agent-specific
Responses API endpoint. Wetin e fit do include file-system, shell, web-fetch and subagent
tools, skills wey dem package inside `SKILL.md` folders, and compatible MCP tools. Each conversation get
separate sandboxed workspace.

> **Important point:** For Foundry, select the Microsoft Copilot harness **(preview)** only when
> you dey create the agent; dem no support switching existing agent. Bring-your-own-model no
> dey supported with dis runtime. Microsoft no recommend the preview for production workloads.

Compare the two runtimes for the [saved agent lab](../lesson-2-agent-development/saved-agents/README.md):
first ask default prompt agent for checklist, then ask the harness to save one and read am for the next turn.

Copilot Studio also dey offer the Microsoft Copilot harness alongside im standard harness.
Natural-language authoring **(preview)** dey replace explicit topic authoring; skills dey replace
prompt tools, and hooks dey replace topics for lifecycle behavior. E include native Code
Interpreter and memory **(preview)**, with billing based on usage for **Copilot Credits**.
Studio upgrade **(preview)** fit create new harness agent from standard agent; no
assume say Foundry selection limits apply exactly the same way across platforms.

### Keep production decisions separate

Choose loop wey Microsoft manage when the supported behavior dey enough. Choose hosted agent
when you need to control the framework, orchestration, middleware, dependencies or process model.
For either case, review identities, tool permissions, approval boundaries, tracing and cost before
deployment. Managed runtime no remove your responsibility for wetin your tools dey do.

For Microsoft 365 users, declarative agents dey inherit Microsoft 365 security, compliance and
Responsible AI controls. Custom engine agents dey give you control but leave your engine security
and compliance responsibilities for your hand. You fit also publish Foundry agents to Microsoft
Teams and Microsoft 365 Copilot: where users meet agent no determine who dey control im engine.

> **Important point:** You want make Microsoft run the decision loop? Choose declarative agent or Foundry
> prompt agent; consider the Copilot harness **(preview)** for Foundry only after you accept im
> preview terms. You need to control dat loop? Choose custom engine agent or Foundry hosted agent.

### Why dis course dey use hosted agent

Your Developer Onboarding Agent dey cover **Employee Search**, **Task Recommendation** and
**Code Assistant** responsibilities. Microsoft Agent Framework dey let you control their routing,
handoffs and multi-agent orchestration instead of depending on fixed managed loop. **Na dis be
why Lesson 4 dey deploy hosted agent.** Dat deployment deliberately start with one agent wey dey use tools
to cover employee search, learning and coding, no be the full specialist workflow; Lessons 2–3
dey teach handoffs, and Lesson 7 dey add networked peers. Hosted agent dey keep dat path to custom
orchestration open without requiring you to manage the hosting infrastructure yourself.

## How We Go Use Our AI Agent

![Wetin We Dey Build?](../../../translated_images/pcm/what-are-we-building.1ff3b9a752eb8570.webp)

For dis course, we go build AI Agent application wey go help new developers settle into our AI Agent Development Team!

Before we start any development work, the first step to create successful AI Agent application na to define clear scenarios for how we expect our users to work with our AI Agents.

For dis application, we go work with dese scenarios:

**Scenario 1**:  New employee join our organization and wan know more about the team wey dem join and how to connect with them.

**Scenario 2:** New employee wan know the best first task wey dem fit start to work on.

**Scenario 3:** New employee wan gather learning resources and code samples to help dem start and complete dis task.

## How to Identify the Tools and Services

Now wey we don create dese scenarios, the next step na to match dem with the tools and services wey our AI agents go need to complete dese tasks.

Dis process fall under Context Engineering because we go focus on making sure say our AI Agents get the right context at the right time to complete the tasks.

Make we handle am scenario by scenario and use good agentic design by listing each agent task, tools and desired outcomes.

![Agent Design](../../../translated_images/pcm/agent-design.07edb7ae37f47803.webp)

### Scenario 1 - Employee Search Agent

**Task** - Answer questions about employees for the organization, like when dem join, their current team, location and last position.

**Tools** - Datastore of current employee list and org chart

**Outcomes** - Fit retrieve information from the datastore to answer general questions about the organization and specific questions about employees.

### Scenario 2 - Task Recommendation Agent

**Task** - Based on the new employee developer experience, suggest 1-3 issues wey the new employee fit work on.

**Tools** - GitHub MCP Server to get open issues and build developer profile

**Outcomes** - Match developer recent visible commits with open issues for repository wey dem specify. If the available history too short to make recommendation, explain wetin dey missing.

### Scenario 3 - Code Assistant Agent

**Task** - Based on the Open Issues wey the "Task Recommendation" Agent recommend, research and provide resources and generate code snippets to help the employee.

**Tools** - Microsoft Learn MCP to find resources; coding model to generate custom code snippets.

**Outcomes** - If you ask for additional coding help, the workflow go use Microsoft Learn MCP to
find resources, then hand off to the Coding Agent to generate snippets with explanations.
The coding sample wey come with am dey generate code with the model; e no dey run dat code inside Code
Interpreter.

## How to Design Our Agent Application Architecture

Now wey we don define each of our Agents, make we create architecture diagram wey go help us understand how each agent go work together and separately depending on the task:

![Agent Architecture](../../../translated_images/pcm/agent-architecture.4fd5efa371e77a3c.webp)

For Lesson 2, the GitHub task recommender dey run separately. Copy recommended issue into the onboarding workflow if you want help to research am or write code for am. The workflow itself dey route work between the employee, learning and coding specialists.

## Next Steps

Now wey we don design each agent and our agentic system, make we move to the next lesson where we go develop each of dese agents!

## Resources

- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use the Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents wey the Microsoft Copilot harness power for Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry declarative workflow retirement and migration](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Resilience for long-running hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Next:** [Lesson 2 — Agent Development](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->