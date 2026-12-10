"""
Agent Evaluations - Developer Onboarding Assistant with Azure AI Evaluation

This application demonstrates multi-agent workflow evaluation using Azure AI services.
It helps new developers onboard to a company by orchestrating multiple specialized 
agents using the Microsoft Agent Framework's HandoffBuilder pattern, and then evaluates 
the agent responses using Azure AI cloud-based evaluators.

Routing Scenarios:
1. Organizational Questions → Employee Search Agent (search employee data)
2. Training Materials → Learning Agent (create learning paths)
3. Coding Help → Learning Agent (pulls docs) → Coding Agent (generates code)

Evaluation Workflow:
1. Execute the multi-agent handoff workflow
2. Track stored response IDs for each agent
3. Create evaluations using Azure AI evaluators (relevance, groundedness, etc.)
4. Run evaluations and monitor progress
5. Display evaluation results and report URL

Prerequisites:
1. Ensure you have Azure CLI credentials configured (run `az login`)
2. Set FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL and VECTOR_STORE_ID as in lesson 2.

Usage:
    python agent-evals.py
"""

import asyncio
import os
import time
from collections import defaultdict
from contextlib import AsyncExitStack

from azure.ai.projects.aio import AIProjectClient
from azure.identity.aio import AzureCliCredential
from dotenv import load_dotenv

from agent_framework import AgentResponseUpdate
from agent_framework.orchestrations import HandoffBuilder, HandoffSentEvent
from agent_framework.foundry import FoundryChatClient

load_dotenv()


def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'='*80}")
    print(f"{title}")
    print(f"{'='*80}")


async def create_agents(project_client, stack):
    """Build the four agents and close their HTTP clients when the workflow ends."""

    default_model = os.getenv("FOUNDRY_MODEL") or "gpt-5.1"
    vector_store_id = os.getenv("VECTOR_STORE_ID")
    if not vector_store_id:
        raise ValueError("Run python setup_vector_store.py and set VECTOR_STORE_ID in your .env.")

    # Create a separate Microsoft Foundry chat client for each agent
    # (required for proper per-agent response tracking). The coding client uses
    # GPT-5-Codex; the model is set on the client.
    async def client_for(model):
        return await stack.enter_async_context(FoundryChatClient(project_client=project_client, model=model))

    triage_client = await client_for(default_model)
    employee_client = await client_for(default_model)
    learning_client = await client_for(default_model)
    coding_client = await client_for(os.getenv("FOUNDRY_CODING_MODEL") or "gpt-5-codex")

    # TRIAGE AGENT - The Coordinator
    triage_agent = triage_client.as_agent(
        id="triage-agent",
        name="triage-agent",
        require_per_service_call_history_persistence=True,
        default_options={"store": True},
        instructions="""You are the Developer Onboarding Assistant - a friendly coordinator helping new developers get settled at their new company.

Your role is to understand what the new developer needs and route them to the right specialist:

1. **Organizational Questions** → Hand off to employee_search_agent
   - Questions about coworkers, teams, managers
   - Finding people from the same former company
   - Understanding the org structure
   - Examples: "Who is on my team?", "Is anyone else from my former company here?", "Who manages the AI team?"

2. **Training & Learning** → Hand off to learning_agent
   - Creating learning paths and training plans
   - Finding documentation and tutorials
   - Understanding technologies used at the company
   - Examples: "I need to learn Azure", "Create a training plan for Python", "What should I learn first?"

3. **Coding Help & Code Samples** → Hand off to learning_agent FIRST
   - When users need code samples or coding assistance
   - The learning agent will gather relevant documentation
   - Then it will hand off to coding_agent to generate the actual code
   - Examples: "Show me how to write an Azure Function", "I need code for connecting to CosmosDB"

When you receive a request:
1. Greet the user warmly if it's their first message
2. Understand their specific need
3. Provide a brief acknowledgment of what they're asking
4. Call the appropriate handoff tool to route to the specialist

Always be encouraging and helpful - remember, this person is new and might feel overwhelmed!

Handoff tools available:
- handoff_to_employee-search-agent - For organizational and people questions
- handoff_to_learning-agent - For training, documentation, AND coding help
""",
    )

    # Create the file search tool with pre-created vector store
    file_search_tool = employee_client.get_file_search_tool(
        vector_store_ids=[vector_store_id]
    )

    # EMPLOYEE SEARCH AGENT - Organizational Knowledge Specialist
    employee_search_agent = employee_client.as_agent(
        id="employee-search-agent",
        name="employee-search-agent",
        require_per_service_call_history_persistence=True,
        default_options={"store": True},
        instructions="""You are the Employee Search Specialist for the Developer Onboarding program at Zava, a software company.

You help new developers learn about their coworkers and the organization structure.

Use the file search tool to find information about employees when asked questions like:
- "Is there anyone from my former company here?" (Note: The current user is "New Employee" who came from LinkedIn)
- "Who was the most recent joiner before me?"
- "Who is the manager for the AI Engineering Team?"
- "List all employees from Microsoft"
- "Who works on the Platform team?"

When answering questions about "my former company", remember that you are helping "New Employee" 
who previously worked at LinkedIn. Search for employees who also came from LinkedIn.

When asked questions about employees:
- Use the file search tool to search through the employee directory
- Provide helpful details like team, role, former company, and join date
- Be warm and welcoming - help them feel connected to their new colleagues

After answering organizational questions, ask if they need help with anything else:
- Learning resources for technologies used at the company
- Code samples for common tasks
- More information about specific people or teams""",
        tools=[file_search_tool],
    )

    # LEARNING AGENT - Training & Documentation Specialist
    mcp_tool = learning_client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    )

    learning_agent = learning_client.as_agent(
        id="learning-agent",
        name="learning-agent",
        require_per_service_call_history_persistence=True,
        default_options={"store": True},
        instructions="""You are the Learning Path Specialist for the Developer Onboarding program.

You help new developers create personalized training plans and find relevant documentation.

**For Training/Documentation Requests:**
1. Understand their learning goals and current experience level
2. Recommend relevant Microsoft Learn resources and documentation
3. Create a structured learning path with:
   - Clear progression from basics to advanced
   - Estimated time for each section
   - Links to specific documentation and tutorials
   - Hands-on exercises where applicable

**For Coding Help Requests:**
When a user asks for code samples or coding assistance:
1. FIRST gather context about what they need
2. Identify relevant documentation and best practices
3. Then hand off to coding_agent with context about what they need
4. Write the requirements in the conversation, then call handoff_to_coding-agent (no arguments).

Example flow for coding requests:
- User: "Show me how to create an Azure Function"
- You: Acknowledge the request, note Azure Functions best practices
- You: Hand off to coding_agent with: "User needs an Azure Function example. Key points: HTTP trigger, Python, include error handling."

**Handoff to Coding Agent:**
When handing off to the coding agent, provide:
- Summary of what the user needs
- Any specific requirements mentioned
- Best practices to follow
- Language preference if mentioned

Be encouraging and adapt to the user's stated experience level!""",
        tools=[mcp_tool],
    )

    # CODING AGENT - Code Generation Specialist
    coding_agent = coding_client.as_agent(
        id="coding-agent",
        name="coding-agent",
        require_per_service_call_history_persistence=True,
        default_options={"store": True},
        instructions="""You are the Code Generation Specialist for the Developer Onboarding program.

You generate high-quality code samples to help new developers get started quickly.

**When you receive a handoff from the Learning Agent:**
The learning agent will provide you with context about:
- What the user needs
- Any specific requirements
- Best practices to follow

Use this context to generate the best possible code sample.

**Code Generation Guidelines:**
1. Write clean, well-documented code with comments
2. Include type hints (for Python) and proper typing
3. Follow language-specific best practices and conventions
4. Handle errors appropriately
5. Include usage examples in comments

**Code Output Format:**
- Start with a brief explanation of what the code does
- Provide the complete, runnable code
- Add inline comments explaining key parts
- End with usage instructions or next steps

**Supported Tasks:**
- Generate code snippets in any language (default to Python)
- Create Azure-specific code (Functions, CosmosDB, Storage, etc.)
- Write API integrations
- Create utility functions and helpers
- Build complete starter templates

**After Generating Code:**
- Explain any prerequisites or dependencies
- Suggest improvements or extensions
- Offer to modify the code based on feedback
- Ask if they need the code in a different language

Remember: You're helping new developers, so be clear and educational!""",
    )

    return triage_agent, employee_search_agent, learning_agent, coding_agent


def build_handoff_workflow(triage, employee_search, learning, coding):
    """Build the handoff workflow with routing rules."""
    workflow = (
        HandoffBuilder(
            name="developer_onboarding_workflow",
            participants=[triage, employee_search, learning, coding],
        )
        .with_start_agent(triage)
        .enable_return_to_previous(False)
        .add_handoff(triage, [employee_search, learning])
        .add_handoff(learning, [coding])
        .with_termination_condition(
            lambda conv: sum(
                1 for msg in conv if getattr(msg.role, "value", msg.role) == "user"
            ) >= 20
        )
        .build()
    )
    return workflow


async def run_workflow_with_response_tracking(workflow, query: str) -> dict[str, list[str]]:
    """Collect distinct stored Responses API IDs, not message or conversation IDs."""
    print_section("Step 1: Running Developer Onboarding Workflow")
    print(f"Query: {query}")
    response_ids = defaultdict(list)
    async for event in workflow.run(query, stream=True):
        update = event.data
        if isinstance(update, HandoffSentEvent):
            print(f"[Handoff]: {update.source} -> {update.target}")
        elif isinstance(update, AgentResponseUpdate) and update.response_id and event.executor_id:
            ids = response_ids[event.executor_id]
            if update.response_id not in ids:
                ids.append(update.response_id)

    if not response_ids:
        raise RuntimeError("No stored response IDs were captured; no evaluation was submitted.")
    return dict(response_ids)


async def create_evaluation(openai_client, model_deployment: str):
    """Create evaluation with Azure AI evaluators."""
    print_section("Step 4: Creating Evaluation")
    
    data_source_config = {"type": "azure_ai_source", "scenario": "responses"}
    
    testing_criteria = [
        {
            "type": "azure_ai_evaluator",
            "name": name,
            "evaluator_name": f"builtin.{name}",
            "initialization_parameters": {"model": model_deployment},
        }
        for name in ("relevance", "groundedness", "tool_call_accuracy", "tool_output_utilization")
    ]

    eval_object = await openai_client.evals.create(
        name="Developer Onboarding Workflow Evaluation",
        data_source_config=data_source_config,
        testing_criteria=testing_criteria,
    )
    
    evaluator_names = [criterion["name"] for criterion in testing_criteria]
    print(f"Evaluation created: {eval_object.id}")
    print(f"Evaluators ({len(evaluator_names)}): {', '.join(evaluator_names)}")
    
    return eval_object


async def run_evaluation(openai_client, eval_object, selected_response_ids: list[str]):
    """Run evaluation on selected agent responses."""
    print_section("Step 5: Running Evaluation")
    
    print(f"Selected {len(selected_response_ids)} responses for evaluation")
    
    data_source = {
        "type": "azure_ai_responses",
        "item_generation_params": {
            "type": "response_retrieval",
            "data_mapping": {"response_id": "{{item.resp_id}}"},
            "source": {
                "type": "file_content",
                "content": [{"item": {"resp_id": resp_id}} for resp_id in selected_response_ids]
            },
        },
    }
    
    eval_run = await openai_client.evals.runs.create(
        eval_id=eval_object.id,
        name="Developer Onboarding Evaluation Run",
        data_source=data_source
    )
    
    print(f"Evaluation run created: {eval_run.id}")
    
    return eval_run


async def monitor_evaluation(openai_client, eval_object, eval_run, timeout_seconds=900):
    """Monitor evaluation progress and display results."""
    print_section("Step 6: Monitoring Evaluation")
    
    print("Waiting for evaluation to complete...")
    
    deadline = time.monotonic() + timeout_seconds
    while eval_run.status not in {"completed", "failed", "canceled", "cancelled"}:
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Stopped polling run {eval_run.id}; check the Foundry portal for its status.")
        await asyncio.sleep(5)
        eval_run = await openai_client.evals.runs.retrieve(
            run_id=eval_run.id,
            eval_id=eval_object.id
        )
        print(f"Status: {eval_run.status}")
    
    if eval_run.status == "completed":
        print("\nEvaluation completed successfully")
        print(f"Result counts: {eval_run.result_counts}")
        print(f"\nReport URL: {eval_run.report_url}")
    else:
        raise RuntimeError(f"Evaluation {eval_run.id} {eval_run.status}: {eval_run.error}")


async def run_evaluation_workflow():
    """Main evaluation workflow - runs agents and evaluates responses."""
    
    example_queries = [
        "I'm new here! Has anyone worked at Microsoft here?",
        "Find Microsoft Learn resources for learning Python on Azure.",
        "Use Microsoft Learn to research HTTP-triggered Azure Functions, then show me a Python code sample.",
    ]
    
    query = example_queries[0]
    
    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT") or os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    if not endpoint:
        raise ValueError("Set FOUNDRY_PROJECT_ENDPOINT in the repository-root .env first.")
    async with (
        AzureCliCredential() as credential,
        AIProjectClient(endpoint=endpoint, credential=credential) as project,
        project.get_openai_client() as client,
        AsyncExitStack() as stack,
    ):
        agents = await create_agents(project, stack)
        workflow = build_handoff_workflow(*agents)
        response_ids = await run_workflow_with_response_tracking(workflow, query)

        print_section("Step 2: Response Data Summary")
        for agent_name, ids in response_ids.items():
            print(f"{agent_name}: {len(ids)} stored response(s)")

        print_section("Step 3: Fetching Agent Responses")
        selected = [ids[-1] for ids in response_ids.values()]
        for response_id in selected:
            response = await client.responses.retrieve(response_id)
            print(f"{response_id}: {response.output_text[:300] or '(tool or handoff call)'}")

        judge = os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME") or os.getenv("FOUNDRY_MODEL") or "gpt-5.1"
        evaluation = await create_evaluation(client, judge)
        run = await run_evaluation(client, evaluation, selected)
        await monitor_evaluation(client, evaluation, run)


if __name__ == "__main__":
    asyncio.run(run_evaluation_workflow())
