# Lesson 1: AI Agent Design

Welcome to the first lesson of the  "Building AI Agent from Zero to Production Course"!

In this lesson we will cover:

- Defining what AI Agents Are

- Choosing an agent type and understanding who owns its orchestration
  
- Discuss the AI Agent Application we are building  

- Identify the required tools and service for each agent
  
- Architect our Agent Application
  
Let's start by defining the what are agent and why we would use them inside an application.

> **Before you start the course.** This first lesson is conceptual — there is no code to run.
> From [Lesson 2](../lesson-2-agent-development/README.md) onward you will need: an **Azure
> subscription** with access to **Microsoft Foundry**, a deployed **GPT-5 series model** (for
> example `gpt-5.1` — avoid the retired GPT-4o / GPT-4.1), **Python 3.12+**, and the **Azure CLI**
> (`az login`). See [What You Need](../README.md#what-you-need) in the course README for the full
> list and links.

## What Are AI Agents?

![What Are AI Agents?](./images/what-are-ai-agents.png)

If this is your first time exploring how to build an AI Agent, you might have questions on how to exactly define what an AI Agent is.

For a simple way to define what an AI Agent is by the components that make it:

**Large Language Model** - The LLM will power both the ability to process natural language from the user to interpret the task they want to complete as well as interpret the descriptions of the tools available to complete those tasks.

**Tools** - These will be functions, APIs , data stores and other services that the LLM can choose to use to complete the tasks requested by the user.

**Memory** - This how we store both short term and long term interactions between the AI Agent and the user. Storing and retrieving this information is important to making improvements and saving user preferences over time.

## Choosing an agent type

Before choosing tools, decide how much of the agent you need to own. Microsoft describes agent
types within each platform, so a Foundry prompt agent and a Microsoft 365 declarative agent
aren't interchangeable names. Start with this production question: **who owns the orchestration
and runtime — Microsoft or you?** Orchestration is the logic that chooses the next model call,
tool, specialist or approval step. Managed hosting doesn't necessarily mean Microsoft owns that
logic: a hosted agent runs your code on Foundry-managed infrastructure.

### Start with the platform and ownership boundary

Use this overview to match the amount of control to your onboarding scenario, rather than
choosing the most flexible option by default.

| Platform and option | What you provide | Who owns orchestration and execution? | Choose it when |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | A model, instructions and supported tools, saved as a versioned configuration | Foundry runs the agent and coordinates its model and tools; you invoke it through the Responses API | Instructions and supported tools cover the task, with no custom runtime code |
| **Foundry Agent Service: voice-based prompt agent** | The voice agent's configuration | Foundry manages orchestration; clients connect through Voice Live | You need real-time spoken interaction without hosting voice orchestration |
| **Foundry Agent Service: hosted agent** | Your code and framework, packaged as a container | You own the application logic; Foundry supplies the endpoint, identity, scaling, sessions and observability | You need custom orchestration, middleware, state, branching, human approvals or multi-agent flows |
| **Microsoft 365 Copilot: declarative agent** | Instructions, knowledge and actions | Copilot supplies its orchestrator and models, with no extra engine hosting | You want to extend Copilot within its existing orchestration and Microsoft 365 controls |
| **Microsoft 365 Copilot: custom engine agent** | Your models and orchestration | You own the engine and arrange hosting outside Microsoft 365 | You need complex or autonomous workflows, or agent-to-agent collaboration |

This course uses **Microsoft Foundry**. A hosted agent can use Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK or another framework; the container is the deployment boundary,
not a requirement to use one particular orchestration library. Long-running resilience for hosted
agents became generally available on **28 October 2026**. That availability doesn't make every
application resilient automatically: keep recovery and duplicate-action handling in your design.

Calling the **Responses API directly** is another option when your application owns the
definition and doesn't need a saved agent resource. Don't confuse that pattern with deploying a
versioned prompt agent or a hosted application. Foundry declarative workflows (preview) retired
on **1 December 2026**; for new custom workflows, use code-based orchestration with Microsoft
Agent Framework in a hosted agent.

### Treat the Microsoft Copilot harness as a runtime choice

The **Microsoft Copilot harness** supplies a Microsoft-managed agent loop. It chooses steps as
work progresses, calls tools, applies reusable skills, works with files in a sandbox and
delegates bounded work to built-in subagents. It isn't a fourth Foundry agent type.

In Foundry, the harness entered **public preview on 28 October 2026**. Select it for a
**prompt agent** that needs multi-step tool, skill, file or command work without making your
team operate the loop. The resource remains a prompt agent, invoked through its agent-specific
Responses API endpoint. Its capabilities include file-system, shell, web-fetch and subagent
tools, skills packaged in `SKILL.md` folders, and compatible MCP tools. Each conversation has a
separate sandboxed workspace.

> **Key point:** In Foundry, select the Microsoft Copilot harness **(preview)** only when
> creating the agent; switching an existing agent isn't supported. Bring-your-own-model isn't
> supported with this runtime. Microsoft doesn't recommend the preview for production workloads.

Copilot Studio also offers the Microsoft Copilot harness alongside its standard harness.
Natural-language authoring **(preview)** replaces explicit topic authoring; skills replace
prompt tools, and hooks replace topics for lifecycle behavior. It includes native Code
Interpreter and memory **(preview)**, with usage-based billing in **Copilot Credits**.
Studio's upgrade **(preview)** can create a new harness agent from a standard agent; don't
assume Foundry's selection limits apply identically across platforms.

### Keep production decisions separate

Choose a Microsoft-managed loop when the supported behavior is enough. Choose a hosted agent
when you need to own the framework, orchestration, middleware, dependencies or process model.
In either case, review identities, tool permissions, approval boundaries, tracing and cost before
deployment. A managed runtime doesn't remove responsibility for what your tools do.

For Microsoft 365 users, declarative agents inherit Microsoft 365 security, compliance and
Responsible AI controls. Custom engine agents give you control but leave your engine's security
and compliance responsibilities with you. Foundry agents can also be published to Microsoft
Teams and Microsoft 365 Copilot: where users meet an agent doesn't determine who owns its engine.

> **Key point:** Want Microsoft to run the decision loop? Choose a declarative agent or Foundry
> prompt agent; consider the Copilot harness **(preview)** in Foundry only after accepting its
> preview terms. Need to own that loop? Choose a custom engine agent or Foundry hosted agent.

### Why this course uses a hosted agent

Your Developer Onboarding Agent spans **Employee Search**, **Task Recommendation** and
**Code Assistant** responsibilities. Microsoft Agent Framework lets you own their routing,
handoffs and multi-agent orchestration instead of depending on a fixed managed loop. **This is
why Lesson 4 deploys a hosted agent.** That deployment deliberately starts with one tool-using
agent covering employee search, learning and coding, not the full specialist workflow; Lessons 2–3
teach handoffs, and Lesson 7 adds networked peers. A hosted agent preserves that path to custom
orchestration without requiring you to manage the hosting infrastructure yourself.

## Our AI Agent Use Case

![What Are We Building?](./images/what-are-we-building.png)

For this course, we are going to build an AI Agent application that helps new developers onboard to our AI Agent Development Team!

Before we do any development work, the first step to creating  a successful AI Agent application, is defining clear scenarios on how we expect our users to work with our AI Agents.

For this application, we will work with these scenarios:

**Scenario 1**:  A new employee joins our organization and wants to know more about the team they joined and how to connect with them.

**Scenario 2:** A new employee wants to know what would the best first task for them to start working on.

**Scenario 3:** A new employee wants to gather learning resources and code samples to help them get started on completing this task.

## Identifying the Tools and Services

Now that we have these scenarios created, the next step is to map them to the tools and services that our AI agents will need to complete these tasks.

This process falls under the category of Context Engineering as we will are going focus on making sure that our AI Agents have the right context at the right time to complete the tasks.

Let's do this scenario by scenario and perform good agentic design by listing each agent's task, tools and desired outcomes.

![Agent Design](./images/agent-design.png)

### Scenario 1 - Employee Search Agent

**Task** -   Answer questions about employees in the organization such as join date, current team, location and last position.

**Tools** - Datastore of current employee list and org chart

**Outcomes** - Able to retrieve information from the datastore to answer general organziational questions and specific questions about employees.

### Scenario 2 - Task Recommendation Agent

**Task** - Based on the new employee's developer experience, come up with 1-3 issues that the new employee can work on.

**Tools** - GitHub MCP Server to get open issues and build a developer profile

**Outcomes** - Able to read the last 5 commits of a GitHub Profile and open issues on a GitHub project and make recommendations based on a match

### Scenario 3 -  Code Assistant Agent

**Task** - Based on the Open Issues that were recommended by the "Task Recommendation" Agent, research and provide resources and generate code snippets for to help the employee.

**Tools** - Microsoft Learn MCP to find resources; a coding model to generate custom code snippets.

**Outcomes** - If you ask for additional coding help, the workflow uses Microsoft Learn MCP to
find resources, then hands off to the Coding Agent to generate snippets with explanations.
The shipped coding sample generates code with the model; it doesn't run that code in Code
Interpreter.

## Architecting our Agent Application

Now that we have defined each of our Agents, lets create an architecture diagram that will help us understand how each agent will work together and separately depending on the task:

![Agent Architecture](./images/agent-architecture.png)

## Next Steps

Now that we have design each agent and our agentic system, lets move on to the next lesson where we will develop each of these agents!

## Resources

- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use the Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents powered by the Microsoft Copilot harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry declarative workflow retirement and migration](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Resilience for long-running hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Next:** [Lesson 2 — Agent Development](../lesson-2-agent-development/README.md)
